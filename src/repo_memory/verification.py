"""Scoped Prompt 01 verification, preserving raw failures and immutable packets."""
import ast
import datetime as dt
import io
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tarfile
import time
import uuid
from .evidence import canonical,RecordStore
from .historical import HistoricalRunner,REVISIONS,BLOBS,TEST_BLOB,utc
from .inputs import digest,verify_archive
from .negative_evidence import verify_negatives
from .records import require
from .reporting import derived_files,inspect_run,regenerate,regenerate_packet
from .runner_registry import register

BASE='a57da9bc4a6e88c4b9e50ad7c45940487fa26ab4'

def inventory(root):
    paths=[]
    for directory in ['src','tests','scripts','protocols']:
        paths.extend(p for p in (root/directory).rglob('*') if p.is_file() and '__pycache__' not in p.parts and '.egg-info' not in str(p))
    paths.extend(p for pattern in ['*.md','*.toml','*.lock','.gitignore','.gitattributes'] for p in root.glob(pattern) if p.is_file())
    return {p.relative_to(root).as_posix():digest(p.read_bytes()) for p in sorted(set(paths)) if p.name!='STATUS.md'}

def historical_snapshot(root):
    result={};directory=root/'.dist'
    def fail(error):raise error
    for parent,dirs,files in os.walk(directory,topdown=True,followlinks=False,onerror=fail):
        if Path(parent)==directory:dirs[:]=[name for name in dirs if name not in {'prompt01','linux-env'}]
        for name in files:
            path=Path(parent)/name
            data=os.readlink(path).encode() if path.is_symlink() else path.read_bytes()
            result[path.relative_to(root).as_posix()]=digest(data)
    return dict(sorted(result.items()))

class Journal:
    def __init__(self,root,run):self.root=root;self.run=run;self.checks=[]
    def command(self,name,command,cwd=None,expected=0,category='CHECK_ONLY',env=None):
        start=utc();clock=time.monotonic()
        try:
            p=subprocess.run(command,cwd=cwd or self.root,env=env,capture_output=True,timeout=300)
            code,out,err=p.returncode,p.stdout,p.stderr
        except subprocess.TimeoutExpired as exc:code,out,err=124,exc.stdout or b'',exc.stderr or b''
        except OSError as exc:code,out,err=None,b'',str(exc).encode('utf-8')
        logs=self.run/'logs';logs.mkdir(exist_ok=True)
        for suffix,data in [('stdout',out),('stderr',err)]:
            with (logs/(name+'.'+suffix)).open('xb') as f:f.write(data)
        self.checks.append(dict(id=name,category=category,command=[str(s).replace(str(self.root),'<checkout>').replace(str(self.root).replace('\\','/'),'<checkout>') for s in command],
            exit_code=code,expected_exit=expected,status='BLOCKED' if code is None else 'PASS' if code==expected else 'FAIL',started_utc=start,seconds=time.monotonic()-clock,
            stdout_sha256=digest(out),stderr_sha256=digest(err),raw_recipe='logs/'+name+'.{stdout,stderr}',
            reproducibility='public command; ZIP checks additionally require owner-provided archive',
            block_reason=err.decode('utf-8','replace').replace(str(self.root),'<checkout>') if code is None else None))
        if 'tests' in name or 'regressions' in name:
            observed=(out+b'\n'+err).decode('utf-8','replace')
            count=re.search(r'Ran (\d+) tests?',observed)
            skipped=re.search(r'skipped=(\d+)',observed)
            self.checks[-1]['observed_tests']=int(count[1]) if count else None
            self.checks[-1]['observed_skips']=int(skipped[1]) if skipped else 0
            if not count:self.checks[-1]['status']='FAIL'
        self.persist();return code,out,err
    def observation(self,name,data,status='PASS',category='CHECK_ONLY',reason=None):
        self.checks.append(dict(id=name,category=category,status=status,observed=data,exit_code=None,
            command='Controller assertion; replay: python -m repo_memory verify-evidence --offline',block_reason=reason,
            reproducibility='public pinned inputs except original owner-provided ZIP'))
        self.persist()
    def persist(self):(self.run/'progress.json').write_bytes(canonical(self.checks))

