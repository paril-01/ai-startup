# Prompt 01 review — PASS

Scope: evidence validation and narrow public p17 historical evaluator controls only.
No Prompt 02 implementation, provider calls, commits or pushes. External independent
review is pending; this packet records controller replay and implementation self-review.

The original validator accepted one real Python version command in all five repair
criteria. `original-defect` intentionally exits 1 because that rejection assertion
fails against the original Git revision. `fixed-defect` runs the identical checker
and must exit 0. No provider identity or model output was fabricated.

V2 records bind controller-frozen assignments, source and checkpoint identities,
approved evaluator and distinct selectors to immutable attempts and execution proofs.
Scoring re-executes the isolated evaluator; submitted result booleans have no authority.
Historical records cannot become GPT outcomes. The GPT capability is unavailable
until Prompt 06; it cannot be enabled by a submitted manifest. Legacy plans remain
readable and unqualified legacy successes fail closed.

The parent iterator failure and the fixed behavior are measured in cases.csv.
The original archive probe returns booleans; the wrapper asserts those values and
cross-checks process status with per-case assertion execution. Upstream test sources
are byte-identical in both processes. Exact import paths, source hashes, test hashes,
exceptions and assertion counts are retained in local execution artifacts. This is
dictutils only: urlutils, the full upstream suite, compatibility, developer-work
preservation and human instruction compliance are not demonstrated by this control.

| Check | Result |
|---|---|
| git-status | PASS |
| git-head | PASS |
| git-version | PASS |
| python-version | PASS |
| dependencies | PASS |
| gpt-runner-unavailable | PASS |
| isolation-backend-version | PASS |
| baseline-source | PASS |
| baseline-tests | PASS |
| baseline-inputs | PASS |
| baseline-audit | PASS |
| original-defect | PASS |
| original-defect-observed | PASS |
| zip-checks | PASS |
| fixed-defect | PASS |
| fixed-defect-observed | PASS |
| regressions | PASS |
| linux-regressions | PASS |
| historical-control | PASS |
| negative-evidence | PASS |
| upstream-continues-without-archive | PASS |
| second-offline-replay | PASS |
| packet-regeneration | PASS |
| build-wheel | PASS |
| clean-environment | PASS |
| clean-install | PASS |
| clean-regressions | PASS |
| clean-package-identity | PASS |
| clean-offline-replay | PASS |
| historical-inputs-unchanged | PASS |
| diff-check | PASS |
| full-packet-regeneration | PASS |

## Replay and evidence

From a clean checkout, create a Python >=3.12 project environment and install the
project. Install Linux bubblewrap (or WSL Ubuntu with bubblewrap on Windows). Place
the owner-provided ZIP at the checkout root for ZIP-specific verification. Run:

```text
python -m repo_memory verify-evidence --fetch
python -m repo_memory verify-evidence --offline --replay <run-id-printed-by-first-command>
python scripts/finalize_reports.py --run-id <run-id-printed-by-first-command> --output <new-directory>
```

The original local run ID is `20261229T190713Z-90b3f227`. A clean checkout creates a new run ID;
use that printed ID in the next two commands. Replaying this original packet requires
its local raw evidence export and exact captured source inventory. The first command
fetches only pinned public source and hash-locked evaluator/build
wheels, separately from restricted execution. Offline replay requires those cached
inputs and local records. Without the ZIP its checks are BLOCKED; without isolation
historical execution is BLOCKED. Neither absence is a successful model trial.

Raw evidence: `.dist/prompt01/20261229T190713Z-90b3f227/`. `checks.json` lists commands, actual exits,
log hashes, observed assertions and omissions. Local raw logs may contain host paths;
do not publish them unchanged. The smallest safe export for a local-only result is
its redacted command/log pair plus the referenced immutable execution objects.
The table regeneration check compares summary.json and cases.csv byte-for-byte
against a second derivation from the same records. The finalizer also regenerates
the complete packet from immutable local packet-metadata.json, progress.json and
validated records; compare every resulting file with this directory. Metadata and
command logs are captured provenance, not regenerated measurements. Baseline Git archive and all
historical outputs are preserved. Source inventory excludes generated reports,
raw evidence, environment directories, bytecode and operational STATUS.md to avoid circular hashes.

## Limitations and independent review

External independent reviewer: not yet assigned; no human approval is claimed.
The local ledger detects mutation relative to recorded hashes but is not an external
authenticity service. The process controller and evaluator code remain trusted.
The unavailable GPT path cannot yet demonstrate end-to-end provider provenance,
actual timeout budgets, independent human adjudication, cost or paired gains; these
remain unqualified until genuine attempts are authorized and a runner is qualified.
Windows may skip the existing symlink privilege check; its exact reason is in logs.
The historical 240 constructed assignments are archival plans and never a denominator.

Failures: []. Blocked checks: [].
Release approval remains false. Review this engineering change before proceeding.
Recommended commit: changed source, scripts, tests, lock, protocol/documentation,
STATUS.md and this sanitized packet. Exclude `.dist/`, environments, ZIP and raw code.
