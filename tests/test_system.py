"""HARNESS_ONLY: no fixture here is a scored repair task."""
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from repo_memory.workspace import Workspace, Conflict, analyze, scan, recover, reverse_closure
from repo_memory.language import Language
from repo_memory.evidence import Store
from repo_memory.inputs import digest

class SystemTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)
        self.root = self.base/'source'
        self.root.mkdir()
        (self.root/'a.py').write_bytes(b'VALUE = 1\ndef f():\n    return VALUE\n')
        (self.root/'b.py').write_bytes(b'import a\ndef g():\n    return a.f()\n')
        self.w = Workspace(self.root, self.base/'index.sqlite')
        self.s = self.w.build(0)

    def tearDown(self):
        self.w.close()
        self.temp.cleanup()

    def rebuild_equal(self, snapshot):
        other = Workspace(self.root, self.base/'clean.sqlite')
        try:
            cold = other.build(other.state()[0])
            for key in ['files','symbols','edges','unknown']:
                self.assertEqual(snapshot[key], cold[key])
        finally:
            other.close()

    def test_bytes_unchanged_and_rebuild(self):
        before = scan(self.root)
        self.rebuild_equal(self.s)
        self.assertEqual(before, scan(self.root))

    def test_shifted_lines(self):
        path = self.root/'a.py'
        path.write_bytes(b'\n'*100 + path.read_bytes())
        newer = self.w.build(1)
        old = next(s for s in self.s['symbols'] if s['qualified']=='f')
        new = next(s for s in newer['symbols'] if s['qualified']=='f')
        self.assertEqual(old['sha256'],new['sha256'])
        self.assertEqual(new['line'],old['line']+100)
        self.w.exact(newer,new)
        self.rebuild_equal(newer)

    def test_dependency_unchanged_caller(self):
        (self.root/'a.py').write_bytes(b'VALUE = 2\ndef f():\n    return VALUE\n')
        newer = self.w.build(1)
        self.assertIn('b.py',newer['invalidated'])
        self.assertEqual(self.s['files']['b.py'],newer['files']['b.py'])
        self.rebuild_equal(newer)

    def test_actual_downstream_behavior(self):
        code = 'import b; assert b.g() == 2'
        a = subprocess.run([sys.executable,'-B','-c',code],cwd=self.root,capture_output=True)
        self.assertNotEqual(a.returncode,0)
        (self.root/'a.py').write_bytes(b'VALUE = 2\ndef f():\n    return VALUE\n')
        b = subprocess.run([sys.executable,'-B','-c',code],cwd=self.root,capture_output=True)
        self.assertEqual(b.returncode,0,b.stderr)

    def test_cycle_union(self):
        old=[{'from':'a','to':'b'},{'from':'b','to':'a'}]
        new=[{'from':'c','to':'a'}]
        self.assertEqual(reverse_closure({'b'},old,new),{'a','b','c'})

    def test_new_binding_invalidates_negative_search(self):
        (self.root/'new.py').write_text('def override(): pass\n')
        newer=self.w.build(1)
        self.assertEqual(set(newer['invalidated']),set(newer['files']))
        self.rebuild_equal(newer)

    def test_delete_rename(self):
        (self.root/'a.py').rename(self.root/'renamed.py')
        newer=self.w.build(1)
        self.assertIn('a.py',newer['changed'])
        self.assertIn('renamed.py',newer['changed'])
        self.rebuild_equal(newer)

    def test_malformed(self):
        (self.root/'a.py').write_text('def (')
        newer=self.w.build(1)
        self.assertTrue(any(u['reason']=='parse_or_encoding_error' for u in newer['unknown']))
        self.rebuild_equal(newer)

    def test_branch_ABA(self):
        middle=self.w.build(1,lineage='B')
        final=self.w.build(2,lineage='A')
        self.assertEqual(middle['files'],final['files'])
        self.assertFalse(self.w.current(self.s))
        self.assertNotEqual(final['id'],self.s['id'])

    def test_parallel_process_stale_writer(self):
        code = ('from pathlib import Path; from repo_memory.workspace import Workspace; '
                f'w=Workspace(Path({str(self.root)!r}),Path({str(self.base / "index.sqlite")!r})); w.build(1)')
        import os
        env=dict(os.environ,PYTHONPATH=str(Path(__file__).resolve().parents[1]/'src'))
        procs=[subprocess.Popen([sys.executable,'-c',code],stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env) for _ in range(2)]
        codes=[]
        for p in procs:
            p.communicate(timeout=30)
            codes.append(p.returncode)
        self.assertEqual(sum(c==0 for c in codes),1)
        self.assertEqual(self.w.state()[0],2)

    def test_crash_transaction(self):
        code=('import sqlite3,os; '
            f'c=sqlite3.connect({str(self.base / "index.sqlite")!r}); '
            'c.execute("BEGIN IMMEDIATE"); c.execute("UPDATE state SET generation=999"); os._exit(9)')
        p=subprocess.run([sys.executable,'-c',code],capture_output=True)
        self.assertEqual(p.returncode,9)
        self.assertEqual(self.w.state()[0],1)

    def test_revocation(self):
        self.w.revoke()
        self.assertFalse(self.w.current(self.s))
        with self.assertRaises(Conflict): self.w.exact(self.s,self.s['symbols'][0])

    def test_check_apply_gap_review_only(self):
        raw=(self.root/'a.py').read_bytes()
        proposal=self.w.propose(self.s,'a.py',digest(raw),raw.hex(),'one')
        self.assertEqual(proposal['status'],'review_only')
        (self.root/'a.py').write_bytes(raw+b'\n')
        with self.assertRaises(Conflict): self.w.propose(self.s,'a.py',digest(raw),raw.hex(),'two')

    def test_repeated_action(self):
        raw=(self.root/'a.py').read_bytes()
        one=self.w.propose(self.s,'a.py',digest(raw),raw.hex(),'one')
        self.assertEqual(one,self.w.propose(self.s,'a.py',digest(raw),raw.hex(),'one'))
        with self.assertRaises(Conflict): self.w.propose(self.s,'a.py',digest(raw),(raw+b'\n').hex(),'one')

    def test_user_edits(self):
        raw=(self.root/'a.py').read_bytes()
        with self.assertRaises(Conflict): self.w.propose(self.s,'a.py',digest(raw),b'bad'.hex(),'one',[(0,5)])

    def test_unicode_CRLF(self):
        (self.root/'a.py').write_bytes('# 🙂\r\ndef café():\r\n    return "你好"\r\n'.encode())
        newer=self.w.build(1)
        binding=next(s for s in newer['symbols'] if s['qualified']=='café')
        exact=self.w.exact(newer,binding)
        self.assertEqual(bytes.fromhex(exact['hex']).decode(),'def café():\r\n    return "你好"')
        self.rebuild_equal(newer)

    def test_noop(self):
        newer=self.w.build(1)
        self.assertEqual(newer['invalidated'],[])
        self.rebuild_equal(newer)

    def test_lost_duplicate_events_reconciled(self):
        (self.root/'a.py').write_bytes(b'def newer(): pass\n')
        newer=self.w.build(1) # observer event not required: full reconciliation
        self.assertIn('a.py',newer['changed'])
        duplicate=self.w.build(2)
        self.assertEqual(duplicate['changed'],[])
        self.rebuild_equal(duplicate)

    def test_recovery(self):
        events=[{'kind':'tool','seen':['ok']},{'kind':'draft','seen':['a']},{'kind':'draft','seen':[]},{'kind':'accepted_requirement','text':'preserve'}]
        output=recover(events,{'a'})
        self.assertEqual(output,[events[0],events[3]])
        self.assertEqual(recover(events,set(),False),[events[3]])

    def test_language_JSON_equivalence(self):
        language=Language(self.w)
        output=language.execute('at workspace.current\nlet f = resolve(qualified="f")\nshow exact(binding=f)\nrequire current(evidence=f)')
        control=Language(self.w)
        f=control.tool('resolve',{'qualified':'f'})
        self.assertEqual(output['shown'][0],control.tool('exact',{'binding':f}))

    def test_closed_language(self):
        for source in ['at workspace.current\nshow system(command="dir")', 'at workspace.current\nshow __import__("os")', 'at workspace.current\nlet f = resolve(qualified="missing")']:
            with self.subTest(source=source), self.assertRaises(ValueError): Language(self.w).execute(source)

    def test_unknown_guard(self):
        with self.assertRaises(ValueError): Language(self.w).execute('at workspace.current\nlet f = resolve(qualified="f")\nlet d = dependencies(binding=f)\nrequire complete(evidence=d)')

    def test_mixed_snapshots(self):
        old=Language(self.w).tool('resolve',{'qualified':'f'})
        self.w.build(1)
        with self.assertRaises(Conflict): Language(self.w).tool('exact',{'binding':old})

    def test_store_tamper(self):
        store=Store(self.base/'evidence')
        key=store.put('HARNESS_ONLY',{'observed':'test'})
        self.assertEqual(store.audit()['events'],1)
        (store.root/(key+'.json')).write_bytes(b'changed')
        with self.assertRaises(ValueError): store.audit()

    def test_git_real_checkout(self):
        def git(*args):
            return subprocess.run(['git',*args],cwd=self.root,capture_output=True,check=True).stdout
        git('init','-q')
        git('config','core.autocrlf','false')
        git('add','a.py','b.py')
        git('-c','user.name=Harness','-c','user.email=harness@example.invalid','commit','-qm','HARNESS_ONLY A')
        first=git('rev-parse','HEAD').decode().strip()
        (self.root/'a.py').write_bytes(b'def f(): return 3\n')
        git('add','a.py')
        git('-c','user.name=Harness','-c','user.email=harness@example.invalid','commit','-qm','HARNESS_ONLY B')
        second=git('rev-parse','HEAD').decode().strip()
        self.w.build(1,lineage=second)
        git('checkout','--detach',first)
        newer=self.w.build(2,lineage=first)
        self.assertEqual(self.s['files'],newer['files'])
        self.assertNotEqual(self.s['id'],newer['id'])
        self.rebuild_equal(newer)

if __name__=='__main__': unittest.main(verbosity=2)
