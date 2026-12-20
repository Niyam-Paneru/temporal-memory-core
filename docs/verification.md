# Verification

Run from the repository root with Python 3.10+, after the [local setup](../RUN.md#run-the-two-clock-example).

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

The [timestamp tests](../tests/test_invalid_time_records.py) reject malformed stored dates one record at a time. A bad end date cannot extend a fact forever. A naive query clock raises `ValueError` even on an empty collection.

The [correction tests](../tests/test_supersession_regression.py) cover ties, self-references and backdating. The [Unicode tests](../tests/test_unicode_retrieval.py) cover Devanagari, combining marks and equivalent spellings.


The snapshot tests compare its complete ordered outputs with direct retrieval
on seeded corpora, including timestamps, correction links and language
variants. The fixed-scope [benchmark](benchmark.md) compares result equality
before printing timings. Run it separately from routine CI.

The installed-package GitHub Actions matrix checks Linux with Python 3.10–3.13
and Windows with Python 3.12. It builds a wheel, installs it, verifies the import
comes from the installed package, and runs the suite and walkthrough. The
benchmark is intentionally not a pass/fail timing gate.
