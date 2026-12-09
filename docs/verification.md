# Verification

Run from the repository root with Python 3.10+, after the [README setup](../README.md#run-the-two-clock-example).

**Windows PowerShell:**

```powershell
.\.venv\Scripts\python.exe -m compileall -q src
.\.venv\Scripts\python.exe -m unittest discover -s tests
.\.venv\Scripts\python.exe -m temporal_memory.demo
```

**macOS / Linux:**

```sh
.venv/bin/python -m compileall -q src
.venv/bin/python -m unittest discover -s tests
.venv/bin/python -m temporal_memory.demo
```

The behavior suite checks the two-clock model, use permissions, lifecycle filtering, eligible-only supersession, lexical ranking, and abstention when no eligible relevant memory remains.

The runnable demo keeps the valid date fixed at February 5 while changing the knowledge cutoff from February 5 to February 20. It then demonstrates a disallowed use and a query with no lexical overlap. All dates and memory text are synthetic fixtures; no model, persistent store, or personal data is involved.

[CircleCI](../.circleci/config.yml) compiles `src/`, runs the behavior suite and demo, and verifies that the public documentation and provenance files are present.