def baseline(root,run,j):
    work=run/'baseline/workspace';work.mkdir(parents=True)
    code,data,_=j.command('baseline-source',['git','archive',BASE])
    if code!=0:return
    with tarfile.open(fileobj=io.BytesIO(data)) as archive:
        for member in archive.getmembers():
            require(not member.name.startswith('/') and '..' not in member.name.split('/'),'Unsafe Git archive')
        archive.extractall(work,filter='data')
    shutil.copy2(root/'scripts/check_unrelated_evidence.py',work/'scripts/check_unrelated_evidence.py')
    env=dict(os.environ,PYTHONPATH=str(work/'src'),PYTHONUTF8='1')
    j.command('baseline-tests',[sys.executable,'-m','unittest','discover','-s','tests','-v'],cwd=work,env=env,category='HARNESS_ONLY')
    archive=root/'Repository_Memory_Evidence.zip'
    if archive.exists():
        shutil.copy2(archive,work/archive.name)
        j.command('baseline-inputs',[sys.executable,'-m','repo_memory','verify-inputs'],cwd=work,env=env)
        j.command('baseline-audit',[sys.executable,'-m','repo_memory','audit'],cwd=work,env=env)
    else:j.observation('baseline-archive-checks',None,'BLOCKED',reason='Owner-provided ZIP absent')
    j.command('original-defect',[sys.executable,'scripts/check_unrelated_evidence.py','--store',str(run/'baseline/CHECK_ONLY')],
              cwd=work,env=env,expected=1)
    observed=json.loads((run/'baseline/unrelated-check.json').read_bytes())
    require(observed['accepted'] is True and observed['unrelated_command_exit']==0,'Original defect was not reproduced')
    j.observation('original-defect-observed',observed)

def clean_install(root,run,j):
    env=dict(os.environ);env.pop('PYTHONPATH',None);env['PYTHONUTF8']='1'
    wheels=root/'.dist/prompt01/wheels';destination=run/'wheel';destination.mkdir()
    for line in (root/'requirements-build.lock').read_text().splitlines():
        if not line or line.startswith('#'):continue
        spec,expected=line.split(' --hash=sha256:');name,version=spec.split('==')
        found=list(wheels.glob(name+'-'+version+'-*.whl'))
        if len(found)!=1:
            j.observation('clean-install-build-inputs',None,'BLOCKED',reason='Missing hash-locked '+spec+' wheel; run --fetch');return
        require(digest(found[0].read_bytes())==expected,'Build wheel digest mismatch')
    code,_,_=j.command('build-wheel',[sys.executable,'-m','pip','wheel','--no-index','--find-links',str(wheels),
        '--no-deps','--wheel-dir',str(destination),str(root)],env=env)
    if code!=0:return
    fresh=run/'clean install with spaces'
    code,_,_=j.command('clean-environment',[sys.executable,'-m','venv',str(fresh)],env=env)
    if code!=0:return
    executable=fresh/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
    wheel=next(destination.glob('*.whl'))
    code,_,_=j.command('clean-install',[str(executable),'-m','pip','install','--no-index','--no-deps',str(wheel)],env=env)
    if code!=0:return
    j.command('clean-regressions',[str(executable),'-m','unittest','discover','-s','tests','-v'],env=env,category='HARNESS_ONLY')
    j.command('clean-package-identity',[str(executable),'-c',
        'import pathlib,repo_memory; p=pathlib.Path(repo_memory.__file__).resolve(); print(p); assert "site-packages" in str(p)'],env=env)
    if (run/'historical/manifest-ref.txt').exists():
        j.command('clean-offline-replay',[str(executable),'-m','repo_memory','verify-evidence','--offline','--replay',run.name],env=env)
    else:j.observation('clean-offline-replay',None,'BLOCKED',reason='No historical manifest; independent installed regressions still executed')

def replay(root,run):
    before={p.relative_to(run).as_posix():digest(p.read_bytes()) for p in (run/'historical/records').rglob('*') if p.is_file()}
    summary,cases,store,runner=inspect_run(root,run)
    negatives=verify_negatives(store,(run/'historical/manifest-ref.txt').read_text(),runner.replay)
    after={p.relative_to(run).as_posix():digest(p.read_bytes()) for p in (run/'historical/records').rglob('*') if p.is_file()}
    require(before==after,'Read-only replay changed immutable evidence')
    return dict(status='verified',summary=summary,cases=len(cases),negative_checks=len(negatives),ledger_unchanged=True)

