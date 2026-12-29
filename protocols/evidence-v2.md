# Evidence protocol v2 — Prompt 01

[v1](v1.md) and its constructed 240-cell roster are immutable historical material.
There is no automatic migration of v1 success flags. The legacy reader admits only
pending, unscored plans; any legacy terminal success is unqualified for new scoring.
The new GPT runner capability is registered as unavailable. It has no execution
adapter, and a supplied manifest cannot enable one. Prompt 06 must qualify it.

## Ownership and records

`repo-memory-evidence/v2` defines exact field sets for manifests, assignments,
actions, provider observations, attempts, executions, criteria, preservation
comparisons, adjudications, terminals, incidents, capabilities and byte artifacts.
Canonical UTF-8 JSON is content addressed. References must name registered immutable
objects. An append-only hash-linked ledger and immutable controller identity maps
detect changed bytes, identity replacement and duplicated primary identities.
The local controller/storage are trusted; hashes do not authenticate a remote provider
or an independent reviewer. File-system administrators can replace a complete store.

The controller freezes assignment identity, qualification, revision, initial checkpoint,
evaluated tree file hashes, evaluator identity, distinct per-criterion selectors,
protected changes, model policy, budgets, human obligations and failure policy before
evaluation. Submitted rows never create expected assignments. A terminal record has
no `success` field. Historical known revisions are evaluator controls, not repairs.

Actual provider attempts require unique immutable IDs, sequenced authorized actions,
input/output and provenance references, observed provider/model/settings and measured
resources. Optional unknown resources use null plus a reason. A command receipt is
never provider provenance. Records for actual unavailable provider events are not
manufactured for this implementation's tests.

## Verification and classification

An execution is bound to its assignment, attempt, source manifest, approved evaluator,
selectors and isolated boundary. The controller verifies per-case assertions and
failures, stdout identity and process status, then independently executes the pinned
evaluator again. Missing, skipped, duplicate, zero-assertion and wrong-tree checks
fail closed. Distinct behavior and regression selectors share one process receipt;
one result cannot blanket-pass the five repair criteria.

All five behavior, regression, compatibility, preservation and instruction criteria
are mandatory for a GPT repair. Preservation requires approved developer hashes to
agree with evaluated source and comparison records. Frozen human obligations need
independent adjudication; absent/unresolved review does not pass. The current
historical evaluator supports only behavior and regression. It cannot qualify the
other three criteria or exercise genuine provider/human provenance end to end.

Planned, excluded and blocked assignments do not contribute. Attempted and awaiting
review remain incomplete. Qualified timeout/crash/abstention are losses only when
the frozen policy says so; a timeout need not invent a final tree. Quarantine prevents
completion, and an incident removes the affected batch from aggregation. Failed
repairs remain recorded. Study completion and release approval are separate.
The unavailable GPT adapter prevents every provider outcome from scoring today;
status/budget branches await genuine qualification evidence, not fake positive runs.

Paired summaries require eligible validated primary outcomes with unique identities.
Unmatched partners are counted, never imputed. Zero pairs leave differences, intervals
and cost per solve undefined. Historical controls and CHECK_ONLY negatives never enter
those denominators. No inference of benefit follows from this engineering validation.

## Reproduction and publication

`python -m repo_memory verify-evidence --fetch` fetches pinned public source and
hash-locked pure Python wheels separately from execution. Production code and the
exact same evaluator-owned upstream tests are run in separate read-only bubblewrap
namespaces for each revision, with no home, host mounts, credentials, network or
control socket. Windows uses WSL Ubuntu. Failure to establish the boundary prevents
execution. The actual test functions are called without altering their source;
line tracing counts assertions reached. This is a focused function runner, not an
invocation of the entire pytest suite. Original archive probes are wrapped with real
assertions so a printed failure plus zero process status cannot pass.

Offline verification uses verified cached inputs only. Read-only replay of a run is
`python -m repo_memory verify-evidence --offline --replay RUN_ID`. It must preserve
the ledger and identities. New verification runs get new UUIDs; old attempts are
never overwritten. Each public review packet is a new directory; finalization writes
record-derived summary/case tables to another new directory. Historical reports and
the ZIP are checked for byte preservation. Raw local artifacts are not published.

The reviewer should inspect red baseline logs, narrow case rows, rejection reasons,
source inventory, clean installed-wheel replay and packet regeneration separately.
Local independent execution is not an external review or release authorization.
