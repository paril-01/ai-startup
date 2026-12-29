"""Controller for prequalified bubblewrap historical mechanism checks only."""
from pathlib import Path
import json
import shutil
from repo_memory.__main__ import ROOT, DATA, STORE, prepare
from repo_memory.inputs import digest

def main():
    prepare()
    work=DATA/'isolated-history'
    if work.exists():raise ValueError('Preserve previous run; select a new immutable work path before rerunning')
    shutil.copytree(DATA/'verified-original',work)
    shutil.copytree(DATA/'archive/src/cache',work/'src/cache')
    probe=STORE.command(['wsl','-d','Ubuntu','--exec','sh','/mnt/e/ai startup/scripts/isolation_probe.sh'],ROOT,60)
    if probe['exit_code']!=0:raise ValueError('Isolation probe failed; no project execution')
    parsed=json.loads(probe['stdout'])
    if not all(parsed['filesystem_absence_checks'].values()) or not parsed['outbound_network_blocked']:raise ValueError('Negative access checks failed')
    record=STORE.command(['wsl','-d','Ubuntu','--exec','sh','/mnt/e/ai startup/scripts/historical_isolated.sh'],ROOT,300)
    result={'status':'completed' if record['exit_code']==0 else 'failed','evidence_id':record['evidence_id'],'probe_evidence_id':probe['evidence_id'],
        'seconds':record['seconds'],'exit_code':record['exit_code'],'scope':'historical targeted-module mechanism checks; not GPT pilot qualification',
        'outputs':{p.name:digest(p.read_bytes()) for p in (work/'src/run').glob('*') if p.is_file()}}
    STORE.put('isolated_historical_result',result)
    (DATA/'isolated-history.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2));print(record['stderr'][-3000:])

if __name__=='__main__':main()