def without_archive(root,run,j,runner):
    """CHECK_ONLY omission of the real archive; independent upstream work continues."""
    isolated_root=run/'CHECK_ONLY-no-archive';cache=isolated_root/'.dist/prompt01/public-inputs'
    cache.mkdir(parents=True)
    for folder in ['base','fix','tests','deps']:shutil.copytree(runner.cache/folder,cache/folder)
    shutil.copytree(root/'.dist/prompt01/wheels',isolated_root/'.dist/prompt01/wheels')
    shutil.copy2(root/'requirements-evidence.lock',isolated_root/'requirements-evidence.lock')
    other=HistoricalRunner(isolated_root,isolated_root/'evaluator-run')
    observations=[]
    for mode in REVISIONS:
        result=other.replay(other.assignment(mode));details=result['details']
        require(len(details['cases'])==2 and all(c['id'].startswith('upstream.') for c in details['cases']),'Missing archive blocked independent upstream work')
        require(result['exit_code']==(1 if mode=='base' else 0),'Upstream-only control disagrees')
        observations.append(dict(condition=mode,command=result['command'],exit_code=result['exit_code'],
            stdout_sha256=digest(result['stdout']),stderr_sha256=digest(result['stderr']),details=details))
    (isolated_root/'receipts.json').write_bytes(canonical(observations))
    safe=[dict(condition=o['condition'],exit_code=o['exit_code'],cases=[
        dict(id=c['id'],status=c['status'],assertions=c['assertions'],exception=c['exception']['type'] if c['exception'] else None)
        for c in o['details']['cases']]) for o in observations]
    j.observation('upstream-continues-without-archive',safe)

