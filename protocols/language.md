# Executable evidence language v0.1

This deliberately narrowed grammar is an executable research subset of the proposed
contract, not a general programming language. UTF-8 source, one statement per line.

```ebnf
program = "at workspace.current", NEWLINE, {statement, NEWLINE};
statement = "let ", identifier, " = ", call
          | "show ", call
          | "require ", call
          | "propose ", keyword_arguments
          | "check proposal";
call = operation, "(", keyword_arguments, ")";
operation = "resolve" | "dependencies" | "exact" | "callers"
          | "current" | "complete" | "propose" | "check";
value = previously_bound_identifier | literal;
```

`literal` is an AST literal only. Arbitrary execution, positional arguments, expanded
arguments, duplicate names and unknown operations are rejected. Every binding carries
the snapshot ID and must resolve uniquely. `exact` returns original bytes as hex,
SHA256 and byte/line source locations. `dependencies` supplies conservative static
import candidates. `callers` cannot prove runtime dispatch and reports unknown.
`complete` is unknown for these static relations; a require guard accepts only proven.
`current` distinguishes false from proven; stale program execution fails closed.

```text
at workspace.current
let f = resolve(qualified="some_unique_function")
show exact(binding=f)
require current(evidence=f)
```

`propose` accepts `path`, exact file `preimage`, `replacement_hex`, unique `action_id`
and `preserving_user_edits` (explicit protected byte intervals). It stores a
review-only staged replacement in SQLite. It never edits source. `check proposal`
compiles the proposed Python bytes as a real syntax check and reports behavioral
validation unknown. Approved behavioral suites need the separate isolated evaluator.
The host offers no publication primitive because disk-only source updates lack
conditional application guarantees.

Ordinary JSON tools invoke `Language.tool` directly, which is also the only backend
used by interpreted calls. Traces record arguments, observations, snapshot and line
diagnostics. Public-repository operation equivalence is a mechanism experiment;
it cannot establish GPT benefit, token savings, or superiority over Python.
