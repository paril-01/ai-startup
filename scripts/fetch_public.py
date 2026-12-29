"""Fetch public repositories as DATA ONLY. No downloaded code is executed."""
from pathlib import Path, PurePosixPath
import hashlib
import io
import json
import stat
import urllib.request
import zipfile

ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'.dist/public'
SOURCES=[('more-itertools/more-itertools','c629214760c78c0a2235e896d335cccfb3a64466'),
         ('mahmoud/boltons','a1ea1030ed85137e999c0bd9b11d16368d3ab241'),
         ('python/cpython','v3.12.0')]

def get(url):
    request=urllib.request.Request(url,headers={'User-Agent':'repo-memory-local-research'})
    with urllib.request.urlopen(request,timeout=60) as response:
        raw=response.read(100_000_001)
        if len(raw)>100_000_000: raise ValueError('Download size limit')
        return raw

def main():
    DEST.mkdir(parents=True,exist_ok=True)
    for repo,revision in SOURCES:
        folder=DEST/repo.replace('/','__')
        if (folder/'provenance.json').exists():
            print('already downloaded',repo,flush=True)
            continue
        record=json.loads(get(f'https://api.github.com/repos/{repo}/commits/{revision}'))
        commit=record['sha']
        if len(revision)==40 and revision!=commit: raise ValueError('Commit mismatch')
        url=f'https://codeload.github.com/{repo}/zip/{commit}'
        raw=get(url)
        archive=zipfile.ZipFile(io.BytesIO(raw))
        extracted={}
        omitted=[]
        total=0
        for item in archive.infolist():
            if item.is_dir():continue
            p=PurePosixPath(item.filename)
            if p.is_absolute() or '..' in p.parts or '\\' in item.filename or ':' in item.filename:
                raise ValueError('Unsafe path')
            relative=PurePosixPath(*p.parts[1:])
            if stat.S_ISLNK(item.external_attr>>16):
                omitted.append({'path':str(relative),'reason':'symlink'})
                continue
            if not (str(relative).endswith('.py') or relative.name.lower().startswith(('license','copying'))):
                omitted.append({'path':str(relative),'reason':'non_python_or_license'})
                continue
            total+=item.file_size
            if total>150_000_000 or item.file_size>5_000_000:raise ValueError('Extraction size limit')
            target=folder/'source'/str(relative)
            target.parent.mkdir(parents=True,exist_ok=True)
            content=archive.read(item)
            target.write_bytes(content)
            extracted[str(relative)]=hashlib.sha256(content).hexdigest()
        provenance={'repo':repo,'commit':commit,'tree':record['commit']['tree']['sha'],'requested_revision':revision,
            'url':url,'archive_sha256':hashlib.sha256(raw).hexdigest(),'files':extracted,'omitted':omitted,
            'execution':'data_only','license_files':[p for p in extracted if PurePosixPath(p).name.lower().startswith(('license','copying'))]}
        (folder/'provenance.json').write_text(json.dumps(provenance,indent=2),encoding='utf-8')
        print(repo,commit,len(extracted),total,flush=True)

if __name__=='__main__':main()
