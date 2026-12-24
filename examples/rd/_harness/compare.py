"""Compare recorded numeric outputs of the Rd-example translations with R.
usage: python compare.py [topic ...]  -> prints one row per topic; writes _out/compare.tsv (and _out/compare-detail.tsv)
Tolerances: 'exact' = |a-b| <= 1e-8*max(|a|,|b|) + 1e-14 ; 'print' = rel 5e-5 (R's default 4 significant digits) ."""
import math, os, sys
RD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.expanduser(os.environ.get("METAFOR_WORK", "~/metafor-work"))   # folder that holds the sibling checkouts and the R library
R_OUT = os.path.join(RD, "_r_outputs")
OUT = {"py": os.path.join(RD, "_out", "py"), "jl": WORK + "/Metafor.jl-m2/examples/rd/_out/jl"}


def load(p):
    d, err = {}, {}
    if not os.path.exists(p):
        return None, None
    for ln in open(p):
        parts = ln.rstrip("\n").split("\t")
        if len(parts) < 4:
            continue
        k, c, dm, v = parts[:4]
        if c == "ERROR":
            err[k] = v
        elif c == "NOKEY":
            err.setdefault("NOKEY", []).append(k)
        elif dm in ("MISSING", "SKIPPED_RAW"):
            d[(k, c)] = dm if dm == "SKIPPED_RAW" else "MISSING: " + v
        else:
            d[(k, c)] = [float("nan") if x == "NA" else float(x) for x in v.split(" ") if x != ""]
    return d, err


def cmp(a, b):
    if isinstance(b, str):
        return "missing"
    if len(a) != len(b):
        return "length"
    worst = "exact"
    for x, y in zip(a, b):
        if math.isnan(x) or math.isnan(y):
            if math.isnan(x) and math.isnan(y):
                continue
            return "diff"
        if math.isinf(x) or math.isinf(y):
            if x == y: continue
            return "diff"
        t = abs(x - y)
        if t <= 1e-8 * max(abs(x), abs(y)) + 1e-14:
            continue
        if t <= 5e-5 * max(abs(x), abs(y)) + 1e-10:
            worst = "print"
        else:
            return "diff"
    return worst


def main(topics):
    if not topics:
        topics = sorted(f[:-2] for f in os.listdir(os.path.join(R_OUT, "src")) if f.endswith(".R"))
    rows, detail = [], []
    for t in topics:
        r, rerr = load(os.path.join(R_OUT, t + ".tsv"))
        r = r or {}
        rv = {k: v for k, v in r.items() if not isinstance(v, str)}
        row = [t, str(len(rv)), str(len(rerr or {}))]
        for lang in ("py", "jl"):
            ext = ".py" if lang == "py" else ".jl"
            src = os.path.join(RD if lang == "py" else os.path.dirname(OUT["jl"].rstrip("/")).replace("/_out", ""), t + ext)
            o, oerr = load(os.path.join(OUT[lang], t + ".tsv"))
            if o is None:
                row.append("no-output"); continue
            cnt = {"exact": 0, "print": 0, "diff": 0, "length": 0, "missing": 0, "absent": 0}
            for k, v in rv.items():
                res = cmp(v, o[k]) if k in o else "absent"
                cnt[res] += 1
                if res not in ("exact",):
                    detail.append([t, lang, k[0], k[1], res, (o.get(k) if isinstance(o.get(k), str) else
                                   " ".join("%.10g" % x for x in (o.get(k) or [])[:4])), " ".join("%.10g" % x for x in v[:4])])
            nk = len((oerr or {}).get("NOKEY", []))
            ne = len([k for k in (oerr or {}) if k != "NOKEY"])
            for k, m in (oerr or {}).items():
                if k != "NOKEY":
                    detail.append([t, lang, k, "", "ERROR", m[:150], ""])
            row.append("ex=%d pr=%d diff=%d len=%d miss=%d abs=%d%s" % (cnt["exact"], cnt["print"], cnt["diff"], cnt["length"],
                       cnt["missing"], cnt["absent"], ((" nokey=%d" % nk) if nk else "") + ((" err=%d" % ne) if ne else "")))
        rows.append(row)
    os.makedirs(os.path.join(RD, "_out"), exist_ok=True)
    with open(os.path.join(RD, "_out", "compare.tsv"), "w") as fh:
        fh.write("topic\tr_comps\tr_errors\tpy\tjl\n")
        for row in rows:
            fh.write("\t".join(row) + "\n")
    with open(os.path.join(RD, "_out", "compare-detail.tsv"), "w") as fh:
        fh.write("topic\tlang\tkey\tcomp\tresult\tport_first4\tr_first4\n")
        for d in detail:
            fh.write("\t".join(map(str, d)) + "\n")
    for row in rows:
        print("\t".join(row))


if __name__ == "__main__":
    main(sys.argv[1:])
