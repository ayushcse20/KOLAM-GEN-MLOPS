"""Run with: python test_kolam_education.py"""
from kolam_education import get_kolam_fact, FACTS
from simple_generator import TYPE_OPTIONS

assert set(FACTS) == set(TYPE_OPTIONS), (set(FACTS) ^ set(TYPE_OPTIONS))
for family in TYPE_OPTIONS:
    fact = get_kolam_fact(family)
    assert fact.name and fact.overview and fact.cultural_note and fact.fun_fact
    assert len(fact.sources) >= 1
    for label, url in fact.sources:
        assert label and url.startswith("https://")
try:
    get_kolam_fact("Unknown")
except ValueError:
    pass
else:
    raise AssertionError("Unknown type must be rejected")
print(f"All {len(TYPE_OPTIONS)} Kolam education cards passed.")
