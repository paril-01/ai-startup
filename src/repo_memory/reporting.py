"""One record-derived reporting path shared by CLI and finalizer."""
import csv
import io
import json
from pathlib import Path
from .evidence import RecordStore,canonical
from .evaluation import OutcomePipeline,paired_counts
from .historical import HistoricalRunner
from .records import require

def inspect_run(root:Path,run:Path):
    store=RecordStore(run/'historical/records')
    manifest_ref=(run/'historical/manifest-ref.txt').read_text().strip()
    runner=HistoricalRunner(root,run/'historical')
    validated=OutcomePipeline(store,manifest_ref,runner.replay).run()
    capabilities=[store.load(ref,'capability') for ref in store.registered('capabilities').values()]
    cases=[]
    for ref in store.registered('executions').values():
        e=store.load(ref,'execution');a=store.load(e['assignment_ref'],'assignment')
        for c in store.json(e['details_ref'])['cases']:
            cases.append(dict(task=a['task'],revision=a['source_revision'],condition=a['condition'],test_id=c['id'],
                status=c['status'],assertions=c['assertions'],exception=c['exception']['type'] if c['exception'] else None,
                execution_ref=ref,source_digest=a['source_digest']))
    cases.sort(key=lambda c:(c['condition'],c['test_id']))
    summary=validated.summary|dict(paired=paired_counts(validated),capabilities=capabilities,
        claims='Narrow public historical evaluator control; no GPT, compatibility, preservation or intent result')
    return summary,cases,store,runner

def derived_files(root,run):
    summary,cases,_,_=inspect_run(root,run)
    stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=list(cases[0]) if cases else ['task'])
    writer.writeheader();writer.writerows(cases)
    return {'summary.json':canonical(summary),'cases.csv':stream.getvalue().encode()}

def regenerate(root,run,destination):
    require(not destination.exists(),'Packet regeneration destination must be new')
    files=derived_files(root,run);destination.mkdir(parents=True)
    for name,data in files.items():(destination/name).write_bytes(data)
    return files

def regenerate_packet(root,run,destination):
    from .verification import Journal,inventory,packet
    metadata=json.loads((run/'packet-metadata.json').read_bytes())
    require(inventory(root)==metadata['source_inventory'],'Implementation differs from captured packet source')
    journal=Journal(root,run);journal.checks=json.loads((run/'progress.json').read_bytes())
    packet(root,run,journal,metadata,derived_files(root,run),destination=destination)
    return {p.name:p.read_bytes() for p in destination.iterdir() if p.is_file()}

def current(root,run_id=None):
    if run_id is None:
        pointer=root/'.dist/prompt01/current.json'
        if not pointer.exists():return dict(status='blocked',reason='No v2 evidence run. Run verify-evidence --fetch (or --offline with verified inputs).')
        run_id=json.loads(pointer.read_bytes())['run_id']
    require(isinstance(run_id,str) and '/' not in run_id and '\\' not in run_id and '..' not in run_id,'Invalid run ID')
    run=root/'.dist/prompt01'/run_id
    from .verification import inventory
    metadata=json.loads((run/'packet-metadata.json').read_bytes())
    require(inventory(root)==metadata['source_inventory'],'Current implementation differs from verified packet source; run verification again')
    summary,_,_,_=inspect_run(root,run)
    return dict(status='verified',run_id=run_id,**summary)
