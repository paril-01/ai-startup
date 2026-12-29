"""CHECK_ONLY corruptions/omissions of genuine receipts, never study outcomes."""
import copy
from pathlib import Path
import shutil
import tempfile
import subprocess
import sys
import uuid
from .evidence import RecordStore
from .evaluation import OutcomePipeline,audit_outcomes,paired_counts
from .records import require
from .records import validate

def verify_negatives(store,manifest_ref,replay):
    pipeline=OutcomePipeline(store,manifest_ref,replay);results=[]
    executions=[(ref,store.load(ref,'execution')) for ref in store.registered('executions').values()]
    by_condition={pipeline.assignments[e['assignment_ref']]['condition']:(ref,e) for ref,e in executions}
    base_ref,base=by_condition['base'];fix_ref,fix=by_condition['fix']
    assignment=pipeline.assignments[fix['assignment_ref']];selectors=fix['selectors'];details=store.json(fix['details_ref'])
    def reject(name,fn):
        try:fn()
        except (ValueError,KeyError,FileNotFoundError,TypeError) as exc:
            results.append(dict(id=name,category='CHECK_ONLY',expected='reject',observed='reject',reason=str(exc)))
        else:raise AssertionError('Invalid evidence accepted: '+name)
    reject('wrong-revision-receipt',lambda:pipeline.execution(base_ref,fix['assignment_ref'],fix['attempt_id']))
    missing_tree=copy.deepcopy(assignment);missing_tree['source_digest']=None
    reject('missing-assignment-tree-digest',lambda:validate(missing_tree))
    missing_checkpoint=copy.deepcopy(assignment);missing_checkpoint['checkpoint_digest']=None
    reject('missing-checkpoint-digest',lambda:validate(missing_checkpoint))
    duplicate_manifest=copy.deepcopy(pipeline.manifest);duplicate_manifest['assignments']+=duplicate_manifest['assignments'][:1]
    reject('duplicate-v2-assignment-reference',lambda:validate(duplicate_manifest))
    changed=copy.deepcopy(details);changed['source_files']={}
    reject('missing-source-digest',lambda:pipeline.check_details(changed,assignment,selectors,0))
    stale=copy.deepcopy(details);stale['source_files']['boltons/dictutils.py']=base['source_digest']
    reject('stale-source-digest',lambda:pipeline.check_details(stale,assignment,selectors,0))
    zero=copy.deepcopy(details);zero['cases']=[]
    reject('zero-executed-tests',lambda:pipeline.check_details(zero,assignment,selectors,0))
    skipped=copy.deepcopy(details);skipped['cases'][0]['status']='skipped'
    reject('skipped-test',lambda:pipeline.check_details(skipped,assignment,selectors,0))
    assertions=copy.deepcopy(details);assertions['cases'][0]['assertions']=0
    reject('zero-assertions',lambda:pipeline.check_details(assertions,assignment,selectors,0))
    duplicate=copy.deepcopy(details);duplicate['cases'].append(duplicate['cases'][0])
    reject('duplicated-test',lambda:pipeline.check_details(duplicate,assignment,selectors,0))
    reject('wrapper-hides-failure',lambda:pipeline.check_details(store.json(base['details_ref']),pipeline.assignments[base['assignment_ref']],base['selectors'],0))
    criterion=next(store.load(ref,'criterion') for ref in store.load(store.registered('outcomes')['p17/fix'],'terminal')['criterion_refs']
                   if store.load(ref,'criterion')['criterion']=='behavior')
    missing=copy.deepcopy(criterion);missing['execution_refs']=[]
    with tempfile.TemporaryDirectory(prefix='CHECK_ONLY_') as temp:
        target=Path(temp)/'records';shutil.copytree(store.root,target);s=RecordStore(target)
        p=OutcomePipeline(s,manifest_ref,replay);missing_ref=s.put_record(missing)
        command=subprocess.run([sys.executable,'--version'],capture_output=True,check=True)
        unrelated=copy.deepcopy(fix);unrelated['execution_id']='CHECK_ONLY-'+str(uuid.uuid4())
        unrelated['command']=[sys.executable,'--version'];unrelated['exit_code']=command.returncode
        unrelated['stdout_ref']=s.artifact(command.stdout);unrelated['stderr_ref']=s.artifact(command.stderr)
        ur=s.put_record(unrelated);s.bind('executions',unrelated['execution_id'],ur)
        reject('v2-unrelated-successful-command',lambda:p.execution(ur,fix['assignment_ref'],fix['attempt_id']))
        from .inputs import digest
        results[-1]['actual_command_receipt']={'recipe':['python','--version'],'exit_code':command.returncode,
            'stdout_sha256':digest(command.stdout),'stderr_sha256':digest(command.stderr),'stdout':command.stdout.decode('utf-8','replace')}
        wrong=copy.deepcopy(base);wrong['execution_id']='CHECK_ONLY-'+str(uuid.uuid4())
        wrong['assignment_ref']=fix['assignment_ref'];wrong['attempt_id']=fix['attempt_id']
        wr=s.put_record(wrong);s.bind('executions',wrong['execution_id'],wr)
        reject('v2-wrong-source-binding',lambda:p.execution(wr,fix['assignment_ref'],fix['attempt_id']))
        reject('missing-criterion-checks',lambda:p.criterion(missing_ref,fix['assignment_ref'],fix['attempt_id']))
        obligation=copy.deepcopy(p.manifest);obligation['review_obligations']=['behavior'];p.manifest=obligation
        cref=s.put_record(criterion)
        reject('unresolved-adjudication',lambda:p.criterion(cref,fix['assignment_ref'],fix['attempt_id']))
        reject('immutable-attempt-replacement',lambda:s.bind('attempts',fix['attempt_id'],base_ref))
        reject('duplicate-execution-identity',lambda:s.bind('executions',fix['execution_id'],base_ref))
        raw=target/(fix['stdout_ref']+'.json');raw.write_bytes(raw.read_bytes()+b' ')
        reject('altered-output',s.audit)
    rows=[dict(task=assignment['task'],condition=assignment['condition'],arm=assignment['arm'],status='completed',success=True)]
    reject('self-declared-paired-success',lambda:paired_counts(rows))
    plans=[dict(task=a['task'],condition=a['condition'],arm=a['arm'],status='pending') for a in pipeline.assignments.values()]
    pending=audit_outcomes(plans,{(r['task'],r['condition'],r['arm']) for r in plans},store.root)
    require(not pending['study_complete'] and pending['attempted']==0,'Pending-only roster counted')
    results.append(dict(id='pending-only-roster',category='CHECK_ONLY',expected='incomplete; zero attempts',observed='incomplete; zero attempts'))
    reject('duplicated-assignment',lambda:audit_outcomes(plans+plans[:1],{(r['task'],r['condition'],r['arm']) for r in plans},store.root))
    require(pipeline.run().summary['gpt_attempts']==0,'Historical control promoted to GPT')
    results.append(dict(id='historical-scope-only',category='CHECK_ONLY',expected='zero GPT attempts',observed='zero GPT attempts'))
    return results
