"""CHECK_ONLY actual operations; no invented providers, model runs or tasks."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from repo_memory.evidence import RecordStore
from repo_memory.evaluation import audit_outcomes,paired_counts,ValidatedStudy
from repo_memory.records import record,validate
from repo_memory.runner_registry import register,require_gpt_runner

class EvidenceV2Tests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.store=RecordStore(Path(self.temp.name)/'records')
        self.result=subprocess.run([sys.executable,'--version'],capture_output=True,check=True)
        self.ref=self.store.artifact(self.result.stdout)
    def tearDown(self):self.temp.cleanup()
    def test_content_roundtrip(self):self.assertEqual(self.store.bytes(self.ref),self.result.stdout)
    def test_tamper_detected(self):
        path=self.store.root/(self.ref+'.json');path.write_bytes(path.read_bytes()+b' ')
        with self.assertRaises(ValueError):self.store.load(self.ref)
        with self.assertRaises(ValueError):self.store.audit()
    def test_inner_digest_detected(self):
        item=self.store.load(self.ref);item['content_hex']=self.result.stderr.hex()
        other=self.store.put_record(item)
        with self.assertRaises(ValueError):self.store.load(other)
        with self.assertRaises(ValueError):self.store.audit()
    def test_exact_schema(self):
        item=self.store.load(self.ref);item['success']=True
        with self.assertRaises(ValueError):validate(item)
    def test_missing_field(self):
        item=self.store.load(self.ref);del item['sha256']
        with self.assertRaises(ValueError):validate(item)
    def test_immutable_identity(self):
        register(self.store)
        with self.assertRaises(ValueError):self.store.bind('capabilities','gpt',self.ref)
    def test_capability_idempotent(self):
        self.assertFalse(register(self.store)['available']);before=(self.store.root/'attempts.jsonl').read_bytes()
        register(self.store);self.assertEqual(before,(self.store.root/'attempts.jsonl').read_bytes())
    def test_no_runner_bypass(self):
        with self.assertRaises(ValueError):require_gpt_runner()
    def test_no_legacy_success(self):
        receipt=self.store.command([sys.executable,'--version'],Path.cwd())
        row=dict(task='p17',condition='base',arm='CHECK_ONLY',status='completed',success=True,trace_id=receipt['evidence_id'])
        with self.assertRaises(ValueError):audit_outcomes([row],{('p17','base','CHECK_ONLY')},self.store.root)
        with self.assertRaises(ValueError):paired_counts([row])
    def test_empty_is_incomplete(self):
        self.assertFalse(audit_outcomes([],set(),self.store.root)['study_complete'])
    def test_unvalidated_pair_container_rejected(self):
        with self.assertRaises(ValueError):ValidatedStudy((),(),{})
    def test_registry_tamper(self):
        register(self.store);path=next((self.store.root/'registry/capabilities').glob('*.json'))
        item=json.loads(path.read_bytes());item['identity']='unrelated-command';path.write_text(json.dumps(item))
        with self.assertRaises(ValueError):self.store.registered('capabilities')
