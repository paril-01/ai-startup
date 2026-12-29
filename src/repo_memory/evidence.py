"""Append-only content-addressed local records. Not a solver sandbox."""
import datetime
import json
from pathlib import Path
import subprocess
import time
import uuid
import sys
import os
from contextlib import contextmanager
from .inputs import digest

def canonical(value) -> bytes:
    return (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()

@contextmanager
def ledger_lock(path: Path):
    with path.open('a+b') as lock:
        if lock.seek(0,2)==0:
            lock.write(b'0');lock.flush()
        deadline=time.monotonic()+10
        while True:
            try:
                lock.seek(0)
                if os.name=='nt':
                    import msvcrt
                    msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
                else:
                    import fcntl
                    fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
                break
            except (OSError,BlockingIOError):
                if time.monotonic()>deadline:raise TimeoutError('Evidence ledger lock unavailable')
                time.sleep(.02)
        try:yield
        finally:
            lock.seek(0)
            if os.name=='nt':msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)
            else:fcntl.flock(lock.fileno(),fcntl.LOCK_UN)

class Store:
    def __init__(self, root: Path):
        self.root = root
        root.mkdir(parents=True, exist_ok=True)

    def put(self, kind: str, value: dict) -> str:
        payload = canonical(value)
        key = digest(payload)
        path = self.root / (key + '.json')
        ledger = self.root / 'attempts.jsonl'
        with ledger_lock(self.root/'ledger.lock'):
            if not path.exists():
                with path.open('xb') as stream:stream.write(payload)
            elif path.read_bytes() != payload:raise ValueError('Evidence changed')
            previous = digest(ledger.read_bytes()) if ledger.exists() else digest(b'')
            with ledger.open('ab') as stream:
                stream.write(canonical({'kind': kind, 'key': key, 'previous': previous}).replace(b'\n', b'') + b'\n')
        return key

    def command(self, command: list[str], cwd: Path, timeout: int = 900) -> dict:
        start = datetime.datetime.now(datetime.timezone.utc).isoformat()
        sources = {str(p):digest(p.read_bytes()) for p in Path(__file__).parent.glob('*.py')}
        for argument in command:
            candidate=Path(argument)
            if not candidate.is_absolute():candidate=cwd/candidate
            if candidate.suffix in {'.py','.sh'} and candidate.is_file():sources[str(candidate)]=digest(candidate.read_bytes())
        manifest={'attempt_id':str(uuid.uuid4()),'command':command,'cwd':str(cwd),'timeout_seconds':timeout,
            'recorded_start':start,'controller_python':sys.version,'source_hashes':sources,
            'usage_source':'not_provider_inference','model':None,'cost':'unknown'}
        manifest_id=self.put('command_manifest',manifest)
        clock = time.monotonic()
        try:
            result = subprocess.run(command, cwd=cwd, capture_output=True, timeout=timeout)
            code, stdout, stderr = result.returncode, result.stdout, result.stderr
        except subprocess.TimeoutExpired as exc:
            code, stdout, stderr = 124, exc.stdout or b'', exc.stderr or b''
        record = {'attempt_id': manifest['attempt_id'], 'manifest_id':manifest_id, 'command': command, 'cwd': str(cwd), 'start': start,
            'seconds': time.monotonic()-clock, 'exit_code': code, 'stdout': stdout.decode('utf-8', 'replace'),
            'stderr': stderr.decode('utf-8', 'replace'), 'stdout_sha256': digest(stdout), 'stderr_sha256': digest(stderr)}
        record['evidence_id'] = self.put('command', record)
        return record

    def audit(self) -> dict:
        ledger = self.root / 'attempts.jsonl'
        if not ledger.exists():
            raise ValueError('No evidence ledger')
        with ledger_lock(self.root/'ledger.lock'):raw=ledger.read_bytes()
        prefix = b''
        count = 0
        for line in raw.splitlines(keepends=True):
            event = json.loads(line)
            if event['previous'] != digest(prefix):
                raise ValueError('Ledger chain mismatch')
            path = self.root / (event['key'] + '.json')
            if digest(path.read_bytes()) != event['key']:
                raise ValueError('Evidence object changed')
            prefix += line
            count += 1
        return {'events': count, 'ledger_sha256': digest(prefix), 'integrity': 'pass', 'authenticity': 'local hashes do not establish external authenticity'}

