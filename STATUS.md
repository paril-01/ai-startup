# Prompt 01 ? completed locally; independent owner review pending

Latest verified run: **20261229T190713Z-90b3f227**. Full scoped verification exited 0:
**32 verification checks PASS**. No commits, pushes, paid model calls or Prompt 02
execution. Release approval remains false. Product implementation remains on hold.

Review [REVIEW.md](reports/reviews/01/20261229T190713Z-90b3f227/REVIEW.md),
[checks.json](reports/reviews/01/20261229T190713Z-90b3f227/checks.json),
[manifest.json](reports/reviews/01/20261229T190713Z-90b3f227/manifest.json),
[requirements.json](reports/reviews/01/20261229T190713Z-90b3f227/requirements.json),
[cases.csv](reports/reviews/01/20261229T190713Z-90b3f227/cases.csv) and
[independent review documentation](reports/reviews/01/20261229T190713Z-90b3f227/INDEPENDENT_REVIEW.md).
The manifest inventories the actual implementation, including new files; operational
STATUS.md is explicitly excluded from that digest so this handoff can be updated.

## Original defects and observed corrections

| Actual check | Before | After |
|---|---|---|
| Real Python version receipt submitted for all five criteria | Accepted, including null provider/model; rejection checker exit 1 | Identical checker rejects; exit 0; v2-wrapped unrelated receipt also rejected |
| Original archive wrapper on genuine p17 parent | Exit 0 while printing target `wrong result` and control `pass` | Corrected evaluator records failed assertion and exits 1 |
| p17 parent iterator behavior | Archive and exact upstream iterator checks fail | Known upstream fix passes both; this is historical replay, not a GPT repair |
| p17 unaffected list-input controls | Pass on parent | Pass on fixed revision |

The original exploit is CHECK_ONLY and never a study outcome. Red baseline and fixed
checker records are in the run's `baseline/` and `after/` directories. The independently
executed original wrapper has its actual command, exit and stdout receipt in
[CHECK_ONLY-original-wrapper/result.json](.dist/prompt01/CHECK_ONLY-original-wrapper/result.json).
A Windows environment-link traversal failure was reproduced with actual exit 1;
pruning environment directories before traversal corrected it, exit 0. That separate
engineering failure is preserved in
[CHECK_ONLY-snapshot-failure/result.json](.dist/prompt01/CHECK_ONLY-snapshot-failure/result.json).

## Acceptance status for this engineering scope

| Requirement | Status | Evidence / boundary |
|---|---|---|
| Evidence integrity and provenance | PASS | Exact v2 schemas, all-object audit, hashes and source/test identities; provider admission blocked |
| Independent behavioral verification | PASS | Separate isolated processes plus controller replay of both public revisions |
| Immutable experiment and attempt records | PASS | Frozen manifests, content-addressed records, immutable identity bindings, unchanged replay ledger |
| Correct outcome classification | PASS | Unscorable legacy/invalid/unstarted evidence excluded; historical failures recorded; GPT adapter unavailable |
| Record-derived reporting | PASS | Audit, report, comparisons and finalizer share one validated pipeline |
| Historical software failure and fix | PASS | Eight case invocations: six passes and two expected parent assertion failures |
| Negative evidence validation | PASS | 22 CHECK_ONLY checks derived from actual artifacts/operations |
| Clean install and reproducibility | PASS | Offline wheel build, fresh environment in a path with spaces, installed-package identity and offline replay |
| Complete regression suite | PASS | Windows: 55 run, 54 pass, one privilege skip; Linux: all 55 pass; clean installed suite passes likewise |
| Independent review documentation | PASS | Separate-execution verification and self-review documented; external human review remains pending |

The ZIP SHA and all 59 member checksums passed; its 240 unique archived assignments
remain historical plans, not the denominator of a real-data study. Both p17 production
blobs and revisions match the archived manifest; the upstream test blob is pinned.
All 3,491 snapshotted existing raw research files, the original ZIP and historical
tracked reports stayed byte-identical. Installed Linux environments and new scoped
run outputs are outside the raw-input snapshot.

There are **zero scored GPT attempts**, zero eligible pairs and null performance/cost
metrics. Genuine provider lifecycle, qualified GPT timeouts, human intent adjudication,
compatibility and preservation outcomes remain **BLOCKED/unqualified until their real
prerequisites and Prompt 06 runner exist**. No fake positive controls were introduced.
The focused dictutils tests do not cover urlutils or the full upstream test suite.
Local hash integrity does not establish external authenticity. External review and
release approval are still required; the table above is not product qualification.

## Exact commands and replay

Run from this checkout with its project-local interpreter. The first command creates
another immutable run and prints its new ID; use that ID for a newly created run.
The commands below replay this captured run when its local evidence/cache is present.

```powershell
& '.research-venv/Scripts/python.exe' -m repo_memory verify-evidence --offline
& '.research-venv/Scripts/python.exe' -m unittest discover -s tests -v
wsl -d Ubuntu --exec env 'PYTHONPATH=/mnt/e/ai startup/src' PYTHONUTF8=1 /usr/bin/python3 -m unittest discover -s '/mnt/e/ai startup/tests' -v
& '.research-venv/Scripts/python.exe' -m repo_memory verify-evidence --offline --replay 20261229T190713Z-90b3f227
& '.research-venv/Scripts/python.exe' -m repo_memory audit --replay 20261229T190713Z-90b3f227
& '.research-venv/Scripts/python.exe' -m repo_memory report --replay 20261229T190713Z-90b3f227
& '.research-venv/Scripts/python.exe' scripts/finalize_reports.py --run-id 20261229T190713Z-90b3f227 --output '<new-directory>'
```

