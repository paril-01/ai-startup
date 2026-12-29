"""Additional independent archived controls, separate immutable work directory."""
import json
import shutil
from repo_memory.__main__ import ROOT, DATA, STORE, prepare
from repo_memory.inputs import digest

def main():
    prepare()
    work=DATA/'isolated-legacy-full'
    if work.exists():raise ValueError('Preserve prior attempt; use a new work path for another run')
    shutil.copytree(DATA/'verified-original',work)
    shutil.copytree(DATA/'archive/src/cache',work/'src/cache')
    probe=STORE.command(['wsl','-d','Ubuntu','--exec','sh','/mnt/e/ai startup/scripts/isolation_probe.sh'],ROOT,60)
    if probe['exit_code']!=0:raise ValueError('Isolation unavailable')
    record=STORE.command(['wsl','-d','Ubuntu','--exec','sh','/mnt/e/ai startup/scripts/legacy_full_isolated.sh'],ROOT,1800)
    result={'status':'completed' if record['exit_code']==0 else 'failed','exit_code':record['exit_code'],
        'evidence_id':record['evidence_id'],'probe_evidence_id':probe['evidence_id'],'seconds':record['seconds'],
        'scope':'older tiny CPU invariants and controls; no GPT task outcomes','work_directory':str(work),
        'outputs':{p.name:digest(p.read_bytes()) for p in (work/'src/run').glob('*') if p.is_file()}}
    STORE.put('isolated_legacy_full_result',result)
    (DATA/'isolated-legacy-full.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2));print(record['stderr'][-3000:])

if __name__=='__main__':main()
