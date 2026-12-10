from copy import deepcopy

import pytest

from jobfeed.feed import dedupe, fresher_feed, load, min_years, normalize_city, search


def job(id="one", **changes):
    return dict({"id": id, "company": "Acme", "title": "Data Analyst",
                 "city": "Pune", "experience": "0-2 yrs",
                 "posted_on": "2026-11-20", "url": "https://example.com/one"}, **changes)


@pytest.mark.parametrize("value, expected", [
    (" BANGALORE ", "Bengaluru"), ("bengaluru", "Bengaluru"),
    ("GURGAON", "Gurugram"), ("Gurugram", "Gurugram"),
    ("Delhi", "New Delhi"), ("NEW DELHI", "New Delhi"),
    (" Navi   Mumbai ", "Mumbai"), ("Mumbai", "Mumbai"),
])
def test_city_canonicalization(value, expected):
    assert normalize_city(value) == expected


@pytest.mark.parametrize("value, expected", [
    ("FRESHERS welcome", 0), ("INTERNSHIP", 0), ("0 to 1 year", 0),
    ("1-3 years", 1), ("2+ years", 2), ("5+ years", 5), ("Not specified", None),
])
def test_experience_parsing(value, expected):
    assert min_years(value) == expected


def test_dedupe_canonical_city_and_preserves_first_record():
    first = job(city=" Bangalore ")
    duplicate = job("two", company=" ACME ", title="DATA ANALYST", city="Bengaluru",
                    url="https://example.com/one?utm_source=feed")
    other = job("three", city="Pune")
    assert dedupe([first, duplicate, other]) == [first, other]


def test_senior_duplicate_cannot_hide_fresher():
    senior = job("senior", experience="3-5 years")
    fresher = job("fresher", city="PUNE")
    assert [j["id"] for j in fresher_feed([senior, fresher])] == ["fresher"]


def test_search_combines_filters_normalizes_and_sorts_without_mutation():
    jobs = [job("old", company="First", city="PUNE"),
            job("new", posted_on="2026-11-30"),
            job("senior", company="Senior", experience="2+ years"),
            job("elsewhere", city="Mumbai"),
            job("other-role", title="Frontend Developer"),
            job("duplicate", title="DATA ANALYST", city="pune", posted_on="2026-11-30")]
    before = deepcopy(jobs)
    result = search(jobs, city=" pune ", role_contains=" ANALYST ")
    assert [j["id"] for j in result] == ["new", "old"]
    assert all(j["city"] == "Pune" for j in result)
    assert jobs == before
    result[0]["city"] = "changed"
    assert jobs == before


def test_search_all_experience_levels_and_stable_date_ties():
    jobs = [job("one"), job("two", company="Other", experience="5+ years")]
    assert [j["id"] for j in search(jobs, fresher_only=False)] == ["one", "two"]
    assert [j["id"] for j in search(jobs)] == ["one"]


def test_alias_filter_and_empty_filters():
    jobs = [job(city="Bangalore")]
    assert search(jobs, city="bengaluru") == search(jobs, city=" BANGALORE ")
    assert search(jobs, city=" ", role_contains=" ") == search(jobs)
    assert search(jobs, role_contains="unknown") == []
    assert search(jobs, city="unknown") == []
    assert search([]) == []


def test_load_works_outside_repository(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    assert len(load()) == 325


def test_full_dataset_invariants():
    result = search(load())
    assert result
    assert result == sorted(result, key=lambda j: j["posted_on"], reverse=True)
    assert all(min_years(j["experience"]) <= 1 for j in result)
    keys = [(j["company"].casefold(), j["title"].casefold(), j["city"]) for j in result]
    assert len(keys) == len(set(keys))
