"""Independent recursive comparison, never relaxes the historical verifier."""
from pathlib import Path
import json
import math
from repo_memory.__main__ import DATA, STORE

def compare(left,right,path='',differences=None):
    if differences is None:differences=[]
    if type(left)!=type(right):differences.append({'path':path,'kind':'type'})
    elif isinstance(left,dict):
        if left.keys()!=right.keys():differences.append({'path':path,'kind':'keys'})
        for key in left.keys()&right.keys():compare(left[key],right[key],path+'/'+str(key),differences)
    elif isinstance(left,list):
        if len(left)!=len(right):differences.append({'path':path,'kind':'length'})
        for i,(a,b) in enumerate(zip(left,right)):compare(a,b,path+'/'+str(i),differences)
    elif isinstance(left,float):
        if not math.isclose(left,right,abs_tol=1e-6):differences.append({'path':path,'kind':'float','reference':left,'actual':right,'absolute_difference':abs(left-right)})
    elif left!=right:differences.append({'path':path,'kind':'exact','reference':left,'actual':right})
    return differences

def main():
    result={}
    for version in ['reproduce','reproduce-portable','isolated-numeric']:
        if not (DATA/(version+'.json')).exists():continue
        record=json.loads((DATA/(version+'.json')).read_text())
        work=Path(record['work_directory'])
        files={}
        for name in ['geometry.json','projection.json','schedules.json','challenge.json','results.json']:
            actual=work/'src/run'/name
            if not actual.exists():continue
            reference=work/'measurements'/name
            differences=compare(json.loads(reference.read_bytes()),json.loads(actual.read_bytes()))
            files[name]={'byte_equal':reference.read_bytes()==actual.read_bytes(),'outside_original_tolerance':differences,
                'mismatch_count':len(differences)}
        result[version]=files
    (DATA/'reproduction-comparison.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    STORE.put('independent_reproduction_comparison',result)
    print(json.dumps({k:{p:v['mismatch_count'] for p,v in r.items()} for k,r in result.items()},indent=2))

if __name__=='__main__':main()
