"""HARNESS_ONLY mutation, parser and path-boundary checks."""
import json
from pathlib import Path
import tempfile
import unittest
from repo_memory.evaluation import audit_outcomes, paired_counts
from repo_memory.model_host import ManualController, validate_action
from repo_memory.evidence import Store
from repo_memory.workspace import Workspace, Conflict
from repo_memory.language import Language
from repo_memory.inputs import digest

class BoundaryTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.base=Path(self.temp.name)
        self.source=self.base/'source';self.source.mkdir()
        (self.source/'pathlib.py').write_text('def f():\n    return 1\n',encoding='utf-8')
        self.store=Store(self.base/'evidence')

    def tearDown(self):self.temp.cleanup()

    def test_pending_not_complete(self):
        rows=[{'task':'HARNESS_ONLY','condition':'clean','arm':'A','status':'pending'}]
        result=audit_outcomes(rows,{('HARNESS_ONLY','clean','A')},self.store.root)
        self.assertFalse(result['study_complete'])
        self.assertEqual(result['attempted'],0)
        rows[0]['success']=True
        with self.assertRaises(ValueError):audit_outcomes(rows,{('HARNESS_ONLY','clean','A')},self.store.root)

    def test_duplicate_cells_rejected(self):
        row={'task':'HARNESS_ONLY','condition':'clean','arm':'A','status':'pending'}
        with self.assertRaises(ValueError):audit_outcomes([row,row],{('HARNESS_ONLY','clean','A')},self.store.root)

    def test_unsupported_success_rejected(self):
        row={'task':'HARNESS_ONLY','condition':'clean','arm':'A','status':'completed','success':True,'trace_id':'0'*64}
        with self.assertRaises((ValueError,FileNotFoundError)):audit_outcomes([row],{('HARNESS_ONLY','clean','A')},self.store.root)

    def test_empty_pairs_undefined(self):
        pairs=paired_counts([])
        self.assertEqual(len(pairs),24)
        self.assertTrue(all(r['pairs']==0 and r['delta_pp'] is None for r in pairs))

    def test_typed_actions(self):
        for action in [{'action':'shell','arguments':{'cmd':'dir'}}, {'action':'read','arguments':{'path':'pathlib.py','start':True,'lines':40}}, {'action':'read','arguments':{'path':'pathlib.py','start':1,'lines':201}}]:
            with self.subTest(action=action),self.assertRaises(ValueError):validate_action(action)

    def test_manual_action_budget_and_restart(self):
        c=ManualController(self.source,self.store,max_actions=1)
        response=json.dumps({'action':'read','arguments':{'path':'pathlib.py','start':1,'lines':2}}).encode()
        output=c.import_action(response)
        self.assertEqual(output['result']['lines'][0],'def f():')
        self.assertFalse(output['scored'])
        restarted=ManualController(self.source,self.store,max_actions=1)
        with self.assertRaises(ValueError):restarted.import_action(response)

    def test_manual_path_escapes(self):
        c=ManualController(self.source,self.store)
        for path in ['../secret','C:/secret','/etc/passwd','..\\secret','schema.json']:
            with self.subTest(path=path),self.assertRaises(ValueError):c.path(path)

    def test_ledger_mutation(self):
        self.store.put('HARNESS_ONLY',{'test':'actual_generated_record'})
        path=self.store.root/'attempts.jsonl'
        data=path.read_bytes()
        path.write_bytes(data.replace(b'"previous": "',b'"previous": "0',1))
        with self.assertRaises(ValueError):self.store.audit()

    def test_non_UTF8_explicit_unknown(self):
        (self.source/'latin.py').write_bytes(b'# coding: latin-1\ndef caf\xe9(): pass\n')
        w=Workspace(self.source,self.base/'db.sqlite')
        try:
            s=w.build(0)
            self.assertTrue(any(x['reason']=='non_utf8_offsets' for x in s['unknown']))
        finally:w.close()

    def test_ambiguous_definition(self):
        (self.source/'second.py').write_text('def f(): pass\n')
        w=Workspace(self.source,self.base/'db.sqlite')
        try:
            w.build(0)
            with self.assertRaises(ValueError):Language(w).tool('resolve',{'qualified':'f'})
        finally:w.close()

    def test_configuration_invalidates_scope(self):
        w=Workspace(self.source,self.base/'db.sqlite')
        try:
            w.build(0)
            (self.source/'settings.toml').write_text('feature = true\n')
            new=w.build(1)
            self.assertEqual(set(new['invalidated']),set(new['files']))
        finally:w.close()

    def test_symlink_excluded_or_denied(self):
        external=self.base/'external.py';external.write_text('secret = 1\n')
        try:(self.source/'linked.py').symlink_to(external)
        except OSError as exc:
            self.skipTest('Windows symlink privilege unavailable: '+str(exc))
        w=Workspace(self.source,self.base/'db.sqlite')
        try:self.assertNotIn('linked.py',w.build(0)['files'])
        finally:w.close()

    def test_language_proposal_and_check(self):
        w=Workspace(self.source,self.base/'db.sqlite')
        try:
            w.build(0)
            language=Language(w)
            raw=(self.source/'pathlib.py').read_bytes()
            source=('at workspace.current\npropose path="pathlib.py", preimage='+repr(digest(raw))+', replacement_hex='+repr(raw.hex())+', action_id="HARNESS_ONLY", preserving_user_edits=[]\ncheck proposal')
            result=language.execute(source)
            self.assertEqual(result['shown'][0]['syntax'],'pass')
            self.assertEqual((self.source/'pathlib.py').read_bytes(),raw)
        finally:w.close()

    def test_foreign_workspace_reject(self):
        w=Workspace(self.source,self.base/'db.sqlite')
        try:
            s=w.build(0)
            forged=dict(s,id='foreign')
            with self.assertRaises(Conflict):w.exact(forged,s['symbols'][0])
        finally:w.close()

    def test_database_ownership(self):
        w=Workspace(self.source,self.base/'db.sqlite');w.close()
        other=self.base/'other';other.mkdir()
        with self.assertRaises(Conflict):Workspace(other,self.base/'db.sqlite')

    def test_forged_completeness(self):
        w=Workspace(self.source,self.base/'db.sqlite')
        try:
            s=w.build(0)
            with self.assertRaises(ValueError):Language(w).tool('complete',{'evidence':{'snapshot':s['id'],'complete':'proven'}})
        finally:w.close()

    def test_predicate_type(self):
        w=Workspace(self.source,self.base/'db.sqlite')
        try:
            w.build(0)
            with self.assertRaises(ValueError):Language(w).tool('current',{'evidence':'forged'})
        finally:w.close()

    def test_evidence_parallel_append(self):
        import subprocess,sys,os
        env=dict(os.environ,PYTHONPATH=str(Path(__file__).resolve().parents[1]/'src'))
        workers=[]
        for worker in range(2):
            code=('from pathlib import Path; from repo_memory.evidence import Store; '
                  f's=Store(Path({str(self.store.root)!r})); '
                  f'[s.put("HARNESS_ONLY",{{"worker":{worker},"index":i}}) for i in range(8)]')
            workers.append(subprocess.Popen([sys.executable,'-c',code],stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env))
        for worker in workers:
            _,stderr=worker.communicate(timeout=30)
            self.assertEqual(worker.returncode,0,stderr)
        self.assertEqual(self.store.audit()['events'],16)

if __name__=='__main__':unittest.main(verbosity=2)
