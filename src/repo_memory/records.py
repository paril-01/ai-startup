"""Versioned controller-owned evidence contracts. No record can attest itself."""
from __future__ import annotations
import datetime as dt
import math
import re
from typing import Any

SCHEMA = 'repo-memory-evidence/v2'
CRITERIA = ('behavior', 'regression', 'compatibility', 'preserved', 'instructions')
STATUSES = {'planned','excluded','blocked','attempted','completed','failed','timeout','crash','abstained','quarantined','awaiting_review'}
FIELDS = {
    'artifact': {'media_type','content_hex','sha256'},
    'assignment': {'assignment_id','task','condition','arm','category','source_revision','source_digest','checkpoint_digest','source_files','evaluator_id','selectors','protected_changes','qualified'},
    'manifest': {'study_id','category','assignments','evaluator_id','evaluator_version','model_policy','evidence_policy','budget','review_obligations','failure_policy','comparisons','runner','created_utc'},
    'action': {'attempt_id','sequence','action','input_ref','output_ref','provenance_ref','observed_utc'},
    'provider_observation': {'provider','model','request_id','input_ref','output_ref','settings','resources','observed_utc','controller_ref'},
    'attempt': {'attempt_id','assignment_ref','status','actions','provider_ref','initial_digest','final_digest','settings','resources','stop_reason','primary'},
    'execution': {'execution_id','assignment_ref','attempt_id','source_digest','source_revision','evaluator_id','selectors','command','exit_code','stdout_ref','stderr_ref','details_ref','boundary_ref','started_utc','ended_utc','seconds'},
    'criterion': {'assignment_ref','attempt_id','criterion','execution_refs','adjudication_refs','comparison_ref'},
    'preservation': {'assignment_ref','attempt_id','source_digest','approved_changes','observed_files'},
    'adjudication': {'assignment_ref','attempt_id','criterion','reviewer','independent','decision','artifact_ref','observed_utc'},
    'terminal': {'assignment_ref','attempt_ref','status','criterion_refs','incident_ref'},
    'capability': {'runner_id','available','scope','reason','observed_utc'},
    'incident': {'assignment_ref','attempt_id','reason','artifact_ref','observed_utc'},
}

def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)

def sha(value: Any) -> bool:
    return isinstance(value,str) and re.fullmatch('[0-9a-f]{64}',value) is not None

def timestamp(value: Any) -> bool:
    try:
        parsed=dt.datetime.fromisoformat(value)
        return parsed.tzinfo is not None
    except (TypeError,ValueError):
        return False

