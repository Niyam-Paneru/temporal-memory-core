"""Two fixed clocks and one synthetic fact: python -m temporal_memory.demo."""

from datetime import datetime, timezone

from . import Memory, retrieve


def main() -> None:
    memories = [
        Memory(
            id="office-move",
            text="office address: riverside building",
            valid_from="2026-02-01T00:00:00Z",
            learned_at="2026-02-10T00:00:00Z",
        )
    ]
    valid_time = datetime(2026, 2, 5, tzinfo=timezone.utc)

    for knowledge_day in (5, 20):
        matches = retrieve(
            "office address",
            memories,
            at=valid_time,
            known_at=datetime(2026, 2, knowledge_day, tzinfo=timezone.utc),
        )
        answer = matches[0].text if matches else "no match"
        print(f"Valid Feb 5, known by Feb {knowledge_day}: {answer}")

    known_now = datetime(2026, 2, 20, tzinfo=timezone.utc)
    for label, query, use in [
        ("Use not permitted", "office address", "marketing"),
        ("No lexical overlap", "favorite movie", "retrieval"),
    ]:
        matches = retrieve(
            query, memories, at=valid_time, known_at=known_now, required_use=use
        )
        print(f"{label}: {matches}")
    print("Synthetic fact and fixed UTC dates. No personal data or model calls.")


if __name__ == "__main__":
    main()
