# Temporal Memory Core

An office moves on **February 1**. The assistant only learns about it on **February 10**. Ask what it knew on February 5, and it confidently gives the new address.

I've apparently built a time machine. Terrible feature for a memory system.

This Python module keeps two dates for a fact: **when it was true**, and **when the assistant learned it**. They aren't interchangeable.

## Run the two-clock example

Requires **Python 3.10+**, with no runtime dependencies, model download, credentials, or personal data. The demo uses one synthetic office move and fixed UTC dates.

```sh
git clone https://github.com/Niyam-Paneru/temporal-memory-core.git
cd temporal-memory-core
python -m venv .venv
```

**Windows PowerShell** (no environment activation required):

```powershell
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe -m temporal_memory.demo
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

**macOS / Linux:**

```sh
.venv/bin/python -m pip install -e .
.venv/bin/python -m temporal_memory.demo
.venv/bin/python -m unittest discover -s tests
```

Actual output from the [demo](src/temporal_memory/demo.py):

```text
Valid Feb 5, known by Feb 5: no match
Valid Feb 5, known by Feb 20: office address: riverside building
Use not permitted: []
No lexical overlap: []
Synthetic fact and fixed UTC dates. No personal data or model calls.
```

## Time travel, but with paperwork

![Timeline showing an office move valid from February 1, learned February 10, and two answers about February 5.](docs/two-clocks.svg)

| Question | Valid date | Knowledge cutoff | Result |
| --- | --- | --- | --- |
| “What could we say on February 5?” | Feb 5 | Feb 5 | Exclude the move; we hadn't learned it |
| “Knowing what we know now, what was true on February 5?” | Feb 5 | Feb 20 | The move can be included; we learned it Feb 10 |
| “What if no eligible fact matches?” | Any | Any | No invented memory; return no match |

**Valid time** tells us when the fact was true. **Knowledge time** tells us when the system learned it. A historical answer needs both.

## The boring checks that prevent magical knowledge

Retrieval filters by allowed use, valid-time bounds, knowledge-time bounds, and active status **before** ranking. Only eligible records can supersede other eligible records. The public ranking counts shared lowercase ASCII word/number tokens, not semantic similarity or a hidden LLM. Ties sort by memory ID, and zero overlap returns an empty list.

Relevant source: [time logic](src/temporal_memory/time.py), [filters and supersession](src/temporal_memory/filters.py), [ranking](src/temporal_memory/ranking.py), and [tests](tests/). For precise cases, use the [eligibility table](docs/eligibility-table.md) and [verification](docs/verification.md).

This is a **synthetic-memory rule engine**. It does not include a personal memory dump, vector index, persistence service, real user authentication, or a deployed AI assistant.

## What the caller must supply

- `at` is the date the fact should be true; `known_at` is the knowledge cutoff. Both query dates must be timezone-aware. If omitted, each defaults to the current UTC time.
- Record timestamps are ISO 8601 strings. Strings without a timezone are interpreted as UTC. `valid_until` is exclusive; an omitted `valid_from` defaults to `learned_at`.
- `allowed_use`, lifecycle status, unique IDs, and `supersedes` links come from the caller. This module filters those values; it does not authenticate the caller, validate the supersession graph, or prove that a superseding record was learned later.

See [provenance](PROVENANCE.md) for the public boundary and [verification](docs/verification.md) for reproducible checks.

If the assistant knows tomorrow's news yesterday, I'd like to borrow it for the lottery. Until then, the timestamps stay separate.
