# Repeated-query benchmark

The snapshot trades an initial build and additional memory for lower repeated
query cost. It filters the entire corpus at construction, including corrections
whose text does not match a later query. The index contains only records
eligible under that scope.

After installing the library, run this from the repository root:

```sh
python benchmarks/snapshot.py --records 1000 10000 --queries 30 --repeats 3
```

The benchmark generates synthetic records and deterministic queries for
existing items, overlapping terms and absent terms. Each repeat compares the
full ordered results with the direct scan. It reports median elapsed timings for
the scan, index construction, queries against the index and index construction
plus queries. It includes the snapshot build cost in the reported speedup.

This measures multiple queries at identical fixed clocks and required use.
It does **not** measure a changing corpus, persistence, vector search or
model quality. A single query may not justify building the index. Rebuilding
frequently can remove the performance advantage; the index also uses memory
proportional to the eligible records and their distinct word occurrences.
