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
