# Temporal Memory Core

The office moved on **February 1**. Your assistant heard about it on **February 10**. Ask what it knew on **February 5**. If it says “Riverside,” ask it for next week’s lottery numbers.

This Python library gives a fact two dates. One tracks when it was true. The other tracks when the assistant learned it.

<a name="run-the-two-clock-example"></a>

**[See the two answers](docs/two-clocks.svg)** · [Run the address example](RUN.md#run-the-two-clock-example)

![Two lookups for February 5. With knowledge from February 5 there is no match. With knowledge from February 20 the answer is the Riverside building.](docs/two-clocks.svg)

[How date boundaries and corrections work](docs/eligibility-table.md)

## What if a record is wrong?

| Input | Result |
| --- | --- |
| A correction learned on February 10, effective February 1 | It can change a February 5 answer only once the query includes knowledge from February 10. |
| A correction with a broken expiry date | Skip it and keep the original fact eligible. |
| A query for `नेपाल` | Compare the whole word, including its vowel marks. |

[Try the Unicode example](RUN.md#search-in-nepali) · [Check the date rules](docs/invariants.md)


## Repeated searches over the same point in time

Use `MemorySnapshot` when several questions share one corpus,
valid-time cutoff, knowledge-time cutoff and permitted use. It resolves
corrections and filters eligible records once, then indexes their words.

```python
from datetime import datetime, timezone
from temporal_memory import Memory, MemorySnapshot

day = datetime(2026, 2, 5, tzinfo=timezone.utc)
rows = [Memory("office", "office address riverside", "2026-02-01T00:00:00Z")]
snapshot = MemorySnapshot(rows, at=day, known_at=day)
print([row.id for row in snapshot.retrieve("office address")])
# ['office']
```

Rebuild the snapshot if the records, clocks or permitted use change.
For one-off queries or changing cutoffs, use the original `retrieve` function.
The index stays in memory; it does not persist facts or perform semantic search.

[Install and run](RUN.md) · [Benchmark](docs/benchmark.md) · [Contribute](CONTRIBUTING.md)
