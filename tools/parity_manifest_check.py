#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Checker for parity/manifest.csv (Rose guard 1).

Fails (exit 1) when
* any python_status or julia_status is empty,
* a status is outside the closed list: works | works-different (<reason>) | refused (<D-id>) | missing,
* the manifest is stale: its R rows differ from a fresh read of the pinned R source,
* (with --decisions FILE) a refused row cites a decision ID that FILE does not contain (guard 11).

Prints counts per kind and status. Standard library only.
Usage: python3 tools/parity_manifest_check.py [--manifest parity/manifest.csv] [--decisions DECISIONS.md]
"""
import argparse
import csv
import os
import re
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import parity_manifest as pm  # noqa: E402


def bucket(s):
    return s.split(" (", 1)[0] if s else "(empty)"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", default=os.path.join(ROOT, "parity", "manifest.csv"))
    ap.add_argument("--src", default=pm.PINNED)
    ap.add_argument("--decisions", default=None)
    ap.add_argument("--no-stale-check", action="store_true")
    a = ap.parse_args()
    with open(a.manifest, encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    errors = []
    for r in rows:
        for lang in ("python", "julia"):
            s = r[lang + "_status"]
            if not s:
                errors.append("%s %s %s: empty %s_status" % (r["row_id"], r["kind"], r["r_name"] or r["topic"], lang))
            elif not pm.STATUS_RE.match(s):
                errors.append("%s: %s_status not in the closed list: %r" % (r["row_id"], lang, s))
    if not a.no_stale_check and os.path.isdir(a.src):
        fresh, _ = pm.build_rows(a.src)
        key = lambda r: (r["kind"], r.get("r_name", ""), r.get("generic", ""), r.get("class", ""),  # noqa: E731
                         r.get("topic", ""), r.get("arg", ""))
        if [key(r) for r in fresh] != [key(r) for r in rows]:
            errors.append("manifest is stale: regenerate with tools/parity_manifest.py")
    if a.decisions:
        text = open(a.decisions, encoding="utf-8").read()
        for r in rows:
            for lang in ("python", "julia"):
                m = re.match(r"refused \((D-\d+)", r[lang + "_status"])
                if m and not re.search(r"\b%s\b" % re.escape(m.group(1)), text):
                    errors.append("%s: %s cites %s, not in %s" % (r["row_id"], lang, m.group(1), a.decisions))
    for lang in ("python", "julia"):
        c = Counter((r["kind"], bucket(r[lang + "_status"])) for r in rows)
        print(lang)
        for kind in ("export", "s3method", "rd_topic", "rd_arg"):
            parts = ["%s %d" % (s, n) for (k, s), n in sorted(c.items()) if k == kind]
            print("  %-9s %s" % (kind, ", ".join(parts)))
    if errors:
        print("\nFAIL: %d problem(s)" % len(errors))
        for e in errors[:40]:
            print("  " + e)
        if len(errors) > 40:
            print("  ... and %d more" % (len(errors) - 40))
        return 1
    print("\nOK: %d rows, every status filled from the closed list" % len(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
