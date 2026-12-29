"""Disk-only, conservative Python evidence index. Never applies source edits."""
from __future__ import annotations
import ast
import hashlib
import io
import json
import os
from pathlib import Path
import sqlite3
import sys
import tokenize
from typing import Any
from .inputs import digest

IGNORED = {'.git', '.venv', '.research-venv', '.clean-venv', '.dist', '__pycache__', 'node_modules'}

class Conflict(ValueError):
    pass

def scan(root: Path) -> dict[str, bytes]:
    result = {}
    for folder, dirs, files in os.walk(root, followlinks=False):
        dirs[:] = sorted(d for d in dirs if d not in IGNORED and not (Path(folder) / d).is_symlink())
        for name in sorted(files):
            p = Path(folder) / name
            if p.is_symlink() or not p.is_file():
                continue
            if p.suffix.lower() in {'.py', '.toml', '.ini', '.cfg', '.json', '.yaml', '.yml', '.txt', '.md', '.lock'}:
                if p.stat().st_size > 5_000_000:
                    raise ValueError('Oversized file requires explicit scope exclusion')
                result[p.relative_to(root).as_posix()] = p.read_bytes()
    if len(result) != len({p.casefold() for p in result}):
        raise ValueError('Case-colliding scope')
    return result

def analyze(files: dict[str, bytes]) -> dict:
    symbols, edges, unknown = [], [], []
    modules = {p[:-3].replace('/', '.').removesuffix('.__init__'): p for p in files if p.endswith('.py')}
    for path, raw in files.items():
        if not path.endswith('.py'):
            continue
        try:
            encoding, _ = tokenize.detect_encoding(io.BytesIO(raw).readline)
            text = raw.decode(encoding)
            tree = ast.parse(text, filename=path)
        except (SyntaxError, UnicodeError, LookupError):
            unknown.append({'path': path, 'reason': 'parse_or_encoding_error'})
            continue
        lines = raw.splitlines(keepends=True)
        # AST columns are UTF-8 bytes even when source encoding differs.
        def offset(line: int, col: int) -> int:
            if encoding.lower().replace('_', '-') not in {'utf-8', 'utf-8-sig', 'ascii'}:
                raise ValueError('Non-UTF8 AST offset unsupported')
            bom = 3 if raw.startswith(b'\xef\xbb\xbf') and line == 1 else 0
            return sum(map(len, lines[:line-1])) + col + bom
        def visit(node: ast.AST, prefix: str = '') -> None:
            for child in ast.iter_child_nodes(node):
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    qualified = prefix + child.name
                    try:
                        start, end = offset(child.lineno, child.col_offset), offset(child.end_lineno, child.end_col_offset)
                    except ValueError:
                        unknown.append({'path': path, 'reason': 'non_utf8_offsets'})
                        continue
                    symbols.append({'id': f'{path}:{qualified}:{child.lineno}', 'path': path,
                        'qualified': qualified, 'kind': type(child).__name__, 'line': child.lineno,
                        'start': start, 'end': end, 'sha256': digest(raw[start:end]),
                        'signature': ast.unparse(child.args) if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)) else ast.unparse(child.bases[0]) if child.bases else '',
                        'quality': 'observed_syntax'})
                    visit(child, qualified + '.')
                else:
                    visit(child, prefix)
        visit(tree)
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                names = [x.name for x in node.names] if isinstance(node, ast.Import) else [node.module or '']
                for name in names:
                    candidates = {p for mod, p in modules.items() if mod == name or mod.endswith('.' + name)}
                    if isinstance(node, ast.ImportFrom) and node.level:
                        unknown.append({'path': path, 'reason': 'relative_import'})
                    if len(candidates) != 1:
                        unknown.append({'path': path, 'reason': 'unresolved_import', 'name': name})
                    for target in sorted(candidates):
                        edges.append({'from': path, 'to': target, 'kind': 'static_import', 'line': node.lineno, 'quality': 'inference'})
            if isinstance(node, ast.Call):
                unknown.append({'path': path, 'reason': 'runtime_call_unproven', 'line': node.lineno, 'name': ast.unparse(node.func)})
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.decorator_list:
                unknown.append({'path': path, 'reason': 'decorator_behavior_unknown', 'line': node.lineno})
    return {'symbols': symbols, 'edges': edges, 'unknown': unknown}

def reverse_closure(roots: set[str], *graphs: list[dict]) -> set[str]:
    reached = set(roots)
    while True:
        new = {edge['from'] for graph in graphs for edge in graph if edge['to'] in reached}
        if new <= reached:
            return reached
        reached |= new

