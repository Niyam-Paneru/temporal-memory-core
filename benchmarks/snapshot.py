"""Measure scan vs a reusable snapshot on synthetic, fixed-scope queries."""

from __future__ import annotations

import argparse
import platform
import random
from datetime import datetime, timezone
from statistics import median
from time import perf_counter

from temporal_memory import Memory, MemorySnapshot, retrieve


CLOCK = datetime(2026, 2, 20, tzinfo=timezone.utc)
SCOPE = {"at": CLOCK, "known_at": CLOCK}


def workload(count: int, query_count: int) -> tuple[list[Memory], list[str]]:
    rng = random.Random(20261220)
    records = []
    for i in range(count):
        records.append(Memory(
            id=f"m{i:06d}",
            text=f"synthetic project update topic{rng.randrange(100)} item{i} "
                 f"status{rng.randrange(10)} owner{rng.randrange(20)}",
            learned_at="2026-02-10T00:00:00Z" if i % 2 else "2026-02-01T00:00:00Z",
            supersedes=(f"m{i - 1:06d}",) if i % 31 == 1 else (),
            valid_until="2026-02-15T00:00:00Z" if i % 11 == 0 else None,
            allowed_use=frozenset({"evaluation" if i % 9 == 0 else "retrieval"}),
        ))
    queries = [
        f"topic{rng.randrange(100)} status{rng.randrange(10)}"
        if i % 3 == 0
        else f"item{rng.randrange(count)}" if i % 3 == 1
        else f"unmatched{i}"
        for i in range(query_count)
    ]
    return records, queries


def run(count: int, query_count: int, repeats: int) -> None:
    records, queries = workload(count, query_count)
    scans, builds, lookups, totals = [], [], [], []
    # Compare complete ordered results, not just counts or timings.
    for _ in range(repeats):
        start = perf_counter()
        expected = [retrieve(query, records, **SCOPE) for query in queries]
        scanned_at = perf_counter()
        snapshot = MemorySnapshot(records, **SCOPE)
        built_at = perf_counter()
        actual = [snapshot.retrieve(query) for query in queries]
        looked_up_at = perf_counter()
        if actual != expected:
            raise AssertionError("snapshot and scan results differ")
        scans.append(scanned_at - start)
        builds.append(built_at - scanned_at)
        lookups.append(looked_up_at - built_at)
        totals.append(looked_up_at - scanned_at)

    scan, build, lookup, total = map(median, (scans, builds, lookups, totals))
    print(
        f"{count:,} records | {query_count} queries | "
        f"{query_count * repeats} matching comparisons\n"
        f"  scan {scan:.4f}s | build {build:.4f}s | lookup {lookup:.4f}s | "
        f"build + lookup {total:.4f}s | end-to-end {scan / total:.2f}x"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--records", nargs="+", type=int, default=[1000, 10000])
    parser.add_argument("--queries", type=int, default=30)
    parser.add_argument("--repeats", type=int, default=3)
    args = parser.parse_args()
    if min(*args.records, args.queries, args.repeats) < 1:
        parser.error("record counts, queries and repeats must be positive")
    print(f"Python {platform.python_version()} | {platform.system()} {platform.machine()}")
    for count in args.records:
        run(count, args.queries, args.repeats)


if __name__ == "__main__":
    main()
