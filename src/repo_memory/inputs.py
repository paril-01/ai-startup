from pathlib import Path, PurePosixPath
import csv
import hashlib
import io
import stat
import zipfile

EXPECTED = '72f8ca0d8e2c060edebbd57d78736035543315ee8c768df795b0accb9bf6aabb'

def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def verify_archive(path: Path, destination: Path | None = None) -> dict:
    actual = digest(path.read_bytes())
    if actual != EXPECTED:
        raise ValueError('Archive digest mismatch')
    with zipfile.ZipFile(path) as archive:
        entries = archive.infolist()
        names = [entry.filename for entry in entries]
        if len(names) != len(set(names)) or len(names) != len({n.casefold() for n in names}):
            raise ValueError('Duplicate archive paths')
        for entry in entries:
            name = entry.filename
            p = PurePosixPath(name)
            if p.is_absolute() or '..' in p.parts or '\\' in name or ':' in name or stat.S_ISLNK(entry.external_attr >> 16):
                raise ValueError('Unsafe archive path')
            if entry.file_size > 20_000_000 or entry.is_dir():
                raise ValueError('Unexpected archive entry')
        sums = {}
        for line in archive.read('SHA256SUMS').decode().splitlines():
            expected, name = line.split(maxsplit=1)
            name = name.lstrip('*')
            if name.startswith('./'):
                name = name[2:]
            if name in sums:
                raise ValueError('Duplicate checksum')
            sums[name] = expected
        if set(sums) != set(names) - {'SHA256SUMS'}:
            raise ValueError('Unexpected or unchecksummed archive members')
        for name, expected in sums.items():
            if digest(archive.read(name)) != expected:
                raise ValueError(f'Internal checksum mismatch: {name}')
        if destination:
            destination.mkdir(parents=True, exist_ok=True)
            for entry in entries:
                target = destination.joinpath(*PurePosixPath(entry.filename).parts)
                target.parent.mkdir(parents=True, exist_ok=True)
                data = archive.read(entry.filename)
                if target.exists() and target.read_bytes() != data:
                    raise ValueError(f'Existing extraction modified: {target}')
                target.write_bytes(data)
        rows = list(csv.DictReader(io.StringIO(archive.read('pilot_v2.csv').decode())))
    return {'archive_sha256': actual, 'verified_members': len(sums), 'roster_rows': len(rows), 'columns': list(rows[0]), 'rows': rows}