def packet(root,run,j,metadata,files,destination=None):
    destination=destination or root/'reports/reviews/01'/run.name;destination.mkdir(parents=True,exist_ok=False)
    for name,data in files.items():(destination/name).write_bytes(data)
    (destination/'checks.json').write_bytes(canonical(j.checks))
    (destination/'manifest.json').write_bytes(canonical(metadata))
    failures=[c['id'] for c in j.checks if c['status']=='FAIL'];blocked=[c['id'] for c in j.checks if c['status']=='BLOCKED']
    verdict='FAIL' if failures else 'PARTIAL' if blocked else 'PASS'
    requirements={
        'evidence_integrity_and_provenance':['zip-checks','historical-inputs-unchanged','negative-evidence'],
        'independent_behavioral_verification':['historical-control','second-offline-replay'],
        'immutable_experiment_and_attempt_records':['negative-evidence','second-offline-replay'],
        'outcome_classification':['negative-evidence','fixed-defect-observed','historical-control'],
        'record_derived_reporting':['packet-regeneration','full-packet-regeneration','historical-control'],
        'historical_failure_and_repair':['historical-control'],
        'negative_evidence_validation':['negative-evidence','fixed-defect-observed'],
        'clean_install_and_reproducibility':['build-wheel','clean-install','clean-package-identity','clean-offline-replay'],
        'complete_regression_testing':['baseline-tests','regressions','clean-regressions'],
        'independent_review_documentation':['diff-check']}
    observed={c['id']:c['status'] for c in j.checks}
    acceptance={name:dict(status='FAIL' if any(observed.get(c)=='FAIL' for c in checks) else
        'PASS' if all(observed.get(c)=='PASS' for c in checks) else 'BLOCKED',checks=checks)
        for name,checks in requirements.items()}
    acceptance['claim_boundaries']={'external_independent_review':'pending; not performed by implementation agent',
        'provider_end_to_end_qualification':'BLOCKED until Prompt 06; no model positive control claimed',
        'release_approval':False,'historical_scope':'dictutils behavior and regression only'}
    (destination/'requirements.json').write_bytes(canonical(acceptance))
    (destination/'INDEPENDENT_REVIEW.md').write_text('''# Independent verification and review boundary

The implementation agent performed a second inspection and invoked separate isolated
processes against each exact public source revision. The controller recomputed case
results and assertion counts before admitting receipts. A fresh installed wheel ran
the complete regression suite and offline replay. This is independent execution,
not an independent human review; owner/external reviewer approval remains pending.

Review findings and corrections:

1. A successful unrelated command originally passed all five criteria. Preserve its
   failing rejection assertion, then rerun the identical checker against v2 rejection.
2. Hash and exit agreement alone cannot verify behavior. Bind source/test identities,
   distinct selectors, actual assertions and independent replay. Reject the same
   unrelated command when wrapped in a v2 execution as well.
3. Report finalization bypassed evidence validation and used fixed counters. Current
   audit, report, pairing and finalizer now share the validated outcome pipeline.
4. A missing owner archive must not block independent public upstream checks. The
   CHECK_ONLY archive-omission execution verifies that separation on genuine p17 data.
5. A supplied manifest must not enable an unqualified model adapter. GPT availability
   is registered separately and admission fails closed until Prompt 06 qualification.

Inspect checks.json, requirements.json, cases.csv and their referenced raw hashes.
Re-run packet regeneration and compare every byte. Confirm no historical files changed
and no CHECK_ONLY/historical record appears as a scored GPT result. Do not infer full
project correctness, live collaboration, model benefit or commercial value here.
''',encoding='utf-8')
    rows='\n'.join('| '+c['id']+' | '+c['status']+' |' for c in j.checks)
    text=f'''# Prompt 01 review — {verdict}

Scope: evidence validation and narrow public p17 historical evaluator controls only.
No Prompt 02 implementation, provider calls, commits or pushes. External independent
review is pending; this packet records controller replay and implementation self-review.

The original validator accepted one real Python version command in all five repair
criteria. `original-defect` intentionally exits 1 because that rejection assertion
fails against the original Git revision. `fixed-defect` runs the identical checker
and must exit 0. No provider identity or model output was fabricated.

V2 records bind controller-frozen assignments, source and checkpoint identities,
approved evaluator and distinct selectors to immutable attempts and execution proofs.
Scoring re-executes the isolated evaluator; submitted result booleans have no authority.
Historical records cannot become GPT outcomes. The GPT capability is unavailable
until Prompt 06; it cannot be enabled by a submitted manifest. Legacy plans remain
readable and unqualified legacy successes fail closed.

The parent iterator failure and the fixed behavior are measured in cases.csv.
The original archive probe returns booleans; the wrapper asserts those values and
cross-checks process status with per-case assertion execution. Upstream test sources
are byte-identical in both processes. Exact import paths, source hashes, test hashes,
exceptions and assertion counts are retained in local execution artifacts. This is
dictutils only: urlutils, the full upstream suite, compatibility, developer-work
preservation and human instruction compliance are not demonstrated by this control.

| Check | Result |
|---|---|
{rows}

## Replay and evidence

From a clean checkout, create a Python >=3.12 project environment and install the
project. Install Linux bubblewrap (or WSL Ubuntu with bubblewrap on Windows). Place
the owner-provided ZIP at the checkout root for ZIP-specific verification. Run:

```text
python -m repo_memory verify-evidence --fetch
python -m repo_memory verify-evidence --offline --replay <run-id-printed-by-first-command>
python scripts/finalize_reports.py --run-id <run-id-printed-by-first-command> --output <new-directory>
```

The original local run ID is `{run.name}`. A clean checkout creates a new run ID;
use that printed ID in the next two commands. Replaying this original packet requires
its local raw evidence export and exact captured source inventory. The first command
fetches only pinned public source and hash-locked evaluator/build
wheels, separately from restricted execution. Offline replay requires those cached
inputs and local records. Without the ZIP its checks are BLOCKED; without isolation
historical execution is BLOCKED. Neither absence is a successful model trial.

Raw evidence: `.dist/prompt01/{run.name}/`. `checks.json` lists commands, actual exits,
log hashes, observed assertions and omissions. Local raw logs may contain host paths;
do not publish them unchanged. The smallest safe export for a local-only result is
its redacted command/log pair plus the referenced immutable execution objects.
The table regeneration check compares summary.json and cases.csv byte-for-byte
against a second derivation from the same records. The finalizer also regenerates
the complete packet from immutable local packet-metadata.json, progress.json and
validated records; compare every resulting file with this directory. Metadata and
command logs are captured provenance, not regenerated measurements. Baseline Git archive and all
historical outputs are preserved. Source inventory excludes generated reports,
raw evidence, environment directories, bytecode and operational STATUS.md to avoid circular hashes.

## Limitations and independent review

External independent reviewer: not yet assigned; no human approval is claimed.
The local ledger detects mutation relative to recorded hashes but is not an external
authenticity service. The process controller and evaluator code remain trusted.
The unavailable GPT path cannot yet demonstrate end-to-end provider provenance,
actual timeout budgets, independent human adjudication, cost or paired gains; these
remain unqualified until genuine attempts are authorized and a runner is qualified.
Windows may skip the existing symlink privilege check; its exact reason is in logs.
The historical 240 constructed assignments are archival plans and never a denominator.

Failures: {failures}. Blocked checks: {blocked}.
Release approval remains false. Review this engineering change before proceeding.
Recommended commit: changed source, scripts, tests, lock, protocol/documentation,
STATUS.md and this sanitized packet. Exclude `.dist/`, environments, ZIP and raw code.
'''
    (destination/'REVIEW.md').write_text(text,encoding='utf-8')
    index={p.name:digest(p.read_bytes()) for p in destination.iterdir() if p.is_file()}
    (destination/'artifact-index.json').write_bytes(canonical(index))
    return verdict,destination

