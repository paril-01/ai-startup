"""HARNESS_ONLY: tamper disposable copies of actual command evidence."""
from pathlib import Path
import json
import shutil
import tempfile
from repo_memory.__main__ import ROOT, DATA, STORE
from repo_memory.evidence import Store
from repo_memory.evaluation import audit_outcomes, paired_counts

def main():
    results=[]
    for mutation in ['command_object','ledger_chain','missing_object']:
        with tempfile.TemporaryDirectory() as directory:
            copied=Path(directory)/'actual-evidence-copy'
            shutil.copytree(STORE.root,copied)
            first=json.loads((copied/'attempts.jsonl').read_bytes().splitlines()[0])
            target=copied/(first['key']+'.json')
            if mutation=='command_object':target.write_bytes(target.read_bytes()+b' ')
            elif mutation=='missing_object':target.unlink()
            else:
                ledger=copied/'attempts.jsonl'
                ledger.write_bytes(ledger.read_bytes().replace(b'"previous": "',b'"previous": "0',1))
            try:Store(copied).audit()
            except (ValueError,FileNotFoundError):results.append({'mutation':mutation,'rejected':True})
            else:raise AssertionError('Tampering accepted')
    rows=json.loads((DATA/'inputs.json').read_text())['rows']
    expected={(r['task'],r['condition'],r['arm']) for r in rows}
    pending=audit_outcomes(rows,expected,STORE.root)
    assert not pending['study_complete'] and pending['attempted']==0
    legacy=STORE.command([__import__('sys').executable,'-X','utf8',str(DATA/'verified-original/src/decision.py'),str(ROOT/'reports/pilot-pending.csv')],ROOT,30)
    if legacy['exit_code']==0:raise AssertionError('Historical scorer accepted pending ledger')
    result={'label':'HARNESS_ONLY','actual_artifact_mutations':results,'pending_ledger':pending,
        'legacy_pending_rejection':legacy['evidence_id'],'paired_comparisons':paired_counts(rows)}
    STORE.put('audit_mutation_checks',result)
    (DATA/'audit-mutations.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
