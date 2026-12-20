"""An in-memory lexical index for repeated queries at fixed query clocks."""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Iterable
from datetime import datetime

from .filters import active_memories
from .models import Memory
from .ranking import tokens
from .time import require_aware


class MemorySnapshot:
    """Index the eligible facts at one valid time, knowledge time and use.

    Construct a new snapshot when the corpus, either clock or the permitted
    use changes. IDs must be unique within the input. Like retrieve(), this
    class ranks by distinct shared words, then by ID, and abstains on no match.
    """

    def __init__(
        self,
        memories: Iterable[Memory],
        *,
        at: datetime,
        known_at: datetime,
        required_use: str = "retrieval",
    ) -> None:
        self._at = require_aware(at, name="at")
        self._known_at = require_aware(known_at, name="known_at")
        self._required_use = required_use

        records = list(memories)
        if len({memory.id for memory in records}) != len(records):
            raise ValueError("memory_ids_must_be_unique")
        eligible_rows = active_memories(
            records,
            at=self._at,
            known_at=self._known_at,
            required_use=required_use,
        )
        self._rows = {memory.id: memory for memory in eligible_rows}

        postings: dict[str, list[str]] = defaultdict(list)
        for memory in eligible_rows:
            for word in tokens(memory.text):
                postings[word].append(memory.id)
        self._postings = {word: tuple(ids) for word, ids in postings.items()}

    @property
    def at(self) -> datetime:
        """The fixed valid-time cutoff, normalized to UTC."""
        return self._at

    @property
    def known_at(self) -> datetime:
        """The fixed knowledge-time cutoff, normalized to UTC."""
        return self._known_at

    @property
    def required_use(self) -> str:
        """The requested use for which records were filtered."""
        return self._required_use

    def retrieve(self, query: str, *, top_k: int = 5) -> list[Memory]:
        """Return up to top_k relevant, eligible memories."""
        if top_k < 1:
            return []

        scores: Counter[str] = Counter()
        for word in tokens(query):
            scores.update(self._postings.get(word, ()))
        ranked = sorted(scores, key=lambda memory_id: (-scores[memory_id], memory_id))
        return [self._rows[memory_id] for memory_id in ranked[:top_k]]
