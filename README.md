# Repository memory research

This is a local validation build. **Commercial product work is on hold for review.**
No scored GPT repair trials have run. Pending assignments are not failures.

Prompt 01 introduces the [v2 evidence protocol](protocols/evidence-v2.md). Current
verification is `python -m repo_memory verify-evidence --fetch`, followed by
`python -m repo_memory verify-evidence --offline --replay RUN_ID` using its reported
run ID. Public downloads require network access; offline runs require the verified
cache. Historical code executes only inside Linux bubblewrap (WSL Ubuntu on Windows).
The owner-provided evidence ZIP enables additional archive checks. Each run creates
a new review packet under `reports/reviews/01/`; raw evidence stays under `.dist/`.
`audit`, `report` and the packet finalizer share the validated v2 pipeline. The broad
legacy `validate` workflow is disabled so it cannot overwrite historical reports.
Older setup and report sections below describe the archived research workflow.
The legacy `doctor` command is retired and returns BLOCKED; it cannot repeat old
login or machine observations as current facts. Actual interpreter/backend commands
for this scope are captured by `verify-evidence`.

Read [the report](reports/REPORT.md), [decisions](reports/decisions.md),
[handoff](reports/handoff.md) and [persistent status](STATUS.md).

## Setup on this Windows host

Use PowerShell from this repository root. Python 3.12.2 is installed at the path below.
The initially auto-created Anaconda environment is broken; do not use `.venv`.

```powershell
& 'C:/Users/Paril Rupani/AppData/Local/Programs/Python/Python312/python.exe' -m venv .research-venv
& '.research-venv/Scripts/python.exe' -m pip install 'setuptools==80.9.0'
& '.research-venv/Scripts/python.exe' -m pip install -r requirements.lock
& '.research-venv/Scripts/python.exe' -m pip install --no-build-isolation --no-deps -e .
& '.research-venv/Scripts/python.exe' -m repo_memory validate --resume
```

Runtime infrastructure uses the standard library only. NumPy **2.3.5** is required
for historical CPU retraining. Build backend is setuptools **80.9.0**. The clean
installation check uses a real wheel installed offline into another virtual environment.
On POSIX, use `python3.12 -m venv .research-venv` and
`.research-venv/bin/python` in place of the PowerShell interpreter prefix.

## Commands and exit status

Run `python -m repo_memory COMMAND` or the installed `repo-memory COMMAND` from
this repository root. `validate --resume` is the single resumable validation entry.
It deliberately exits **2** while mandatory study gates remain blocked. Exit **1**
indicates a failed command or local validation stage. Exit **0** is local command
success only and never implies a completed research study. A failed full reproduction
is retained as failed; changing assertions is forbidden.

| Command | Actual behavior |
|---|---|
| `doctor` | Records Python, disk, installed interfaces and capability limitations |
| `verify-inputs` | Validates original ZIP, all 59 checksums, and the 240-cell roster |
| `prepare` | Creates checked original extraction, work copy and immutable development schedule |
| `test-system` | Runs real file, database, process, Git, language and audit tests, labelled HARNESS_ONLY |
| `reproduce` | Retrains using verified cached inputs and original assertions, with immutable attempt directories |
| `qualify` | Writes the 12-candidate preflight inventory; refuses qualification without behavioral proof and review |
| `calibrate` | Exports an unscored public-source manual interface probe; does not simulate a solver |
| `freeze` | Records a development freeze; rejects primary freeze while mandatory fields are missing |
| `run --study pilot --resume` | Checks gates, records the blocked study, never invents outcomes |
| `run --study representation --resume` | Same gate discipline for actual GPT representation trials |
| `run --study natural --resume` | Same gate discipline; no qualifying natural cohort exists |
| `audit` | Rechecks evidence chain, output hashes and pending study state |
| `report` | Writes sanitized machine summary and per-task pending comparison table |
| `measure` | Measures the local research package only |
| `validate --resume` | Executes eligible core stages, verifies saved evidence and resumes without repeating terminal attempts at unchanged source |

The study commands are **gate checks**, not implemented solver backends. A primary
controller with enforceable isolated GPT tool execution is still missing. The CLI
does not claim that exporting a packet qualifies a repair solver.

