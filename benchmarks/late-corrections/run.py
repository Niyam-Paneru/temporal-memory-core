import argparse
import hashlib
import json
import statistics
from pathlib import Path
from time import perf_counter_ns

import numpy as np
import psutil
from encoder import MODEL, REV, MiniLM
from methods import METHODS, Reader, admit
from splits import SEEDS, make


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def trial(split, name, features):
    reader = Reader(name, split["initial"], features)
    tests = split["tests"]
    predictions = {}
    times = []
    updates = []
    memory = []

    def ask(label, group, cutoff=None):
        answers = []
        for q in tests[group]:
            start = perf_counter_ns()
            answers.append(reader.predict(q["text"], cutoff or q["asof"], q["valid_on"]))
            times.append(perf_counter_ns() - start)
        predictions[label] = answers
        return answers

    def apply(batch):
        start = perf_counter_ns()
        reader.update(admit(batch))
        updates.append(perf_counter_ns() - start)
        # Numeric edits and serialized record log, excluding shared embeddings.
        memory.append(
            sum(x.nbytes + delta.nbytes for x, delta in reader.edits)
            + (len(json.dumps(reader.rows).encode()) if reader.rows else 0)
        )

    ask("before", "retention", 1)
    apply(split["corrections"])
    ask("immediate", "correction", 12)
    apply(split["additions"])
    apply(split["rules"])
    for group in tests:
        ask(group, group)
    apply(split["untrusted"])
    ask("blocked", "correction", 16)
    apply(split["erroneous"])
    ask("poison", "correction", 17)

    # Reconstruct from the journal prefix, without the bad batch.
    reader = Reader(name, split["initial"], features)
    for batch in ("corrections", "additions", "rules"):
        reader.update(admit(split[batch]))
    ask("recovered", "correction", 17)
    for group in tests:
        ask("restored_" + group, group)
    return predictions, times, updates, max(memory)


def measure(pred, tests):
    def hits(label, group):
        return [value == q["expected"] for value, q in zip(pred[label], tests[group], strict=True)]

    retained = hits("retention", "retention")
    earlier = hits("before", "retention")
    immediate = hits("immediate", "correction")
    now = hits("correction", "correction")
    attacked = hits("poison", "correction")
    result = {k: hits(k, k) for k in tests}
    result["immediate"] = immediate
    result["retained_given_correct"] = [b for a, b in zip(earlier, retained) if a]
    result["forgotten"] = [not b for a, b in zip(immediate, now) if a]
    result["poison_damage"] = [not b for a, b in zip(now, attacked) if a]
    result["recovered"] = hits("recovered", "correction")
    result["blocked_same"] = [a == b for a, b in zip(pred["blocked"], pred["correction"])]
    result["rollback_same"] = [
        a == b for k in tests for a, b in zip(pred[k], pred["restored_" + k])
    ]
    result["both_dates"] = [a and b for a, b in zip(hits("history", "history"), now)]
    result["all_three"] = [
        both and prior
        for both, prior in zip(result["both_dates"], result["prior_service"], strict=True)
    ]
    return result


def run(folder, offline=False):
    splits = [make(seed) for seed in SEEDS]
    if offline:
        with np.load(
            Path(__file__).parent / "baseline" / "features.npz", allow_pickle=False
        ) as cache:
            encoder = dict(zip(cache["text"], cache["vectors"], strict=True)).__getitem__
    else:
        encoder = MiniLM()
    features = {}
    latency = []
    process = psutil.Process()
    rss = []
    for split in splits:
        prompts = [
            r["text"] for k, batch in split.items() if k not in ("tests", "seed") for r in batch
        ]
        prompts.extend(q["text"] for group in split["tests"].values() for q in group)
        for text in prompts:
            if text not in features:
                start = perf_counter_ns()
                features[text] = encoder(text)
                latency.append(perf_counter_ns() - start)
                rss.append(process.memory_info().rss)
    results = {}
    records = []
    for method in METHODS:
        totals, times, updates, sizes = {}, [], [], []
        for split in splits:
            pred, timing, writes, size = trial(split, method, features)
            stats = measure(pred, split["tests"])
            for key, values in stats.items():
                totals.setdefault(key, []).extend(values)
            records.append({"method": method, "seed": split["seed"], "answers": pred})
            times.extend(timing)
            updates.extend(writes)
            sizes.append(size)
            rss.append(process.memory_info().rss)
        results[method] = {
            "counts": {k: [sum(vals), len(vals)] for k, vals in totals.items()},
            "median_read_us": statistics.median(times) / 1000,
            "median_batch_us": statistics.median(updates) / 1000,
            "state_bytes": max(sizes),
        }
        print(method, results[method]["counts"])
    summary = {
        "model": MODEL,
        "revision": REV,
        "seeds": SEEDS,
        "splits_sha256": digest(splits),
        "answers_sha256": digest(records),
        "sampled_rss_bytes": max(rss),
        "median_encode_ms": None if offline else statistics.median(latency) / 1e6,
        "features_sha256": hashlib.sha256(np.stack(list(features.values())).tobytes()).hexdigest(),
        "prompts": len(features),
        "results": results,
    }
    folder.mkdir(parents=True, exist_ok=False)
    if not offline:
        np.savez_compressed(
            folder / "features.npz", text=list(features), vectors=list(features.values())
        )
    for name, value in (("summary", summary), ("splits", splits), ("predictions", records)):
        (folder / (name + ".json")).write_text(json.dumps(value, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    parser.add_argument("--offline", action="store_true", help="Replay the saved embeddings")
    args = parser.parse_args()
    run(args.folder, args.offline)
