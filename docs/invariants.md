# Invariants

1. **Knowledge time and valid time are different clocks.**
2. **A memory unknown at the requested knowledge time is invisible.**
3. **A memory invalid at the requested world time is invisible.**
4. **Use permission is checked before relevance.**
5. **Only an eligible record learned strictly later can suppress a referenced record.**
6. **Retired memories do not participate in retrieval.**
7. **No eligible relevant memory → abstain.**

Similarity is the last question, not the first.

The caller must supply unique IDs and valid supersession links. The filter compares knowledge times for the supplied links. It does not validate the whole graph.


A snapshot fixes these rules to one explicit pair of aware query clocks and
one required use. It applies all eligibility and correction rules before
indexing any records. The caller must rebuild it after corpus or scope changes.
