"""Independent structural outcome validation; absence is never a loss."""
import json
from pathlib import Path
from .inputs import digest

CHECKS = ['behavior','regression','compatibility','preserved','instructions']

def audit_outcomes(rows: list[dict], expected: set[tuple], evidence: Path) -> dict:
    keys=[(r['task'],r['condition'],r['arm']) for r in rows]
    if len(keys)!=len(set(keys)) or set(keys)!=expected:
        raise ValueError('Missing, duplicate or unexpected assignments')
    pending=0
    completed=0
    for row in rows:
        if row['status']=='pending':
            if row.get('success') is not None:
                raise ValueError('Unsupported success on pending row')
            pending+=1
            continue
        if row['status'] not in {'completed','timeout','crash','abstain','quarantined'}:
            raise ValueError('Unknown trial status')
        trace=row.get('trace_id','')
        if len(trace)!=64 or any(c not in '0123456789abcdef' for c in trace):
            raise ValueError('Invalid trace ID')
        raw=(evidence/(trace+'.json')).read_bytes()
        if digest(raw)!=trace: raise ValueError('Trace digest mismatch')
        observed=json.loads(raw)
        required={'task','condition','arm','snapshot','final_digest','provider','model','settings','budget','checks','incident','events'}
        if not required<=set(observed): raise ValueError('Incomplete underlying proof')
        for field in ['task','condition','arm']:
            if observed[field]!=row[field]: raise ValueError('Trace assignment mismatch')
        if observed['incident']!='no': raise ValueError('Incident requires batch stop')
        if not isinstance(observed['events'],list) or not observed['events']:
            raise ValueError('Missing observable actions')
        verified=[]
        for check in CHECKS:
            proof=observed['checks'].get(check)
            if not isinstance(proof,dict) or not {'result','artifact_sha256','command','exit_code'}<=set(proof):
                raise ValueError('Missing check proof')
            artifact=(evidence/(proof['artifact_sha256']+'.json')).read_bytes()
            if digest(artifact)!=proof['artifact_sha256']: raise ValueError('Changed check artifact')
            command_record=json.loads(artifact)
            if proof['command']!=command_record.get('command') or proof['exit_code']!=command_record.get('exit_code'):
                raise ValueError('Check differs from underlying execution')
            verified.append(proof['result'] is True and proof['exit_code']==0)
        success=row['status']=='completed' and all(verified)
        if row.get('success')!=success: raise ValueError('Unsupported success declaration')
        completed+=1
    return {'pending':pending,'attempted':completed,'study_complete':pending==0,'promotion_allowed':False}

def paired_counts(rows: list[dict]) -> list[dict]:
    completed={(r['task'],r['condition'],r['arm']):r for r in rows if type(r.get('success')) is bool and r['status'] not in {'pending','quarantined'}}
    results=[]
    for condition in ['clean','edit','message','edit_message']:
        for left,right in [('C','B'),('C','R'),('B','A'),('D','B'),('D','C'),('D','R')]:
            pairs=[(r,completed[(task,c,right)]) for (task,c,arm),r in completed.items() if c==condition and arm==left and (task,c,right) in completed]
            wins=sum(a['success'] and not b['success'] for a,b in pairs)
            losses=sum(b['success'] and not a['success'] for a,b in pairs)
            results.append({'condition':condition,'comparison':left+'-'+right,'pairs':len(pairs),'wins':wins,'reverse_wins':losses,'ties':len(pairs)-wins-losses,'delta_pp':100*(wins-losses)/len(pairs) if pairs else None})
    return results
