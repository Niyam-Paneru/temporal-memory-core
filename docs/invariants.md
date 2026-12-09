# Invariants

1. **Knowledge time and valid time are different clocks.**
2. **A memory unknown at the requested knowledge time is invisible.**
3. **A memory invalid at the requested world time is invisible.**
4. **Use permission is checked before relevance.**
5. **Only an eligible record can suppress the IDs in its `supersedes` list.**
6. **Retired memories do not participate in retrieval.**
7. **No eligible relevant memory → abstain.**

Similarity is the last question, not the first.

The caller must supply unique IDs and valid supersession links. Eligibility filtering does not establish chronology or validate that graph.
