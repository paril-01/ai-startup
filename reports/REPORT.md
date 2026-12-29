# Research findings

This is a **partial research delivery**. Product implementation is on hold. There
were **0 real GPT solver runs and 0 manual-transfer solver runs**. All 240 proposed
pilot continuations remain pending, across 12 candidate tasks and eight projects.
No repair rates, token savings, cost superiority or product readiness are established.

| Track | Observed result | Proof |
|---|---|---|
| Input integrity | Original expected ZIP SHA256 and all 59 internal checksums match; 240 unique cells | [input verification](../.dist/inputs.json) |
| Engineering checks | 43 tests executed; 42 passed, 1 skipped; HARNESS_ONLY | [test output](../.dist/evidence/74ecaa1a5558a510aa57618dce3c8b169e12891216c9f78f6f92ec85d09a090a.json) |
| Historical quick reproduction | completed; real pinned base/fix behavioral executions in isolated WSL | [command receipt](../.dist/evidence/0fc2715e5efe9e0b8dbfdb8ee268ad04d42978bce15a87714ab0e92c30f3d845.json) |
| Original Windows full retraining | failed; original assertions retained | [reproduction receipts](../.dist/reproduce.json) |
| Windows portability-only correction | failed; LF/UTF-8 corrected separately, numerical mismatch retained | [command receipt](../.dist/evidence/285c0943cc9cffb86e5c63741317bbd25f44274552dde434d42c98a7d4bf7a11.json) |
| Pristine Linux full retraining | failed; no source corrections | [command receipt](../.dist/evidence/8d902e53568b134c1d2c39548eda571838816bdfe166ff71168418460a4dba69.json) |
| Additional archived tiny controls | completed; separate sandbox and outputs | [command receipt](../.dist/evidence/9dd5c1b8e08e4949f8ae0339917994b2fef9c2c0af16f6f73c081e199c8f6ef5.json) |
| JSON/language/source semantics | Same source bytes and operations checked on two pinned public projects; no GPT comparison | [mechanism receipts](../.dist/representation-mechanism.json) |
| Primary comparisons | Blocked before scoring; D additionally requires a human curator | [per-task table](per-task.csv) |
| Evidence mutation audit | Three alterations to copies of actual evidence rejected; pending ledger rejected | [audit checks](../.dist/audit-mutations.json) |

## Measured engineering limits

| Public Python scope | Files | Symbols | Cold build seconds | Warm lookup p95 ms | One-file refresh p95 ms |
|---|---:|---:|---:|---:|---:|
| more-itertools/more-itertools | 7 | 1343 | 1.764 | 13.92 | 704.60 |
| mahmoud/boltons | 65 | 1574 | 1.938 | 69.91 | 556.71 |
| python/cpython | 1970 | 75924 | 117.579 | 1353.71 | 25176.57 |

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

Clean wheel installation and verification passed in a separate project-local environment ([receipt](../.dist/clean-install.json)). Resume was executed and preserved both the completed test receipt and the failed reproduction attempt without creating another reproduction directory; full validation correctly returned exit 1 ([resume proof](../.dist/resume-check.json)). Cold timings mean an initially empty index, with no claim that the operating-system page cache was cold.

The initial local Git commit was blocked by sandbox/host ownership mismatch. On 2026-12-29, ownership of only the repository's Git metadata was corrected to the intended host account, resolving the earlier block without a Git safety exception or global setting change. The user requested GitHub publication of code and sanitized reports. Raw evidence remains local; proof links into `.dist` require the original research workspace.
