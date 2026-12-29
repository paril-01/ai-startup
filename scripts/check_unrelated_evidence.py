"""CHECK_ONLY: a real unrelated receipt must never establish repair criteria.

This is deliberately invalid evidence submitted to the validator, not a solver run.
No provider identity or model response is invented.
"""
import argparse
import json
from pathlib import Path
import sys
from repo_memory.evidence import Store
from repo_memory.evaluation import CHECKS, audit_outcomes
from repo_memory.inputs import digest

def check(root: Path) -> dict:
    store=Store(root)
    receipt=store.command([sys.executable,'--version'],Path.cwd(),30)
    source=digest(Path(__file__).read_bytes())
    invalid={'category':'CHECK_ONLY','task':'p17','condition':'historical','arm':'CHECK_ONLY',
        'snapshot':source,'final_digest':source,'provider':None,'model':None,'settings':{},'budget':{},
        'incident':'no','events':[{'category':'CHECK_ONLY','command_receipt':receipt['evidence_id']}],
        'checks':{criterion:{'result':True,'artifact_sha256':receipt['evidence_id'],
            'command':receipt['command'],'exit_code':receipt['exit_code']} for criterion in CHECKS}}
    key=store.put('CHECK_ONLY_invalid_evidence',invalid)
    row={'task':'p17','condition':'historical','arm':'CHECK_ONLY','status':'completed','success':True,'trace_id':key}
    try:
        observed=audit_outcomes([row],{('p17','historical','CHECK_ONLY')},store.root)
    except (ValueError,FileNotFoundError) as exc:
        return {'category':'CHECK_ONLY','unrelated_command_exit':receipt['exit_code'],'accepted':False,
            'rejection':str(exc),'receipt_id':receipt['evidence_id'],'invalid_claim_id':key}
    return {'category':'CHECK_ONLY','unrelated_command_exit':receipt['exit_code'],'accepted':True,
        'old_validator_observation':observed,'receipt_id':receipt['evidence_id'],'invalid_claim_id':key}

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--store',type=Path,required=True)
    args=parser.parse_args();result=check(args.store)
    args.store.parent.mkdir(parents=True,exist_ok=True)
    (args.store.parent/'unrelated-check.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))
    sys.exit(1 if result['accepted'] else 0)