All executed versions of these checks exited 0 (the original vulnerable rejection
checker intentionally exited 1). Complete command vectors, original exits, test/skip
counts and log hashes are in checks.json. Clean installation and its independent
replay have separate actual receipts there. With no cached inputs, use
`verify-evidence --fetch` first; it fetches public data/dependencies, never model calls.
A clean checkout generates its own run ID. The owner-provided ZIP is required only
for ZIP/probe-specific checks; missing ZIP does not block independent upstream checks.

Raw evidence: [.dist/prompt01/20261229T190713Z-90b3f227/](.dist/prompt01/20261229T190713Z-90b3f227/).
After final publication, separate actual CLI audit/report calls exited 0 with identical
record-derived output. The standalone finalizer exited 0 and reproduced all eight
public packet files byte-for-byte; its receipts and file hashes are in
[post-review-checks/result.json](.dist/prompt01/20261229T190713Z-90b3f227/post-review-checks/result.json).
Replays append no duplicate primary records. The prior review packets and failed
engineering evidence were retained, not overwritten. The legacy broad validator and
fixed machine/login doctor are retired, preventing accidental historical rewrites or
old observations being reported as current facts.

## Files changed and recommended owner commit

Commit the intended changes in [src/repo_memory/](src/repo_memory/) (CLI, evaluator,
evidence store and seven new v2 validation/replay/reporting modules),
[check_unrelated_evidence.py](scripts/check_unrelated_evidence.py),
[finalize_reports.py](scripts/finalize_reports.py),
[test_evidence_v2.py](tests/test_evidence_v2.py),
[evidence-v2.md](protocols/evidence-v2.md),
[requirements-evidence.lock](requirements-evidence.lock),
[requirements-build.lock](requirements-build.lock), [README.md](README.md), this status
and the sanitized [review packets](reports/reviews/01/). The supplied
[implementation specification](Repository_Memory_Implementation_Prompts.md) is unchanged;
include it if committing this captured source inventory, since the inventory includes it.
Do not commit raw .dist artifacts, environments or the evidence ZIP. Original v1 and
historical reports remain unchanged. No existing test assertion was weakened.

Suggested message: `Fix outcome verification and derive reports from auditable evidence`.
Stop here for owner/external review. Do not begin Prompt 02 until that review is accepted.

---

## Archived progress notes and earlier research status (superseded above)

# Persistent research status

Prompt 01 IN PROGRESS. No commits, pushes, paid calls or Prompt 02 work authorized.
Active evidence root: `.dist/prompt01/20261229T182844Z-aa6d81be/`.
Latest verification in progress: `.dist/prompt01/20261229T185747Z-2fc92f72/`.
Earlier full runs `20261229T184701Z-3d1949e8` and
`20261229T185207Z-b2c03da3` passed their captured implementation versions;
their immutable packets remain under `reports/reviews/01/`.
Current work adds complete packet regeneration and preservation checks over existing
raw artifacts. A Windows Linux-environment link caused a snapshot traversal failure;
actual reproduction exit 1 and corrected snapshot exit 0 are preserved separately in
`.dist/prompt01/CHECK_ONLY-snapshot-failure/result.json`. Environment directories are
pruned before traversal; no raw research files were deleted or altered.
Baseline in its disposable workspace: 43 tests, 42 passed, one Windows symlink skip;
input verification and original audit exited 0. The identical real Python version
receipt rejection check exited 1 because the original evaluator accepted it for all
five criteria, with null provider/model. Baseline logs and hashes are preserved in
`baseline.json` and `baseline/`; this is CHECK_ONLY, not a model attempt.
Resume this scope by reading the implementation prompt, this status, and the active
run evidence; finish v2 validation, historical replay, regression and clean-install
checks, then create a new immutable review packet under `reports/reviews/01/`.
Historical reports below describe the previous research run and remain archival.

Product implementation ON HOLD pending review.

Last verification UTC: 2026-12-28T11:09:42.868346+00:00
Source digest: 8a4878a0bc7bd6ed99762969ec09c666cd0f0b0c1b03dea859f83e9d5452307e

See reports/summary.json for measured stages and .dist/progress.json for durable stage records.
Zero real solver runs; all 240 pilot cells pending, not failures.
Blockers: qualified pilot environments/checkpoints and compatibility proof, calibrated fresh GPT interface with understood quota and enforced tool boundary, independent intent reviewers and D curator. Historical bubblewrap sandbox passed negative checks.
Resume: `& '.research-venv/Scripts/python.exe' -m repo_memory validate --resume`
Resume skips verified stages only when the controller source digest matches; no paid calls implemented or made.

Final independent checks: 42 tests passed, one Windows symlink test skipped. Clean wheel installation passed. Resume preserved prior expensive attempts and correctly retained full-validation exit 1. Both Windows and pristine Linux exact CPU reference verification failed; historical quick and older full CPU controls passed.

The initial local Git commit was blocked by ownership mismatch between sandbox-created metadata and host-account Git. On 2026-12-29, ownership of only .git metadata was corrected to the intended host account, resolving that block without a security exception or global setting change. The user requested publication to https://github.com/paril-01/ai-startup. Only research code, documentation and sanitized reports are included; raw local evidence remains excluded. The reviewed result is reports/REPORT.md; machine summaries, decisions and handoff are in reports/.