class RecordStore(Store):
    """V2 records share storage mechanics, never legacy scoring authority."""
    def audit(self) -> dict:
        result=super().audit()
        keys={json.loads(line)['key'] for line in (self.root/'attempts.jsonl').read_bytes().splitlines()}
        for key in keys:self.load(key)
        return result|{'validated_v2_objects':len(keys),'legacy_scoring_allowed':False}

    def put_record(self, value: dict) -> str:
        from .records import validate
        validate(value)
        return self.put(value['kind'],value)

    def load(self, key: str, kind: str | None = None) -> dict:
        from .records import sha, validate, require
        require(sha(key),'Invalid evidence object ID')
        path=self.root/(key+'.json')
        require(not path.is_symlink(),'Evidence symlink rejected')
        raw=path.read_bytes()
        require(digest(raw)==key,'Evidence object digest mismatch')
        value=validate(json.loads(raw))
        require(canonical(value)==raw,'Noncanonical evidence record')
        require(kind is None or value['kind']==kind,'Wrong evidence kind')
        ledger=self.root/'attempts.jsonl'
        require(ledger.exists(),'Unregistered evidence object')
        require(any(json.loads(line).get('key')==key for line in ledger.read_bytes().splitlines()),'Unregistered evidence object')
        if value['kind']=='artifact':
            require(digest(bytes.fromhex(value['content_hex']))==value['sha256'],'Artifact content digest mismatch')
        return value

    def artifact(self, data: bytes, media_type: str = 'application/octet-stream') -> str:
        from .records import record
        return self.put_record(record('artifact',media_type=media_type,content_hex=data.hex(),sha256=digest(data)))

    def bytes(self, key: str) -> bytes:
        return bytes.fromhex(self.load(key,'artifact')['content_hex'])

    def json(self, key: str):
        return json.loads(self.bytes(key))

    def bind(self, namespace: str, identity: str, key: str) -> None:
        """Immutable controller registration, separate from submitted result values."""
        from .records import require
        kinds={'manifests':'manifest','assignments':'assignment','attempts':'attempt','executions':'execution',
               'outcomes':'terminal','capabilities':'capability','adjudications':'adjudication'}
        require(namespace in kinds,'Unknown controller registry')
        self.load(key,kinds[namespace])
        safe=digest(identity.encode())
        folder=self.root/'registry'/namespace;folder.mkdir(parents=True,exist_ok=True)
        path=folder/(safe+'.json')
        data=canonical({'identity':identity,'ref':key})
        with ledger_lock(self.root/'ledger.lock'):
            if path.exists():
                require(path.read_bytes()==data,'Immutable identity reused with different contents')
            else:
                with path.open('xb') as stream:stream.write(data)

    def registered(self, namespace: str) -> dict[str,str]:
        from .records import require
        result={}
        for path in sorted((self.root/'registry'/namespace).glob('*.json')):
            require(not path.is_symlink(),'Registry symlink rejected')
            value=json.loads(path.read_bytes())
            require(set(value)=={'identity','ref'} and path.stem==digest(value['identity'].encode()),'Changed registry identity')
            require(value['identity'] not in result,'Duplicate registry identity')
            self.load(value['ref'])
            result[value['identity']]=value['ref']
        return result

    def assert_registered(self, namespace: str, identity: str, ref: str) -> None:
        from .records import require
        require(self.registered(namespace).get(identity)==ref,'Receipt is not a controller-registered '+namespace+' record')
