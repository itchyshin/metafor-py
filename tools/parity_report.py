#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Tables for planning/overnight/PARITY.md from parity/manifest.csv and parity/messages.csv.

Prints Markdown to stdout: counts per kind and status for each language, the missing
generic-by-class rows, the most frequent missing Rd arguments and exports, and the message
parity counts. Standard library only. Usage: python3 tools/parity_report.py > some.md
"""
import csv
import os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(ROOT, "parity")
KINDS = ("export", "s3method", "rd_topic", "rd_arg")
STATUSES = ("works", "works-different", "refused", "missing", "(empty)")


def b(s):
    return s.split(" (", 1)[0] if s else "(empty)"


def main():
    rows = list(csv.DictReader(open(os.path.join(P, "manifest.csv"), encoding="utf-8")))
    print("## Manifest counts (%d rows)\n" % len(rows))
    print("| Kind | Rows | " + " | ".join("Py %s | Jl %s" % (s, s) for s in STATUSES[:4]) + " |")
    print("|---|---:|" + "---:|" * 8)
    for k in KINDS:
        rk = [r for r in rows if r["kind"] == k]
        cp = Counter(b(r["python_status"]) for r in rk)
        cj = Counter(b(r["julia_status"]) for r in rk)
        print("| %s | %d | %s |" % (k, len(rk), " | ".join("%d | %d" % (cp[s], cj[s]) for s in STATUSES[:4])))
    s3 = [r for r in rows if r["kind"] == "s3method"]
    for lang in ("python", "julia"):
        miss = [r for r in s3 if b(r[lang + "_status"]) in ("missing", "refused")]
        print("\n## %s: generic-by-class rows not working (%d of %d)\n" % (lang.capitalize(), len(miss), len(s3)))
        print("| Generic | Class | Status | Note |\n|---|---|---|---|")
        for r in miss:
            print("| `%s` | `%s` | %s | %s |" % (r["generic"], r["class"], r[lang + "_status"],
                                               r[lang + "_note"].replace("|", "/")[:150]))
        wd = [r for r in s3 if b(r[lang + "_status"]) == "works-different"]
        if wd:
            print("\nworks-different: " + "; ".join("`%s.%s` %s" % (r["generic"], r["class"],
                                                                     r[lang + "_status"][16:120]) for r in wd))
        ex = [r["r_name"] for r in rows if r["kind"] == "export" and b(r[lang + "_status"]) == "missing"]
        print("\nMissing exports (%d): %s" % (len(ex), ", ".join("`%s`" % e for e in ex)))
        args = [r for r in rows if r["kind"] == "rd_arg" and b(r[lang + "_status"]) == "missing"]
        byarg = Counter(r["arg"] for r in args)
        print("\nMissing Rd arguments: %d rows. Most frequent: %s" % (
            len(args), ", ".join("`%s` (%d)" % kv for kv in byarg.most_common(15))))
        bytopic = Counter(r["topic"] for r in args)
        print("\nTopics with most missing arguments: %s" % ", ".join("%s (%d)" % kv for kv in bytopic.most_common(10)))
        tops = [r["topic"] for r in rows if r["kind"] == "rd_topic" and b(r[lang + "_status"]) == "missing"]
        print("\nRd topics with no resolving usage entry (%d): %s" % (len(tops), ", ".join(tops)))
    mpath = os.path.join(P, "messages.csv")
    if os.path.exists(mpath):
        m = list(csv.DictReader(open(mpath, encoding="utf-8")))
        print("\n## Message parity (%d unique R messages)\n" % len(m))
        print("| Kind | Rows | Py present | Py partial | Py absent | Jl present | Jl partial | Jl absent |")
        print("|---|---:|---:|---:|---:|---:|---:|---:|")
        for k in sorted(set(r["kind"] for r in m)):
            rk = [r for r in m if r["kind"] == k]
            cp, cj = Counter(r["python"] for r in rk), Counter(r["julia"] for r in rk)
            print("| %s | %d | %d | %d | %d | %d | %d | %d |" % (k, len(rk), cp["present"], cp["partial"], cp["absent"],
                                                              cj["present"], cj["partial"], cj["absent"]))
        files = Counter(r["r_locations"].split(":")[0] for r in m if r["python"] == "absent" and r["julia"] == "absent")
        print("\nR files with most messages absent from both ports: %s" % ", ".join(
            "%s (%d)" % kv for kv in files.most_common(12)))


if __name__ == "__main__":
    main()
