"""HARNESS_ONLY: real public source/JSON/language operation equivalence, no GPT."""
import json
from repo_memory.__main__ import ROOT, DATA, STORE
from repo_memory.workspace import Workspace
from repo_memory.language import Language
from repo_memory.inputs import digest

def main():
    results=[]
    for name in ['more-itertools__more-itertools','mahmoud__boltons']:
        folder=DATA/'public'/name
        provenance=json.loads((folder/'provenance.json').read_text())
        workspace=Workspace(folder/'source',folder/'representation.sqlite')
        snapshot=workspace.build(workspace.state()[0],lineage=provenance['commit'])
        binding=snapshot['symbols'][0]
        identifier=binding['id']
        program='at workspace.current\nlet f = resolve(qualified='+repr(identifier)+')\nshow exact(binding=f)\nrequire current(evidence=f)'
        language=Language(workspace).execute(program)
        ordinary=Language(workspace)
        resolved=ordinary.tool('resolve',{'qualified':identifier})
        json_result=ordinary.tool('exact',{'binding':resolved})
        raw=(folder/'source'/binding['path']).read_bytes()[binding['start']:binding['end']]
        assert language['shown'][0]==json_result
        assert bytes.fromhex(json_result['hex'])==raw
        record={'label':'HARNESS_ONLY','repo':provenance['repo'],'commit':provenance['commit'],'snapshot':snapshot['id'],
            'candidate_id':identifier,'source_bytes_sha256':digest(raw),'same_evidence':True,'language_program':program,
            'language_trace':language['trace'],'structured_trace':ordinary.trace,'language_program_utf8_bytes':len(program.encode()),
            'syntax_document_utf8_bytes':len((ROOT/'protocols/language.md').read_bytes()),'token_count':'unknown',
            'GPT_trials':0,'equal_budget_solver_comparison':'not_run'}
        workspace.close();results.append(record)
    STORE.put('public_representation_mechanism',{'results':results})
    (DATA/'representation-mechanism.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
    print(json.dumps([{k:v for k,v in r.items() if k not in {'language_trace','structured_trace'}} for r in results],indent=2))

if __name__=='__main__':main()