## Additional executed experiments

These commands have real results in the artifact index; they are separate to avoid
silently restarting long or externally permissioned experiments on resume:

```powershell
& '.research-venv/Scripts/python.exe' -X utf8 scripts/fetch_public.py
& '.research-venv/Scripts/python.exe' -X utf8 scripts/measure_public.py
& '.research-venv/Scripts/python.exe' -X utf8 scripts/reproduce_portable.py
& '.research-venv/Scripts/python.exe' -X utf8 scripts/compare_reproduction.py
& '.research-venv/Scripts/python.exe' -X utf8 scripts/audit_mutations.py
```

The initial historical cache was downloaded by the reviewed archive command
`python src/verify.py --fetch --full` in its disposable archive directory. On a
fresh setup, run that fetch only after reviewing the archived scripts. No downloaded
project code is run by that command: training reads source bytes. Historic quick
reproduction **does** execute imported upstream code and must use the verified
bubblewrap path, never an unrestricted Windows host process.

The WSL sandbox scripts expose `/usr` read-only, a private `/proc`, `/dev`, `/tmp`,
and exactly one disposable work directory. Host drives/homes, evaluator data and
network are unavailable. `scripts/run_isolated.py` and
`scripts/run_isolated_numeric.py` preserve existing work directories and refuse
accidental reruns; use a newly versioned path for a deliberate new attempt.
Neither creates a benchmark task image or qualifies a GPT backend by itself.

## Evidence and resume

Authoritative command stdout/stderr, hashes, exit codes and monotonic durations are
in `.dist/evidence/`. Object names are SHA256; `attempts.jsonl` links append records
by prior-ledger digest. This detects local alteration, not authenticity against a
malicious host. Raw public datasets, answer-bearing records, generated databases
and model output stay out of Git. **Git exclusion is not access control**: no solver
may be launched in this research workspace. The executed upstream code used OS
namespace isolation; manual packets have no verified host isolation and are exploratory.

The bundled Codex executable exists even though `codex` is absent from PATH.
Supported `login status` reports ChatGPT authentication. This does not establish
remaining quota, a fixed model or a tool boundary. No provider inference was called.
Official route documentation is recorded from
<https://developers.openai.com/codex/noninteractive/>.

The first manual packet is `.dist/manual-solver-packet/`. To advance that dependency,
open a **fresh separate GPT chat**, attach only its public source and schema, paste
`PASTE_PROMPT.txt`, and return the actual JSON response. This is one unscored
interface probe, not repair calibration or a primary study. Import the actual
exported response with `python -m repo_memory calibrate --response response.json`;
the controller validates the action, records its actual result and writes the next
packet. No master prompt,
answer-bearing dataset or research directory should enter that chat.

## Troubleshooting and cleanup

- Use explicit interpreter paths and quoted paths with spaces.
- Set `PYTHONUTF8=1` for inherited historical subprocesses. `-X utf8` alone does not
  propagate to child interpreters.
- Windows JSON newline translation breaks the original byte assertions. A separately
  versioned portability-only correction is preserved; it does not fix numerical drift.
- WSL access needs host tool permission here. Ubuntu and bubblewrap are installed;
  Docker has no reachable daemon. WSL PATH translation warnings are retained.
- Symlink creation is denied on Windows, and that acceptance check is skipped.
- Do not delete `.dist` if you want reproducible receipts and failed attempts. For
  disposable cleanup, first verify the exact root resolves to this repository, and
  remove only a specifically reviewed generated subdirectory (for example
  `.dist/bench`). Never run recursive cleanup on the repository or its parents.

No global Git/system configuration was changed, no private project was read, no
credentials were copied, and no package was published. The research delivery is
being saved to the user-requested GitHub repository; commercial product work stays on hold.

Local commit delivery was blocked: sandbox Git cannot write its index, while the
authorized host process rejects the sandbox-owned repository as dubious ownership.
On 2026-12-29, ownership of only this repository's Git metadata was corrected to
the intended host account, resolving that earlier block. No global safe-directory
exception or protection bypass was added. Raw evidence stays local and excluded;
links into `.dist` resolve only in the original research workspace, not a GitHub clone.
