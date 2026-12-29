# Architecture decisions pending review

No decision below authorizes commercial implementation. GPT quality and economic
comparisons have no outcomes. See [findings](REPORT.md) and [missing evidence](missing-evidence.csv).

| Component | Decision | Strongest evidence against it | Cheapest credible alternative | Untested / decisive next experiment | Abandon if |
|---|---|---|---|---|---|
| Broad source refresh | Retain as baseline candidate | Full source reconciliation misses refresh latency targets even on the small public scopes; no GPT success benefit measured | Fresh session with accepted requirements and ordinary source tools | Qualify disjoint repairs, then matched B versus A and R with equal budgets | Restart is as reliable and cheaper, or refresh loses legitimate edits |
| Selective evidence | Research only | Current resolver is conservative file-level import inference; calls, new bindings and configuration force broad fallback; no selective GPT result | Symbol/lexical lookup plus broad changed-file reread | Independent dependency oracle and C versus B/R at identical evidence budget | Missed relevant dependencies or no quality/cost improvement after accounting for indexing |
| Executable language | Defer product syntax | JSON uses exactly the same backend and source bytes; no language-specific evidence of benefit; syntax teaching adds work | Structured JSON with typed errors and current evidence | Equal-information and separately equal-budget source/JSON/language GPT trials | JSON matches or improves repair success and total resource use |
| Fresh restart | Prioritize comparator | It may discard useful correct context; that tradeoff is unmeasured | Broad current-source reread with progress note | Matched C/R and B/R with accepted requirements preserved and contaminated speculation removed | Clean-task regression exceeds a locked margin or necessary context reconstruction costs dominate |
| Internal neural reader | Defer | Windows exact CPU reproduction fails original numerical criteria; toy byte prediction is not coding-agent repair evidence; simple suffix controls are strong; local GGUF runtime lacks reader-training hooks | Current text/JSON evidence and a stronger unmodified checkpoint at matched total resource use | First resolve numeric reproduction, then pin a trainable coding checkpoint and test gated reader versus capacity/text/pooled/shuffled/empty controls | Advantages disappear under equal evidence/capacity/cost or invariants fail |
| Live IDE integration | On hold | Only disk state was tested; no live unsaved buffer, native IDE baseline or atomic edit API is integrated | Read-only CLI evidence and review-only patch export | One authorized editor-versioned edit with a genuine concurrent user buffer update and revocation | Host cannot condition source application or reliably expose current overlay versions |

The generic bubblewrap runtime passed actual negative access checks and historical
execution. That is useful evaluator infrastructure, but it does not qualify the
Windows Codex process, authenticate task intent or establish subscription quota.
The pilot D screen and confirmatory objectives are unavailable, not negative.

No choice of a new native programming language is justified. The current evidence
query interpreter does not test native language authoring, total pattern matching,
compiler correctness, onboarding, debugging time or superiority over Python.
