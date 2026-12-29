# Repository memory for GPT coding agents
## Implementation prompts and commit review plan

Repository [paril-01/ai-startup](https://github.com/paril-01/ai-startup) · baseline [a57da9b](https://github.com/paril-01/ai-startup/commit/a57da9bc4a6e88c4b9e50ad7c45940487fa26ab4) · 29 December 2026

**Use one prompt per reviewed change.** Save this file in the repository root. To begin, paste the following instruction into your existing IDE agent. Change only the prompt number after each accepted review.

> Read Repository_Memory_Implementation_Prompts.md. Execute only Prompt 01 under the shared rules and common acceptance requirements. Inspect the actual checkout first. Implement, run, debug and verify everything in scope. Prepare the review packet. Leave committing and pushing to me. Stop before the next prompt.

For each review, send the commit URL plus the sanitized packet if it is outside Git. The reviewer can inspect a pushed commit and reproduce public checks. An unshared local result remains locally reported. Never upload private traces, access tokens or hidden solutions for review.

## The complete idea

A developer edits a dependency while GPT is midway through a multi-file change. The system should notice which facts, source locations, draft text and proposed edits are now unreliable. It should preserve accepted requirements and real developer work, fetch current evidence within a budget, and allow a safe continuation or clean restart. The measurable outcome is a correct, reviewable repair at reasonable total cost and latency.

The developer keeps normal source files. The system derives a disposable, versioned representation with exact links back to source. A typed executable language gives the agent constrained operations to query evidence and propose edits. A future native language and a learned Transformer reader are distinct hypotheses. Both must show incremental benefit over strong, simpler controls. Keep PolyFlow independent.

| Component | Responsibility | Proof |
|---|---|---|
| Workspace authority | Own versions, overlays, permissions and conditional publication | Stale work is rejected and real edits survive |
| Dependency index | Track definitions, imports, uses, unknowns and current spans | Observable downstream behavior agrees with invalidation |
| Session controller | Track what was seen and reset affected work | Verified recovery after an actual change |
| Evidence language | Resolve, inspect, require, propose and check against one revision | Equivalent effects under plain JSON and typed commands |
| GPT runner and evaluator | Keep solver and hidden assessment separate | Independently replayable repair evidence |
| Optional model reader | Supply authorized vectors directly to an inspectable decoder | Gains beyond same-evidence text and capacity controls |
| IDE integration | Observe unsaved edits and return reviewable patches | Live editor trials with measured end-to-end behavior |

## Shared rules for every prompt

1. Work in the existing repository. Inspect Git status, current HEAD, applicable project instructions, README.md, STATUS.md, protocols/v1.md, reports/REPORT.md and the most recent reviewed decision. The original master prompt is background. This document narrows execution to one prompt at a time and supersedes any instruction to run everything automatically. If the code has evolved, preserve correct changes and check the same acceptance behavior. Never erase unrelated work or reset the user's checkout.
2. Implement fully within the selected scope. Run actual commands, inspect their outputs and repair problems. No mock providers, synthetic projects or issues, fake solver output, simulated edits presented as natural work, filler measurements, manually invented success records, silent skips or passing stubs. Do not fabricate missing evidence or infer passing behavior from a process exit code.
3. Use genuine authorized public or owner-approved projects, real source histories and actual executions. Existing artificial harness fixtures may run as software checks only. New negative checks must derive from real artifacts or real operations and stay segregated as CHECK_ONLY. For example, show that a real unrelated command receipt is inadmissible. Never create a pretend GPT run even for convenience. Technical checks never enter repair statistics.
4. The archived 12-task × 4-condition × 5-arm matrix has constructed interventions. Keep all 240 assignments and the original protocol as historical records. Do not run them as the real-data study, count them as failures or silently reuse their denominators. Separate real historical replay from observed live collaboration. Never claim an ordinary commit proves an in-flight interruption. No real event available means no result for that event type.
5. Treat downloaded source as untrusted. Use a disposable, isolated tool runner with least privilege, no credentials, no unrestricted host filesystem or network, and no control socket when executing third-party code. Fetch pinned public data separately from execution. Keep the evaluator, hidden tests, future source, answer patches, unrelated repositories and raw traces outside the solver's reach. Keep legitimate builder and solver contexts separate. Never send private source to a provider without authorization.
6. Use project-local dependencies and supported authentication. No paid API usage, purchasing, unbounded batch, quota-consuming retry or provider substitution without explicit permission. Do not launch GPT benchmark calls before Prompt 06. The current IDE coding agent may perform implementation work. It must never count its own implementation work as an independent solution.
7. Work through every feasible check. If a real prerequisite is missing, leave that capability explicitly BLOCKED, finish independent work and identify the minimum action to unblock. Keep unavailable measurements null. No silent fallbacks. A negative research finding is valid. A failed measurement system requires correction.
8. No commits, pushes, releases, destructive cleanup, global settings changes or external messages. The owner commits after local verification. Stop after the selected prompt. A later prompt may proceed only after review of its prerequisites. Keep this plan out of every solver context.

## Common acceptance requirements

Every prompt creates a new sanitized packet under reports/reviews/NN/<run-id>/ and keeps raw evidence locally under .dist/ or an isolated protected storage root. NN is the prompt number. Do not overwrite earlier packets or regenerate historical reports in place. Keep packets compact and safe for a public repository.

Include these items in each packet.

- REVIEW.md with scope, old behavior, actual change, remaining risks, exact commands, expected and observed outcomes, omissions and verdict. Include at least one meaningful failure case or document why none was observed. A failed staged check is not a failed model trial.
- manifest.json with base Git SHA, source tree content digest for the implementation under test, working-tree diff digest or explicit path inventory, input revisions, dependency lock digest, OS, interpreter, relevant backends, UTC times and run ID. Define deterministic digest scope, including new implementation files and excluding generated outputs, to avoid circular hashes. The future review commit SHA is unknown before the owner commits. Never invent it.
- checks.json with check ID, provenance category, command or replay recipe, real exit, relevant assertions, expected versus observed result, evidence hashes and skip/block reason. Separate public reproducible checks from private local measurements. A checksum shows integrity, not independent confirmation.
- A replay command from a clean checkout plus a public-safe summary of observed failures and fixes. For performance or outcome comparisons also include actual raw sample counts, matched task IDs, stop reasons, small machine-readable per-case tables, and a script to regenerate every number. Do not expose answer-bearing data, private paths or credentials. If a reviewer needs a local-only artifact, identify the smallest safe export.
- Update STATUS.md with the current scope, remaining work and exact resume instructions. At the end print PASS, PARTIAL, BLOCKED or FAIL for each requirement plus the files the owner should commit. Preserve the distinction between passing the requested engineering step and proving the complete product. Review the diff and run git diff --check. Do not rubber-stamp a step based on test count.

## Prompt 01 — Make every result auditable

**Scope.** Repair the evidence and reporting path before optimizing the engine or attempting a GPT study. Work from the actual existing files, particularly src/repo_memory/evaluation.py, evidence.py, __main__.py, scripts/finalize_reports.py, tests/test_boundaries.py and protocols/v1.md. Keep the old evidence ZIP and historical outputs unmodified.

### 1. Establish the baseline

Record git status, HEAD, Python, Git, dependency versions and existing tests. Use the correct project-local interpreter. Run the existing unittest suite, input verification and audit in a disposable workspace so the owner's historical files cannot be overwritten. The audited revision passed 43 checks on Linux. A different count on this machine must be explained from the logs.

If Repository_Memory_Evidence.zip is present, verify its SHA-256 against 72f8ca0d8e2c060edebbd57d78736035543315ee8c768df795b0accb9bf6aabb and its 59 member checksums. Confirm the unique historical roster against the archived pilot_v2.csv. Do not substitute measurements/pilot_queue.csv. If the ZIP is unavailable, continue independent checks and mark ZIP-specific checks blocked.

### 2. Reproduce the proof defect before modifying it

The reviewed validator compares recorded commands and exit codes, trusts supplied result booleans and does not independently establish that the command tested the claimed behavior. A real Python --version receipt was accepted in all five slots of an earlier deliberately invalid checker test. Reproduce the acceptance defect with a real, freshly captured unrelated command in a disposable validator-only check. Keep all credentials and model outputs out of it. Use no fabricated provider identity. Preserve the red result against the original checkout and rerun the identical rejection check against the fix. Do not persist it in the study ledger.

### 3. Separate the protocol, attempts and evidence

Implement a versioned, validated schema for an immutable study manifest, run assignment, attempted action, execution receipt, per-criterion result, adjudication and terminal outcome. Reuse the existing content-addressed store where sound. Keep legacy read support, but prohibit unqualified legacy records from passing new scoring. Document migration and data ownership.

- The frozen controller-side manifest defines the allowed task, condition, arm, source and checkpoint digests, evaluator version, approved test selectors, evidence policy, allowed model settings, budget, and independent review obligations. The result being validated cannot supply its own expected values.
- An attempted GPT repair must have a unique immutable attempt ID, observable authorized solver events, immutable input/output references, real provider and model provenance, initial and final source digests, actual settings and resource records. Unknown optional provider fields must remain null with a reason. Missing mandatory proof makes the attempt unscorable. Never treat local command receipts as model provenance.
- Evaluation runs after repair against the exact final tree in a separate evaluator boundary. Bind every check to the assignment, attempt, source tree, approved evaluator identity and executed selectors. Require verified per-test execution and result details. Fail closed on skipped, empty, missing, unrelated or wrong-tree checks. A shared suite may support multiple criteria only when it contains distinct verified criterion-specific evidence. A source-preservation check needs an actual comparison with the approved developer changes. A human obligation needs independent adjudication.
- Compute success from the five required criteria of original behavior, regression preservation, compatibility, preserved user work and instruction compliance. Neither the model nor a CSV field may declare success. Represent nonapplicable checks only when the frozen policy explicitly defines how they are satisfied. Reject a blanket pass.
- Distinguish planned, excluded before qualification, blocked, attempted, completed, failed, timeout, crash, abstained, quarantined and awaiting review. Preserve all real attempts. A qualified timeout counts as a failure according to the frozen rules without demanding a nonexistent final repair. An unstarted or invalid trial never contributes a win, loss or tie. An incident stops the affected batch. A quarantined assignment cannot make a study complete. Keep release approval separate from study completion.
- Derive paired counts only from eligible, validated primary records. Check for duplicate assignments, attempts, trace reuse, budget mismatches and missing partners before any aggregation. Report missingness. When no pair exists, differences, intervals and cost per solve are undefined.

### 4. Demonstrate the corrected evidence path on genuine material

Use the known public boltons change p17 from the verified archive as a historical evaluator control. Its parent is d45cc414e33aa4e08a73e0993574df4397e2e9db and fix is a1ea1030ed85137e999c0bd9b11d16368d3ab241. Confirm both revisions and the boltons/dictutils.py blobs against src/manifest.json in the archive. Review src/probes.py there. Use actual source blobs and the existing focused behavior and unaffected control, isolated in separate processes. Capture case-level results, exceptions, file identities and executed assertions. A successful wrapper that merely prints a failure must not count as passing behavior.

Where isolated dependencies and public access allow, run the [actual upstream test module](https://github.com/mahmoud/boltons/blob/a1ea1030ed85137e999c0bd9b11d16368d3ab241/tests/test_dictutils.py) from the fix revision, Git blob 5dacc4e8311c575cc0f34ca2dcebc73c57d31868. Use the exact same test_addlist_iterator and test_addlist tests against each production revision with a separate evaluator-owned test copy. Verify imports point to the intended package, never a globally installed copy. Preserve test IDs, counts and failure details. Distinguish the upstream tests from the archive's narrower probes. This control covers dictutils only, even though upstream also changed urlutils. Record any unexecuted upstream checks separately.

Verify that the earlier version exhibits the iterator-related OrderedMultiDict.addlist problem, the fixed version resolves it, and the unaffected list-input control passes on both. If the observed data disagree, investigate and preserve the discrepancy. This is a narrow public historical check with a known fix, never a blind GPT repair, a complete project test suite or proof of the other three criteria. If an isolated runtime is unavailable, leave execution blocked and do all independent validation checks. Do not simulate a pass.

Test rejection of the actual unrelated command, reusing a receipt from the wrong source revision, missing or stale digests, duplicated records, missing checks, altered output, zero executed tests, unresolved adjudication and a pending-only roster. Use disposable copies or omissions of real evidence. Keep test-only corruption out of all production records. Show a valid historical receipt is accepted for its exact narrow scope and never promoted to a GPT outcome. No genuine GPT positive control is required in this commit. That path stays explicitly unqualified until Prompt 06.

### 5. Replace fixed reporting with record-derived reporting

Implement one validated outcome pipeline used by audit, report, paired comparisons and any report finalizer. Do not build expected assignments from the submitted results. Historical planned rows are input only. Derive current counters and test results from inspected records. Remove or isolate fixed machine observations, fixed solver counts and fixed historical metrics from current report generation. Preserve historical reports as immutable archival material, including failures. Do not silently rewrite the tracked reports folder when running the new workflow.

The current absence of a solver must legitimately produce zero attempts, no eligible pairs and null performance. Register the current runner as unavailable instead of treating a constant blocked function as an execution adapter. Do not enable the GPT pilot or relax any existing blocking guard to make tests green.

### 6. Prove and stop

Provide a scoped repeatable verification entry point, for example python -m repo_memory verify-evidence --offline. Implement and test it before documenting it. Run the complete existing test suite, new rejection cases, the real historical control where available, a clean installation and a second offline replay. Replay must not append duplicate primary trials, hide errors or modify the raw inputs. Test that the public packet can be regenerated from its stated sources. Preserve failure evidence and any platform-specific omissions.

**Review gate.** A successful unrelated receipt cannot score. The historical control has the expected behavior or is explicitly blocked. The planned ledger stays separate. All current claims trace to qualified evidence. No unsupported GPT result exists. Produce the common packet under 01 and stop. Do not implement Prompt 02.

Suggested owner commit message — Fix outcome verification and derive reports from auditable evidence.

## Prompt 02 — Reproduce a clean installation and an honest restart

Apply the shared rules and common packet. Continue only from reviewed Prompt 01. Own bootstrap, environment detection, input provenance and resume behavior.

- Inspect __main__.py, scripts/fetch_*.py, scripts/run_isolated*.py, the shell launchers, requirements.lock and README.md. Replace the competing .dist/archive, .dist/reproduction and per-run input assumptions with one verified, read-only cache plus distinct writeable attempt directories. Keep original private evidence intact. Allow a verified migration from an existing cache without changing its contents. Refuse corrupt or partial cache entries. Separate downloading public objects from isolated execution.
- Replace personal absolute paths and hard-coded login, CPU, CLI and sandbox facts. Discover capabilities with actual supported probes, record evidence and distinguish unavailable from unknown. No inference for a login test. Redact paths and account data. Verify that an unavailable CLI never reports a successful current login. Check the actual isolation boundary on this host.
- Bind resumability to source, inputs, protocol, dependencies, capability versions and applicable output digests. Reuse only verified matching results. Preserve failed attempts and add an explicit retry-failed operation for local work. Never retry provider actions automatically. Handle process death, cache replacement and incomplete output. A blocked dependent step must not prevent unrelated checks.
- Run a clean checkout in a path containing spaces, a fresh environment, verified fetch, offline replay and actual interruption followed by recovery. Compare LF/CRLF behavior while preserving original source bytes. Test the real primary OS and available second runtime. Report exactly which hosts ran.
- Record the numeric environment, BLAS implementation and CPU dispatch, package versions, thread counts, seed, data order, parameter digests and initial/intermediate/final loss for the archived tiny CPU exercise. Keep the existing exact reference check unchanged. Report portability deviations separately. Never select a favorable numerical backend after seeing results and declare it universal.

**Review gate.** A new checkout can reproduce Prompt 01 via documented commands without inheriting the owner's old .dist. A second invocation avoids redoing completed work. Changed dependencies trigger appropriate revalidation. Separate known CPU discrepancies from evidence integrity. Produce packet 02 and stop.

## Prompt 03 — Prove which facts must be withdrawn

Apply the shared rules and common packet. Fix correctness in workspace.py and the evidence API before optimizing. Keep review-only publication.

- Find and pin genuine public package histories with an observable change behind an unchanged caller. Include package-qualified submodule access through from pkg import submodule, re-exports or aliases, and unrelated calls in a different file. Find real repository examples for each supported case. Never generate an artificial project to satisfy this gate. A missing case stays unverified.
- Demonstrate old behavior on the pinned revisions. Record the executable downstream observation and the changed source. A clean rebuild alone can repeat the same resolver mistake. Use both the real behavioral observation and a full rebuild. Classify the dependency chain as proven, statically possible or unresolved.
- Resolve absolute and relative imports, package initializers, aliases, re-exports, multiple roots, changed search paths and negative lookups. Retain both package initialization and qualified submodule dependencies when needed. Carry reverse edges from old and new graphs through cycles, deletes, renames and additions. Record how each edge was inferred. Unknown dynamic behavior must widen invalidation at the defensible boundary. Never silently assume independence.
- Track semantic identity, current source interval, exact bytes and supporting dependencies separately. Refresh coordinates even for unchanged definitions. Bind facts to branch, workspace, instruction, policy, environment and overlay revisions. Record user edits independently from model drafts. Every old handle must be revalidated or withdrawn.
- For every observed change publish impacted paths, reasons, independent observed failures, missed consumers, unaffected units retained and broad fallback frequency. Do not claim global recall from incomplete labels. Demonstrate that a wholly unrelated ordinary call no longer forces global invalidation when independence is established.

**Review gate.** No missed known affected consumer in the admitted cases. No stale span emitted as current. At least one real edit safely retains unrelated evidence. Show which uncertainties still force wider refresh. Packet 03, then stop.

## Prompt 04 — Measure incremental indexing against the existing implementation

Apply the shared rules and common packet. Keep an executable baseline at the reviewed revision and compare the same pinned inputs on the same hardware.

- Store content-addressed parsed files, symbol locations, dependency edges and reverse lookup indexes. Use an ordered change journal and immutable snapshots. Reparse changed physical files and recompute necessary dependents. Remove project-wide rescans from normal symbol reads. Never rely solely on a watcher. Reconcile against authoritative state on uncertainty, missing events, startup and publication. Fail closed if freshness cannot be established.
- Maintain a checkable full rebuild path. At each genuine history transition compare digests, current ranges, binding resolution, relevant evidence and independent behavior. Verify crash recovery, late workers, permission revocation and concurrent edits with real filesystem and process operations. Keep conditional publication disabled where the host cannot guarantee it.
- Reuse the same public projects and exact revisions in reports/summary.json where obtainable. Include more-itertools, boltons and CPython. Benchmark real single-file revisions, multi-file commits, additions, deletion and checkout changes. Historical blank-line timings are background only. Freeze workload and sampling before timing. Target at least 100 warm lookups and 30 distinct eligible one-file transitions per project. If insufficient, report actual coverage and withhold unsupported tail claims.
- Alternate baseline and candidate order. Use matching instrumentation, source scopes, machine, cache temperature and test exclusions. Report elapsed and CPU time, disk, peak process memory, cold build, p50/p95 lookup and refresh, source files read, parsed units, fallback rate and blocked reads. Publish distributions and individual samples. Keep slow runs.
- Evaluate the provisional targets of 150 ms p95 warm lookup and 500 ms p95 single-file refresh per project. These are targets only. A speed win never compensates for stale evidence. Separate time to revoke old evidence from time to obtain fresh evidence.

**Review gate.** Correctness and performance are separate decisions. If a target fails, report the measured bottleneck and retain the safest correct baseline. Do not claim IDE responsiveness from a CLI microbenchmark. Packet 04, then stop.

## Prompt 05 — Build an isolated real repair environment

Apply the shared rules and common packet. Replace the unconditional qualification and study placeholders with an evidence-driven state machine. Do not consume GPT quota in this prompt.

- Select one public calibration issue outside the archived 12 tasks, the p17 control, previous development cases and the future confirmation pool. Record immutable issue, revision, provenance, permissible data use, dependency versions and actual upstream behavior tests. Use an existing compatible, genuine project change for interruption if available. If none exists, qualify only ordinary repair capability and leave interruption qualification open.
- Capture real broken behavior, an unaffected regression and a compatible independently verified resolution on each admitted revision. Preserve valid user work. Use the genuine broken revision as the negative case. Keep answer patches and future tests outside the solver. Resolve ambiguous intent independently or mark it blocked.
- Build the isolated controller, disposable worktrees, separate evaluator, limited file/symbol access, allowlisted visible tests, staged patch operation and final hidden evaluation. Apply patches only to the isolated working copy, verifying revision and preimage. No direct external writes. Prove the sandbox denies unrelated filesystem scope, hidden evaluation data and unapproved operations. Capture real command results.
- Introduce immutable checkpoints of approved source, accepted requirements, visible events, tool state and recorded side effects. Fork cleanly by matching digests. Ensure the controller can enforce per-turn and cumulative bounds, interruption, cancellation, distinct attempt identities and restart. Validate the evaluator against upstream versions directly. Do not create a fake solver to exercise this.
- Distinguish controller readiness, task qualification, solver calibration and frozen experiment eligibility. A run request lacking a dependency must name the missing evidence. No provider or benchmark claims yet.

**Review gate.** An independent reviewer can reproduce a broken and a repaired behavior in isolation. The evaluator rejects unrelated evidence and the wrong revision. The controller cannot access hidden data through model tools. Packet 05, then stop.

## Prompt 06 — Complete one real GPT repair and recovery comparison

Apply the shared rules and common packet. Use the qualified calibration issue and an isolated GPT solver distinct from the builder. Use an explicitly authorized, supported interface within the available quota. Never assume API billing is authorized.

- Inspect the installed tooling and current supported interface. Record observable provider, model, version when exposed, reasoning settings, tool configuration, system instructions, usage source and context limits. Use a new restricted context for every branch. No agent chat history, project instructions, answers, external tools or prior solutions may leak from the builder. Pin tool schema and visible tasks. If only manual transfer is feasible, export authorized packets, import actual GPT responses and mark isolation, usage and provenance limitations. With insufficient isolation, keep results exploratory.
- First demonstrate a genuine tool read, patch, visible check and terminal evaluation. The controller owns execution. The solver may propose changes, never grade itself. A failed repair still counts as an observed attempt under the locked policy. Independently replay an outcome against the exact evaluated tree.
- Implement actual evidence exposure tracking. For a relevant observed revision change, cancel the affected draft, locate the earliest dependent event, withdraw affected downstream claims and reconstruct from the last valid checkpoint. Preserve all newer approved requirements and developer edits. Never automatically replay external effects. Restart if lineage is uncertain.
- Compare B broad reread, C selective recovery and R fresh restart on one qualifying genuine change from the same neutral prefix. Use the comparison rules below. Confirm identical pre-interruption state and matched resources. If the historical change has been replayed, explicitly label it retrospective. Only call an interruption live when it actually occurred.
- Verify trial identity, trace and patch provenance, test execution, preserved work, coverage and usage for each arm. When no valid interruption exists, report ordinary repair separately and block the three-way comparison. If authorization is missing, deliver the first real safe packet and exact resume command.

**Review gate.** Demonstrate a working end-to-end measurement path or explicitly retain the block. No model impersonation. No primary batch yet. One task cannot prove an advantage. Packet 06, then stop.

## Prompt 07 — Implement the executable evidence language

Apply the shared rules and common packet. Extend the real interpreter in language.py and the common tool backend. Use current and historical project files only.

- Specify grammar, types, stable diagnostics and explicit effect boundaries. Implement snapshot-bound resolve, dependencies, callers, exact, current, complete, require, propose, preserving_user_edits and check. Maintain independently tracked protected edits. The solver must not be able to remove protection by sending an empty list. Reject mixed revisions and ambiguous replacements. Predicates support proven, false and unknown. Unknown cannot authorize a change.
- Use one implementation of semantic operations. Provide ordinary JSON and typed programs over exactly the same allowed calls. Maintain byte-preserving source and current location maps. Never reconstruct source by printing a lossy tree. Deleting the generated data and rebuilding must leave exact source unchanged.
- Connect proposal validation to the real isolated behavioral evaluator from Prompt 05. Separate compilation, behavior and compatibility. Never display syntax success as repair success. For every response include actual supporting spans, provenance, uncertainty and truncation. Avoid transmitting opaque hexadecimal full files to GPT when a bounded source span or reviewable patch suffices.
- Execute real queries and patch validations on at least two pinned projects. Compare operation sequences, evidence IDs, returned facts and resulting patches across JSON and language. Include supported and legitimately unsupported constructs. Run an isolated representation study only when there is permission and an eligible development cohort. First match evidence, then separately match token or total cost budgets. Count grammar instructions, repeated tool calls, examples and errors.

**Review gate.** Show actual semantic equivalence, explicit unsupported cases and real resource measurements where available. No language benefit claim from a parser test, byte length or token count alone. Packet 07, then stop.

## Prompt 08 — Freeze the real comparison before observing outcomes

Apply the shared rules and common packet. Prepare an immutable development study without solving its tasks. Freeze a new roster separate from all historical, calibration and training material.

- Find eligible real cross-file tasks with a genuine issue or approved requirement, tested base, independent behavior oracle and real observed change. Keep genuine historical replays and observed live interruptions in distinct cohorts. Do not invent messages, patches, incidents, timestamps or requirements. Do not transform a known fix into the intervention. Exclude future commits and hidden solutions from all solver views.
- Record screening flow, provenance, environment, reproducible failure, solvability, compatible requirements, protected edits, reviewer disposition and exclusion reasons. Lock the procedure for neutral trigger capture without inspecting outcomes. Use a practical initial target of 12 eligible development tasks across several projects. Publish actual availability. Do not fill a shortage with artificial cases. Use a disjoint clean-task cohort to check regression.
- Freeze the primary comparison, arm order randomization, actual model and budget, immutable data and source digests, eligibility, treatment definition, evaluation rubric, timeouts, interruption point, pricing source if any, clean regression guard, missingness, stopping and inference plan. Use the comparison contract below. Publish the dated protocol digest before the first scored task. Keep future confirmation repositories and dates inaccessible to model development.
- Record whether the provider, interface, policy, exposed usage and quota permit the planned run. Require a real hard stop for maximum authorized use. Separate this decision from API billing. Make an independent audit command reject an incomplete or inconsistent freeze.

**Review gate.** The reviewer can inspect the roster, baseline choice, budget and freeze before seeing any primary outcome. No scoring in this prompt. Packet 08, then stop.

## Prompt 09 — Run the matched GPT benchmark

Apply the shared rules and common packet. Check the accepted freeze and the authorized usage ceiling before invoking GPT. Never switch models, alter the task list or change the scoring rule to improve results.

- Run only eligible frozen cells, preserving each real attempt. Match checkpoint and evidence access, isolate solver sessions and randomize order. Use common limits and instrument all inputs and actions. No best-of selection. Persist mandatory review blocks and quota pauses. Resume by immutable assignment ID with no duplicate provider action.
- Score through the independent evaluator. Capture exact source preimages, patch digest, behavior and regression test identities, protected edits, instruction checks, trace receipts, resource use, stop reason and reviewer decision. Keep disagreements visible. Replay all discordant cases for evaluation verification without selecting a new primary solution. No unapproved extra inference.
- Generate matched outcome tables, per-repository differences, clean regressions, raw time and token distributions, unavailable measurements and costs. Report which failures involved missing evidence, stale facts, wrong use of valid facts, obsolete drafts or task ambiguity. An independent reviewer must examine failures without seeing treatment labels where feasible.
- Separate retrieval improvement from encoding improvement. Report the typed-language comparison on its own. Compare against the cheapest strong solution. If R or B ties C on quality and beats it on cost, recommend the simpler choice.

**Review gate.** Rebuild counts from validated traces, not the summary. Preserve every lost or inconclusive comparison. State what the pilot supports and what it cannot prove. Packet 09, then stop.

## Prompt 10 — Verify the actual IDE experience

Apply the shared rules and common packet. Build the smallest usable local integration for the selected IDE using documented capabilities. Continue only the parts supported by prior evidence. Keep normal developer source authoritative.

- Connect real file versions, unsaved buffers, rename/save events, branch changes, workspace trust and authorization changes to the local coordinator. Reconcile dropped events. Handle Unicode and UTF-16 editor coordinates, CRLF and overlapping edits. Return an ordinary reviewable diff when atomic conditional publication is unavailable.
- Integrate evidence access through an authorized tool interface. Record what the IDE exposes. Do not infer hidden prompt content or attention state. Test a genuine unsaved change, cancellation of an affected turn and preserved developer work using actual editor operations. Technical checks remain separate from live developer productivity outcomes.
- Compare the unmodified IDE workflow with the enabled integration on fresh, eligible tasks under comparable settings. Show usage, visible retries, time to first useful patch, accepted repair, human review time and unwanted edits. Separate observed live collaboration from historical replay. Report unavailable native metrics honestly.
- Provide a reviewer demo using a pinned, authorized real change. Show original source, actual revision change, withdrawn evidence, new source and independently tested patch. Include an unsuccessful case if observed. Make it explicit whether the recording is a replay. Do not cherry-pick the demo as the benchmark.

**Review gate.** Demonstrate real integration and exact limits. With only disk tests, the IDE track remains unverified. Packet 10, then stop.

## Prompt 11 — Test the two advanced hypotheses separately

Apply the shared rules and common packet. Select the eligible research branch explicitly after review. Keep separate commits and packets 11A and 11B. Neither branch is required for an honest negative or positive result from Prompt 09.

**11A. Native language.** Proceed if real diagnoses justify stronger contracts or first-class revision semantics. Design an executable typed subset with explicit imports, effects, data variants, error behavior, versioned source maps and supported foreign boundaries. Start with real licensed functions and requirements, independently verified behavior suites and equivalent Python plus type and contract tooling. Implement a genuine parser, type checker, interpreter or compiler and source-mapped diagnostics. Record unsupported constructs, reversibility limits, debugging and migration costs. Compare on unseen real tasks under equal tool support and budgets. If ordinary JSON or conventional typed code is sufficient, document that outcome and stop expansion.

**11B. Learned reader.** Proceed only when matched evidence studies indicate headroom and a permitted, inspectable open-weight coding model is available. Keep GPT external and unmodified. Pin checkpoint, tokenizer, license, backend, precision and budget. Freeze the base model, isolate training by project and time, remove answer leakage and compare no reader, current text, shuffled/empty memory, simple copying, pooled vectors, an equal-capacity adapter, a zero-gated late reader and a middle reader with valid higher-layer cache recomputation. Check zero-gate equality, invalid-slot masking, all-empty behavior, exact prefix reuse, interrupted draft replay and cost including encoding. Train on genuine authorized examples only. Record seeds, numerical settings and actual compute. Compare verified real repairs. Never sell tiny next-byte results as GPT improvements. If hardware or permission is absent, report the exact gap.

**Review gate.** Each branch must show an independently measurable advantage over matched simpler alternatives before integration. If unsupported, retain the evidence and stop that branch.

## Prompt 12 — Independent confirmation and product decision

Apply the shared rules and common packet. Freeze the best deployable baseline, one candidate and one primary objective on development data only. Keep held-out repositories and future time periods untouched until freeze. Check overlap across forks, duplicate issues and similar solutions. Determine required sample size from observed disagreement, repository clustering, missingness and the actual promotion criterion. Do not reuse the original pilot as independent confirmation.

Execute an authorized matched study with blind outcome review. Regenerate every reported number from the raw evidence. Report paired intervals accounting for repository clustering, project-weighted sensitivity, leave-one-project-out checks, cost uncertainty and clean-task impact. If there are too few projects or observations, withhold the general claim. Do not substitute additional generations for independent tasks.

For the final decision separate technical usefulness, operational readiness and commercial demand. Require actual reproducible benefit and no confirmed disclosure or stale publication before rollout. For a business recommendation also require observed repeat use, quantified rework avoided and evidence of willingness to pay. Do not contact potential customers without authorization. Recommend one of continue research, retain simpler baseline, limited opt-in rollout or stop. Give the reasons against your own recommendation. Packet 12, then stop.

## Comparison contract for Prompts 06–12

### Controls and attribution

| Arm | What GPT receives | Question |
|---|---|---|
| A | Normal tools and ordinary visible history | What happens by default in this controller? |
| B | Progress note, revision check and broad current-source reread | Is simple refresh enough? |
| C | Dependency-aware withdrawal, safe recovery and selected current source text | Does selective memory add value? |
| R | Fresh session, latest authorized workspace and accepted requirements | Is restarting cheaper or more reliable? |
| D | Budget-matched current spans from an independent blinded human | Is there evidence-selection headroom? |

D is diagnostic and may remain unavailable. Never label a model or builder selection as D. A is a controller baseline until independently observed inside the IDE. Start C with ordinary current source, keeping syntax changes out of the freshness comparison. Separately compare equal evidence through raw source, identical structured operations and the new language. A direct comparison of the entire system with A shows combined effect only.

Use the same immutable checkpoint, request, legitimate change, permission scope, permitted actions, model settings, terminal rules and budgets for each paired condition. R intentionally discards earlier speculative history. Only include conditions with real, coherent provenance. Never invent counterfactual messages. Randomize treatment order with a recorded scheduling seed. Do not claim model determinism where the provider exposes none.

A proposed calibration ceiling is 30 tool actions and 900 seconds per continuation. The previous 16,384 cumulative input and 2,048 cumulative output token limits are provisional. Measure feasibility before freeze. If usage is not observable, lock verified action and wall-time budgets instead and withhold token and financial claims. Keep total approved usage separate from technical caps.

### Required scorecard

| Measure | Computation and evidence |
|---|---|
| Verified repair | All five approved criteria pass against the exact final tree. Preserve per-criterion evidence. |
| Paired quality gain | 100 × (C-only wins − baseline-only wins) / eligible matched pairs. Use percentage points. Show ties, losses, missing partners and total planned. |
| Current evidence | Among independently labeled facts required for the task, report how many were supplied, stale or relied on incorrectly. Unknown labels stay unknown. |
| Resource use | Report provider-observed input, output and cache usage, retries, tool time, end-to-end elapsed time and reviewer effort. Show cold and warm overhead separately. |
| Cost per verified repair | Total measured comparable cost of all eligible attempts including failures, setup allocation and review divided by verified successes. Undefined if none solved or cost inputs missing. |
| Efficiency gain | 100 × (1 − candidate cost per solve / baseline cost per solve), only for finite comparable costs and positive baseline. Never treat an included subscription as free compute. |
| Harm | Clean-task losses, valid developer changes overwritten, stale publications, unauthorized exposure, abstentions and blocked requests. Report separately. |

Use the frozen primary comparator for formal decisions. Show C versus B, C versus R, B versus A and available D contrasts descriptively. Publish denominators, mismatched budgets and missingness. A pilot can identify promising failure modes. It cannot certify broad impact.

### Independent confirmation thresholds

Select one objective before seeing confirmation outcomes. For quality require at least +5 percentage points observed with a paired 95% lower bound above zero. For efficiency require a lower success-difference bound above −2 percentage points and the upper 95% cost-per-solve ratio bound at or below 0.80. Require a frozen clean-task guard and latency limit, plus zero confirmed stale publication or unauthorized disclosure incidents. Do not change the objective after inspection. A measured negative result beats an unsupported claim.

## Owner handoff after each prompt

Review the changed files and commit only the intended code, tests, protocol, documentation and sanitized packet. Exclude raw evidence, secrets and benchmark answers. Push the reviewed branch yourself. Send the following message with the URL filled in.

> Review Prompt NN against this commit URL. Verify the diff, evidence packet, negative tests, clean replay, missing work and claim boundaries. Distinguish what you reproduced from local-only reports. Give PASS, PARTIAL, BLOCKED or FAIL with file and line references. If the gate fails, give one corrective prompt for this same step. Otherwise adapt the next prompt to the actual commit. Do not change the repository.
