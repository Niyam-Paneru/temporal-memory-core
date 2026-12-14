# Memory eligibility table

| Known by query time? | Valid at world time? | Allowed use? | Active? | Eligible? |
|---:|---:|---:|---:|---:|
| no | any | any | any | no |
| yes | no | any | any | no |
| yes | yes | no | any | no |
| yes | yes | yes | no | no |
| yes | yes | yes | yes | yes |

A record must satisfy `learned_at <= known_at` and `valid_from <= at < valid_until`. A missing start defaults to the learning date. A missing end leaves the interval open. A malformed date excludes that record.

A correction must pass all four checks and have a strictly later learning time than its target. A backdated correction can qualify. Ties, self-references and links from older records have no effect. Ranking runs last.

A highly relevant row cannot “score its way back in” after failing eligibility.
