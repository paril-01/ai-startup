"""Evaluator-owned p17 runner; executed only inside the qualified namespace."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import socket
import sys
import traceback

def filehash(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def boundary():
    absent=all(not Path(p).exists() for p in ['/home','/root','/mnt','/run','/var/run/docker.sock','/source/.git','/eval/../fix'])
    try:
        with socket.create_connection(('1.1.1.1',443),timeout=.2):blocked=False
    except OSError:blocked=True
    readonly=True
    try:
        with Path('/source/boltons/dictutils.py').open('ab'):pass
        readonly=False
    except OSError:pass
    result=dict(qualified=absent and blocked and readonly,host_absent=absent,network_blocked=blocked,readonly=readonly)
    if not result['qualified']:raise RuntimeError('Namespace qualification failed: '+str(result))
    return result

def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    return mod

def main():
    isolation=boundary()
    if sys.argv[-1]=='--probe':print(json.dumps(isolation,sort_keys=True));return 0
    sys.path[:0]=['/source','/deps']
    import boltons.dictutils as production
    assert production.__file__=='/source/boltons/dictutils.py'
    paths=sorted(Path('/source').rglob('*.py'))
    source={str(p.relative_to('/source')):filehash(p) for p in paths}
    upstream=load('upstream_dictutils','/eval/test_dictutils.py')
    probes=load('archive_probes','/eval/probes.py') if Path('/eval/probes.py').exists() else None
    assertions={n.lineno for n in ast.walk(ast.parse(Path('/eval/test_dictutils.py').read_bytes())) if isinstance(n,ast.Assert)}
    cases=[]
    selected=([('archive.target',lambda:probes.target('p17',production)),
               ('archive.control',lambda:probes.control('p17',production))] if probes else [])
    selected.extend([('upstream.test_addlist_iterator',upstream.test_addlist_iterator),
                     ('upstream.test_addlist',upstream.test_addlist)])
    for name,func in selected:
        count=[0]
        def trace(frame,event,arg):
            if event=='line' and frame.f_code.co_filename=='/eval/test_dictutils.py' and frame.f_lineno in assertions:count[0]+=1
            return trace
        error=None
        try:
            if name.startswith('upstream.'):sys.settrace(trace)
            observed=func()
            if name.startswith('archive.'):
                count[0]+=1
                assert observed is True, 'Archive probe returned '+repr(observed)
            status='pass'
        except Exception as exc:
            status='fail';error=dict(type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc())
        finally:sys.settrace(None)
        # A failing assertion is execution evidence too; exceptions before any assert
        # remain zero and are rejected by the controller as unqualified checks.
        cases.append(dict(id=name,status=status,assertions=count[0],exception=error))
    assert source=={str(p.relative_to('/source')):filehash(p) for p in paths}
    print(json.dumps(dict(source_files=source,import_path=production.__file__,
        test_sha256=filehash(Path('/eval/test_dictutils.py')),probe_sha256=filehash(Path('/eval/probes.py')) if probes else None,
        boundary=isolation,cases=cases),sort_keys=True))
    return int(any(c['status']=='fail' for c in cases))

if __name__=='__main__':sys.exit(main())
