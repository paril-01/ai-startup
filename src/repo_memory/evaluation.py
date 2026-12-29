"""Fail-closed outcome pipeline; outcomes cannot supply their own expectations."""
from dataclasses import dataclass,field
from pathlib import Path
from .records import CRITERIA, require

CHECKS=list(CRITERIA)
_VALIDATION_SEAL=object()

def audit_outcomes(rows: list[dict], expected: set[tuple], evidence: Path) -> dict:
    """Read legacy plans without granting legacy attestations scoring authority."""
    keys=[(r['task'],r['condition'],r['arm']) for r in rows]
    require(len(keys)==len(set(keys)) and set(keys)==expected,'Missing, duplicate or unexpected assignments')
    for row in rows:
        require(row['status']=='pending' and row.get('success') is None,
                'Legacy outcome is unqualified: registered v2 controller and behavioral replay required')
    return dict(pending=len(rows),attempted=0,study_complete=False,promotion_allowed=False)

@dataclass(frozen=True)
class ValidatedStudy:
    rows: tuple
    comparisons: tuple
    summary: dict
    _seal: object=field(default=None,repr=False)

    def __post_init__(self):
        require(self._seal is _VALIDATION_SEAL,'Validated studies must be produced by the outcome pipeline')

def paired_counts(study) -> list[dict]:
    if not isinstance(study,ValidatedStudy):
        require(not any(r.get('success') is not None or r.get('status') not in {'pending','planned'} for r in study),
                'Pairing requires pipeline-validated primary outcomes')
        comparisons=[(c,a,b) for c in ['clean','edit','message','edit_message']
                     for a,b in [('C','B'),('C','R'),('B','A'),('D','B'),('D','C'),('D','R')]]
        rows=[]
    else:comparisons=study.comparisons;rows=[r for r in study.rows if r['eligible']]
    index={(r['task'],r['condition'],r['arm']):r for r in rows}
    require(len(index)==len(rows),'Duplicate primary outcomes')
    results=[]
    for condition,left,right in comparisons:
        tasks={t for t,c,a in index if c==condition and a in {left,right}}
        pairs=[(index[t,condition,left],index[t,condition,right]) for t in sorted(tasks)
               if (t,condition,left) in index and (t,condition,right) in index]
        wins=sum(a['success'] and not b['success'] for a,b in pairs)
        losses=sum(b['success'] and not a['success'] for a,b in pairs)
        results.append(dict(condition=condition,comparison=left+'-'+right,pairs=len(pairs),
            matched_tasks=[a['task'] for a,b in pairs],missing_partners=len(tasks)-len(pairs),wins=wins,
            reverse_wins=losses,ties=len(pairs)-wins-losses,delta_pp=100*(wins-losses)/len(pairs) if pairs else None,
            interval=None,cost_per_solve=None))
    return results

