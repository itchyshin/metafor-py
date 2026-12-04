"""Compare Python and Julia sweep outputs leaf by leaf; where they disagree, compare both against R.

Inputs : tests/crosslang/outputs/py.json, Julia worktree tests/crosslang/outputs/jl.json,
         optionally tests/crosslang/outputs/r.json (from run_r.R on the disagreeing cases).
Outputs: tests/crosslang/outputs/compare.json (every call, every disagreeing leaf, R verdicts)
         tests/crosslang/outputs/disagree_ids.txt (case ids for run_r.R)

Tolerance: two numbers agree when |a - b| <= 1e-8 * max(|a|, |b|), or |a - b| < 1e-12 (absolute floor so
that 0 vs 1e-15 is not a disagreement). null (NaN/NA/missing) agrees only with null; strings must be equal.

Field names are normalised (lower case, '.' and '_' removed) so R `ci.lb`, Python `ci_lb` and Julia
`ci_lb` meet. Only leaves present on both sides are compared; leaves present on one side only are counted
as "unmatched" (a naming or coverage difference, not a numeric disagreement).
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
JL = "/Users/z3437171/metafor-work/Metafor.jl-m2/tests/crosslang/outputs/jl.json"
RTOL, ATOL = 1e-8, 1e-12
# Leaves that describe bookkeeping, not results: study labels (Julia keeps them as strings), row ids (0- vs
# 1-based), and optimizer internals (parameterisation differs by design). Reported, never counted as bugs.
REPR = {"slab", "ids", "optres", "notna", "coefna", "allvipos", "mfs", "time", "slabnull"}
NEARZERO = 1e-9   # both values below this in absolute size: a boundary estimate (e.g. sigma2 ~ 0)


def leaf_class(path, a, b):
    if any(part in REPR for part in path.split("/")):
        return "repr"
    x, y = num(a), num(b)
    if x is not None and y is not None and abs(x) < NEARZERO and abs(y) < NEARZERO:
        return "nearzero"
    return "num"


def reldiff(a, b):
    x, y = num(a), num(b)
    if x is None or y is None:
        return None
    m = max(abs(x), abs(y))
    return abs(x - y) / m if m else 0.0


def norm(k):
    return re.sub(r"[._]", "", str(k)).lower()


def flatten(o, path="", out=None):
    if out is None:
        out = {}
    if isinstance(o, dict) and {norm(k) for k in o} == {"ll", "dev", "aic", "bic", "aicc"}:
        # Python keeps fit statistics by name; R and Julia keep the vector (logLik, deviance, AIC, BIC, AICc)
        o = [o[k] for k in sorted(o, key=lambda k: ["ll", "dev", "aic", "bic", "aicc"].index(norm(k)))]
    if isinstance(o, dict):
        for k, v in o.items():
            flatten(v, f"{path}/{norm(k)}" if path else norm(k), out)
    elif isinstance(o, list):
        # scalar wrapped in a length-1 list on one side and bare on the other should still meet:
        if len(o) == 1 and not isinstance(o[0], (list, dict)):
            out[path] = o[0]
            out[path + "/0"] = o[0]
        else:
            out[path + "/#len"] = len(o)
            for i, v in enumerate(o):
                flatten(v, f"{path}/{i}", out)
    else:
        out[path] = o
    return out


def num(v):
    if isinstance(v, bool):
        return float(v)
    if isinstance(v, (int, float)):
        return float(v)
    if v == "Inf":
        return float("inf")
    if v == "-Inf":
        return float("-inf")
    return None


def same(a, b):
    if a is None or b is None:
        return a is None and b is None
    x, y = num(a), num(b)
    if x is not None and y is not None:
        if x == y:
            return True
        d = abs(x - y)
        return d < ATOL or d <= RTOL * max(abs(x), abs(y))
    return a == b


def is_err(v):
    return isinstance(v, dict) and "__error__" in v


def main():
    py = json.load(open(os.path.join(HERE, "outputs", "py.json")))
    jl = json.load(open(JL))
    rpath = os.path.join(HERE, "outputs", "r.json")
    rr = json.load(open(rpath)) if os.path.exists(rpath) else {}
    rows, dis_ids = [], set()
    for cid in sorted(set(py) | set(jl)):
        P, J, R = py.get(cid, {}), jl.get(cid, {}), rr.get(cid, {})
        for key in sorted(set(P) | set(J)):
            p, j = P.get(key), J.get(key)
            row = dict(case=cid, call=key, fn=key.split("|")[0])
            if key not in P or key not in J:
                row["status"] = "one_side_only"
                row["side"] = "py" if key in P else "jl"
            elif is_err(p) and is_err(j):
                row["status"] = "both_error"
                row["py_error"], row["jl_error"] = p["__error__"], j["__error__"]
            elif is_err(p) or is_err(j):
                row["status"] = "error_one_side"
                row["py_error"] = p.get("__error__") if is_err(p) else None
                row["jl_error"] = j.get("__error__") if is_err(j) else None
                dis_ids.add(cid)
            else:
                fp, fj = flatten(p), flatten(j)
                common = sorted(set(fp) & set(fj))
                bad = [k for k in common if not same(fp[k], fj[k])]
                row["n_common"], row["n_unmatched"] = len(common), len(set(fp) ^ set(fj))
                cls = {k: leaf_class(k, fp[k], fj[k]) for k in bad}
                numbad = [k for k in bad if cls[k] == "num"]
                row["status"] = ("disagree" if numbad else "agree_except_repr" if bad else
                                 "agree" if common else "no_common_fields")
                if bad:
                    dis_ids.add(cid)
                    row["leaves"] = [dict(path=k, py=fp[k], jl=fj[k], cls=cls[k], rel=reldiff(fp[k], fj[k]))
                                     for k in bad]
                    rd = [l["rel"] for l in row["leaves"] if l["cls"] == "num" and l["rel"] is not None]
                    row["max_rel"] = max(rd) if rd else None
            # every call that has an R result: does each side match R on the leaves shared with R?
            if key in R and not is_err(R[key]):
                fr = flatten(R[key])
                for side, v in (("py", p), ("jl", j)):
                    if v is None or is_err(v):
                        continue
                    fv = flatten(v)
                    cm = [k for k in set(fv) & set(fr) if leaf_class(k, fv[k], fr[k]) == "num"]
                    row[side + "_vs_r"] = "match" if all(same(fv[k], fr[k]) for k in cm) else "differ"
                    if row[side + "_vs_r"] == "differ":
                        row[side + "_vs_r_leaves"] = [dict(path=k, val=fv[k], r=fr[k], rel=reldiff(fv[k], fr[k]))
                                                      for k in sorted(cm) if not same(fv[k], fr[k])][:12]
            # adjudicate against R where available
            if row["status"] in ("disagree", "error_one_side") and key in R:
                r = R[key]
                if is_err(r):
                    row["r_error"] = r["__error__"]
                    row["verdict"] = ("R errors too; Python errors" if row.get("py_error") else
                                      "R errors too; Julia errors" if row.get("jl_error") else "R errors")
                elif row["status"] == "error_one_side":
                    other = p if not is_err(p) else j
                    fo, fr = flatten(other), flatten(r)
                    cm = set(fo) & set(fr)
                    ok = bool(cm) and all(same(fo[k], fr[k]) for k in cm)
                    side = "Julia" if is_err(p) else "Python"
                    row["verdict"] = f"{side} matches R (other side errors)" if ok else \
                        f"{'Python' if side == 'Julia' else 'Julia'} errors; {side} also differs from R"
                else:
                    fr = flatten(r)
                    vs = []
                    for lf in row["leaves"]:
                        if lf["cls"] != "num":
                            continue
                        k = lf["path"]
                        if k not in fr:
                            lf["r"] = "<absent in R>"
                            vs.append("no R field")
                            continue
                        lf["r"] = fr[k]
                        pm, jm = same(lf["py"], fr[k]), same(lf["jl"], fr[k])
                        lf["match"] = "both" if pm and jm else "py" if pm else "jl" if jm else "neither"
                        vs.append(lf["match"])
                    s = set(vs) - {"no R field"}
                    row["verdict"] = ("Python matches R" if s == {"py"} else "Julia matches R" if s == {"jl"} else
                                      "neither matches R" if s == {"neither"} else
                                      "no R field to compare" if not s else "mixed: " + ",".join(sorted(s)))
            rows.append(row)
    os.makedirs(os.path.join(HERE, "outputs"), exist_ok=True)
    json.dump(rows, open(os.path.join(HERE, "outputs", "compare.json"), "w"), indent=1)
    open(os.path.join(HERE, "outputs", "disagree_ids.txt"), "w").write("\n".join(sorted(dis_ids)) + "\n")
    from collections import Counter
    print(Counter(r["status"] for r in rows))
    print("cases with a disagreement:", len(dis_ids))


if __name__ == "__main__":
    main()
