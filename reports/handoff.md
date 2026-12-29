# Implementation handoff — product work on hold

Review [findings](REPORT.md), [decisions](decisions.md), [protocol](../protocols/v1.md)
and [coverage](acceptance.csv) before authorizing any product change.

## Components to retain for research

- `repo_memory.inputs`: actual archive digest/path/member verification. Keep the
  original pinned checks and reject unexpected input. Audit extraction twice before
  admitting any new archive format or source. The original ZIP is filesystem read-only.
- `repo_memory.evidence`: content-addressed command receipts, manifests and an
  append-only chained ledger with cross-process locking. It detects alteration;
  it does not prove honest execution against a malicious host or provide durable
  authenticated remote storage. Early bootstrap records have weaker provenance.
- `repo_memory.workspace`: source byte ownership, generation checks, real SQLite
  snapshots, conservative invalidation and review-only proposals. Tests provide
  bounded evidence for these behaviors. Keep it as a correctness oracle.
- `repo_memory.language`: one allowlisted backend for JSON and the documented
  executable subset. Retain for controlled experiments only. Unknown callers and
  completeness must remain unknown, never promoted to runtime guarantees.
- `repo_memory.evaluation`: structural pending/outcome proof checks and partial
  paired counts. Independent behavioral evaluation and blinded review remain
  required; structural hashes do not certify a patch's correctness.
- `scripts/*isolated*`: verified bubblewrap boundary for reviewed historical
  execution. Re-run negative probes before every new mount/runtime configuration.

## Components needing redesign or completion

The full-scope scan at every materialization and full reparse at every refresh
miss measured latency targets. A product would need immutable content handles,
host-authoritative generations, conservative caching and incremental parsing with
clean-rebuild equivalence tests. Changing the algorithm requires rerunning the
latency and failure matrix; the current timings do not predict the new design.

The index lacks full Python binding resolution, precise callers, configuration
semantics, generated-code handling, vectors and a fact/proposal dependency graph.
Whole-file protected byte offsets do not support all line-moving user edits.
Recovery is an executable event-lineage mechanism, not a connected live model host.
The manual controller is an unscored read-only interface probe, not a repair solver.
Study CLI commands refuse missing gates; no GPT repair backend is implemented.

The primary controller must execute only typed allowlisted operations in a fresh
isolated solver context, with host credentials outside task execution, no external
tools, no hidden labels, bounded usage, independent evaluation and a frozen model.
The signed-in bundled CLI is merely a potential supported route. Its tool boundary,
instruction inheritance, model identity and included quota need verified controls.

## Boundaries and acceptance

Source bytes remain authoritative. Index stores are scoped by root and generation.
No SQLite transaction is claimed to control arbitrary filesystem/editor writes.
No proposal automatically publishes source. A versioned editor host must perform
conditional application; otherwise the only supported result is review-only.

Research acceptance requires all current tests, receipt audit and original failed
attempt preservation, plus independent cold-rebuild agreement after each new
invalidation case. Product acceptance additionally requires qualified real task
outcomes, preserved developer intent, measured clean-task regressions, stable
latency/coverage and zero confirmed disclosure or stale publication incidents.
All missing controls in [the register](missing-evidence.csv) remain requirements.

Dependencies: Python 3.12, standard library runtime, NumPy 2.3.5 for archived CPU
experiments, setuptools 80.9.0 for packaging, Git, and WSL Ubuntu/bubblewrap for the
executed isolated historical checks. No model weights, credentials or raw task
answers belong in Git or in a solver workspace.

Rollback or stop immediately on an unauthorized read, leaked label, stale evidence
published as current, lost valid edit, missing evidence object, changed preimage,
failed rebuild equivalence or unmetered provider call. Preserve the incident and
affected artifacts; never silently replay external actions or replace failed cells.

If research later supports a product, the first end-to-end change should be a
read-only, disk-only evidence query for a single explicitly selected Python file,
with snapshot identity and exact byte reconstruction visible in review. Add no
autonomous source publication, custom syntax requirement or learned reader until
its own independently reviewed evidence supports that addition.
