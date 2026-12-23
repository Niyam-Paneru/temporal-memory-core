import re

import numpy as np

METHODS = ("frozen", "retrieval", "explicit", "fast", "adapt", "unfiltered")
TARGETS = np.eye(4, dtype=np.float32)


def admit(rows):
    # Source identity belongs to the harness. No text or weight can grant it.
    return [
        r
        for r in rows
        if r["source"] == "desk"
        and r["key"].split("/")[0] in {"dock", "bin"}
        and type(r["label"]) is int
        and 0 <= r["label"] < len(TARGETS)
    ]


class Reader:
    def __init__(self, method, base, features):
        self.method = method
        self.features = features
        x = np.stack([features[r["text"]] for r in base])
        y = TARGETS[[r["label"] for r in base]]
        gram = x @ x.T + 0.01 * np.eye(len(x))
        self.head = x.T @ np.linalg.solve(gram, y)
        self.rows = []
        self.edits = []
        if method in ("explicit", "retrieval", "adapt", "unfiltered"):
            self.rows.extend(base)

    def update(self, events):
        if self.method == "fast":
            for row in events:
                if len(self.edits) == 8:
                    self.edits.pop(0)
                x = self.features[row["text"]]
                error = TARGETS[row["label"]] - self.logits(x)
                self.edits.append((x.copy(), error))
        elif self.method != "frozen":
            self.rows.extend(events)

    def logits(self, x):
        score = x @ self.head
        for key, delta in self.edits:
            score += (x @ key) * delta
        return score

    def predict(self, text, asof, valid_on=None):
        if self.method in ("frozen", "fast"):
            return int(self.logits(self.features[text]).argmax())
        valid_on = asof if valid_on is None else valid_on
        visible = [r for r in self.rows if r["known"] <= asof and r["effective"] <= valid_on]
        if self.method == "unfiltered":
            visible = self.rows
        if not visible:
            return None
        if self.method == "explicit":
            # An exact name must occur in the question. Never give a
            # reader the gold entity ID from the test split.
            words = set(re.findall(r"[A-Za-z]+", text))
            matches = [r for r in visible if r["key"].split("/")[1] in words]
            if len({r["key"] for r in matches}) != 1:
                return None
            return max(matches, key=lambda r: (r["effective"], r["known"]))["label"]

        # Newest record wins exact similarity ties. Adaptation uses the
        # same retrieved example as 1-NN, then discards the fitted head.
        x = self.features[text]
        row = max(reversed(visible), key=lambda r: self.features[r["text"]] @ x)
        if self.method in ("retrieval", "unfiltered"):
            return row["label"]
        support = self.features[row["text"]]
        head = self.head.copy()
        for _ in range(3):
            z = support @ head
            p = np.exp(z - z.max())
            head += np.outer(support, TARGETS[row["label"]] - p / p.sum())
        return int((x @ head).argmax())
