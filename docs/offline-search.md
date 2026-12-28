# Offline search and Corpora integration

Python 3.12 with SQLite FTS5 is qualified by CI. No external Python packages are needed.

## CLI
From the repository root:
```sh
python scripts/offline_search.py build build/search.db
python scripts/offline_search.py search build/search.db "שמע ישראל" --book Berakhot --phrase
```
Build refuses to overwrite an existing database. Rebuild into a new path after manifest changes.

## Python consumer
Add the pinned checkout's scripts directory to the consumer's module search path in an isolated process, or invoke the CLI as a subprocess and parse stdout JSON.
```python
from offline_search import build, search
build("build/search.db")
rows = search("build/search.db", "שמע ישראל", book="Berakhot", phrase=True)
```
Results contain book (catalog ID), daf (e.g. 2a), line (one-based), and body (original source markup). Default query is AND across normalized tokens; phrase mode matches consecutive tokens. Search is not morphological. Render body as untrusted text or sanitize markup.

## Corpora
Use a pinned Git submodule referencing a reviewed Steinsaltz commit. Keep the index outside tracked source data; build it locally from the pinned manifest. Do not duplicate source JSON in Corpora. Preserve attribution and noncommercial restrictions; do not treat excluded records as available. The CLI JSON boundary is preferred to avoid module name collisions. This is an integration contract, not evidence that Corpora has already been modified.

New indexes can represent both Bavli (book, daf, line, body) and Yerushalmi (book, chapter, halakhah, line, body) citations. Legacy Bavli indexes remain readable when their manifest digest matches. Consumers must not assume a daf field exists for every future source. The production build still admits only verified Bavli records; Yerushalmi insertion is exercised by synthetic tests, not enabled for external editions. Shekalim requires exact-edition rights, a verified source schema, and an independently validated daf mapping before publication.
