"""Real scope measurements. Source is parsed as data, never imported."""
from pathlib import Path
import json
import statistics
import time
import tracemalloc
from repo_memory.workspace import Workspace
from repo_memory.inputs import digest

ROOT=Path(__file__).resolve().parents[1]

def main():
    results=[]
    for provenance in sorted((ROOT/'.dist/public').glob('*/provenance.json')):
        meta=json.loads(provenance.read_text())
        source=provenance.parent/'source'
        for path,sha in meta['files'].items():
            if digest((source/path).read_bytes())!=sha:raise ValueError('Changed public input')
        db=provenance.parent/'index.sqlite'
        workspace=Workspace(source,db)
        tracemalloc.start()
        start=time.perf_counter()
        snapshot=workspace.build(workspace.state()[0],lineage=meta['commit'])
        cold=time.perf_counter()-start
        _,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
        lookups=[]
        for i in range(20):
            start=time.perf_counter()
            workspace.exact(snapshot,snapshot['symbols'][i%len(snapshot['symbols'])])
            lookups.append(1000*(time.perf_counter()-start))
        # Actual edit / restore on a disposable public-data copy, not source authority.
        target=source/snapshot['symbols'][0]['path']
        original=target.read_bytes()
        refresh=[]
        try:
            for i in range(5):
                target.write_bytes(b'\n'+original if i%2==0 else original)
                start=time.perf_counter()
                snapshot=workspace.build(workspace.state()[0],lineage=meta['commit'])
                refresh.append(1000*(time.perf_counter()-start))
                clean=Workspace(source,provenance.parent/f'cold-{i}.sqlite')
                rebuilt=clean.build(0,lineage=meta['commit'])
                for key in ['files','symbols','edges','unknown']:
                    if snapshot[key]!=rebuilt[key]:raise AssertionError('Clean rebuild mismatch')
                clean.close()
        finally:
            target.write_bytes(original)
        result={'repo':meta['repo'],'commit':meta['commit'],'scope':'Python files only, full repository archive filtered; not full mixed-language coverage',
            'files':len(snapshot['files']),'bytes':snapshot['bytes'],'symbols':len(snapshot['symbols']),'cold_build_seconds':cold,
            'warm_lookup_ms':{'n':20,'p50':statistics.median(lookups),'p95':sorted(lookups)[18],'raw':lookups},
            'single_file_refresh_ms':{'n':5,'p50':statistics.median(refresh),'p95':max(refresh),'raw':refresh},
            'peak_python_tracemalloc_bytes':peak,'db_bytes':sum(p.stat().st_size for p in db.parent.glob('index.sqlite*')),
            'refresh_algorithm':'full_reparse_and_reconciliation','rebuild_equivalence_checks':5,
            'ignored_paths_record':'provenance.json omitted field','unresolved_records':len(snapshot['unknown']),
            'missed_runtime_dependencies':'unknown','over_invalidation':'broad_fallback_expected','bulk_latency':'unmeasured'}
        workspace.close()
        results.append(result)
        print(json.dumps(result),flush=True)
    (ROOT/'.dist/public-measurements.json').write_text(json.dumps(results,indent=2),encoding='utf-8')

if __name__=='__main__':main()
