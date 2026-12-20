# Contributing

This library is deliberately small and dependency-free at runtime. Changes to
the two-clock rules need a reproducible example, particularly if they affect
date boundaries, corrections, use scopes or empty results.

1. Open an issue with a small synthetic record set and the expected result.
   Do not include private conversations or real personal records.
2. Add a regression test that fails before the change.
3. From a Python 3.10+ environment, run the existing suite:

   ```sh
   python -m pip install -e .
   python -m unittest discover -s tests
   python -m temporal_memory.demo
   ```

4. Open a focused pull request with the expected behavior, actual checks,
   and any remaining limitations.

For ranking and snapshot changes, [run the benchmark](docs/benchmark.md) and
check that the ordered results match the direct scan. Performance is secondary
to the eligibility rules in [the invariants](docs/invariants.md).

## Release checklist

- Run the full suite and walkthrough against the release candidate.
- Build both source and wheel distributions, then install the wheel in an
  empty virtual environment without the source tree on the import path.
- Check the installed version, public imports, demo and regression suite.
- Update the changelog and review the distribution before tagging or publishing.

No release is implied by changing the version number in a development branch.
