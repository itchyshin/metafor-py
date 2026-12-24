#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Warning and message parity (Rose guard 6, ROSE-GAPS.md section 4).

Extracts every stop(), warning() and message() call, and every mstyle$warning / mstyle$verbose /
mstyle$message line that is not already inside one of those, from the pinned R metafor 5.3-4
source (R/*.r). For each call it takes the string literals (the fixed text around pasted values)
and looks for them in the Python sources (src/metafor/**/*.py) and the Julia sources
(Metafor.jl src/**/*.jl). R's TRUE/FALSE are looked for as True/False (Python) and true/false (Julia).

A message is
  present  every literal fragment of >= 3 word characters is found in that port's source
  partial  some fragments are found
  absent   none is found
Matching is on normalised text (lower case, one kind of quote, whitespace collapsed, string
concatenation across lines removed). It shows the text exists in the port, not that the port
raises it in the same situation; tests/crosslang/test_errors_py.py covers behaviour for 129 cases.

Usage: python3 tools/message_parity_check.py [--src PINNED] [--jl JULIA_REPO] [--out parity/messages.csv]
Exit status 0 always (a report, not a gate); use --fail-on-absent to make absent messages fail.
"""
import argparse
import csv
import os
import re
import sys
from collections import Counter, OrderedDict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from parity_manifest import PINNED  # noqa: E402

JL_REPO = "/Users/z3437171/metafor-work/Metafor.jl-m2"
CALL_RE = re.compile(r"(?<![\w.$])(stop|warning|message)\s*\(|mstyle\$(warning|verbose|message|stop)\s*\(")
STR_RE = re.compile(r'"((?:[^"\\]|\\.)*)"|\'((?:[^\'\\]|\\.)*)\'')


def strip_r_comments(line):
    out, q = [], None
    for i, c in enumerate(line):
        if q:
            out.append(c)
            if c == q and line[i - 1] != "\\":
                q = None
            continue
        if c in "\"'":
            q = c
        if c == "#":
            break
        out.append(c)
    return "".join(out)


def call_span(text, open_idx):
    depth, q, i = 0, None, open_idx
    while i < len(text):
        c = text[i]
        if q:
            if c == "\\":
                i += 2
                continue
            if c == q:
                q = None
        elif c in "\"'":
            q = c
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return i
        i += 1
    return len(text) - 1


def unescape(s):
    return s.replace('\\"', '"').replace("\\'", "'").replace("\\n", " ").replace("\\t", " ").replace("\\\\", "\\")


def extract(src):
    """[(kind, file, line, template, [fragments])]"""
    out = []
    rdir = os.path.join(src, "R")
    for fn in sorted(os.listdir(rdir)):
        if not fn.lower().endswith(".r"):
            continue
        raw = open(os.path.join(rdir, fn), encoding="utf-8", errors="replace").read()
        text = "\n".join(strip_r_comments(ln) for ln in raw.splitlines())
        covered = []
        for m in CALL_RE.finditer(text):
            start = m.start()
            if any(a <= start <= b for a, b in covered):
                continue  # mstyle$stop inside stop(), etc.
            end = call_span(text, m.end() - 1)
            kind = m.group(1) or ("mstyle$" + m.group(2))
            body = text[m.end():end]
            covered.append((start, end))
            frags = [unescape(a if a is not None else b) for a, b in STR_RE.findall(body)]
            frags = [f for f in frags if f.strip()]
            if not frags:
                continue
            pieces, last = [], 0
            for sm in STR_RE.finditer(body):
                if body[last:sm.start()].strip(" ,\n\t)(") and pieces:
                    pieces.append("…")
                pieces.append(unescape(sm.group(1) if sm.group(1) is not None else sm.group(2)))
                last = sm.end()
            template = re.sub(r"\s+", " ", "".join(pieces)).strip()
            line = text.count("\n", 0, start) + 1
            out.append((kind, fn, line, template, frags))
    return out


def norm(s):
    s = s.lower().replace('"', "'").replace("`", "'")
    return re.sub(r"\s+", " ", s)


def corpus(paths, ext, lang):
    chunks = []
    for base in paths:
        for dp, _, files in os.walk(base):
            if "__pycache__" in dp:
                continue
            for f in files:
                if f.endswith(ext) and not f.endswith(".bak"):
                    t = open(os.path.join(dp, f), encoding="utf-8", errors="replace").read()
                    # string concatenation across lines: "abc "\n   "def" (Python), "abc " *\n "def" (Julia)
                    t = re.sub(r"([\"'])\s*\\?\n\s*[fbr]?([\"'])", "", t) if lang == "py" else \
                        re.sub(r"\"\s*\*\s*\n?\s*\"", "", t)
                    t = t.replace('\\"', '"').replace("\\'", "'").replace("\\n", " ")
                    chunks.append(t)
    return norm("\n".join(chunks))


def lang_frag(f, lang):
    if lang == "py":
        return re.sub(r"\bTRUE\b", "True", re.sub(r"\bFALSE\b", "False", f))
    return re.sub(r"\bTRUE\b", "true", re.sub(r"\bFALSE\b", "false", f))


def status(frags, text, lang):
    keep = [f for f in frags if len(re.findall(r"\w", f)) >= 3]
    if not keep:
        return "trivial", 0, 0
    found = sum(1 for f in keep if norm(lang_frag(f, lang)).strip() in text)
    if found == len(keep):
        return "present", found, len(keep)
    return ("partial" if found else "absent"), found, len(keep)


def main():
    ap = argparse.ArgumentParser(description="R message parity report")
    ap.add_argument("--src", default=PINNED)
    ap.add_argument("--jl", default=JL_REPO)
    ap.add_argument("--out", default=os.path.join(ROOT, "parity", "messages.csv"))
    ap.add_argument("--fail-on-absent", action="store_true")
    a = ap.parse_args()
    calls = extract(a.src)
    py = corpus([os.path.join(ROOT, "src", "metafor")], ".py", "py")
    jl = corpus([os.path.join(a.jl, "src")], ".jl", "jl")
    uniq = OrderedDict()
    for kind, fn, line, tmpl, frags in calls:
        key = (kind.replace("mstyle$", ""), tmpl)
        if key not in uniq:
            uniq[key] = {"kind": kind, "template": tmpl, "frags": frags, "where": []}
        uniq[key]["where"].append("%s:%d" % (fn, line))
    rows = []
    for (_, tmpl), u in uniq.items():
        ps, pf, pn = status(u["frags"], py, "py")
        js, jf, jn = status(u["frags"], jl, "jl")
        rows.append({"kind": u["kind"], "message": tmpl[:300], "r_locations": " ".join(u["where"][:6]),
                     "n_r_calls": len(u["where"]), "python": ps, "python_fragments": "%d/%d" % (pf, pn),
                     "julia": js, "julia_fragments": "%d/%d" % (jf, jn)})
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    with open(a.out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("R calls extracted: %d; unique messages: %d" % (len(calls), len(rows)))
    for lang in ("python", "julia"):
        c = Counter(r[lang] for r in rows)
        print("%-7s present %d  partial %d  absent %d  trivial %d" % (lang, c["present"], c["partial"],
                                                                      c["absent"], c["trivial"]))
    byk = Counter((r["kind"], r["python"]) for r in rows)
    print("by kind (python):", dict(sorted(byk.items())))
    print("wrote", a.out)
    if a.fail_on_absent and any(r["python"] == "absent" or r["julia"] == "absent" for r in rows):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
