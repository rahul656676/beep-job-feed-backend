# Job feed - backend track

A corrected fresher job feed and Flask search API over the supplied 325 fictional posts.
The original tests and source JSON are unchanged. See [NOTES.md](NOTES.md) for the
ten-line change summary and [AI_USAGE.md](AI_USAGE.md) for AI assistance disclosure.

## Install and test

Requires Python 3.10 or later. From the repository directory:

```sh
python -m venv .venv
```

Activate it with `.venv\Scripts\Activate.ps1` on Windows PowerShell, or
`source .venv/bin/activate` on macOS/Linux, then:

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

Validation: 40 tests pass, including the three unchanged starter tests. A real
local HTTP smoke check verified `/health`, `/jobs?city=Pune&q=analyst` and
`/jobs?fresher_only=false`. The cleaned sample contains 176 fresher posts and
231 posts across all experience levels.
The suite also passes in a fresh virtual environment with Flask 3.1.3 and
pytest 9.2.0; `pip check` reports no broken requirements.

## Run locally

```sh
python -m jobfeed.api
```

Open <http://127.0.0.1:8000/jobs?city=Pune&q=analyst>.
The local development server binds to loopback and runs without debug mode.

## HTTP API

`GET /jobs` returns a JSON array sorted by `posted_on`, newest first.
Dates in the supplied data use ISO `YYYY-MM-DD` format. Each item retains the
source fields (`id`, `company`, `title`, `experience`, `posted_on`, `url`) with a
canonical `city`. No matches returns `[]` with HTTP 200.

| Parameter | Default | Behavior |
| --- | --- | --- |
| `city` | All cities | Exact match after case, whitespace and alias normalization |
| `q` | All titles | Case-insensitive substring of the job title |
| `fresher_only` | `true` | Accepts `true`, `false`, `1`, `0`, ignoring case |

Examples:

```text
/jobs
/jobs?city=Pune&q=analyst
/jobs?city=Bangalore
/jobs?fresher_only=false&q=developer
```

Blank city/title filters match all records. An invalid `fresher_only` value returns
HTTP 400 with a JSON `error`. Unknown paths and unsupported methods also return
JSON errors. `GET /health` returns `{"status":"ok"}`.

## Search and cleanup rules

```python
from jobfeed.feed import load, search

jobs = search(load(), city="Pune", role_contains="analyst", fresher_only=True)
```

- Freshers are posts accepting zero or one years. Fresher/intern labels accept zero;
  ranges use their smallest number. Unknown experience is excluded by default.
- City aliases: Bangalore -> Bengaluru, Gurgaon -> Gurugram, Delhi -> New Delhi,
  Navi Mumbai -> Mumbai. Case and whitespace are normalized.
- Duplicate identity is company + title + canonical city, ignoring case and outer
  whitespace. URLs are not identity keys, so tracking parameters cannot split duplicates.
- The first eligible duplicate is retained. Freshers are filtered before deduplication;
  `fresher_only=False` deduplicates across all experience levels.
- Date ties preserve input order. Functions do not modify source records.
- `load()` resolves the bundled data from the package location, independent of the
  working directory; `load(path)` accepts an explicit JSON file.

## Production deployment

No public API deployment has been made. For a Linux Python host, install
`requirements.txt`, set its `PORT` environment variable, and use the included
`Procfile`, or run:

```sh
gunicorn 'jobfeed.api:create_app()' --bind 0.0.0.0:$PORT --access-logfile -
```

Use `/health` as the health-check path. The bundled dataset is read-only and loaded
once per app process. This is the backend track; no frontend is required.
