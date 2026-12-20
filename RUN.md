# Temporal Memory Core — local guide

[Back to the project](README.md)

## Run the two-clock example

With Git and Python 3.10 or newer, run these in a terminal. The example uses only the standard library.

```sh
git clone https://github.com/Niyam-Paneru/temporal-memory-core.git
cd temporal-memory-core/src
python -m temporal_memory.demo
```

![The same question about February 5 returns no match using what was known then, and the Riverside address using what was known by February 20.](docs/two-clocks.svg)

The first lookup returns `no match`. Advance only the knowledge date to February 20 and the [same example](src/temporal_memory/demo.py) returns `office address: riverside building`. Getting it right with next week’s information would make for a very suspicious historian.

## Which memories qualify?

The library filters on permitted use, active status, validity and knowledge dates before it ranks candidates. An eligible correction can supersede an older record. Ranking counts shared word tokens, breaks ties by ID and returns an empty list for zero overlap.

Supply timezone-aware query dates, unique record IDs, permissions and correction links. The app owns identity and storage. [Exact date boundaries](docs/eligibility-table.md) · [Filter code](src/temporal_memory/filters.py) · [Ranking](src/temporal_memory/ranking.py) · [Verification](docs/verification.md)

<details>
<summary>Set up a development environment and run the tests</summary>

From the repository root, run `python -m venv .venv`.

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

**macOS or Linux**

```sh
.venv/bin/python -m pip install -e .
.venv/bin/python -m unittest discover -s tests
```

</details>

## Search in Nepali

From the `src` directory, start Python and paste this example.

```python
from datetime import datetime, timezone
from temporal_memory import Memory, retrieve

day = datetime(2026, 2, 5, tzinfo=timezone.utc)
rows = [Memory("country", "नेपाल", "2026-02-01T00:00:00Z")]
print([row.id for row in retrieve("नेपाल", rows, at=day, known_at=day)])
```

Expected output is `['country']`. The tokenizer applies Unicode NFKC normalization and case folding. It keeps combining marks attached to letters and numbers. It splits on delimiters and does not perform language-specific segmentation for text such as Chinese or Thai.


## Install as a library

From the repository root in your virtual environment:

```sh
python -m pip install .
python -m temporal_memory.demo
```

No model, GPU or third-party runtime package is needed. This installs the
checked-out version, not a published PyPI release.

## Compare repeated searches

Once installed, run the synthetic [snapshot benchmark](docs/benchmark.md).
The same tests used by direct retrieval also serve as the comparison baseline
for the new index.
