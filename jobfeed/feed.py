"""Load, clean and search the fictional job feed without mutating input data."""
import json
from pathlib import Path
import re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.json"


def load(path=None):
    """Load UTF-8 JSON; bundled data works from any working directory."""
    with open(DATA_PATH if path is None else path, encoding="utf-8") as f:
        return json.load(f)

def normalize_city(city):
    c = " ".join(city.split()).casefold()
    return CITY_ALIASES.get(c, c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.casefold()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(map(int, nums)) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def dedupe(jobs):
    """Keep the first company/title/canonical-city match, ignoring URL tracking."""
    seen, out = set(), []
    for j in jobs:
        k = (j["company"].strip().casefold(), j["title"].strip().casefold(),
             normalize_city(j["city"]).casefold())
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    # A senior variant must not hide an eligible post with the same duplicate key.
    eligible = (job for job in jobs if is_fresher(job))
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(eligible)]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Return cleaned jobs, newest first (posted_on uses ISO YYYY-MM-DD dates).

    City is an exact, alias-aware match; role_contains matches the job title.
    Both filters ignore case and surrounding whitespace. Empty filters match all.
    Duplicate ties retain the first input record; equal dates retain input order.
    """
    if fresher_only:
        result = fresher_feed(jobs)
    else:
        result = [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]
    if city and city.strip():
        wanted_city = normalize_city(city)
        result = [j for j in result if j["city"] == wanted_city]
    if role_contains and role_contains.strip():
        query = role_contains.strip().casefold()
        result = [j for j in result if query in j["title"].casefold()]
    return sorted(result, key=lambda j: j.get("posted_on", ""), reverse=True)
