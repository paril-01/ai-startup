from __future__ import annotations
import argparse
import csv
import datetime
import importlib.metadata
import io
import json
import os
from pathlib import Path
import platform
import random
import shutil
import subprocess
import sys
import time
import tracemalloc
import uuid
from .inputs import verify_archive, digest
from .evidence import Store, canonical
from .workspace import Workspace, scan
from .language import Language

ROOT = Path.cwd().resolve()
DATA = ROOT/'.dist'
STORE = Store(DATA/'evidence')

def save(path: Path, value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(canonical(value))

def source_digest() -> str:
    paths=sorted((ROOT/'src').rglob('*.py'))+sorted((ROOT/'tests').rglob('*.py'))+sorted((ROOT/'scripts').glob('*'))+sorted((ROOT/'protocols').glob('*.md'))+[ROOT/'pyproject.toml',ROOT/'requirements.lock']
    paths=[p for p in paths if p.is_file()]
    return digest(canonical({p.relative_to(ROOT).as_posix():digest(p.read_bytes()) for p in paths}))

def doctor() -> dict:
    result={'python':sys.version,'executable':sys.executable,'platform':platform.platform(),'cpu_count':os.cpu_count(),
        'disk_free':shutil.disk_usage(ROOT).free,'capabilities':{n:bool(shutil.which(n)) for n in ['codex','docker','wsl','ollama','git']},
        'editor':'disk_only','API_spend_authorized':False,'included_GPT_allowance_understood':False,
        'isolation':'not_qualified','hardware_RAM':'unknown: CIM denied in initial probe'}
    result['cpu_identifier']=platform.processor()
    cli=Path('C:/Users/Paril Rupani/.vscode/extensions/openai.chatgpt-26.51218.51550-win32-x64/bin/windows-x86_64/codex.exe')
    result['bundled_codex']={'exists':cli.is_file(),'observed_version':'0.180.0-alpha.5.1','observed_supported_login_status':'Logged in using ChatGPT',
        'inference_calls':0,'remaining_included_quota':'unknown','fresh_solver_tool_isolation':'not_verified'}
    if (DATA/'isolated-history.json').exists():
        result['isolation']='bubblewrap negative checks passed for historical code; pilot environments and solver boundary unqualified'
    for name,args in [('git',['git','--version']),('ollama',['ollama','list'])]:
        if shutil.which(args[0]):
            record=STORE.command(args,ROOT,30)
            result[name]={'exit_code':record['exit_code'],'evidence_id':record['evidence_id'],'output':record['stdout']}
    save(DATA/'doctor.json',result)
    STORE.put('doctor',result)
    return result

def verify_inputs() -> dict:
    result=verify_archive(ROOT/'Repository_Memory_Evidence.zip')
    rows=result['rows']
    keys=[(r['repo'],r['task'],r['condition'],r['arm']) for r in rows]
    assert len(keys)==len(set(keys))==240
    assert len({r['task'] for r in rows})==12
    assert len({r['repo'] for r in rows})==8
    assert {r['arm'] for r in rows}==set('ABCDR')
    assert {r['condition'] for r in rows}=={'clean','edit','message','edit_message'}
    result.update(tasks=12,projects=8,unique_assignments=240)
    save(DATA/'inputs.json',result)
    STORE.put('inputs',result)
    return {k:v for k,v in result.items() if k!='rows'}

def prepare() -> dict:
    verify_inputs()
    destination=DATA/'verified-original'
    verify_archive(ROOT/'Repository_Memory_Evidence.zip',destination)
    # Work copy may produce run/cache files; original extraction is never executed.
    work=DATA/'reproduction'
    if not work.exists(): shutil.copytree(destination,work)
    rows=json.loads((DATA/'inputs.json').read_text())['rows']
    rng=random.Random(20261228)
    tasks=sorted({r['task'] for r in rows})
    schedule=[]
    for task in tasks:
        cells=[r for r in rows if r['task']==task]
        rng.shuffle(cells)
        schedule.extend(cells)
    manifest={'kind':'development_only','created':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'source_digest':source_digest(),'seed':20261228,'assignments':schedule,'primary_frozen':False}
    path=DATA/'development-manifest.json'
    if not path.exists():
        with path.open('xb') as f:f.write(canonical(manifest))
        STORE.put('manifest',manifest)
    return {'status':'prepared','assignments':len(schedule),'primary_frozen':False}

def reproduce() -> dict:
    prepare()
    work=DATA/'reproductions'/str(uuid.uuid4())
    shutil.copytree(DATA/'verified-original',work)
    # Reuse only object-verified public caches, never saved predictions as full training.
    cache=DATA/'archive/src/cache'
    target=work/'src/cache'
    if cache.exists() and not target.exists(): shutil.copytree(cache,target)
    version=importlib.metadata.version('numpy')
    if version!='2.3.5': raise ValueError('Pinned NumPy 2.3.5 required')
    records=[]
    old_utf8=os.environ.get('PYTHONUTF8')
    os.environ['PYTHONUTF8']='1'
    try:
        for script,args in [('schedules.py',[]),('decision.py',['--check']),('verify.py',['--full'])]:
            records.append(STORE.command([sys.executable,'-X','utf8',str(work/'src'/script),*args],work,1800))
    finally:
        if old_utf8 is None: os.environ.pop('PYTHONUTF8',None)
        else: os.environ['PYTHONUTF8']=old_utf8
    result={'status':'completed' if all(r['exit_code']==0 for r in records) else 'failed',
        'numpy':version,'python':sys.version,'full_retraining':True,'work_directory':str(work),
        'commands':[{'exit_code':r['exit_code'],'evidence_id':r['evidence_id'],'seconds':r['seconds']} for r in records],
        'outputs':{p.name:digest(p.read_bytes()) for p in (work/'src/run').glob('*') if p.is_file()},
        'inputs':{p.relative_to(target).as_posix():digest(p.read_bytes()) for p in target.rglob('*') if p.is_file()}}
    save(DATA/'reproduce.json',result)
    STORE.put('reproduction_result',result)
    return result

def test_system() -> dict:
    record=STORE.command([sys.executable,'-X','utf8','-m','unittest','discover','-s','tests','-v'],ROOT,180)
    result={'label':'HARNESS_ONLY','status':'completed' if record['exit_code']==0 else 'failed','evidence_id':record['evidence_id'],
        'exit_code':record['exit_code'],'output':record['stdout']+record['stderr'],'seconds':record['seconds'],'source_digest':source_digest()}
    save(DATA/'test-system.json',result)
    return result

def qualify() -> dict:
    verify_inputs()
    rows=json.loads((DATA/'inputs.json').read_text())['rows']
    records=[]
    for task in sorted({r['task'] for r in rows}):
        records.append({'task':task,'status':'preflight_pending','broken_behavior':None,'clean_repair':None,
            'compatible_conditions':None,'blinded_intent_review':None,'neutral_checkpoint':None,
            'reason':'Pilot-specific dependency environments, compatible solutions, blinded intent adjudication and neutral checkpoints unqualified. Generic bubblewrap isolation is available; no outcomes scored.'})
    result={'status':'blocked','qualified':0,'candidates':12,'records':records}
    save(DATA/'qualification.json',result)
    return result

def freeze() -> dict:
    prepare()
    record={'kind':'development_freeze','timestamp':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'source_digest':source_digest(),'protocol_sha256':digest((ROOT/'protocols/v1.md').read_bytes()),
        'primary_freeze':'rejected','missing':['qualified_tasks','calibrated_GPT_interface','model_and_effort','quota','isolated_evaluator','blinded_review','final_limits']}
    record['evidence_id']=STORE.put('freeze',record)
    save(DATA/'freeze.json',record)
    return record

def measure() -> dict:
    """Own research code only; no extrapolation to public monorepos."""
    db=DATA/'bench/index.sqlite'
    workspace=Workspace(ROOT/'src/repo_memory',db)
    tracemalloc.start()
    started=time.perf_counter()
    snap=workspace.build(workspace.state()[0])
    cold=time.perf_counter()-started
    bindings=snap['symbols']
    samples=[]
    for i in range(40):
        start=time.perf_counter()
        workspace.exact(snap,bindings[i%len(bindings)])
        samples.append((time.perf_counter()-start)*1000)
    _,peak=tracemalloc.get_traced_memory()
    tracemalloc.stop()
    ordered=sorted(samples)
    result={'scope':'own_research_code_only','files':len(snap['files']),'bytes':snap['bytes'],'symbols':len(bindings),
        'cold_build_seconds':cold,'warm_lookup_ms':{'n':len(samples),'p50':ordered[len(ordered)//2],'p95':ordered[37],'raw':samples},
        'python_tracemalloc_peak_bytes':peak,'db_bytes':sum(p.stat().st_size for p in db.parent.glob('*')),
        'public_monorepo_scaling':'unmeasured','single_edit_p95':'unmeasured','full_rescan_per_lookup':True}
    workspace.close()
    save(DATA/'measure.json',result)
    STORE.put('measure',result)
    return result

def calibrate(response: Path | None = None) -> dict:
    # Real packet containing public pinned source, with no issue labels or future repair.
    if response is not None:
        from .model_host import ManualController
        packet=DATA/'manual-solver-packet'
        if not packet.exists():raise ValueError('Export initial packet first')
        controller=ManualController(packet,Store(DATA/'manual-evidence'))
        event=controller.import_action(response.read_bytes())
        save(packet/'NEXT_PACKET.json',{'provenance':'manual_unscored_interface_probe','last_visible_action':event['action'],
            'observed_tool_result':event['result'],'request':'Return one allowed action using schema.json; no shell or external tools.'})
        return {'status':'actual_manual_probe_imported','scored':False,'evidence_id':event['evidence_id'],
            'next_packet':str(packet/'NEXT_PACKET.json'),'remaining_gate':'Fresh-context provenance, repair calibration and isolated solver boundary remain unverified'}
    public=DATA/'archive/src/cache/train/Lib/pathlib.py'
    if not public.exists():
        result={'status':'blocked','reason':'Pinned public calibration source unavailable'}
    else:
        packet=DATA/'manual-solver-packet'
        packet.mkdir(exist_ok=True)
        (packet/'pathlib.py').write_bytes(public.read_bytes())
        from .model_host import schema as action_schema
        schema=action_schema()
        save(packet/'schema.json',schema)
        prompt='In a fresh GPT chat with only this packet, return exactly one JSON action: read the first 40 lines of pathlib.py. Use {"action":"read","arguments":{"path":"pathlib.py","start":1,"lines":40}}. Do not run shell commands. This is an unscored manual-transfer interface probe, not a repair trial. Return the actual response to the controller; do not claim checks passed.'
        (packet/'PASTE_PROMPT.txt').write_text(prompt,encoding='utf-8')
        save(packet/'provenance.json',{'repo':'python/cpython','revision':'v3.12.0','path':'Lib/pathlib.py','sha256':digest(public.read_bytes()),'stage':'unscored_interface_probe'})
        result={'status':'blocked','packet':str(packet),'next_action':'Open a separate fresh GPT context with only this packet and return its actual JSON action.',
            'repair_calibration':'not_attempted','usage':'unknown','isolation':'manual, not verified'}
    save(DATA/'calibrate.json',result)
    return result

def run_study(study: str) -> dict:
    qualified=qualify()
    result={'study':study,'status':'blocked','real_solver_runs':0,'manual_runs':0,'completed':0,'pending':240 if study=='pilot' else None,
        'reason':'Mandatory qualification, isolated GPT capability and frozen primary protocol unavailable',
        'D':'pending_independent_curator','qualified_tasks':qualified['qualified']}
    save(DATA/(study+'.json'),result)
    STORE.put('study_gate',result)
    return result

def audit() -> dict:
    result=STORE.audit()
    rows=json.loads((DATA/'inputs.json').read_text())['rows']
    assert all(r['status']=='pending' and not r['trace_id'] for r in rows)
    result.update(planned_cells=len(rows),completed=0,real_solver_runs=0,study_complete=False,primary_success_claim_allowed=False)
    from .evaluation import audit_outcomes
    result['outcome_audit']=audit_outcomes(rows,{(r['task'],r['condition'],r['arm']) for r in rows},STORE.root)
    if (DATA/'reproduce.json').exists():
        reproduction=json.loads((DATA/'reproduce.json').read_text())
        work=Path(reproduction.get('work_directory',str(DATA/'reproduction')))/'src/run'
        for name,sha in reproduction['outputs'].items():
            if digest((work/name).read_bytes())!=sha: raise ValueError('Reproduction output changed')
    save(DATA/'audit.json',result)
    return result

def verify_receipts() -> dict:
    checked=[]
    for name,default in [('reproduce-portable',None),('isolated-history',DATA/'isolated-history'),('isolated-numeric',DATA/'isolated-numeric'),('isolated-legacy-full',DATA/'isolated-legacy-full')]:
        path=DATA/(name+'.json')
        if not path.exists():continue
        record=json.loads(path.read_text())
        work=Path(record.get('work_directory',str(default)))
        for filename,sha in record.get('outputs',{}).items():
            if digest((work/'src/run'/filename).read_bytes())!=sha:raise ValueError('Changed experiment output: '+name+'/'+filename)
        checked.append({'experiment':name,'status':record['status'],'evidence_id':record['evidence_id']})
    public=DATA/'public-measurements.json'
    if public.exists():
        metrics=json.loads(public.read_text())
        for metric in metrics:
            provenance=DATA/'public'/metric['repo'].replace('/','__')/'provenance.json'
            original=json.loads(provenance.read_text())
            if metric['commit']!=original['commit']:raise ValueError('Public measurement commit mismatch')
            for filename,sha in original['files'].items():
                if digest((provenance.parent/'source'/filename).read_bytes())!=sha:raise ValueError('Public source modified after measurement')
        checked.append({'experiment':'public-measurements','projects':len(metrics),'sha256':digest(public.read_bytes())})
    return {'status':'verified_receipts','checked':checked}

def report() -> dict:
    reports=ROOT/'reports'
    reports.mkdir(exist_ok=True)
    summary={name:json.loads((DATA/(name+'.json')).read_text()) for name in ['doctor','test-system','reproduce','reproduce-portable','isolated-history','isolated-numeric','isolated-legacy-full','public-measurements','reproduction-comparison','representation-mechanism','measure','qualification','calibrate','pilot','representation','natural','audit','audit-mutations','clean-install'] if (DATA/(name+'.json')).exists()}
    summary.update(real_solver_runs=0,manual_solver_runs=0,commercial_implementation='ON_HOLD',complete_validation=False,
        recommendation='Do not promote. Test restart and broad source reread before investing in language or learned readers.')
    # Public report contains selected metrics only; no raw traces/corpora.
    sanitized={k:{a:b for a,b in v.items() if a not in {'output','inputs','records'}} if isinstance(v,dict) else v for k,v in summary.items()}
    if 'representation-mechanism' in sanitized:
        sanitized['representation-mechanism']=[{k:v for k,v in row.items() if k in {'label','repo','commit','snapshot','same_evidence','source_bytes_sha256','language_program_utf8_bytes','syntax_document_utf8_bytes','token_count','GPT_trials','equal_budget_solver_comparison'}} for row in summary['representation-mechanism']]
    save(reports/'summary.json',sanitized)
    rows=json.loads((DATA/'inputs.json').read_text())['rows']
    with (reports/'per-task.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(['task','repo','planned_cells','qualified','real_runs','A','B','C','D','R'])
        for task in sorted({r['task'] for r in rows}):
            group=[r for r in rows if r['task']==task]
            w.writerow([task,group[0]['repo'],20,0,0,*(['pending']*5)])
    proof={p.name:digest(p.read_bytes()) for p in reports.iterdir() if p.is_file() and p.name!='artifact-index.json'}
    save(reports/'artifact-index.json',{'sanitized_artifacts':proof,'protected_evidence_root':'.dist/evidence','source_digest':source_digest()})
    return {'status':'partial_report_written','real_solver_runs':0,'complete_validation':False}

def validate(resume: bool) -> dict:
    stages=[('doctor',doctor),('verify-inputs',verify_inputs),('prepare',prepare),('test-system',test_system),('reproduce',reproduce),('measure',measure),('qualify',qualify),('calibrate',calibrate),('freeze',freeze),('saved-experiment-receipts',verify_receipts)]
    journal_path=DATA/'progress.json'
    journal=json.loads(journal_path.read_text()) if journal_path.exists() else {}
    current=source_digest()
    for name,fn in stages:
        previous=journal.get(name)
        if resume and previous and previous.get('source_digest')==current and previous.get('status') in {'verified','failed'}:
            continue
        try:
            result=fn()
            status='verified' if result.get('status') not in {'blocked','failed'} and result.get('exit_code',0)==0 and result.get('primary_freeze')!='rejected' else result.get('status','blocked')
        except Exception as exc:
            result={'status':'failed','error':type(exc).__name__+': '+str(exc)}
            status='failed'
            STORE.put('stage_failure',{'stage':name,**result})
        journal[name]={'source_digest':current,'status':status,'result':result}
        save(journal_path,journal)
        print(json.dumps({'stage':name,'status':status}),flush=True)
    for study in ['pilot','representation','natural']: run_study(study)
    audit()
    report()
    (ROOT/'STATUS.md').write_text('# Persistent research status\n\nProduct implementation ON HOLD pending review.\n\n'
        f'Last verification UTC: {datetime.datetime.now(datetime.timezone.utc).isoformat()}\nSource digest: {current}\n\n'
        'See reports/summary.json for measured stages and .dist/progress.json for durable stage records.\n'
        'Zero real solver runs; all 240 pilot cells pending, not failures.\n'
        'Blockers: qualified pilot environments/checkpoints and compatibility proof, calibrated fresh GPT interface with understood quota and enforced tool boundary, independent intent reviewers and D curator. Historical bubblewrap sandbox passed negative checks.\n'
        'Resume: `& \'.research-venv/Scripts/python.exe\' -m repo_memory validate --resume`\n'
        'Resume skips verified stages only when the controller source digest matches; no paid calls implemented or made.\n',encoding='utf-8')
    return {'status':'failed' if any(v['status']=='failed' for v in journal.values()) else 'blocked','complete':False,'journal':str(journal_path)}

def main() -> int:
    p=argparse.ArgumentParser()
    p.add_argument('command',choices=['doctor','verify-inputs','reproduce','prepare','qualify','test-system','calibrate','freeze','run','audit','report','validate','measure'])
    p.add_argument('--resume',action='store_true')
    p.add_argument('--study',choices=['pilot','representation','natural'],default='pilot')
    p.add_argument('--response',type=Path,help='Actual exported manual GPT response; only for calibrate')
    args=p.parse_args()
    commands={'doctor':doctor,'verify-inputs':verify_inputs,'prepare':prepare,'reproduce':reproduce,'qualify':qualify,'test-system':test_system,'calibrate':calibrate,'freeze':freeze,'audit':audit,'report':report,'measure':measure}
    try:
        if args.response is not None and args.command!='calibrate':raise ValueError('--response is only supported for calibrate')
        result=validate(args.resume) if args.command=='validate' else run_study(args.study) if args.command=='run' else calibrate(args.response) if args.command=='calibrate' else commands[args.command]()
        print(json.dumps(result,indent=2))
        return 1 if result.get('status')=='failed' else 2 if result.get('status')=='blocked' or result.get('primary_freeze')=='rejected' else 0
    except Exception as exc:
        print(json.dumps({'status':'failed','error':type(exc).__name__+': '+str(exc)}))
        return 1

if __name__=='__main__': sys.exit(main())
