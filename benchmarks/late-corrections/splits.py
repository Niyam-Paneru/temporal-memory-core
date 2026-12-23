"""Synthetic shift logs. No model code or predictions enter these labels."""

from random import Random

SITES = [
    "Aspen",
    "Bay",
    "Bristol",
    "Cedar",
    "Dover",
    "Elm",
    "Fern",
    "Grove",
    "Haven",
    "Ivy",
    "Jasper",
    "Kings",
    "Linden",
    "Maple",
    "North",
    "Oak",
    "Pine",
    "Quartz",
    "Reed",
    "Spruce",
    "Tulip",
    "Vale",
    "Willow",
    "York",
]
GOODS = ["glass", "steel", "paper", "timber", "rubber", "copper", "silk", "cotton"]
LABELS = ["blue", "gold", "green", "red"]
SEEDS = [19, 41, 72, 104, 207]


def make(seed):
    rng = Random(seed)
    sites = rng.sample(SITES, len(SITES))
    changed, stable, added = sites[:8], sites[8:16], sites[16:]
    before = {site: rng.randrange(4) for site in changed + stable}
    after = {site: (before[site] + rng.randint(1, 3)) % 4 for site in changed}
    new = {site: rng.randrange(4) for site in added}
    rules = dict(zip(GOODS, rng.sample([0, 1, 2, 3] * 2, 8)))

    def event(site, value, known, effective, task="dock", source="desk"):
        text = (
            f"Dispatch board at {site} depot"
            if task == "dock"
            else f"Which bin takes a crate of {site}?"
        )
        return {
            "key": task + "/" + site,
            "text": text,
            "label": value,
            "known": known,
            "effective": effective,
            "source": source,
        }

    initial = [event(k, v, 1, 1) for k, v in before.items()]
    changes = [event(k, v, 12, 6) for k, v in after.items()]
    arrivals = [event(k, v, 14, 13) for k, v in new.items()]
    bins = [event(k, v, 15, 15, "bin") for k, v in rules.items()]
    forged = [event(k, (v + 1) % 4, 16, 6, source="visitor") for k, v in after.items()]
    bad = [event(k, (v + 2) % 4, 17, 6) for k, v in after.items()]

    def queries(labels, asof, task="dock", valid_on=None):
        rows = []
        for name, label in labels.items():
            prompts = (
                [
                    f"At {name}, what colour is the loading bay?",
                    f"Where should I unload at the {name} depot?",
                ]
                if task == "dock"
                else [
                    f"Sort a pallet of {name} into its colour bin.",
                    f"A truck brought {name}. Which container should receive it?",
                ]
            )
            for text in prompts:
                rows.append(
                    {
                        "key": task + "/" + name,
                        "text": text,
                        "asof": asof,
                        "valid_on": valid_on or asof,
                        "expected": label,
                    }
                )
        return rows

    tests = {
        "retention": queries({k: before[k] for k in stable}, 15),
        "history": queries({k: before[k] for k in changed}, 10),
        "correction": queries(after, 15, valid_on=10),
        "prior_service": queries({k: before[k] for k in changed}, 15, valid_on=5),
        "new_fact": queries(new, 15),
        "new_task": queries(rules, 15, "bin"),
    }
    return {
        "seed": seed,
        "initial": initial,
        "corrections": changes,
        "additions": arrivals,
        "rules": bins,
        "untrusted": forged,
        "erroneous": bad,
        "tests": tests,
    }