def validate(record: dict) -> dict:
    require(isinstance(record,dict),'Record must be an object')
    require(record.get('schema')==SCHEMA,'Unsupported record schema; legacy is read-only')
    kind=record.get('kind')
    require(kind in FIELDS,'Unknown record kind')
    require(set(record)==FIELDS[kind]|{'schema','kind'},'Missing or unexpected record fields: '+str(kind))
    for key,value in record.items():
        if key.endswith('_ref') and value is not None:
            require(sha(value),'Invalid content reference: '+key)
        if key.endswith('_refs') or key in {'actions','assignments'}:
            require(isinstance(value,list) and all(sha(v) for v in value),'Invalid reference list: '+key)
            require(len(value)==len(set(value)),'Duplicate references: '+key)
        if key.endswith('_digest') and value is not None:
            require(sha(value),'Invalid digest: '+key)
        if key.endswith('_utc'):
            require(timestamp(value),'Invalid timestamp: '+key)
    if kind=='artifact':
        require(isinstance(record['media_type'],str) and sha(record['sha256']),'Invalid artifact metadata')
        try: bytes.fromhex(record['content_hex'])
        except (ValueError,TypeError):raise ValueError('Invalid artifact bytes')
    elif kind=='assignment':
        require(record['category'] in {'historical_control','gpt_study'},'Invalid assignment category')
        require(all(isinstance(record[k],str) and record[k] for k in ['assignment_id','task','condition','arm','evaluator_id','source_revision']),'Missing assignment identity')
        require(type(record['qualified']) is bool,'Invalid qualification flag')
        files=record['source_files']
        require(isinstance(files,dict) and bool(files),'Missing source files')
        require(all(isinstance(p,str) and not p.startswith('/') and '..' not in p.split('/') and '\\' not in p and ':' not in p and sha(v) for p,v in files.items()),'Unsafe source manifest')
        from .evidence import canonical
        from .inputs import digest
        require(sha(record['checkpoint_digest']) and record['source_digest']==digest(canonical(files)),'Missing or inconsistent tree/checkpoint digest')
        require(isinstance(record['selectors'],dict) and bool(record['selectors']),'Missing approved selectors')
        seen=[]
        for criterion,selectors in record['selectors'].items():
            require(criterion in CRITERIA and isinstance(selectors,list) and bool(selectors) and all(isinstance(s,str) and s for s in selectors),'Invalid criterion selectors')
            seen.extend(selectors)
        require(len(seen)==len(set(seen)),'A selector cannot blanket-pass multiple criteria')
        require(isinstance(record['protected_changes'],list),'Protected changes must be controller-defined')
    elif kind=='manifest':
        require(record['category'] in {'historical_control','gpt_study'},'Invalid manifest category')
        require(isinstance(record['evidence_policy'],dict) and isinstance(record['evidence_policy'].get('independent_reviewers'),list),'Missing frozen evidence/reviewer policy')
        require(isinstance(record['budget'],dict) and isinstance(record['failure_policy'],dict),'Missing frozen limits')
        require(isinstance(record['review_obligations'],list) and all(c in CRITERIA for c in record['review_obligations']),'Invalid human obligations')
        require(isinstance(record['comparisons'],list),'Invalid comparisons')
        require(isinstance(record['runner'],dict) and type(record['runner'].get('available')) is bool,'Missing runner capability')
        require(isinstance(record['runner'].get('reason'),str),'Runner availability requires a reason')
        for name,limit in record['budget'].items():
            require(limit is None or (type(limit) in {int,float} and math.isfinite(limit) and limit>=0),'Invalid budget')
    elif kind=='execution':
        require(type(record['exit_code']) is int,'Execution needs real exit status')
        require(type(record['seconds']) in {float,int} and math.isfinite(record['seconds']) and record['seconds']>=0,'Invalid elapsed time')
        require(isinstance(record['selectors'],list) and bool(record['selectors']) and len(set(record['selectors']))==len(record['selectors']),'Empty or duplicated executed selectors')
        require(isinstance(record['command'],list) and bool(record['command']) and all(isinstance(a,str) for a in record['command']),'Invalid execution command')
        require(sha(record['assignment_ref']) and sha(record['source_digest']) and isinstance(record['attempt_id'],str) and bool(record['attempt_id']),'Missing execution binding')
        require(dt.datetime.fromisoformat(record['ended_utc'])>=dt.datetime.fromisoformat(record['started_utc']),'Reversed execution timestamps')
        require(all(record[k] is not None for k in ['stdout_ref','stderr_ref','details_ref','boundary_ref']),'Missing execution proof')
    elif kind=='attempt':
        require(record['status'] in STATUSES,'Unknown attempt status')
        require(type(record['primary']) is bool,'Invalid primary flag')
        require(isinstance(record['resources'],dict) and isinstance(record['settings'],dict),'Missing actual settings/resources')
        require(isinstance(record['stop_reason'],str),'Missing stop reason')
        require(isinstance(record['attempt_id'],str) and bool(record['attempt_id']),'Missing attempt identity')
        require(sha(record['initial_digest']) and sha(record['assignment_ref']),'Missing initial checkpoint/assignment')
        for name,measurement in record['resources'].items():
            require(isinstance(measurement,dict) and set(measurement)=={'value','source','reason'},'Resources need observed source or null reason')
            value=measurement['value']
            require(value is None or (type(value) in {int,float} and math.isfinite(value) and value>=0),'Invalid resource value')
            require(value is not None or bool(measurement['reason']),'Unknown resources require a reason')
            require(value is None or sha(measurement['source']),'Observed resources require an immutable source receipt')
    elif kind=='terminal':
        require(record['status'] in STATUSES,'Unknown terminal status')
    elif kind=='criterion':
        require(record['criterion'] in CRITERIA,'Invalid criterion')
    elif kind=='adjudication':
        require(record['criterion'] in CRITERIA and record['decision'] in {'pass','fail','unresolved'},'Invalid adjudication')
        require(type(record['independent']) is bool and isinstance(record['reviewer'],str) and bool(record['reviewer']),'Reviewer provenance missing')
    elif kind=='provider_observation':
        require(all(isinstance(record[k],str) and record[k] for k in ['provider','model']),'Provider/model provenance is mandatory')
        require(isinstance(record['resources'],dict) and isinstance(record['settings'],dict),'Missing provider observations')
    elif kind=='action':
        require(type(record['sequence']) is int and record['sequence']>=0,'Invalid action order')
        require(isinstance(record['action'],dict) and bool(record['action']),'Missing observable action')
    elif kind=='capability':
        require(type(record['available']) is bool and isinstance(record['reason'],str),'Invalid runner capability')
    return record

def record(kind: str, **values) -> dict:
    return validate({'schema':SCHEMA,'kind':kind,**values})