class Workspace:
    def __init__(self, root: Path, database: Path):
        self.root = root.resolve()
        database.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(database, timeout=10)
        self.db.execute('PRAGMA journal_mode=WAL')
        self.db.executescript('''CREATE TABLE IF NOT EXISTS state(id INTEGER PRIMARY KEY CHECK(id=1), generation INTEGER, scope INTEGER, snapshot TEXT);
        CREATE TABLE IF NOT EXISTS ownership(id INTEGER PRIMARY KEY CHECK(id=1), root TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS snapshots(generation INTEGER PRIMARY KEY, data TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS actions(id TEXT PRIMARY KEY, data TEXT NOT NULL);
        INSERT OR IGNORE INTO state VALUES(1,0,1,NULL);''')
        self.db.execute('INSERT OR IGNORE INTO ownership VALUES(1,?)',(str(self.root),))
        if self.db.execute('SELECT root FROM ownership WHERE id=1').fetchone()[0] != str(self.root):
            self.db.close()
            raise Conflict('Index belongs to a different workspace')
        self.db.commit()

    def close(self) -> None:
        self.db.close()

    def state(self) -> tuple[int, int, str | None]:
        return self.db.execute('SELECT generation,scope,snapshot FROM state').fetchone()

    def snapshot(self, generation: int | None = None) -> dict:
        g = self.state()[0] if generation is None else generation
        row = self.db.execute('SELECT data FROM snapshots WHERE generation=?', (g,)).fetchone()
        if row is None:
            raise Conflict('Unknown snapshot')
        result=json.loads(row[0])
        claimed=result.pop('id')
        if digest(json.dumps(result,sort_keys=True).encode())!=claimed:
            raise Conflict('Snapshot integrity mismatch')
        result['id']=claimed
        return result

    def build(self, expected_parent: int, lineage: str = 'disk', requirements: str = '') -> dict:
        scope = self.state()[1]
        files = scan(self.root)
        manifest = {p: digest(v) for p, v in files.items()}
        parsed = analyze(files)
        old = self.snapshot(expected_parent) if expected_parent else {'files': {}, 'edges': []}
        changed = {p for p in set(manifest) | set(old['files']) if manifest.get(p) != old['files'].get(p)}
        invalidated = reverse_closure(changed, old['edges'], parsed['edges'])
        # Negative results, calls, configuration and ambiguous resolution require broad fallback.
        if changed and (parsed['unknown'] or old.get('unknown') or any(not p.endswith('.py') for p in changed) or set(manifest) != set(old['files'])):
            invalidated |= set(manifest) | set(old['files'])
        data = dict(parsed, generation=expected_parent+1, parent=expected_parent,
            workspace=digest(str(self.root).encode()), lineage=lineage, scope=scope,
            files=manifest, bytes=sum(map(len, files.values())), invalidated=sorted(invalidated),
            changed=sorted(changed), requirements=digest(requirements.encode()),
            parser=sys.version, coverage='disk_only', ignored=sorted(IGNORED))
        data['id'] = digest(json.dumps(data, sort_keys=True).encode())
        # No claim that this transaction controls external source writes.
        self.db.execute('BEGIN IMMEDIATE')
        try:
            if self.state()[:2] != (expected_parent, scope):
                raise Conflict('Stale worker or revoked scope')
            if {p: digest(v) for p, v in scan(self.root).items()} != manifest:
                raise Conflict('Source changed during indexing')
            self.db.execute('INSERT INTO snapshots VALUES(?,?)', (data['generation'], json.dumps(data, sort_keys=True)))
            self.db.execute('UPDATE state SET generation=?,snapshot=? WHERE id=1', (data['generation'], data['id']))
            self.db.commit()
        except BaseException:
            self.db.rollback()
            raise
        return data

    def current(self, snapshot: dict) -> bool:
        g, scope, sid = self.state()
        return (g, scope, sid) == (snapshot['generation'], snapshot['scope'], snapshot['id']) and snapshot['files'] == {p: digest(v) for p, v in scan(self.root).items()}

    def revoke(self) -> None:
        self.db.execute('UPDATE state SET scope=scope+1 WHERE id=1')
        self.db.commit()

    def exact(self, snapshot: dict, binding: dict) -> dict:
        if not self.current(snapshot) or binding not in snapshot['symbols']:
            raise Conflict('Stale or foreign evidence')
        raw = scan(self.root)[binding['path']][binding['start']:binding['end']]
        if digest(raw) != binding['sha256']:
            raise Conflict('Source map mismatch')
        return {'hex': raw.hex(), 'sha256': digest(raw), 'snapshot': snapshot['id'], 'location': binding}

    def propose(self, snapshot: dict, path: str, preimage: str, replacement_hex: str, action_id: str, protected: list[tuple[int, int]] | None = None) -> dict:
        # Review-only whole-file replacement with exact protected byte intervals.
        if not self.current(snapshot):
            raise Conflict('Stale proposal')
        files = scan(self.root)
        if path not in files or digest(files[path]) != preimage:
            raise Conflict('Unresolved target or changed preimage')
        replacement = bytes.fromhex(replacement_hex)
        for start, end in protected or []:
            if not 0 <= start <= end <= len(files[path]) or replacement[start:end] != files[path][start:end]:
                raise Conflict('Protected user edit changed')
        result = {'status': 'review_only', 'snapshot': snapshot['id'], 'scope': snapshot['scope'], 'path': path,
                  'preimage': preimage, 'replacement_hex': replacement.hex(), 'action_id': action_id}
        serialized = json.dumps(result, sort_keys=True)
        old = self.db.execute('SELECT data FROM actions WHERE id=?', (action_id,)).fetchone()
        if old and old[0] != serialized:
            raise Conflict('Action ID reused for different proposal')
        self.db.execute('INSERT OR IGNORE INTO actions VALUES(?,?)', (action_id, serialized))
        self.db.commit()
        return result

def recover(events: list[dict], invalidated: set[str], lineage_complete: bool = True) -> list[dict]:
    accepted = [event for event in events if event.get('kind') == 'accepted_requirement']
    if not lineage_complete:
        return accepted
    clean = []
    for event in events:
        if event.get('kind') == 'accepted_requirement':
            continue
        if set(event.get('seen', [])) & invalidated:
            break
        clean.append(event)
    return clean + accepted
