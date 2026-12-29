"""Produce sanitized findings directly from executed receipts, without outcome invention."""
from pathlib import Path
import csv
import json
import re
from repo_memory.__main__ import ROOT, DATA, STORE, report, audit, verify_receipts, source_digest
from repo_memory.evaluation import paired_counts
from repo_memory.inputs import digest

def read(name):
    path=DATA/(name+'.json')
    return json.loads(path.read_text(encoding='utf-8')) if path.exists() else None

def csv_file(name,fields,rows):
    with (ROOT/'reports'/name).open('w',newline='',encoding='utf-8') as stream:
        writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(rows)

def main():
    integrity=audit();receipts=verify_receipts();report()
    reports=ROOT/'reports'
    tests=read('test-system')
    count=re.search(r'Ran (\d+) tests',tests['output'])
    skipped=re.search(r'OK \(skipped=(\d+)\)',tests['output'])
    n=int(count[1]) if count else None
    skips=int(skipped[1]) if skipped else 0
    metrics=read('public-measurements') or []
    original=read('reproduce');portable=read('reproduce-portable')
    linux=read('isolated-numeric');legacy=read('isolated-legacy-full');quick=read('isolated-history')
    def evidence(record):
        if not record:return 'Not run'
        key=record.get('evidence_id')
        return f'[command receipt](../.dist/evidence/{key}.json)' if key else '[reproduction receipts](../.dist/reproduce.json)'
    table='\n'.join(f"| {m['repo']} | {m['files']} | {m['symbols']} | {m['cold_build_seconds']:.3f} | {m['warm_lookup_ms']['p95']:.2f} | {m['single_file_refresh_ms']['p95']:.2f} |" for m in sorted(metrics,key=lambda m:m['files']))
    original_status=original['status'] if original else 'not_run'
    portable_status=portable['status'] if portable else 'not_run'
    linux_status=linux['status'] if linux else 'not_run'
    legacy_status=legacy['status'] if legacy else 'not_run'
    narrative=f'''# Research findings

This is a **partial research delivery**. Product implementation is on hold. There
were **0 real GPT solver runs and 0 manual-transfer solver runs**. All 240 proposed
pilot continuations remain pending, across 12 candidate tasks and eight projects.
No repair rates, token savings, cost superiority or product readiness are established.

| Track | Observed result | Proof |
|---|---|---|
| Input integrity | Original expected ZIP SHA256 and all 59 internal checksums match; 240 unique cells | [input verification](../.dist/inputs.json) |
| Engineering checks | {n} tests executed; {n-skips if n else '?'} passed, {skips} skipped; HARNESS_ONLY | [test output](../.dist/evidence/{tests['evidence_id']}.json) |
| Historical quick reproduction | {quick['status'] if quick else 'not_run'}; real pinned base/fix behavioral executions in isolated WSL | {evidence(quick)} |
| Original Windows full retraining | {original_status}; original assertions retained | {evidence(original)} |
| Windows portability-only correction | {portable_status}; LF/UTF-8 corrected separately, numerical mismatch retained | {evidence(portable)} |
| Pristine Linux full retraining | {linux_status}; no source corrections | {evidence(linux)} |
| Additional archived tiny controls | {legacy_status}; separate sandbox and outputs | {evidence(legacy)} |
| JSON/language/source semantics | Same source bytes and operations checked on two pinned public projects; no GPT comparison | [mechanism receipts](../.dist/representation-mechanism.json) |
| Primary comparisons | Blocked before scoring; D additionally requires a human curator | [per-task table](per-task.csv) |
| Evidence mutation audit | Three alterations to copies of actual evidence rejected; pending ledger rejected | [audit checks](../.dist/audit-mutations.json) |

## Measured engineering limits

| Public Python scope | Files | Symbols | Cold build seconds | Warm lookup p95 ms | One-file refresh p95 ms |
|---|---:|---:|---:|---:|---:|
{table}

Each project has 20 timed warm lookups and five actual edit/restore refreshes,
each compared with an independent cold database. Quantiles use nearest-rank p95;
five refreshes give only a maximum, not a stable tail estimate. Cold build has one
sample with tracemalloc enabled; it is not comparable to uninstrumented refresh
timings. Public archives were filtered to Python files and license files. Their
commits, source hashes, omitted paths and raw samples are retained in
[measurement data](../.dist/public-measurements.json) and provenance manifests.

CPython warm lookup and every project's refresh miss the provisional targets of
150 ms and 500 ms. The implementation rechecks the full scope at lookup and fully
reparses it at refresh. Its correctness-first strategy is a poor latency design
at this measured size. No extrapolation to million-file repositories is justified.
Memory is Python tracemalloc peak, not process RSS. Bulk latency, concurrency
throughput, retry distributions and runtime dependency recall are unmeasured.
Measurements precede the later database-ownership and snapshot-integrity hardening;
they describe the same full-scan algorithm, not a final production revision benchmark.

## Reproduction investigation

The initial Windows run trained all three seeds, then failed during UTF-8 data
decoding under cp1252. Inherited PYTHONUTF8=1 fixed that issue. The next run failed
byte comparison because Windows translated JSON LF to CRLF; parsed geometry,
projection and scheduling objects were identical. A separately versioned writer
correction preserved all numerical assertions and still failed exact reproduction.
An independent recursive comparison found **475 floating-point and 126 integer
challenge entries outside the original criterion**, including an NLL difference
of approximately 0.03885. These are not merely serialization or greedy tie differences.
The CPU training outputs are retained as exploratory, quarantined for exact
reference claims. [Comparison details](../.dist/reproduction-comparison.json).
The pristine Linux run also fails challenge.json, so this is not explained solely
by Windows serialization. Reference matching remains unresolved across the tested
platforms. The reference interpreter was 3.12.16, versus tested Windows 3.12.2 and
Linux 3.12.3. Floating-point backend or interpreter differences are hypotheses,
not an established cause. No tolerance was relaxed and no prior failure erased.

The historical behavioral cases are targeted modules with tests written after
visible fixes. They are not the 12 SWE-Touch pilot tasks, not independent GPT
repairs, and not a blind success benchmark. Their successful and failed revisions
were executed by separate processes within the verified private namespace.

## Solver, qualification and statistical boundaries

The bundled Codex CLI is version 0.180.0-alpha.5.1 and its supported login command
reports ChatGPT authentication. Official documentation and local help establish
ephemeral JSON/schema execution support. The executable is absent from PATH.
Authentication does not establish remaining included quota or prove absence of
inherited instructions and external tools. No paid API route or provider inference
was used. The local Qwen 1.5B GGUF runtime is not substituted for GPT; it exposes
completion, not a trainable memory-reader interface with activation hooks.

All 12 original task statements and base revisions were retrieved as public data.
The dataset row server omitted immutable revision proof, which is explicitly
unverified. Pilot-specific dependency images, clean/repair execution, four-condition
compatibility, independent intent review, neutral triggers and protected-edit
validators remain unfinished. Generic bubblewrap isolation is available; lack of a
generic sandbox is no longer the blocker. No setup failure is recorded as a model loss.

[Paired counts](paired-comparisons.csv) report **zero eligible pairs**, not zero
performance. All percentage-point contrasts, confidence intervals, sample-size
estimates based on measured discordance, cost per success and efficiency ratios
are undefined. Usage/cost is unknown, not free. No natural-cohort or native-IDE
comparison ran. The D-over-B screen is unavailable. Nothing tests modified hosted
Transformer weights, activations, attention state or private IDE caches.

## Delivery and missing work

The interpreter and JSON backend share real operations, but implement a narrowed
[language subset](../protocols/language.md). Runtime callers, precise negative
binding dependencies, embeddings, live editor overlays and conditional source
publication are not implemented. Static inference reports unknown. The index uses
full reconciliation plus conservative old/new import closure, not an optimized
incremental compiler. Proposals remain review-only. Passing these checks is not
production certification.

See [acceptance coverage](acceptance.csv), [missing evidence](missing-evidence.csv),
[incidents/deviations](incidents.csv), [decisions](decisions.md), and
[implementation handoff](handoff.md). Early bootstrap command details remain in the
conversation transcript; the local append-only ledger begins after setup, so
bootstrap chain of custody is incomplete. Hash chains detect local alteration,
not a malicious host or fabricated observations. Immutable command manifests were
added during hardening; earlier command receipts do not all have them.

Recommendation: retain the audit and fail-closed research components, defer the
language and learned-reader investment, and first qualify a bounded fresh-GPT
comparison of restart versus broad source reread. Review these findings before
authorizing any product implementation.
'''
    (reports/'REPORT.md').write_text(narrative,encoding='utf-8')
    rows=read('inputs')['rows']
    csv_file('paired-comparisons.csv',['condition','comparison','pairs','wins','reverse_wins','ties','delta_pp'],paired_counts(rows))
    missing=[
        ('pilot environments','pending','Pinned interpreter/dependencies and actual broken, clean-repair and unaffected checks for each candidate'),
        ('intent qualification','blocked','Independent blinded intent review and compatible four-condition solutions'),
        ('fresh GPT controller','blocked','Verified no external tools/inherited memory plus understood included quota and calibrated fixed configuration'),
        ('human D curator','blocked','Independent blinded span selector; no GPT substitution'),
        ('task dataset pin proof','unverified','Immutable row-response revision proof or pinned parquet validation'),
        ('neutral task prefixes','pending','One identical observable checkpoint per qualified task before treatment forks'),
        ('natural cohort','unavailable','Independent qualifying histories, no future repairs exposed'),
        ('native IDE comparison','unavailable','Authorized live integration with observable unsaved buffers and session reset'),
        ('pretrained internal reader','unavailable','Compatible trainable weights/tokenizer, activation hooks, exact revision, reviewed license, measured compute budget'),
        ('neural invalid-slot controls','unmeasured','Real empty/invalid-slot masking and tenant/cache partition checks on compatible checkpoint'),
        ('performance tails','unmeasured','Larger n, bulk changes, RSS, throughput, missed-dependency oracle and held-out workloads'),
        ('Windows symlink test','skipped','OS symlink privilege; no security settings changed'),
        ('full source publication','unsupported','Host atomic versioned edits; current output is review-only'),
        ('confirmation study','pending','Development outcomes then separate locked comparator, objective, clustered sample-size and coverage plan')]
    csv_file('missing-evidence.csv',['item','status','minimum_requirement'],[dict(zip(['item','status','minimum_requirement'],r)) for r in missing])
    deviations=[
        ('bootstrap','setup_failure','Broken Anaconda venv; replaced with separate Python 3.12.2 project venv','resolved'),
        ('shell','setup_failure','Initial relative interpreter paths wrong; explicit paths used thereafter','resolved'),
        ('Windows-Git','harness_failure','Git CRLF checkout changed test preimage; local disposable repo autocrlf disabled','resolved'),
        ('Windows-encoding','reproduction_failure','cp1252 decoding prevented review after full training','preserved; inherited UTF8 rerun'),
        ('Windows-newlines','reproduction_failure','Original LF byte equality fails on CRLF serialization','preserved; versioned writer correction'),
        ('Windows-numeric','quarantined','Full original numerical tolerance not met','not relaxed'),
        ('task-metadata','provenance_limitation','Requested dataset revision not exposed in row replies','unverified'),
        ('symlink','capability_omission','Windows privilege denied','test skipped'),
        ('solver-security','preflight_gate','No scored solver boundary qualified','zero solver runs'),
        ('bootstrap-ledger','evidence_limitation','Early tool commands not all captured in local ledger','conversation transcript retained')]
    csv_file('incidents.csv',['track','kind','observation','disposition'],[dict(zip(['track','kind','observation','disposition'],r)) for r in deviations])
    coverage=[
        ('byte exact and moved lines','tested','test_shifted_lines, test_unicode_CRLF'),
        ('changed dependency unchanged caller','tested','test_dependency_unchanged_caller'),
        ('new override / negative lookup','conservative fallback tested','test_new_binding_invalidates_negative_search; no precise runtime resolver'),
        ('cycles deletion rename','tested','test_cycle_union, test_delete_rename'),
        ('malformed / nonUTF8','unknown tested','test_malformed, test_non_UTF8_explicit_unknown'),
        ('A-B-A checkout','tested','test_git_real_checkout, test_branch_ABA'),
        ('parallel index writers','tested','test_parallel_process_stale_writer'),
        ('parallel evidence writers','tested','test_evidence_parallel_append'),
        ('crash publication rollback','tested','test_crash_transaction'),
        ('revocation and source change gap','tested review-only','test_revocation, test_check_apply_gap_review_only'),
        ('repeated action and edit preservation','tested','test_repeated_action, test_user_edits'),
        ('recovery contaminated suffix','tested synthetic event lineage','test_recovery; no hosted attention-state claim'),
        ('lost / duplicate events','full reconciliation tested','test_lost_duplicate_events_reconciled'),
        ('cold-rebuild equivalence','tested','temporary fixtures plus 15 public edit checks'),
        ('source JSON language equivalence','tested mechanism only','two pinned public projects, no GPT trials'),
        ('no-op','tested','test_noop'),
        ('symlink boundary','skipped on Windows','host denied creation; original archive rejects symlink entries'),
        ('live editor / pending GPT cancellation','unimplemented','disk-only source; no live model cancellation'),
        ('bulk updates / real collaborator frequency','unmeasured','no prevalence or throughput inference'),
        ('conditional source application','unsupported','review-only; no source write API')]
    csv_file('acceptance.csv',['requirement','coverage','proof_or_limit'],[dict(zip(['requirement','coverage','proof_or_limit'],r)) for r in coverage])
    index={'source_digest':source_digest(),'local_ledger':integrity,'verified_receipts':receipts,
        'sanitized_artifacts':{p.name:digest(p.read_bytes()) for p in reports.iterdir() if p.is_file() and p.name!='artifact-index.json'},
        'protected_receipts':{p.name:digest(p.read_bytes()) for p in DATA.glob('*.json')},
        'evidence_root':'.dist/evidence','real_solver_runs':0,'manual_solver_runs':0}
    (reports/'artifact-index.json').write_text(json.dumps(index,indent=2),encoding='utf-8')
    print(json.dumps({'report':'reports/REPORT.md','tests':n,'skipped':skips,'real_solver_runs':0,'receipts_checked':len(receipts['checked'])}))

if __name__=='__main__':main()
