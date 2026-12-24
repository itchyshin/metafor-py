#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Parity manifest generated from R, not from our code (Rose guard 1, ROSE-GAPS.md section 4).

Reads the pinned R metafor 5.3-4 source (NAMESPACE, R/*.r, man/*.Rd) and writes
``parity/manifest.csv``: one row per export, per S3method(generic, class), per Rd topic and per
Rd argument. ``python_status`` and ``julia_status`` take values from the closed list

    works | works-different (<reason>) | refused (<decision ID>) | missing

They are filled from probes of the live packages, never from our own export lists:

* ``parity/probe_py_names.tsv``, ``parity/probe_py_smoke.tsv``  (tools/parity_probe_py.py)
* ``parity/probe_jl_names.tsv``, ``parity/probe_jl_smoke.tsv``  (Julia test/parity/parity_probe.jl)
* ``parity/r_smoke.tsv``  (tools/parity_smoke_r.R: what R itself does for each S3 row)

Usage
    python3 tools/parity_manifest.py names      # write parity/port_names.txt for the probes
    python3 tools/parity_manifest.py            # merge the probes into parity/manifest.csv

Standard library only. ``--src DIR`` overrides the pinned source directory.
"""
import argparse
import csv
import os
import re
import sys
from collections import OrderedDict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARITY = os.path.join(ROOT, "parity")
PINNED = ("/private/tmp/claude-503/-Users-z3437171--claude-spares-spare-wRsNKE/"
          "890d0f3e-7962-4f8a-92c7-e3a9b7d4511d/scratchpad/pinned/x/"
          "metafor-0031b3ea9d76a38fde69961af957a3fe16f40c1a")
STATUS_RE = re.compile(r"^(works|missing|works-different \(.+\)|refused \(D-\d+[^)]*\))$")
COLUMNS = ["row_id", "kind", "r_name", "generic", "class", "topic", "arg", "r_outcome",
           "python_status", "python_note", "julia_status", "julia_note"]


# ---------------------------------------------------------------------------------------------
# R source
# ---------------------------------------------------------------------------------------------
def read_namespace(src):
    lines = open(os.path.join(src, "NAMESPACE"), encoding="utf-8").read().splitlines()
    s3, explicit, patterns = [], [], []
    for ln in lines:
        m = re.match(r'^S3method\(\s*"?([^",]+?)"?\s*,\s*([^)\s]+)\s*\)', ln)
        if m:
            s3.append((m.group(1), m.group(2)))
            continue
        m = re.match(r'^export\((.+)\)', ln)
        if m:
            explicit += [x.strip().strip('"') for x in m.group(1).split(",")]
            continue
        m = re.match(r'^exportPattern\("(.+)"\)', ln)
        if m:
            patterns.append(m.group(1).replace("\\\\", "\\"))
    return s3, explicit, patterns


RLIB = "/Users/z3437171/metafor-work/Rlib-5.3-4"


def read_exports(src, explicit, patterns):
    """Exported names. Asked from R itself (getNamespaceExports of the pinned 5.3-4 library) when
    Rscript is available; otherwise top-level objects in R/*.r (column 0) matching exportPattern."""
    import shutil
    import subprocess
    if shutil.which("Rscript") and os.path.isdir(RLIB):
        code = ('.libPaths(c("%s", .libPaths())); stopifnot(packageVersion("metafor") == "5.3.4"); '
                'cat(getNamespaceExports("metafor"), sep="\\n")' % RLIB)
        out = subprocess.run(["Rscript", "-e", code], capture_output=True, text=True, check=True).stdout
        return sorted(set(out.split()), key=str.lower)
    print("Rscript or the pinned library is unavailable; exports parsed from R/*.r", file=sys.stderr)
    names = set(explicit)
    top = re.compile(r'^(?:`([^`]+)`|"([^"]+)"|([A-Za-z.][A-Za-z0-9._]*))\s*(?:<-|=)')
    for fn in sorted(os.listdir(os.path.join(src, "R"))):
        if not fn.lower().endswith(".r"):
            continue
        for ln in open(os.path.join(src, "R", fn), encoding="utf-8", errors="replace"):
            m = top.match(ln)
            if m:
                n = m.group(1) or m.group(2) or m.group(3)
                if any(re.search(p, n) for p in patterns):
                    names.add(n)
    return sorted(names, key=str.lower)


def _braced(text, start):
    """Contents of the balanced {...} group that opens at text[start] == '{'."""
    assert text[start] == "{"
    depth, i = 0, start
    while i < len(text):
        c = text[i]
        if c == "\\" and i + 1 < len(text) and text[i + 1] in "{}%\\":
            i += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return text[start + 1:i], i + 1
        i += 1
    raise ValueError("unbalanced braces")


def _sections(text, macro):
    out, pos = [], 0
    pat = re.compile(r"\\" + macro + r"\s*\{")
    while True:
        m = pat.search(text, pos)
        if not m:
            return out
        body, pos = _braced(text, m.end() - 1)
        out.append(body)


def _strip_comments(text):
    return "\n".join(re.sub(r"(?<!\\)%.*$", "", ln) for ln in text.splitlines())


def _split_top(s, sep=","):
    parts, depth, cur, q = [], 0, [], None
    for c in s:
        if q:
            cur.append(c)
            if c == q:
                q = None
            continue
        if c in "\"'":
            q = c
        elif c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        if c == sep and depth == 0:
            parts.append("".join(cur))
            cur = []
        else:
            cur.append(c)
    parts.append("".join(cur))
    return [p.strip() for p in parts if p.strip()]


def parse_usage(usage):
    """[(r_function_name, [formal names])] from an Rd \\usage block."""
    u = _strip_comments(usage)
    u = re.sub(r"\\(?:S3)?method\{([^}]*)\}\{([^}]*)\}", lambda m: m.group(1) + "." + m.group(2), u)
    u = u.replace("\\dots", "...").replace("\\ldots", "...").replace("\\%", "%")
    out, i = [], 0
    name_re = re.compile(r"(?:^|(?<=[\s;]))([A-Za-z.][\w.]*|[\[$][^\s(]*)\s*\(")
    while True:
        m = name_re.search(u, i)
        if not m:
            return out
        j, depth = m.end() - 1, 0
        for k in range(j, len(u)):
            if u[k] == "(":
                depth += 1
            elif u[k] == ")":
                depth -= 1
                if depth == 0:
                    break
        inner = u[j + 1:k]
        formals = [re.split(r"\s*=", a, maxsplit=1)[0].strip() for a in _split_top(inner)]
        fname = m.group(1)
        if re.match(r"\s*<-", u[k + 1:]):  # replacement function, e.g. \method{$}{escalc}(x, name) <- value
            fname = re.sub(r"^([^.]+)", r"\1<-", fname) if fname[0] in "[$" else fname + "<-"
        out.append((fname, formals))
        i = k + 1


def read_rd(src):
    topics = []
    mandir = os.path.join(src, "man")
    for fn in sorted(os.listdir(mandir)):
        if not fn.endswith(".Rd"):
            continue
        text = open(os.path.join(mandir, fn), encoding="utf-8", errors="replace").read()
        name = (_sections(text, "name") or [fn[:-3]])[0].strip()
        keywords = [k.strip() for k in _sections(text, "keyword")]
        usage = parse_usage(_sections(text, "usage")[0]) if _sections(text, "usage") else []
        args = []
        for block in _sections(text, "arguments"):
            pos = 0
            while True:
                m = re.compile(r"\\item\s*\{").search(block, pos)
                if not m:
                    break
                label, pos = _braced(block, m.end() - 1)
                if pos < len(block) and block[pos] == "{":
                    _, pos = _braced(block, pos)
                for a in label.split(","):
                    a = a.strip().replace("\\dots", "...").replace("\\ldots", "...")
                    a = re.sub(r"\\code\{([^}]*)\}", r"\1", a)
                    if a:
                        args.append(a)
        topics.append({"topic": name, "file": fn, "usage": usage, "args": list(OrderedDict.fromkeys(args)),
                       "internal": "internal" in keywords})
    return topics


# ---------------------------------------------------------------------------------------------
# R name -> port names
# ---------------------------------------------------------------------------------------------
def port_name(r):
    return r.replace(".", "_")


def candidates(rfun, s3set):
    """Port function names that could implement R function rfun, most specific first."""
    for g, c in s3set:
        if rfun == g + "." + c:
            parts = c.split(".")
            cands = [port_name(g) + "_" + port_name(".".join(parts[:i])) for i in range(len(parts), 0, -1)]
            return [x for x in cands + [port_name(g)] if not x.startswith(("[", "$"))]
    return [port_name(rfun)]


def build_rows(src):
    s3, explicit, patterns = read_namespace(src)
    s3set = set(s3)
    exports = read_exports(src, explicit, patterns)
    topics = read_rd(src)
    rows = []
    for n in exports:
        rows.append({"kind": "export", "r_name": n})
    for g, c in s3:
        rows.append({"kind": "s3method", "r_name": g + "." + c, "generic": g, "class": c})
    for t in topics:
        rows.append({"kind": "rd_topic", "r_name": t["topic"], "topic": t["topic"], "_t": t})
    for t in topics:
        for a in t["args"]:
            fns = [f for f, formals in t["usage"] if a in formals] or [f for f, _ in t["usage"]]
            rows.append({"kind": "rd_arg", "r_name": "|".join(fns), "topic": t["topic"], "arg": a, "_t": t,
                         "_fns": fns})
    for i, r in enumerate(rows, 1):
        r["row_id"] = "%04d" % i
    return rows, s3set


def all_port_names(rows, s3set):
    names = set()
    for r in rows:
        if r["kind"] == "export":
            names.update(candidates(r["r_name"], s3set))
        elif r["kind"] == "s3method":
            names.update(candidates(r["r_name"], s3set))
        elif r["kind"] == "rd_topic":
            for f, _ in r["_t"]["usage"]:
                names.update(candidates(f, s3set))
    return sorted(n for n in names if re.match(r"^[A-Za-z_][\w]*$", n))


# ---------------------------------------------------------------------------------------------
# probes -> statuses
# ---------------------------------------------------------------------------------------------
def read_tsv(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as fh:
        return list(csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE))


def load_lang(lang):
    names = read_tsv(os.path.join(PARITY, "probe_%s_names.tsv" % lang))
    smoke = read_tsv(os.path.join(PARITY, "probe_%s_smoke.tsv" % lang))
    if names is None or smoke is None:
        return None
    nm = {}
    for r in names:
        nm[r["name"]] = {"exists": r["exists"] == "yes", "args": set(filter(None, (r.get("args") or "").split(","))),
                         "varkw": r.get("varkw") == "yes",
                         "internal": set(filter(None, (r.get("internal_args") or "").split(",")))}
    sm = {(r["generic"], r["class"]): r for r in smoke}
    return nm, sm


def clean(s):
    return re.sub(r"[()\t\r\n]+", " ", s or "").strip()[:160]


def s3_status(r, smoke, rsm):
    key = (r["generic"], r["class"])
    p = smoke.get(key)
    rr = rsm.get(key, {})
    # R oracle unavailable (a Suggests package is not installed in the pinned library): expect success.
    r_env = "Please install" in (rr.get("r_message") or "")
    r_ok = rr.get("r_outcome", "ok") == "ok" or r_env
    if p is None:
        return "missing", "no probe result"
    other = p.get("other_names", "")
    alt = ("; port has %s" % other.replace(";", ", ")) if other else ""
    if p["outcome"] == "ok":
        if not r_ok:
            return ("works-different (port returns a result where R stops: %s)" % clean(rr.get("r_message")), "")
        if p.get("print_ok") == "no":
            if r["generic"] == "print":
                return "missing", "print through the user path fails: " + clean(p.get("print_note"))
            return ("works-different (call works but the result does not print R-style: %s)"
                    % clean(p.get("print_note")), "")
        return "works", ""
    if p.get("decision"):
        return "refused (%s)" % p["decision"], clean(p.get("error"))
    if not r_ok:
        return "works", "R stops too: " + clean(rr.get("r_message"))
    return "missing", "%s: %s%s" % (p.get("error_type", ""), clean(p.get("error")), alt)


def s3_works(st):
    return st == "works" or st.startswith("works-different")


def name_status(names, cands):
    hit = [c for c in cands if names.get(c, {}).get("exists")]
    return hit


def arg_variants(a):
    v = port_name(a)
    return [a, v, v + "_", v.lower()]


def fill(rows, s3set, lang, probe, rsm):
    names, smoke = probe
    s3_by_rname = {}
    for r in rows:
        if r["kind"] == "s3method":
            st, note = s3_status(r, smoke, rsm)
            r[lang + "_status"], r[lang + "_note"] = st, note
            s3_by_rname[r["r_name"]] = (st, r["generic"])
    for r in rows:
        k = r["kind"]
        if k == "s3method":
            continue
        if k == "export":
            n = r["r_name"]
            direct = port_name(n)
            if names.get(direct, {}).get("exists"):
                r[lang + "_status"], r[lang + "_note"] = "works", "public name %s exists (presence only)" % direct
            elif n in s3_by_rname:
                st, g = s3_by_rname[n]
                if st == "works" or st.startswith("works-different"):
                    r[lang + "_status"] = "works-different (no %s; reached through the generic %s)" % (direct, port_name(g))
                    r[lang + "_note"] = ""
                else:
                    r[lang + "_status"], r[lang + "_note"] = st, "S3 row status; no public %s" % direct
            else:
                r[lang + "_status"], r[lang + "_note"] = "missing", "no public %s" % direct
        elif k == "rd_topic":
            usage = r["_t"]["usage"]
            if not usage:
                r[lang + "_status"] = "works-different (documentation-only topic: no usage section)"
                r[lang + "_note"] = ""
                continue
            ok = [f for f, _ in usage if name_status(names, candidates(f, s3set))
                  or s3_works(s3_by_rname.get(f, ("missing", ""))[0])]
            miss = [f for f, _ in usage if f not in ok]
            if not miss:
                r[lang + "_status"], r[lang + "_note"] = "works", "all %d usage entries resolve (presence)" % len(ok)
            elif ok:
                r[lang + "_status"] = "works-different (%d of %d usage entries resolve)" % (len(ok), len(usage))
                r[lang + "_note"] = "unresolved: " + ", ".join(miss)[:150]
            else:
                r[lang + "_status"], r[lang + "_note"] = "missing", "no usage entry resolves: " + ", ".join(miss)[:150]
        elif k == "rd_arg":
            a = r["arg"]
            fns = r["_fns"]
            formals = dict(r["_t"]["usage"])
            hit, internal = [], set()
            for f in fns:
                hit += name_status(names, candidates(f, s3set))
                for c in candidates(f, s3set):
                    internal |= names.get(c, {}).get("internal", set())
            # the dispatched object itself (first formal of an S3 method that works through the generic)
            s3ok = [f for f in fns if s3_works(s3_by_rname.get(f, ("missing", ""))[0])]
            if any(formals.get(f, [None])[0] == a for f in s3ok):
                r[lang + "_status"], r[lang + "_note"] = "works", "the object passed to the generic"
                continue
            if not hit:
                r[lang + "_status"], r[lang + "_note"] = "missing", "no port function for " + ", ".join(fns)[:120]
                continue
            args = set().union(*[names[h]["args"] for h in hit])
            varkw = any(names[h]["varkw"] for h in hit)
            if a == "...":
                st = "works" if varkw else "missing"
                note = "" if varkw else "no **kwargs/varargs in " + ", ".join(hit)
            elif any(v in args for v in arg_variants(a)):
                st, note = "works", "in the signature of " + ", ".join(sorted(set(hit)))[:120]
            elif any(v in internal for v in arg_variants(a)):
                st, note = "works", "in the signature of the internal implementation behind " + \
                    ", ".join(sorted(set(hit)))[:100]
            elif varkw:
                st = "works-different (accepted only through **kwargs of %s; effect not verified)" % ", ".join(sorted(set(hit)))[:100]
                note = ""
            else:
                st, note = "missing", "not an argument of " + ", ".join(sorted(set(hit)))[:120]
            r[lang + "_status"], r[lang + "_note"] = st, note


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("cmd", nargs="?", default="manifest", choices=["manifest", "names"])
    ap.add_argument("--src", default=PINNED)
    ap.add_argument("--out", default=os.path.join(PARITY, "manifest.csv"))
    a = ap.parse_args()
    rows, s3set = build_rows(a.src)
    os.makedirs(PARITY, exist_ok=True)
    if a.cmd == "names":
        path = os.path.join(PARITY, "port_names.txt")
        names = all_port_names(rows, s3set)
        open(path, "w").write("\n".join(names) + "\n")
        print("wrote %s (%d names)" % (path, len(names)))
        return 0
    rsm = {(r["generic"], r["class"]): r for r in (read_tsv(os.path.join(PARITY, "r_smoke.tsv")) or [])}
    for lang, tag in (("python", "py"), ("julia", "jl")):
        probe = load_lang(tag)
        if probe is None:
            print("no probe files for %s (parity/probe_%s_*.tsv); its statuses stay empty" % (lang, tag),
                  file=sys.stderr)
            continue
        fill(rows, s3set, lang, probe, rsm)
    for r in rows:
        if r["kind"] == "s3method":
            r["r_outcome"] = rsm.get((r["generic"], r["class"]), {}).get("r_outcome", "")
    with open(a.out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in COLUMNS})
    print("wrote %s (%d rows)" % (a.out, len(rows)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