def verify(root:Path,fetch=False,replay_id=None):
    root=root.resolve()
    if replay_id:
        require('/' not in replay_id and '\\' not in replay_id and '..' not in replay_id,'Invalid run ID')
        return replay(root,root/'.dist/prompt01'/replay_id)
    run_id=dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:8]
    run=root/'.dist/prompt01'/run_id;run.mkdir(parents=True)
    j=Journal(root,run);start=utc();scope=inventory(root)
    legacy_before=historical_snapshot(root)
    (run/'legacy-inputs-before.json').write_bytes(canonical(legacy_before))
    protected={p.relative_to(root).as_posix():digest(p.read_bytes()) for p in (root/'reports').glob('*') if p.is_file()}
    archive=root/'Repository_Memory_Evidence.zip';archive_before=digest(archive.read_bytes()) if archive.exists() else None
    for name,cmd in [('git-status',['git','status','--short']),('git-head',['git','rev-parse','HEAD']),
                     ('git-version',['git','--version']),('python-version',[sys.executable,'--version']),
                     ('dependencies',[sys.executable,'-m','pip','freeze'])]:j.command(name,cmd)
    capability=register(RecordStore(run/'capabilities'))
    j.observation('gpt-runner-unavailable',capability)
    backend=['wsl','-d','Ubuntu','--exec','bwrap','--version'] if os.name=='nt' else ['bwrap','--version']
    j.command('isolation-backend-version',backend)
    baseline(root,run,j)
    if archive.exists():
        verified=verify_archive(archive)
        import zipfile
        with zipfile.ZipFile(archive) as z:
            archived=json.loads(z.read('src/manifest.json'));p17=next(t for t in archived if t['id']=='p17')
        require(p17['parent']==REVISIONS['base'] and p17['sha']==REVISIONS['fix'],'Historical revision differs from archived manifest')
        require({f['mode']:f['blob'] for f in p17['filelist']}==BLOBS,'Historical production blobs differ from archived manifest')
        keys=[(r['task'],r['condition'],r['arm']) for r in verified['rows']]
        require(len(keys)==len(set(keys)),'Duplicate archived assignments')
        j.observation('zip-checks',dict(archive_sha256=verified['archive_sha256'],verified_members=verified['verified_members'],historical_planned_rows=len(keys)))
    else:j.observation('zip-checks',None,'BLOCKED',reason='Owner-provided ZIP absent')
    env=dict(os.environ,PYTHONUTF8='1');env.pop('PYTHONPATH',None)
    j.command('fixed-defect',[sys.executable,'scripts/check_unrelated_evidence.py','--store',str(run/'after/CHECK_ONLY')],env=env)
    observed=json.loads((run/'after/unrelated-check.json').read_bytes())
    require(observed['accepted'] is False and observed['unrelated_command_exit']==0,'Invalid unrelated evidence accepted')
    j.observation('fixed-defect-observed',observed)
    j.command('regressions',[sys.executable,'-m','unittest','discover','-s','tests','-v'],category='HARNESS_ONLY',env=env)
    if os.name=='nt' and shutil.which('wsl'):
        linux_root='/mnt/'+str(root)[0].lower()+str(root)[2:].replace('\\','/')
        j.command('linux-regressions',['wsl','-d','Ubuntu','--exec','env','PYTHONPATH='+linux_root+'/src','PYTHONUTF8=1',
            '/usr/bin/python3','-m','unittest','discover','-s',linux_root+'/tests','-v'],category='HARNESS_ONLY')
    files={};historical_ok=False
    try:
        runner=HistoricalRunner(root,run/'historical',fetch);store=RecordStore(run/'historical/records');register(store)
        ref=runner.capture(store);(run/'historical/manifest-ref.txt').write_text(ref)
        if not (runner.cache/'probes.py').exists():
            j.observation('archive-focused-probes',None,'BLOCKED',reason='Verified archive probes unavailable; executing independent upstream controls only')
        summary,cases,_,_=inspect_run(root,run)
        expected={(mode,name):('fail' if mode=='base' and name in ['archive.target','upstream.test_addlist_iterator'] else 'pass')
                  for mode in REVISIONS for group in runner.assignment(mode)['selectors'].values() for name in group}
        require({(c['condition'],c['test_id']):c['status'] for c in cases}==expected,'Historical outcome disagrees; inspect failure evidence')
        j.observation('historical-control',dict(summary=summary,cases=cases),category='historical_control')
        negatives=verify_negatives(store,ref,runner.replay);j.observation('negative-evidence',negatives)
        without_archive(root,run,j,runner)
        j.observation('second-offline-replay',replay(root,run))
        files=derived_files(root,run);rebuilt=regenerate(root,run,run/'regenerated')
        require(files==rebuilt,'Regenerated packet differs');j.observation('packet-regeneration', {name:digest(data) for name,data in files.items()})
        historical_ok=True
    except (FileNotFoundError,OSError,subprocess.TimeoutExpired) as exc:
        j.observation('historical-control',None,'BLOCKED',reason=type(exc).__name__+': '+str(exc).replace(str(root),'<checkout>'))
    except Exception as exc:
        j.observation('historical-control',None,'FAIL',reason=type(exc).__name__+': '+str(exc).replace(str(root),'<checkout>'))
    if fetch:
        j.command('fetch-build-dependencies',[sys.executable,'-m','pip','download','--only-binary=:all:','--no-deps',
            '--require-hashes','--dest',str(root/'.dist/prompt01/wheels'),'-r',str(root/'requirements-build.lock')])
    clean_install(root,run,j)
    require(legacy_before==historical_snapshot(root),'Existing raw research artifacts changed')
    require(protected=={p:digest((root/p).read_bytes()) for p in protected},'Historical report changed')
    require(archive_before==(digest(archive.read_bytes()) if archive.exists() else None),'Raw archive changed')
    require(scope==inventory(root),'Implementation source changed during verification')
    j.observation('historical-inputs-unchanged',dict(archive_sha256=archive_before,reports=protected,
        legacy_files=len(legacy_before),legacy_inventory_sha256=digest(canonical(legacy_before))))
    j.command('diff-check',['git','diff','--check'])
    metadata=dict(run_id=run_id,base_git_sha=BASE,head_git_sha=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip(),
        future_review_commit_sha=None,source_digest=digest(canonical(scope)),source_inventory=scope,
        digest_scope='src/tests/scripts/protocols excluding bytecode/egg-info; root markdown except operational STATUS.md, toml, locks and Git policy files; outputs excluded',
        dependency_lock_sha256=digest((root/'requirements-evidence.lock').read_bytes()),
        build_lock_sha256=digest((root/'requirements-build.lock').read_bytes()),
        input_revisions=REVISIONS,production_git_blobs=BLOBS,upstream_test_git_blob=TEST_BLOB,
        os=platform.platform(),python=sys.version,backend='WSL Ubuntu bubblewrap' if os.name=='nt' else 'Linux bubblewrap',
        started_utc=start,ended_utc=utc(),raw_evidence_root='.dist/prompt01/'+run_id)
    (run/'packet-metadata.json').write_bytes(canonical(metadata))
    if historical_ok:
        _,candidate=packet(root,run,j,metadata,files,destination=run/'packet-candidate')
        regenerated=regenerate_packet(root,run,run/'full-packet-regeneration')
        original={p.name:p.read_bytes() for p in candidate.iterdir() if p.is_file()}
        require(original==regenerated,'Complete packet regeneration differs')
        regenerated_hashes={name:digest(data) for name,data in regenerated.items()}
        (run/'full-packet-regeneration.json').write_bytes(canonical(regenerated_hashes))
        j.observation('full-packet-regeneration',regenerated_hashes)
    verdict,destination=packet(root,run,j,metadata,files)
    if historical_ok and verdict=='PASS':(root/'.dist/prompt01/current.json').write_bytes(canonical({'run_id':run_id}))
    return dict(status='failed' if verdict=='FAIL' else 'blocked' if verdict=='PARTIAL' else 'verified',
        verdict=verdict,run_id=run_id,packet=str(destination),checks=len(j.checks))
