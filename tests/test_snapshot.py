import random
import unittest
from datetime import datetime, timedelta, timezone

from temporal_memory import Memory, MemorySnapshot, retrieve


EARLY = datetime(2026, 2, 5, tzinfo=timezone.utc)
LATE = datetime(2026, 2, 20, tzinfo=timezone.utc)


class SnapshotTests(unittest.TestCase):
    def test_nonmatching_correction_still_supersedes(self):
        records = [
            Memory("old", "office downtown", "2026-02-01T00:00:00Z"),
            Memory(
                "new", "riverside",
                "2026-02-10T00:00:00Z",
                valid_from="2026-02-01T00:00:00Z",
                supersedes=("old",),
            ),
        ]
        earlier = MemorySnapshot(records, at=EARLY, known_at=EARLY)
        later = MemorySnapshot(records, at=EARLY, known_at=LATE)
        self.assertEqual(earlier.retrieve("downtown"), [records[0]])
        self.assertEqual(later.retrieve("downtown"), [])
        self.assertEqual(later.retrieve("riverside"), [records[1]])

    def test_expiry_and_permitted_use(self):
        records = [
            Memory("public", "report", "2026-02-01T00:00:00Z"),
            Memory("expired", "report", "2026-02-01T00:00:00Z",
                   valid_until="2026-02-05T00:00:00Z"),
            Memory("eval", "report", "2026-02-01T00:00:00Z",
                   allowed_use=frozenset({"evaluation"})),
            Memory("retired", "report", "2026-02-01T00:00:00Z", status="retired"),
            Memory("broken", "report", "2026-02-01T00:00:00Z",
                   valid_until="invalid"),
        ]
        self.assertEqual(
            MemorySnapshot(records, at=EARLY, known_at=EARLY).retrieve("report"),
            [records[0]],
        )
        self.assertEqual(
            MemorySnapshot(records, at=EARLY, known_at=EARLY,
                           required_use="evaluation").retrieve("report"),
            [records[2]],
        )

    def test_duplicate_ids_are_rejected_even_if_one_is_ineligible(self):
        records = [
            Memory("same", "one", "2026-02-01T00:00:00Z"),
            Memory("same", "two", "2026-03-01T00:00:00Z"),
        ]
        with self.assertRaisesRegex(ValueError, "memory_ids_must_be_unique"):
            MemorySnapshot(records, at=EARLY, known_at=EARLY)

    def test_explicit_aware_clocks_required_on_empty_input(self):
        naive = datetime(2026, 2, 5)
        for at, known_at in [(naive, EARLY), (EARLY, naive), (None, EARLY)]:
            with self.subTest(at=at, known_at=known_at):
                with self.assertRaises(ValueError):
                    MemorySnapshot([], at=at, known_at=known_at)

    def test_snapshot_does_not_follow_mutated_source_collection(self):
        original = Memory("old", "apple", "2026-02-01T00:00:00Z")
        records = [original]
        snapshot = MemorySnapshot(records, at=EARLY, known_at=EARLY)
        records[:] = [Memory("new", "banana", "2026-02-01T00:00:00Z")]
        self.assertEqual(snapshot.retrieve("apple"), [original])
        self.assertEqual(snapshot.retrieve("banana"), [])

    def test_repeat_words_unicode_ties_and_top_k(self):
        records = [
            Memory("b", "नेपाल café", "2026-02-01T00:00:00Z"),
            Memory("a", "cafe\u0301 नेपाल", "2026-02-01T00:00:00Z"),
            Memory("c", "नेपाल नेपाल नेपाल", "2026-02-01T00:00:00Z"),
        ]
        index = MemorySnapshot(iter(records), at=EARLY, known_at=EARLY)
        self.assertEqual(index.retrieve("नेपाल नेपाल CAFÉ"), [records[1], records[0], records[2]])
        self.assertEqual(index.retrieve("नेपाल CAFÉ", top_k=1), [records[1]])
        self.assertEqual(index.retrieve("नेपाल", top_k=0), [])
        self.assertEqual(index.retrieve("नेपाल", top_k=-1), [])
        self.assertEqual(index.retrieve(""), [])
        self.assertEqual(index.retrieve("unmatched"), [])

    def test_scope_properties_normalize_timezones(self):
        offset = timezone(timedelta(hours=5, minutes=45))
        index = MemorySnapshot(
            [], at=EARLY.astimezone(offset), known_at=LATE.astimezone(offset),
            required_use="evaluation",
        )
        self.assertEqual(index.at, EARLY)
        self.assertIs(index.at.tzinfo, timezone.utc)
        self.assertEqual(index.known_at, LATE)
        self.assertEqual(index.required_use, "evaluation")

    def test_matches_scan_on_seeded_mixed_corpora(self):
        rng = random.Random(42)
        vocabulary = ("alpha", "beta", "gamma", "नेपाल", "café", "delta")
        start = datetime(2026, 2, 1, tzinfo=timezone.utc)

        def date(day):
            return (start + timedelta(days=day)).isoformat()

        comparisons = 0
        for corpus_number in range(6):
            records = []
            for i in range(80):
                day = rng.randrange(10)
                records.append(Memory(
                    str(i),
                    " ".join(rng.choices(vocabulary, k=4)),
                    "invalid" if i % 19 == 0 else date(day),
                    valid_from=date(rng.randrange(10)),
                    valid_until=None if i % 3 else date(10 + rng.randrange(5)),
                    supersedes=(str(rng.randrange(i)),) if i and i % 5 == 0 else (),
                    allowed_use=frozenset({"evaluation" if i % 4 == 0 else "retrieval"}),
                    status="retired" if i % 13 == 0 else "active",
                ))
            rng.shuffle(records)
            for at in (start + timedelta(days=4), start + timedelta(days=12)):
                for known_at in (at, start + timedelta(days=15)):
                    for use in ("retrieval", "evaluation"):
                        scope = dict(at=at, known_at=known_at, required_use=use)
                        index = MemorySnapshot(records, **scope)
                        for query in ("alpha beta", "ग", "नेपाल café", "cafe\u0301", "", "delta delta"):
                            for k in (1, 5, 100):
                                with self.subTest(corpus=corpus_number, query=query, k=k, scope=scope):
                                    self.assertEqual(
                                        index.retrieve(query, top_k=k),
                                        retrieve(query, records, top_k=k, **scope),
                                    )
                                comparisons += 1
        self.assertEqual(comparisons, 864)


if __name__ == "__main__":
    unittest.main()
