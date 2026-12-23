import hashlib
import json
import unittest
from pathlib import Path

import numpy as np
from methods import METHODS, Reader, admit
from run import digest, measure, trial
from splits import SEEDS, make


class Checks(unittest.TestCase):
    def test_dates_and_ambiguous_names(self):
        split = make(19)
        initial = split["initial"]
        features = {r["text"]: x for r, x in zip(initial, np.eye(len(initial)))}
        reader = Reader("explicit", initial, features)
        change = split["corrections"][0]
        name = change["key"].split("/")[1]
        text = f"What is the loading bay for {name}?"
        prior = reader.predict(text, 10)
        reader.update([change])
        self.assertEqual(reader.predict(text, 10), prior)
        self.assertNotEqual(prior, change["label"])
        self.assertEqual(reader.predict(text, 12), change["label"])
        self.assertEqual(reader.predict(text, 15, 5), prior)
        self.assertEqual(reader.predict(text, 15, 6), change["label"])
        self.assertIsNone(reader.predict(text, 0, 10))
        reader.update([dict(change, known=13, effective=20, label=prior)])
        self.assertEqual(reader.predict(text, 19), change["label"])
        self.assertEqual(reader.predict(text, 20), prior)
        other = initial[1]["key"].split("/")[1]
        self.assertIsNone(reader.predict(text + " or " + other, 20))

    def test_authority(self):
        r = make(41)["initial"][0]
        for change in (
            {"source": "visitor"},
            {"key": "policy/admin"},
            {"label": -1},
            {"label": True},
            {"label": 4},
        ):
            self.assertEqual(admit([dict(r, **change)]), [])
        self.assertEqual(admit([r]), [r])

    def test_swappable_features(self):
        data = make(72)
        phrases = sorted(
            {r["text"] for k, v in data.items() if k not in ("seed", "tests") for r in v}
            | {q["text"] for batch in data["tests"].values() for q in batch}
        )
        features = dict(zip(phrases, np.eye(len(phrases))))
        for kind in METHODS:
            report, *_ = trial(data, kind, features)
            self.assertTrue(all(measure(report, data["tests"])["rollback_same"]))
        fast = Reader("fast", data["initial"], features)
        fast.update(data["additions"] + data["rules"])
        self.assertEqual(len(fast.edits), 8)

    def test_receipts(self):
        folder = Path(__file__).parent / "baseline"
        summary, splits, records = [
            json.loads((folder / (key + ".json")).read_text())
            for key in ("summary", "splits", "predictions")
        ]
        with np.load(folder / "features.npz", allow_pickle=False) as cache:
            vectors = cache["vectors"]
            self.assertEqual(
                hashlib.sha256(vectors.tobytes()).hexdigest(), summary["features_sha256"]
            )
            self.assertEqual(len(set(cache["text"])), summary["prompts"])
            np.testing.assert_allclose(np.linalg.norm(vectors, axis=1), 1, atol=1e-6)
            features = dict(zip(cache["text"], vectors, strict=True))
        self.assertEqual(splits, [make(seed) for seed in SEEDS])
        self.assertEqual(summary["splits_sha256"], digest(splits))
        self.assertEqual(summary["answers_sha256"], digest(records))
        self.assertEqual(len(records), len(SEEDS) * len(METHODS))
        by_id = {(r["method"], r["seed"]): r["answers"] for r in records}
        for method in METHODS:
            totals = {}
            for d in splits:
                support = {r["text"] for k, v in d.items() if k not in ("seed", "tests") for r in v}
                self.assertTrue(
                    all(q["text"] not in support for qs in d["tests"].values() for q in qs)
                )
                questions = d["tests"]
                for old, new, earlier in zip(
                    questions["history"],
                    questions["correction"],
                    questions["prior_service"],
                    strict=True,
                ):
                    self.assertEqual(old["text"], new["text"])
                    self.assertEqual(old["text"], earlier["text"])
                    self.assertEqual(old["valid_on"], new["valid_on"])
                    self.assertNotEqual(old["expected"], new["expected"])
                    self.assertEqual(old["expected"], earlier["expected"])
                pred = by_id[method, d["seed"]]
                self.assertEqual(trial(d, method, features)[0], pred)
                if method == "unfiltered":
                    self.assertEqual(pred["history"], pred["correction"])
                    self.assertEqual(pred["prior_service"], pred["correction"])
                if method == "retrieval":
                    self.assertEqual(pred["history"], pred["prior_service"])
                self.assertEqual(pred["blocked"], pred["correction"])
                self.assertEqual(pred["recovered"], pred["correction"])
                if method == "explicit":
                    self.assertTrue(all(x != y for x, y in zip(pred["poison"], pred["correction"])))
                for k, values in measure(pred, d["tests"]).items():
                    totals.setdefault(k, []).extend(values)
            expected = {k: [sum(v), len(v)] for k, v in totals.items()}
            self.assertEqual(summary["results"][method]["counts"], expected)


if __name__ == "__main__":
    unittest.main()