class OutcomePipeline:
    def __init__(self,store,manifest_ref,replay):
        self.store=store;self.replay=replay
        store.audit();self.manifest=store.load(manifest_ref,'manifest')
        store.assert_registered('manifests',self.manifest['study_id'],manifest_ref)
        self.assignments={};keys=set()
        for ref in self.manifest['assignments']:
            a=store.load(ref,'assignment');store.assert_registered('assignments',a['assignment_id'],ref)
            key=(a['task'],a['condition'],a['arm'])
            require(key not in keys,'Duplicate assignment')
            require(a['category']==self.manifest['category'] and a['evaluator_id']==self.manifest['evaluator_id'],'Controller policy mismatch')
            keys.add(key);self.assignments[ref]=a

    @staticmethod
    def check_details(details,a,selectors,exit_code):
        require(details['source_files']==a['source_files'],'Executed source identity mismatch')
        cases=details['cases']
        require(len(cases)==len(selectors) and {c['id'] for c in cases}==set(selectors),'Missing, empty or duplicated tests')
        for c in cases:
            require(c['status'] in {'pass','fail'} and type(c['assertions']) is int and c['assertions']>0,'Skipped or empty assertion evidence')
        require(exit_code==int(any(c['status']=='fail' for c in cases)),'Wrapper status disagrees with assertions')

    def execution(self,ref,assignment_ref,attempt_id):
        s=self.store;a=self.assignments[assignment_ref];e=s.load(ref,'execution')
        s.assert_registered('executions',e['execution_id'],ref)
        require(e['assignment_ref']==assignment_ref and e['attempt_id']==attempt_id,'Wrong execution assignment or attempt')
        require(e['source_digest']==a['source_digest'] and e['source_revision']==a['source_revision'],'Wrong source revision/digest')
        require(e['evaluator_id']==self.manifest['evaluator_id'],'Unapproved evaluator')
        selectors=[v for group in a['selectors'].values() for v in group]
        require(sorted(e['selectors'])==sorted(selectors),'Missing or unrelated selectors')
        b=s.json(e['boundary_ref'])
        require(b.get('qualified') is True and all(b.get(k) is True for k in ['network_blocked','host_absent','readonly']),'Unqualified evaluator boundary')
        details=s.json(e['details_ref'])
        require(s.json(e['stdout_ref'])==details,'Altered output or detached test details');s.bytes(e['stderr_ref'])
        self.check_details(details,a,selectors,e['exit_code'])
        repeated=self.replay(a)
        require(repeated['details']==details and repeated['exit_code']==e['exit_code'],'Independent behavior replay disagrees')
        return details

    def criterion(self,ref,assignment_ref,attempt_id,cache=None):
        s=self.store;a=self.assignments[assignment_ref];c=s.load(ref,'criterion')
        require(c['assignment_ref']==assignment_ref and c['attempt_id']==attempt_id,'Wrong criterion identity')
        name=c['criterion'];require(name in a['selectors'],'Criterion outside frozen scope')
        cases=[]
        for e in c['execution_refs']:
            if cache is not None and e in cache:details=cache[e]
            else:
                details=self.execution(e,assignment_ref,attempt_id)
                if cache is not None:cache[e]=details
            cases.extend(details['cases'])
        selected=[case for case in cases if case['id'] in a['selectors'][name]]
        require(len(selected)==len(a['selectors'][name]),'Missing or duplicated criterion checks')
        if name=='preserved':
            p=s.load(c['comparison_ref'],'preservation')
            require(p['assignment_ref']==assignment_ref and p['attempt_id']==attempt_id and p['source_digest']==a['source_digest']
                    and p['approved_changes']==a['protected_changes'],'Wrong preservation comparison')
            require(all(p['observed_files'].get(ch['path'])==a['source_files'].get(ch['path'])==ch['sha256'] for ch in a['protected_changes']),'Developer changes not preserved')
        if name in self.manifest['review_obligations']:
            require(bool(c['adjudication_refs']),'Independent adjudication missing')
            for ar in c['adjudication_refs']:
                r=s.load(ar,'adjudication');s.bytes(r['artifact_ref'])
                require(r['reviewer'] in self.manifest['evidence_policy']['independent_reviewers'],'Reviewer is not controller-approved')
                s.assert_registered('adjudications',r['reviewer']+'/'+attempt_id+'/'+name,ar)
                require(r['assignment_ref']==assignment_ref and r['attempt_id']==attempt_id and r['criterion']==name
                        and r['independent'] and r['decision']=='pass','Independent adjudication unresolved or failed')
        return all(case['status']=='pass' for case in selected)

    def run(self):
        s=self.store;m=self.manifest;outcomes=s.registered('outcomes');attempts=s.registered('attempts')
        terminals={};used=set();providers=set();rows=[];incidents=[];cache={}
        for identity,ref in outcomes.items():
            t=s.load(ref,'terminal');ar=t['assignment_ref']
            require(ar in self.assignments and identity==self.assignments[ar]['assignment_id'],'Unexpected terminal assignment')
            require(ar not in terminals,'Duplicate terminal assignment');terminals[ar]=t
        for ar,a in self.assignments.items():
            t=terminals.get(ar);status=t['status'] if t else 'planned';eligible=False;success=None;checks={}
            if t and t['incident_ref']:
                incident=s.load(t['incident_ref'],'incident');require(incident['assignment_ref']==ar,'Wrong incident assignment')
                incidents.append(t['incident_ref'])
            if t and t['attempt_ref']:
                at=s.load(t['attempt_ref'],'attempt');aid=at['attempt_id']
                require(attempts.get(aid)==t['attempt_ref'] and aid not in used,'Unregistered or reused attempt');used.add(aid)
                require(at['assignment_ref']==ar and at['status']==status,'Attempt/terminal mismatch')
                require(at['initial_digest']==a['checkpoint_digest'],'Wrong checkpoint digest')
                if m['category']=='gpt_study':
                    from .runner_registry import require_gpt_runner
                    require_gpt_runner()
                    p=s.load(at['provider_ref'],'provider_observation')
                    require(at['provider_ref'] not in providers,'Provider trace reused');providers.add(at['provider_ref'])
                    require(p['settings']==at['settings']==m['model_policy']['settings'],'Unapproved model settings')
                    require(p['provider']==m['model_policy']['provider'] and p['model']==m['model_policy']['model'],'Wrong provider/model')
                    require(bool(at['actions']),'No observable solver actions')
                    for seq,aref in enumerate(at['actions']):
                        action=s.load(aref,'action')
                        require(action['attempt_id']==aid and action['sequence']==seq,'Wrong action sequence')
                        for k in ['input_ref','output_ref','provenance_ref']:s.load(action[k])
                    for name,limit in m['budget'].items():
                        observed=at['resources'].get(name)
                        require(observed is not None and (limit is None or observed['value'] is not None),'Missing mandatory budget observation')
                        require(limit is None or observed['value']<=limit or status=='timeout','Budget mismatch')
                if status in {'completed','failed'}:
                    require(at['final_digest']==a['source_digest'],'Missing or stale final tree')
                    for cref in t['criterion_refs']:
                        name=s.load(cref,'criterion')['criterion'];require(name not in checks,'Duplicate criterion')
                        checks[name]=self.criterion(cref,ar,aid,cache)
                    require(set(checks)==set(a['selectors']),'Missing checks')
                    if m['category']=='gpt_study':
                        require(set(checks)==set(CRITERIA),'All five criteria required')
                        success=all(checks.values());eligible=a['qualified'] and at['primary']
                    else:require(at['provider_ref'] is None,'Historical control cannot claim model provenance')
                elif status in {'timeout','crash','abstained'}:
                    require(m['failure_policy'].get(status)=='loss','Terminal failure policy not frozen')
                    if m['category']=='gpt_study':eligible=a['qualified'] and at['primary'];success=False
            else:require(status in {'planned','excluded','blocked','quarantined','awaiting_review'},'Terminal status requires attempt')
            rows.append(dict(task=a['task'],condition=a['condition'],arm=a['arm'],status=status,eligible=eligible,success=success,criteria=checks))
        require(set(attempts)==used,'Orphan or duplicate primary attempts require investigation')
        if incidents:
            for r in rows:r['eligible']=False
        summary=dict(category=m['category'],assignments=len(rows),attempts=len(attempts),eligible_attempts=sum(r['eligible'] for r in rows),
            gpt_attempts=len(attempts) if m['category']=='gpt_study' else 0,
            historical_controls=len(attempts) if m['category']=='historical_control' else 0,
            status_counts={v:sum(r['status']==v for r in rows) for v in sorted({r['status'] for r in rows})},
            study_complete=bool(rows) and m['category']=='gpt_study' and not incidents and all(r['eligible'] for r in rows),
            promotion_allowed=False,incidents=incidents,performance=None)
        return ValidatedStudy(tuple(rows),tuple(tuple(c) for c in m['comparisons']),summary,_VALIDATION_SEAL)
