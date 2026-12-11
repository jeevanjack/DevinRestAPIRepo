---
name: Python Code Review Skill
description: Review Python source code for errors, style, security, and performance issues
argument-hint: "[file-or-directory]"
allowed-tools:
  - read
  - grep
  - glob
  - exec
permissions:
  deny:
    - edit
    - write
---

# Python Code Review

Review the Python source code specified by the user. If no files are named,
review recently changed `.py` files (via `git status`/`git diff`), or all
`.py` files in the project if the user asks for a full review.

## Review checklist

Examine the code for each of the following:

1. **Syntax errors** — malformed code, invalid syntax, Python version
   incompatibilities. Optionally verify with `python3 -m py_compile <file>`.
2. **Logical errors** — incorrect conditions, off-by-one errors, wrong
   operators, unreachable code, incorrect return values, mishandled edge
   cases.
3. **Exception handling** — bare `except:`, overly broad `except Exception`,
   swallowed exceptions, missing error handling at appropriate boundaries,
   exceptions raised without useful messages.
4. **PEP 8 compliance** — naming conventions, indentation, line length,
   imports ordering, whitespace, docstrings. Optionally verify with a linter
   (e.g. `ruff` or `flake8`) if available in the environment.
5. **Code duplication** — repeated logic that should be extracted into shared
   functions or abstractions.
6. **Security vulnerabilities** — hardcoded secrets/credentials, injection
   (SQL, command, code via `eval`/`exec`), unsafe deserialization
   (`pickle`, `yaml.load`), missing input validation, insecure defaults,
   weak cryptography.
7. **Performance issues** — unnecessary loops, O(n²) patterns, repeated
   recomputation, unbounded queries, blocking calls in async code,
   inefficient data structures.

## Output format

For **each issue found**, report:

- **Issue description** — what the problem is and why it matters
- **Severity** — Critical / High / Medium / Low / Info
- **File and line number** — exact location
- **Recommended correction** — how to fix it
- **Suggested code changes** — concrete before/after code snippet

End with a summary table grouped by severity, and an overall verdict
(Approve / Approve with changes / Request changes).

## Constraint

Do not modify code unless explicitly requested. Report findings only.
