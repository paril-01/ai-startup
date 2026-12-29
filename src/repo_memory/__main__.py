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
    return {'status':'blocked','reason':'Legacy machine/login observations are archival and cannot establish current capability. Prompt 01 records actual interpreter/backend commands in its packet; fresh environment qualification belongs to Prompt 02.'}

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
    from .evidence import RecordStore
    from .runner_registry import register
    capability=register(RecordStore(DATA/'prompt01/capabilities'))
    return {'status':'blocked','requested_study':study,'capability':capability}

def audit() -> dict:
    from .reporting import current
    return current(ROOT)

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
    from .reporting import current
    return current(ROOT)

def validate(resume: bool) -> dict:
    return {'status':'blocked','reason':'Legacy broad validation is archival. Use verify-evidence --offline for Prompt 01; no historical reports are regenerated.'}

def main() -> int:
    p=argparse.ArgumentParser()
    p.add_argument('command',choices=['doctor','verify-inputs','reproduce','prepare','qualify','test-system','calibrate','freeze','run','audit','report','validate','measure','verify-evidence'])
    p.add_argument('--offline',action='store_true',help='Use verified cached inputs only')
    p.add_argument('--fetch',action='store_true',help='Fetch pinned public evaluator inputs separately from execution')
    p.add_argument('--replay',help='Read-only replay of an existing Prompt 01 run ID')
    p.add_argument('--resume',action='store_true')
    p.add_argument('--study',choices=['pilot','representation','natural'],default='pilot')
    p.add_argument('--response',type=Path,help='Actual exported manual GPT response; only for calibrate')
    args=p.parse_args()
    commands={'doctor':doctor,'verify-inputs':verify_inputs,'prepare':prepare,'reproduce':reproduce,'qualify':qualify,'test-system':test_system,'calibrate':calibrate,'freeze':freeze,'audit':audit,'report':report,'measure':measure}
    try:
        if args.command=='verify-evidence':
            from .verification import verify
            if args.fetch and args.offline:raise ValueError('--fetch and --offline are mutually exclusive')
            result=verify(ROOT,fetch=args.fetch,replay_id=args.replay)
            print(json.dumps(result,indent=2))
            return 1 if result.get('status')=='failed' else 2 if result.get('status')=='blocked' else 0
        if args.replay:
            if args.command not in {'audit','report'}:raise ValueError('--replay requires audit, report or verify-evidence')
            from .reporting import current
            result=current(ROOT,args.replay);print(json.dumps(result,indent=2));return 0
        if args.response is not None and args.command!='calibrate':raise ValueError('--response is only supported for calibrate')
        result=validate(args.resume) if args.command=='validate' else run_study(args.study) if args.command=='run' else calibrate(args.response) if args.command=='calibrate' else commands[args.command]()
        print(json.dumps(result,indent=2))
        return 1 if result.get('status')=='failed' else 2 if result.get('status')=='blocked' or result.get('primary_freeze')=='rejected' else 0
    except Exception as exc:
        print(json.dumps({'status':'failed','error':type(exc).__name__+': '+str(exc)}))
        return 1

if __name__=='__main__': sys.exit(main())
