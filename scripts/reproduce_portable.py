"""Versioned portability correction, preserving original assertions and failed runs."""
from pathlib import Path
import json
import os
import shutil
import sys
import uuid
from repo_memory.__main__ import ROOT, DATA, STORE, prepare
from repo_memory.inputs import digest

def main():
    prepare()
    work=DATA/'reproductions'/('portable-'+str(uuid.uuid4()))
    shutil.copytree(DATA/'verified-original',work)
    shutil.copytree(DATA/'archive/src/cache',work/'src/cache')
    common=work/'src/common.py'
    original=common.read_text(encoding='utf-8')
    old="(OUT/name).write_text(json.dumps(x,indent=2,sort_keys=True)+'\\n')"
    new="(OUT/name).write_text(json.dumps(x,indent=2,sort_keys=True)+'\\n', encoding='utf-8', newline='\\n')"
    if original.count(old)!=1:raise ValueError('Portability patch preimage mismatch')
    corrected=original.replace(old,new)
    common.write_text(corrected,encoding='utf-8',newline='\n')
    correction={'file':'src/common.py','preimage':digest(original.encode()),'postimage':digest(corrected.encode()),
        'change':'Explicit UTF-8 LF output only; no assertions or numerical tolerances changed',
        'original_line':old,'corrected_line':new}
    STORE.put('portability_correction',correction)
    os.environ['PYTHONUTF8']='1'
    record=STORE.command([sys.executable,'-X','utf8',str(work/'src/verify.py'),'--full'],work,1800)
    result={'status':'completed' if record['exit_code']==0 else 'failed','full_retraining':True,'work_directory':str(work),
        'correction':correction,'evidence_id':record['evidence_id'],'exit_code':record['exit_code'],'seconds':record['seconds'],
        'outputs':{p.name:digest(p.read_bytes()) for p in (work/'src/run').glob('*') if p.is_file()}}
    STORE.put('portable_reproduction_result',result)
    (DATA/'reproduce-portable.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2))
    return record['exit_code']

if __name__=='__main__':sys.exit(main())
