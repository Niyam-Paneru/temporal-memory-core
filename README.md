# Temporal Memory Core

The office moved on **February 1**. The assistant learned the new address on **February 10**. What should it have told you on **February 5**?

This Python library retrieves facts using two dates. One says when a fact was true. The other says when the assistant could have known it.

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
