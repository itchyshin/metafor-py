"""ONE status policy for the whole site (reference pages, index, Verification, Compared with R, Examples).

Every badge is derived here from the same kind of record:  (R cases, passes, tolerance, gaps listed, reasons the counts do not agree).
Nothing in this file is typed per page.  gen.py holds the records; extra_pages.py holds the Compared-with-R entries; both call weakest()
so that one function never carries two different labels on different pages (check.py repeats the comparison on the built HTML).
"""
from __future__ import annotations

# strength order: higher is stronger
ORDER = {"measured": 3, "gaps": 2, "recorded": 1, "nv": 0}
DISPLAY = {"measured": "Measured",
           "gaps": "Measured with gaps",
           "recorded": "Recorded as matching R (details below)",
           "nv": "NOT VERIFIED against R"}
CSS = {"measured": "ok", "gaps": "partial", "recorded": "partial", "nv": "nv"}
GLOSS = {
    "measured": "The record gives a tolerance, a number of R cases, a pass count that does not exceed the case count, and lists no gaps.",
    "gaps": "The record gives case counts that agree with each other, but it lists cases that did not match, options that are not implemented, or parts that were not checked.",
    "recorded": "The record says the results matched R, but it lacks a tolerance or a usable case count, or its counts do not agree with each other. Read the details; this is weaker than Measured.",
    "nv": "No comparison with R is recorded for this one. Treat its results as unchecked; this does not mean it is wrong.",
}
# the one standard sentence for counts that disagree
NOT_RECONCILED = "Counts not reconciled"


def weakest(labels):
    labels = list(labels)
    return min(labels, key=lambda k: ORDER[k]) if labels else "nv"


def not_reconciled_sentence(detail: str) -> str:
    return f"{NOT_RECONCILED}: {detail}. These numbers are not a match count."


def policy(cases, passes, tol, gaps, unrec=None):
    """Return (label key, reasons).  cases/passes are ints or None; tol is a string or None; gaps is a bool;
    unrec is a ready detail string when the reports disagree in a way the numbers alone do not show."""
    reasons = []
    bad_counts = False
    if cases is None:
        reasons.append("the total number of R cases is not stated")
        bad_counts = True
    if passes is None:
        reasons.append("no pass count is stated")
        bad_counts = True
    if cases is not None and passes is not None and passes > cases and not unrec:
        reasons.append(not_reconciled_sentence(f"{passes} passes are recorded against {cases} R cases"))
    if cases is not None and passes is not None and passes > cases:
        bad_counts = True
    if unrec:
        reasons.append(not_reconciled_sentence(unrec))
        bad_counts = True
    if tol is None:
        reasons.append("no tolerance is recorded")
    if gaps:
        reasons.append("the record lists gaps (see the gap line)")
    if bad_counts:
        return "recorded", reasons
    if gaps:
        return "gaps", reasons
    if tol is None:
        return "recorded", reasons
    return "measured", reasons
