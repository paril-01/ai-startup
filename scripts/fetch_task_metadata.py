"""Public dataset metadata only. Raw answer-bearing records never enter solver scope."""
from pathlib import Path
import json
import urllib.parse
import urllib.request
from repo_memory.inputs import digest

ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'.dist/task-metadata'

def get(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'repo-memory-local-research'}),timeout=60) as r:
        raw=r.read(30_000_000)
    return raw

def main():
    DEST.mkdir(exist_ok=True)
    repository='princeton-nlp/SWE-bench_Verified'
    info_raw=get('https://huggingface.co/api/datasets/'+repository)
    info=json.loads(info_raw)
    revision=info['sha']
    rows=[];responses=[]
    for offset in range(0,500,100):
        query=urllib.parse.urlencode({'dataset':repository,'config':'default','split':'test','offset':offset,'length':100,'revision':revision})
        url='https://datasets-server.huggingface.co/rows?'+query
        raw=get(url)
        parsed=json.loads(raw)
        observed=parsed.get('dataset_git_revision')
        if observed and observed!=revision:raise ValueError('Dataset revision mismatch')
        # When backend omits revision proof, record that pinning remains unverified.
        name=f'rows-{offset}.json'
        (DEST/name).write_bytes(raw)
        responses.append({'url':url,'sha256':digest(raw),'file':name,'revision_exposed':observed})
        rows.extend(r['row'] for r in parsed['rows'])
    roster=json.loads((ROOT/'.dist/inputs.json').read_text())['rows']
    tasks=sorted({r['task'] for r in roster})
    selected={row['instance_id']:row for row in rows if row['instance_id'] in tasks}
    records=[]
    for task in tasks:
        row=selected.get(task)
        records.append({'task':task,'found':bool(row),'base_commit':row.get('base_commit') if row else None,
            'repo':row.get('repo') if row else None,'version':row.get('version') if row else None,
            'issue_text_present':bool(row and row.get('problem_statement')),'behavior_executed':False,
            'qualification':'preflight_pending','solution_leak_screen':'not_adjudicated'})
    manifest={'dataset':repository,'requested_revision':revision,'metadata_sha256':digest(info_raw),
        'response_revision_proof':'verified' if all(r['revision_exposed']==revision for r in responses) else 'not_exposed_unverified',
        'responses':responses,'records':records,'license_metadata':info.get('cardData',{}).get('license'),
        'data_sharing':'Only public dataset downloaded; no local code uploaded'}
    (DEST/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    print(json.dumps(manifest,indent=2))

if __name__=='__main__':main()
