"""Pinned public p17 control. No solver, model output or invented repair is used."""
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import time
import uuid
import zipfile
from .evidence import RecordStore,canonical
from .inputs import digest
from .records import record,require

REVISIONS={'base':'d45cc414e33aa4e08a73e0993574df4397e2e9db','fix':'a1ea1030ed85137e999c0bd9b11d16368d3ab241'}
BLOBS={'base':'12c58ded3447e583fd9734422ab2707f4b7a270e','fix':'f0c71ef28a1a49577ec84ba1ccad834a6c01302b'}
TEST_BLOB='5dacc4e8311c575cc0f34ca2dcebc73c57d31868'
PROBE_SHA='cf3b72f4209c454c6835262fa142a83839b308e84dc9731936c3dbed6610dd3c'
SELECTORS={'behavior':['archive.target','upstream.test_addlist_iterator'],
           'regression':['archive.control','upstream.test_addlist']}

def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def blob(data):return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
def tree(files):return digest(canonical(files))

def inputs(root:Path,fetch=False):
    cache=root/'.dist/prompt01/public-inputs';cache.mkdir(parents=True,exist_ok=True)
    for mode,revision in REVISIONS.items():
        for relative,expected in [('boltons/dictutils.py',BLOBS[mode]),('boltons/__init__.py',None)]:
            path=cache/mode/relative
            if not path.exists():
                archived=root/'.dist/archive/src/cache/p17'/mode/relative
                if archived.exists():data=archived.read_bytes()
                elif fetch:
                    from urllib.request import urlopen
                    with urlopen('https://raw.githubusercontent.com/mahmoud/boltons/'+revision+'/'+relative,timeout=30) as response:data=response.read()
                else:raise FileNotFoundError('Public source missing; run verify-evidence --fetch first: '+str(path))
                path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
            if expected:require(blob(path.read_bytes())==expected,'Pinned production Git blob mismatch')
            else:require(blob(path.read_bytes())=='374bf7d90741c988c0a67126eea3ab3928d4982c','Unexpected upstream package initializer')
    test=cache/'tests/test_dictutils.py'
    if not test.exists() and fetch:
        from urllib.request import urlopen
        test.parent.mkdir(parents=True,exist_ok=True)
        with urlopen('https://raw.githubusercontent.com/mahmoud/boltons/'+REVISIONS['fix']+'/tests/test_dictutils.py',timeout=30) as response:test.write_bytes(response.read())
    require(blob(test.read_bytes())==TEST_BLOB,'Pinned upstream test Git blob mismatch')
    probes=cache/'probes.py'
    if not probes.exists():
        archived=root/'.dist/archive/src/probes.py'
        if archived.exists():data=archived.read_bytes()
        else:
            archive=root/'Repository_Memory_Evidence.zip'
            if archive.exists():
                with zipfile.ZipFile(archive) as z:
                    name=next(n for n in z.namelist() if n.endswith('src/probes.py'));data=z.read(name)
            else:data=None
        if data is not None:
            require(digest(data)==PROBE_SHA,'Archive probe hash mismatch');probes.write_bytes(data)
    if probes.exists():require(digest(probes.read_bytes())==PROBE_SHA,'Archive probe hash mismatch')
    wheels=root/'.dist/prompt01/wheels'
    if fetch:
        import sys
        subprocess.run([sys.executable,'-m','pip','download','--require-hashes','--no-deps','--only-binary=:all:',
                        '-r',str(root/'requirements-evidence.lock'),'--dest',str(wheels)],check=True,capture_output=True)
    deps=cache/'deps';deps.mkdir(exist_ok=True)
    lock=(root/'requirements-evidence.lock').read_text()
    for line in lock.splitlines():
        if not line or line.startswith('#'):continue
        requirement,expected=line.split(' --hash=sha256:');name,version=requirement.split('==')
        candidates=list(wheels.glob(name+'-'+version+'-*.whl'));require(len(candidates)==1,'Missing pinned dependency wheel: '+requirement)
        require(digest(candidates[0].read_bytes())==expected,'Wheel digest mismatch')
        with zipfile.ZipFile(candidates[0]) as z:
            for member in z.infolist():
                require(not member.filename.startswith('/') and '..' not in member.filename.split('/'),'Unsafe wheel path')
                if member.is_dir():continue
                target=deps/member.filename;data=z.read(member)
                if target.exists():require(target.read_bytes()==data,'Evaluator dependency changed')
                else:target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
    return cache

