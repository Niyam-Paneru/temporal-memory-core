# Decisions

## Two clocks, not one timestamp

`learned_at` answers “when did the system know this?” while `valid_from` / `valid_until` answer “when was this true?”

Collapsing them creates historical leakage.

## Permission before similarity

A memory that is not allowed for retrieval never reaches the ranker. A very relevant forbidden memory is still forbidden.

## Supersession is conditional on eligibility

A superseding record only hides its referenced IDs when that record itself is eligible at the requested time. Otherwise future knowledge would rewrite the past. The caller supplies those links. A correction has to be learned strictly later than the fact it replaces. Two timestamps that represent the same instant count as a tie, even with different UTC offsets.

## Abstention is normal

No lexical overlap returns no result. Retrieval is not required to manufacture a candidate just so the UI has something to show.

> Memory should be helpful, not haunted.
