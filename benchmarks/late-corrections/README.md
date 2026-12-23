# The correction arrived on day 12

A depot changed bays on day 6. The desk learned about it on day 12. Ask for the day 10 assignment twice, first with the day 10 log and then with the day 15 log. Finally, use the day 15 log to look up day 5. The three answers should be old, new, old.

Across five synthetic logs, 40 depots and two phrasings give 80 triples. Each accuracy column is out of 80. The last column counts correct answers lost to a bad update from the desk.

| Reader | All three | Corrected | Unchanged | New depot | New sorting task | Lost |
|---|---:|---:|---:|---:|---:|---:|
| Frozen head | 0 | 5 | 61 | 12 | 19 | 0/5 |
| Retrieval | 64 | 67 | 70 | 65 | 80 | 65/67 |
| Explicit log | 80 | 80 | 80 | 80 | 80 | 80/80 |
| Fast weights | 0 | 7 | 43 | 11 | 20 | 5/7 |
| Test-time fit | 64 | 67 | 70 | 65 | 80 | 65/67 |
| Retrieval without dates | 0 | 62 | 70 | 65 | 80 | 58/62 |

With date filtering, retrieval kept 68 of 77 previously correct unchanged answers. Two other answers improved. The source check blocked visitor edits for every reader. Replaying the journal without the bad desk update restored all 2,880 pre-error predictions, including mistakes.

## Reproduce

Start in `benchmarks/late-corrections` with Python 3.12. Run `python -m pip install -r requirements.txt`, then `python -m unittest` and `python run.py repeat --offline`. This replays all six readers from 96 saved embeddings. Compare the three SHA-256 fields in [summary.json](baseline/summary.json) with the new summary.

To regenerate the embeddings, run `python run.py fresh` on an AVX2 CPU. It downloads a hash-checked [MiniLM encoder](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/tree/1110a243fdf4706b3f48f1d95db1a4f5529b4d41) (Apache-2.0). Median encoding took 66.9 ms here. Sampled process memory peaked at 118 MiB. The summary separates cached reads and batch updates. State bytes count serialized records or edit arrays, excluding shared features, the common head and Python overhead.

## What the scores measure

The frozen ridge head sees the initial notices. Fast weights keep eight rank-one edits. Neither head has a clock, so neither can answer all three identical prompts correctly. Retrieval uses cosine similarity and breaks ties by recency. Test-time fitting takes three gradient steps on one retrieved example and discards the fitted head. The explicit log benefits from exact, case-sensitive names. Dates and source identity are trusted metadata.

The [questions](baseline/splits.json) use held-out wording for familiar names. Sorting tests new label associations with known materials. [Predictions](baseline/predictions.json) use blue, gold, green and red as 0–3. To try another encoder, replace MiniLM with any callable returning a unit vector.

[Hanzo #7](https://github.com/hanzoai/research/issues/7) · [Apache-2.0](LICENSE) · Built with OpenAI Codex.
