"""Cross-platform diagnosis using pristine scripts and original assertions."""
import json
import shutil
from repo_memory.__main__ import ROOT, DATA, STORE, prepare
from repo_memory.inputs import digest

def main():
    prepare()
    work=DATA/'isolated-numeric'
    if work.exists():raise ValueError('Preserve prior attempt; use a new work path for another run')
    shutil.copytree(DATA/'verified-original',work)
    shutil.copytree(DATA/'archive/src/cache',work/'src/cache')
    probe=STORE.command(['wsl','-d','Ubuntu','--exec','sh','/mnt/e/ai startup/scripts/isolation_probe.sh'],ROOT,60)
    if probe['exit_code']!=0:raise ValueError('Isolation unavailable')
    record=STORE.command(['wsl','-d','Ubuntu','--exec','sh','/mnt/e/ai startup/scripts/numeric_isolated.sh'],ROOT,1800)
    result={'status':'completed' if record['exit_code']==0 else 'failed','exit_code':record['exit_code'],
        'evidence_id':record['evidence_id'],'probe_evidence_id':probe['evidence_id'],'seconds':record['seconds'],
        'full_retraining':True,'platform':'WSL Linux Python 3.12.3 NumPy 2.3.5','script_corrections':None,
        'work_directory':str(work),'outputs':{p.name:digest(p.read_bytes()) for p in (work/'src/run').glob('*') if p.is_file()}}
    STORE.put('isolated_numeric_result',result)
    (DATA/'isolated-numeric.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2));print(record['stderr'][-3000:])

if __name__=='__main__':main()