class HistoricalRunner:
    def __init__(self,root:Path,work:Path,fetch=False):
        self.root=root.resolve();self.work=work.resolve();self.cache=inputs(self.root,fetch)
        self.evaluator=work/'evaluator';self.evaluator.mkdir(parents=True,exist_ok=True)
        selected=[(Path(__file__).with_name('behavior_runner.py'),'behavior_runner.py'),(self.cache/'tests/test_dictutils.py','test_dictutils.py')]
        if (self.cache/'probes.py').exists():selected.append((self.cache/'probes.py','probes.py'))
        self.selectors={criterion:[s for s in values if (self.cache/'probes.py').exists() or not s.startswith('archive.')]
                        for criterion,values in SELECTORS.items()}
        for source,name in selected:
            target=self.evaluator/name
            if target.exists():require(target.read_bytes()==source.read_bytes(),'Evaluator changed during run')
            else:target.write_bytes(source.read_bytes())
        controller={name:digest(Path(__file__).with_name(name).read_bytes())
                    for name in ['historical.py','evaluation.py','evidence.py','records.py']}
        self.evaluator_id=tree({p.name:digest(p.read_bytes()) for p in self.evaluator.iterdir()}|
                               controller|{'dependency_lock':digest((root/'requirements-evidence.lock').read_bytes())})
        self.boundary=self.execute('base',probe=True)
        require(self.boundary['exit_code']==0 and self.boundary['details'].get('qualified') is True,'No qualified isolated runtime')

    def command(self,mode,probe=False):
        def linux(path):
            path=str(path.resolve()).replace('\\','/')
            return '/mnt/'+path[0].lower()+path[2:] if os.name=='nt' else path
        args=['bwrap','--unshare-all','--die-with-parent','--new-session','--ro-bind','/usr','/usr',
              '--symlink','usr/lib','/lib','--symlink','usr/lib64','/lib64','--proc','/proc','--dev','/dev','--tmpfs','/tmp',
              '--clearenv','--setenv','PATH','/usr/bin','--setenv','HOME','/nonexistent','--setenv','LANG','C.UTF-8',
              '--ro-bind',linux(self.cache/mode),'/source','--ro-bind',linux(self.evaluator),'/eval',
              '--ro-bind',linux(self.cache/'deps'),'/deps','--chdir','/tmp','/usr/bin/python3','-I','-S','-B','/eval/behavior_runner.py']
        if probe:args.append('--probe')
        return ['wsl','-d','Ubuntu','--exec',*args] if os.name=='nt' else args

    def execute(self,mode,probe=False):
        command=self.command(mode,probe);start=utc();clock=time.monotonic()
        run=subprocess.run(command,capture_output=True,timeout=90)
        try:details=json.loads(run.stdout)
        except (ValueError,UnicodeError):raise RuntimeError('Isolated evaluator returned no JSON: '+run.stderr.decode('utf-8','replace')[-2000:])
        return dict(command=command,exit_code=run.returncode,stdout=run.stdout,stderr=run.stderr,details=details,
                    started_utc=start,ended_utc=utc(),seconds=time.monotonic()-clock)

    def assignment(self,mode):
        files={str(p.relative_to(self.cache/mode)).replace('\\','/'):digest(p.read_bytes()) for p in (self.cache/mode).rglob('*.py')}
        return record('assignment',assignment_id='p17/'+mode,task='p17',condition=mode,arm='historical',
            category='historical_control',source_revision=REVISIONS[mode],source_digest=tree(files),checkpoint_digest=tree(files),
            source_files=files,evaluator_id=self.evaluator_id,selectors=self.selectors,protected_changes=[],qualified=True)

    def replay(self,assignment):
        mode=assignment['condition'];require(mode in REVISIONS,'Unsupported control revision')
        require(assignment==self.assignment(mode),'Controller historical assignment changed')
        result=self.execute(mode)
        require(result['details']['test_sha256']==digest((self.evaluator/'test_dictutils.py').read_bytes())
                and result['details']['probe_sha256']==(PROBE_SHA if (self.cache/'probes.py').exists() else None),'Executed test identity mismatch')
        return result

    def capture(self,store:RecordStore):
        refs=[];assignments={}
        for mode in REVISIONS:
            a=self.assignment(mode);ar=store.put_record(a);store.bind('assignments',a['assignment_id'],ar);refs.append(ar);assignments[ar]=a
        m=record('manifest',study_id='p17-historical-v2',category='historical_control',assignments=refs,
            evaluator_id=self.evaluator_id,evaluator_version='p17-v2',model_policy={'provider':None,'model':None,'reason':'Historical replay has no model'},
            evidence_policy={'independent_reviewers':[],'allowed_actions':[],'nonapplicable':[]},
            budget={},review_obligations=[],failure_policy={'timeout':'loss','crash':'loss','abstained':'loss'},comparisons=[],
            runner={'available':True,'reason':'Qualified read-only bubblewrap historical evaluator'},created_utc=utc())
        mr=store.put_record(m);store.bind('manifests',m['study_id'],mr)
        for ar,a in assignments.items():
            aid='historical-'+str(uuid.uuid4());result=self.replay(a);eid=str(uuid.uuid4())
            e=record('execution',execution_id=eid,assignment_ref=ar,attempt_id=aid,source_digest=a['source_digest'],
                source_revision=a['source_revision'],evaluator_id=self.evaluator_id,selectors=[s for v in self.selectors.values() for s in v],
                command=result['command'],exit_code=result['exit_code'],stdout_ref=store.artifact(result['stdout'],'application/json'),
                stderr_ref=store.artifact(result['stderr']),details_ref=store.artifact(canonical(result['details']),'application/json'),
                boundary_ref=store.artifact(canonical(self.boundary['details']),'application/json'),
                started_utc=result['started_utc'],ended_utc=result['ended_utc'],seconds=result['seconds'])
            er=store.put_record(e);store.bind('executions',eid,er)
            status='failed' if result['exit_code'] else 'completed'
            at=record('attempt',attempt_id=aid,assignment_ref=ar,status=status,actions=[],provider_ref=None,
                initial_digest=a['checkpoint_digest'],final_digest=a['source_digest'],settings={},
                resources={'wall_seconds':{'value':result['seconds'],'source':er,'reason':None}},
                stop_reason='Historical evaluator returned '+str(result['exit_code']),primary=False)
            atr=store.put_record(at);store.bind('attempts',aid,atr)
            criteria=[store.put_record(record('criterion',assignment_ref=ar,attempt_id=aid,criterion=c,
                execution_refs=[er],adjudication_refs=[],comparison_ref=None)) for c in self.selectors]
            terminal=store.put_record(record('terminal',assignment_ref=ar,attempt_ref=atr,status=status,criterion_refs=criteria,incident_ref=None))
            store.bind('outcomes',a['assignment_id'],terminal)
        return mr
