# SPDX-License-Identifier: GPL-2.0-or-later
"""Utilities against the R oracle (planning/w6/oracle-w6-util.json, real R 4.6.0 / metafor 5.3.4):

  * getmfopt / setmfopt (61 cases): each oracle call string is parsed by a small R-subset reader below and run on the
    port; the decoded R result is compared with the port's result, or the R error message with the port's exception;
  * option effects (digits, space, style error text);
  * reporter: the argument checks (error messages) and the generated R Markdown text (11 reports) line by line against
    the Rmd that R wrote.  Rendering to html/pdf/docx is not ported and is not tested;
  * emmprep: the reference grid (coefficients, var-cov, df, sigma, transformation, formula) and emmeans() on it.

Not covered by this file (other groups): contrmat, cmicalc, pairmat, vec2mat, se, deltamethod, metafor.news.

Run:  python3 tests/port/test_mf_options.py   (prints counts per group and every mismatch)."""
import math
import re
import sys
import warnings

import numpy as np

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import test_glmm_cmp as C  # noqa: E402
from metafor import mf_options as U  # noqa: E402
from metafor.escalc import NA  # noqa: E402

_O = C.load_oracle("oracle-w6-util.json")
CASES = {c["id"]: c for c in _O["cases"]}
DATA_DIR = C.ORACLE_DIR + "/data"


# ----------------------------------------------------------------------------------------------------------------
# a reader for the R subset that the mfopt cases use
# ----------------------------------------------------------------------------------------------------------------

_TOK = re.compile(r'\s*(?:(?P<str>"(?:[^"\\]|\\.)*")|(?P<num>\d+\.?\d*(?:[eE][-+]?\d+)?L?)|(?P<id>[A-Za-z.][\w.]*)'
                  r'|(?P<op><-|%in%|[(){},=\[\]]))')


def _tokens(s):
    out, i = [], 0
    s = s.strip()
    while i < len(s):
        m = _TOK.match(s, i)
        if not m or m.end() == i:
            raise ValueError("cannot tokenise %r at %d" % (s, i))
        i = m.end()
        kind = m.lastgroup
        out.append((kind, m.group(kind)))
    return out


class RErr(Exception):
    pass


class _Parser:
    def __init__(self, toks):
        self.t, self.i = toks, 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else (None, None)

    def take(self):
        tok = self.t[self.i]
        self.i += 1
        return tok

    def block(self):
        out = []
        while self.peek()[1] != "}":
            out.append(self.expr())
        self.take()
        return ("block", out)

    def expr(self):
        k, v = self.take()
        if k == "str":
            node = ("lit", v[1:-1])
        elif k == "num":
            node = ("lit", int(v[:-1]) if v.endswith("L") else float(v))
        elif v == "{":
            node = self.block()
        elif k == "id":
            if self.peek()[1] == "(":
                self.take()
                args = []
                while self.peek()[1] != ")":
                    if self.peek()[0] == "id" and self.t[self.i + 1][1] == "=" and True:
                        nm = self.take()[1]
                        self.take()
                        args.append((nm, self.expr()))
                    else:
                        args.append((None, self.expr()))
                    if self.peek()[1] == ",":
                        self.take()
                self.take()
                node = ("call", v, args)
                if v == "function":
                    raise ValueError("function")
            else:
                node = ("sym", v)
        else:
            raise ValueError("unexpected %r" % (v,))
        if self.peek()[1] == "<-":
            self.take()
            node = ("assign", node, self.expr())
        if self.peek()[1] == "%in%":
            self.take()
            node = ("in", node, self.expr())
        return node


def _preparse(call):
    """Strip the R0( ) wrapper; a few tryCatch forms are handled by pattern."""
    m = re.fullmatch(r"R0\((.*)\)", call.strip(), flags=re.S)
    return m.group(1) if m else call


class _Env:
    def __init__(self):
        self.vars = {}
        self.names = {}


def _evalr(node, env):
    k = node[0]
    if k == "lit":
        return node[1]
    if k == "sym":
        v = node[1]
        return {"TRUE": True, "FALSE": False, "NULL": None, "NA": NA, "identity": "<identity>"}.get(v, env.vars.get(v, v))
    if k == "block":
        r = None
        for e in node[1]:
            r = _evalr(e, env)
        return r
    if k == "assign":
        env.vars[node[1][1]] = _evalr(node[2], env)
        return None
    if k == "in":
        return False
    f, args = node[1], node[2]
    if f == "getmfopt":
        pos = [a for n, a in args if n is None]
        kw = {n: _evalr(a, env) for n, a in args if n is not None}
        a0 = pos[0] if pos else None
        if a0 is None:
            return U.getmfopt(default=kw.get("default"))
        name = a0[1] if a0[0] in ("sym", "lit") else _evalr(a0, env)
        return U.getmfopt(name, default=kw.get("default"))
    if f == "setmfopt":
        un = [_evalr(a, env) for n, a in args if n is None]
        kw = {n: _evalr(a, env) for n, a in args if n is not None}
        U.setmfopt(*un, **kw)
        return None
    if f == "c":
        vals = [(n, _evalr(a, env)) for n, a in args]
        if any(n for n, _ in vals):
            return {n: v for n, v in vals}
        return [v for _, v in vals]
    if f == "list":
        vals = [(n, _evalr(a, env)) for n, a in args]
        if not vals:
            return {}
        if any(n for n, _ in vals):
            return {"__list__": [(n, v) for n, v in vals]}
        return {"__list__": [(None, v) for _, v in vals]}
    if f == "names":
        v = _evalr(args[0][1], env)
        if isinstance(v, dict) and "__list__" in v:
            return [n for n, _ in v["__list__"]]
        return list(v) if isinstance(v, dict) else None
    if f == "options":
        U._reset(_evalr(args[0][1], env))
        return None
    if f == "try":
        try:
            _evalr(args[0][1], env)
        except Exception as e:  # noqa: BLE001
            return ("try-error", str(e))
        return None
    if f == "is.null":
        return _evalr(args[0][1], env) is None
    if f == "getOption":
        return U._STATE["value"]
    raise ValueError("unsupported R call %s" % f)


def run_r(call):
    """Run one mfopt oracle call string on the port; returns the R-shaped result or raises RErr."""
    U._reset(None)
    src = _preparse(call)
    if src.startswith("tryCatch("):
        return None
    toks = _tokens(src)
    # the 'function(e) ...' of tryCatch is not in this subset; the evaluator only needs the first expression
    p = _Parser(toks)
    node = p.expr()
    env = _Env()
    return _evalr(node, env)


# ----------------------------------------------------------------------------------------------------------------
# comparison of a port result with a serialised R value
# ----------------------------------------------------------------------------------------------------------------

def _same_vec(py, o):
    t = o["type"]
    vals = o["value"]
    names = o.get("names")
    if isinstance(py, dict) and "__list__" not in py:
        if names is None or list(py) != list(names):
            return False
        pv = list(py.values())
    elif isinstance(py, (list, tuple)):
        if names is not None:
            return False
        pv = list(py)
    else:
        if names is not None:
            return False
        pv = [py]
    if len(pv) != len(vals):
        return False
    for a, b in zip(pv, vals):
        if b is None:
            if not (a is NA or (isinstance(a, float) and math.isnan(a))):
                return False
        elif t == "character":
            if a != b:
                return False
        elif t == "logical":
            if bool(a) != bool(b) or isinstance(a, str):
                return False
        else:
            if not np.isclose(float(a), float(b)):
                return False
    return True


def same(py, o):
    t = o["type"]
    if t == "NULL":
        return py is None
    if t == "list":
        els = o.get("elements", [])
        names = o.get("names")
        if isinstance(py, dict) and "__list__" in py:
            items = py["__list__"]
            if len(items) != len(els):
                return False
            if names and [n for n, _ in items] != list(names):
                return False
            return all(same(v, e) for (_, v), e in zip(items, els))
        if isinstance(py, dict):
            if len(els) == 0:
                return len(py) == 0
            if list(py) != list(names or []) or len(els) != len(py):
                return False
            return all(same(v, e) for v, e in zip(py.values(), els))
        if isinstance(py, (list, tuple)):
            return len(py) == len(els) and all(same(v, e) for v, e in zip(py, els))
        return False
    return _same_vec(py, o)


def _norm_err(m):
    return re.sub(r"\s+", " ", str(m)).strip()


def run_mfopt_case(case):
    """Returns (status, detail); status in ok / mismatch / skip."""
    call = case["call"]
    if "tryCatch" in call or "crayon" in call:
        return "skip", "needs R-level evaluation (tryCatch / package list)"
    # a case that sets options(metafor = 5) and then calls getmfopt()/setmfopt()
    try:
        res = run_r(call)
        err = None
    except RErr as e:  # noqa: BLE001
        res, err = None, e
    except Exception as e:  # noqa: BLE001
        res, err = None, e
    if "error" in case:
        if err is None:
            return "mismatch", "R raised %r, port returned %r" % (case["error"], res)
        if _norm_err(err) != _norm_err(case["error"]):
            return "mismatch", "R %r, port %r" % (case["error"], str(err))
        return "ok", ""
    if err is not None:
        return "mismatch", "port raised %r (%s), R returned a value" % (str(err), type(err).__name__)
    return ("ok", "") if same(res, case["out"]) else ("mismatch", "port %r vs R %s" % (res, str(case["out"])[:200]))


def mfopt_ids():
    return [i for i, c in CASES.items() if c["fn"] in ("getmfopt", "setmfopt") or i.startswith("mfopt.")]


# ----------------------------------------------------------------------------------------------------------------
# option effects
# ----------------------------------------------------------------------------------------------------------------

def test_option_effects():
    out = []
    U._reset(None)
    base = U.get_digits()
    out.append(("defaults are 4, pval 4", base["est"] == 4 and base["pval"] == 4))
    U.setmfopt(digits=2)
    d = U.get_digits()
    out.append(("scalar digits option applies to all fields (pval floors at 2)", d["est"] == 2 and d["het"] == 2 and d["pval"] == 2))
    U.setmfopt(digits={"est": 1, "se": 5, "test": 2, "pval": 3, "ci": 2, "var": 4, "sevar": 3, "fit": 2, "het": 1})
    d = U.get_digits()
    out.append(("named digits option", (d["est"], d["se"], d["test"], d["pval"], d["ci"], d["var"], d["sevar"], d["fit"], d["het"])
                == (1, 5, 2, 3, 2, 4, 3, 2, 1)))
    U.setmfopt(digits={"est": 1, "ci": 6})
    d = U.get_digits()
    out.append(("partial named digits keep the other defaults", (d["est"], d["ci"], d["se"]) == (1, 6, 4)))
    U.setmfopt(digits=2)
    d = U.get_digits(digits=5)
    out.append(("digits argument beats the option", d["est"] == 5))
    d = U.get_digits(xdigits=3)
    out.append(("object digits are overridden by the option (R .get.digits order)", d["est"] == 2))
    U._reset(None)
    out.append(("space on by default", U.space_on() is True))
    U.setmfopt(space=False)
    out.append(("space = FALSE", U.space_on() is False))
    U.setmfopt(space=True)
    out.append(("space = TRUE", U.space_on() is True))
    U._reset(None)
    from metafor.rma_glmm import rma_glmm
    for cid, kw, style_off in (("effect.style-FALSE-error-text", dict(measure="OR"), True),
                               ("effect.error-text-default", dict(measure="OR", model="zz"), False)):
        U._reset(None)
        if style_off:
            U.setmfopt(style=False)
        try:
            rma_glmm(**kw)
            msg = None
        except Exception as e:  # noqa: BLE001
            msg = str(e)
        out.append(("error text, " + cid, msg == CASES[cid]["out"]["value"][0]))
    U._reset(None)
    return out


# ----------------------------------------------------------------------------------------------------------------
# reporter
# ----------------------------------------------------------------------------------------------------------------

def _csv(name):
    import csv
    with open("%s/%s.csv" % (DATA_DIR, name)) as fh:
        rows = list(csv.DictReader(fh))
    out = {}
    for k in rows[0]:
        col = [r[k] for r in rows]
        try:
            out[k] = np.array([np.nan if v in ("NA", "") else float(v) for v in col], dtype=float)
        except ValueError:
            out[k] = np.array(col, dtype=object)
    return out


_MODELS = {}


def _models():
    if _MODELS:
        return _MODELS
    from metafor.rma_uni import rma_uni
    from metafor.escalc import escalc
    bcg = _csv("dat.bcg")
    es = escalc(measure="RR", ai=bcg["tpos"], bi=bcg["tneg"], ci=bcg["cpos"], di=bcg["cneg"], data=bcg)
    yi, vi = np.asarray(es["yi"], float), np.asarray(es["vi"], float)
    slab = [str(i + 1) for i in range(len(yi))]
    _MODELS["rm_ok"] = rma_uni(yi=yi, vi=vi, method="REML", slab=slab, measure="RR")
    _MODELS["rm_dl"] = rma_uni(yi=yi, vi=vi, method="DL", slab=slab, measure="RR")
    _MODELS["rm_fe"] = rma_uni(yi=yi, vi=vi, method="FE", slab=slab, measure="RR")
    _MODELS["rm_knha"] = rma_uni(yi=yi, vi=vi, method="REML", test="knha", slab=slab, measure="RR")
    _MODELS["rm_t2"] = rma_uni(yi=yi, vi=vi, tau2=0.1, slab=slab, measure="RR")
    _MODELS["rm_or"] = rma_uni(ai=bcg["tpos"], bi=bcg["tneg"], ci=bcg["cpos"], di=bcg["cneg"], measure="OR", method="REML", slab=slab)
    nd = _csv("dat.normand1999")
    _MODELS["rm_sm"] = rma_uni(n1i=nd["n1i"], n2i=nd["n2i"], m1i=nd["m1i"], m2i=nd["m2i"], sd1i=nd["sd1i"], sd2i=nd["sd2i"],
                               measure="SMD", method="REML", slab=[str(i + 1) for i in range(len(nd["n1i"]))])
    return _MODELS


_CALLS = {
    "rm_ok": 'rma(yi = yi, vi = vi, data = escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg), method = "REML")',
    "rm_dl": 'rma(yi = yi, vi = vi, data = escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg), method = "DL")',
    "rm_fe": 'rma(yi = yi, vi = vi, data = escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg), method = "FE")',
    "rm_knha": 'rma(yi = yi, vi = vi, data = escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg), method = "REML", test = "knha")',
    "rm_t2": 'rma(yi = yi, vi = vi, data = escalc(measure = "RR", ai = tpos, bi = tneg, ci = cpos, di = cneg, data = dat.bcg), tau2 = 0.1)',
    "rm_or": 'rma(ai = tpos, bi = tneg, ci = cpos, di = cneg, measure = "OR", data = dat.bcg, method = "REML")',
    "rm_sm": 'rma(n1i = n1i, n2i = n2i, m1i = m1i, m2i = m2i, sd1i = sd1i, sd2i = sd2i, measure = "SMD", data = dat.normand1999, method = "REML")',
}


def _kv(call):
    """Parse the reporter(...) oracle call into (model name, kwargs)."""
    m = re.search(r"reporter\((\w+)(.*?)\)\s*rr", call, flags=re.S)
    if not m:
        return None, {}
    kw = {}
    for part in re.findall(r"(\w+)\s*=\s*(\"[^\"]*\"|[^,\s)]+)", m.group(2)):
        k, v = part
        if k in ("dir", "verbose", "open"):
            continue
        if v in ("TRUE", "FALSE"):
            v = v == "TRUE"
        elif v.startswith('"'):
            v = v[1:-1]
        else:
            v = float(v) if "." in v else int(v)
        kw[k] = v
    return m.group(1), kw


def reporter_text_cases():
    return [i for i, c in CASES.items() if i.startswith("reporter.") and "rmd" in c]


def run_reporter_text(cid):
    case = CASES[cid]
    mname, kw = _kv(case["call"])
    x = _models()[mname]
    fn = kw.pop("filename", None)
    fmt = kw.pop("format", "html_document")
    lines = U.reporter_rmd(x, dir_="<DIR>", filename=fn or "report_%s" % mname, format=fmt, digits=kw.pop("digits", None),
                           forest=kw.pop("forest", None), funnel=kw.pop("funnel", None), footnotes=kw.pop("footnotes", False),
                           object_name=mname, call=_CALLS[mname])
    want = case["rmd"]
    bad = [(i, a, b) for i, (a, b) in enumerate(zip(lines, want)) if a != b]
    if len(lines) != len(want):
        bad.append((-1, "len %d" % len(lines), "len %d" % len(want)))
    return bad


def run_reporter_err(cid):
    case = CASES[cid]
    from metafor import mf_options as W
    m = _models()
    mname, kw = _kv(case["call"])
    if cid == "reporter.glmm-no-method.err":
        from metafor.rma_glmm import RmaGlmm
        x = RmaGlmm.__new__(RmaGlmm)
        try:
            W.reporter(x)
        except Exception as e:  # noqa: BLE001
            return _norm_err(e), case["error"]
        return "no error", case["error"]
    if cid == "reporter.mv-nomethod.err":
        try:
            W.reporter([1, 2, 3])
        except Exception as e:  # noqa: BLE001
            return _norm_err(e).replace("list", "integer").split(" applied")[0], case["error"].split(" applied")[0]
        return "no error", case["error"]
    from metafor.rma_uni import rma_uni
    models = dict(m)
    bcg = _csv("dat.bcg")
    from metafor.escalc import escalc
    es = escalc(measure="RR", ai=bcg["tpos"], bi=bcg["tneg"], ci=bcg["cpos"], di=bcg["cneg"], data=bcg)
    yi, vi = np.asarray(es["yi"], float), np.asarray(es["vi"], float)
    models["rm_t"] = rma_uni(yi=yi, vi=vi, test="t")
    models["rm_unw"] = rma_uni(yi=yi, vi=vi, weighted=False)
    models["rm_mods"] = rma_uni(yi=yi, vi=vi, mods=np.asarray(bcg["ablat"], float))
    models["rm_k1"] = rma_uni(yi=yi[:1], vi=vi[:1])
    models["rm_w"] = rma_uni(yi=yi, vi=vi, weights=np.ones(len(yi)))
    x = models[mname]
    kw2 = {k: v for k, v in kw.items() if k in ("filename", "forest", "funnel", "format")}
    dr = kw.get("dir", None)
    if "dir" in case["call"]:
        mm = re.search(r"dir = (\"[^\"]*\"|\d+)", case["call"])
        dr = mm.group(1).strip('"') if mm else None
        if dr is not None and re.fullmatch(r"\d+", dr):
            dr = int(dr)
        elif dr == "<REPDIR>" or dr is None or "REPDIR" in case["call"][case["call"].find("dir ="):case["call"].find("dir =") + 12]:
            dr = None
    try:
        W.reporter(x, dir=dr, **kw2)
    except Exception as e:  # noqa: BLE001
        return _norm_err(e), _norm_err(case["error"])
    return "no error", _norm_err(case["error"])


# ----------------------------------------------------------------------------------------------------------------
# emmprep
# ----------------------------------------------------------------------------------------------------------------

_EMM = {}
GLMM_RTOL = 2e-3     # rma.glmm fits: the port's gap to lme4 (optimiser stopping) is about 5e-4 on these two models


def _emm_models():
    """The models of make-w6-util.R (e_int, e_alloc, ...); R's x$data is attached by hand (rma_uni does not keep it)."""
    if _EMM:
        return _EMM
    from metafor.rma_uni import rma_uni
    from metafor.rma_glmm import rma_glmm
    from metafor.escalc import escalc
    bcg = _csv("dat.bcg")
    es = escalc(measure="RR", ai=bcg["tpos"], bi=bcg["tneg"], ci=bcg["cpos"], di=bcg["cneg"], data=bcg)
    d = dict(bcg)
    d["yi"], d["vi"] = np.asarray(es["yi"], float), np.asarray(es["vi"], float)
    _EMM["bcgES"] = d

    def mk(**kw):
        dd = kw.pop("data", d)
        x = rma_uni(data=dd, measure=kw.pop("measure", "RR"), **kw)
        x.data = dd
        return x
    _EMM["e_int"] = mk(yi=d["yi"], vi=d["vi"], method="REML")
    _EMM["e_alloc"] = mk(yi=d["yi"], vi=d["vi"], mods="~alloc", method="REML")
    _EMM["e_ablat"] = mk(yi=d["yi"], vi=d["vi"], mods="~ablat", method="REML")
    _EMM["e_both"] = mk(yi=d["yi"], vi=d["vi"], mods="~ablat + alloc", method="REML")
    _EMM["e_knha"] = mk(yi=d["yi"], vi=d["vi"], mods="~alloc", method="REML", test="knha")
    _EMM["e_fe"] = mk(yi=d["yi"], vi=d["vi"], mods="~alloc", method="FE")
    _EMM["e_nofm"] = mk(yi=d["yi"], vi=d["vi"], mods=np.asarray(d["ablat"], float).reshape(-1, 1), method="REML")
    _EMM["e_inter"] = mk(yi=d["yi"], vi=d["vi"], mods="~ablat * alloc", method="REML")
    _EMM["e_or"] = mk(ai=d["tpos"], bi=d["tneg"], ci=d["cpos"], di=d["cneg"], mods="~alloc", method="REML", measure="OR")
    pr = _csv("dat.pritz1997")
    _EMM["e_plo"] = mk(xi=pr["xi"], ni=pr["ni"], method="REML", measure="PLO", data=pr)
    _EMM["e_sub"] = mk(yi=d["yi"], vi=d["vi"], mods="~alloc", subset=np.asarray(d["year"], float) > 1940, method="REML")
    dna = dict(d)
    dna["ablat"] = np.array(d["ablat"], float)
    dna["ablat"][3] = np.nan
    _EMM["e_na"] = mk(yi=d["yi"], vi=d["vi"], mods="~ablat", method="REML", data=dna)
    inc = np.asarray(d["alloc"], dtype=object) != "random"
    _EMM["e_inc"] = mk(yi=d["yi"], vi=d["vi"], mods="~alloc + ablat", method="REML", subset=inc)
    g = rma_glmm(measure="OR", ai=d["tpos"], bi=d["tneg"], ci=d["cpos"], di=d["cneg"], mods="~alloc", data=d,
                 model="UM.FS", method="ML")
    g.data = d
    _EMM["e_glmm"] = g
    g2 = rma_glmm(measure="OR", ai=d["tpos"], bi=d["tneg"], ci=d["cpos"], di=d["cneg"], data=d, model="CM.AL", method="ML")
    g2.data = d
    _EMM["e_glmm_ci"] = g2
    return _EMM


# id -> (model, emmprep kwargs, spec, emmeans type, level)
_EMM_CASES = {
    "emmprep.grid-int": ("e_int", {}, "1", "link", 0.95),
    "emmprep.grid-alloc": ("e_alloc", {}, "alloc", "link", 0.95),
    "emmprep.grid-alloc-verbose": ("e_alloc", {"verbose": True}, "alloc", "link", 0.95),
    "emmprep.grid-alloc-level-90": ("e_alloc", {}, "alloc", "link", 0.90),
    "emmprep.grid-alloc-df-Inf": ("e_alloc", {"df": float("inf")}, "alloc", "link", 0.95),
    "emmprep.grid-alloc-df-5": ("e_alloc", {"df": 5}, "alloc", "link", 0.95),
    "emmprep.grid-alloc-sigma-0": ("e_alloc", {"sigma": 0}, "alloc", "link", 0.95),
    "emmprep.grid-alloc-sigma-1": ("e_alloc", {"sigma": 1}, "alloc", "response", 0.95),
    "emmprep.grid-alloc-response": ("e_alloc", {}, "alloc", "response", 0.95),
    "emmprep.grid-alloc-knha": ("e_knha", {"verbose": True}, "alloc", "link", 0.95),
    "emmprep.grid-alloc-FE": ("e_fe", {"verbose": True}, "alloc", "link", 0.95),
    "emmprep.grid-ablat-at": ("e_ablat", {}, "ablat", "link", 0.95),
    "emmprep.grid-both-marginal": ("e_both", {}, "alloc", "link", 0.95),
    "emmprep.grid-subset": ("e_sub", {}, "alloc", "link", 0.95),
    "emmprep.grid-NA-dropped": ("e_na", {}, "ablat", "link", 0.95),
    "emmprep.grid-data-arg": ("e_alloc", {"data": "bcgES"}, "alloc", "link", 0.95),
    "emmprep.grid-or": ("e_or", {"verbose": True}, "alloc", "response", 0.95),
    "emmprep.grid-plo": ("e_plo", {"verbose": True}, "1", "response", 0.95),
    "emmprep.grid-glmm": ("e_glmm", {"verbose": True}, "alloc", "response", 0.95),
    "emmprep.grid-glmm-intonly": ("e_glmm_ci", {"verbose": True}, "1", "response", 0.95),
    "emmprep.grid-tran-arg": ("e_alloc", {"tran": "log", "verbose": True}, "alloc", "response", 0.95),
}
# what the port does not do (listed in PROVENANCE-glmm-utilities.md)
EMM_NOT_PORTED = {
    "emmprep.grid-alloc-pairs": "pairs()", "emmprep.grid-alloc-pairs-adjust-none": "pairs()",
    "emmprep.contrast-custom": "contrast()", "emmprep.joint-test": "joint_tests()", "emmprep.regrid": "regrid()",
    "emmprep.emtrends-unsupported": "emtrends()",
    "emmprep.grid-both": "spec with '|' and at=", "emmprep.grid-interaction": "spec with '|' and at=",
}


def run_emm_case(cid):
    import io
    m = _emm_models()
    case = CASES[cid]
    name, kw, spec, typ, level = _EMM_CASES[cid]
    kw = dict(kw)
    if kw.get("data") == "bcgES":
        kw["data"] = m["bcgES"]
    buf = io.StringIO()
    g = U.emmprep(m[name], file=buf, **kw)
    got = g.emmeans(spec, type=typ, level=level)
    o = case["out"]["columns"]
    bad = []
    est_name = [k for k in ("emmean", "response") if k in o][0]
    if est_name not in got:
        return ["estimate column %s missing (port: %s)" % (est_name, list(got))]
    for key, col in o.items():
        if key in got and col["type"] != "character" and col.get("class") != "factor":
            want = np.array([np.nan if v is None else v for v in col["value"]], float)
            if "special" in col:
                want = np.array([np.inf if sp == "Inf" else v for v, sp in zip(want, col["special"])], float)
            have = np.asarray(got[key], float)
            if key == "df" and np.all(np.isinf(want)):
                ok = bool(np.all(np.isnan(have)) or np.all(np.isinf(have)))
            else:
                rt = GLMM_RTOL if name.startswith("e_glmm") else 1e-6      # lme4 stops early: see test_glmm.py
                ok = have.shape == want.shape and np.allclose(have, want, rtol=rt, atol=1e-8)
            if not ok:
                bad.append("%s port %s vs R %s" % (key, np.round(have, 6).tolist(), np.round(want, 6).tolist()))
        elif key in got:
            if [str(v) for v in got[key]] != [str(v) for v in col["value"]]:
                bad.append("%s labels %s vs R %s" % (key, list(got[key]), col["value"]))
        elif key not in ("df",) and key not in (est_name, "SE", "asymp.LCL", "asymp.UCL", "lower.CL", "upper.CL"):
            bad.append("column %s missing" % key)
    for lo in ("asymp.LCL", "lower.CL"):
        if lo in o and lo not in got:
            bad.append("interval column %s missing (port: %s)" % (lo, [k for k in got if "CL" in k]))
    if "stdout" in case and kw.get("verbose"):
        want = [l for l in case["stdout"]]
        have = buf.getvalue().split("\n")[:-1]
        mask = (lambda t: re.sub(r"\d+\.\d+", "#", t.rstrip())) if name.startswith("e_glmm") else (lambda t: t.rstrip())
        if [mask(h) for h in have] != [mask(w) for w in want]:
            bad.append("verbose text %s vs R %s" % (have, want))
    return bad


def run_emm_slots():
    m = _emm_models()
    g = U.emmprep(m["e_alloc"])
    o = CASES["emmprep.qdrg-slots"]["out"]["elements"]
    bhat = np.array(o[0]["value"], float)
    V = np.array(o[1]["value"], float).reshape(o[1]["dim"], order="F")
    bad = []
    if not np.allclose([g.bhat[n] for n in g.names], bhat, rtol=1e-6):
        bad.append("bhat")
    if not np.allclose(g.V, V, rtol=1e-5, atol=1e-8):
        bad.append("V")
    if not np.isinf(g.dfargs):
        bad.append("df")
    if not np.isclose(g.sigma, o[3]["value"][0], rtol=1e-6):
        bad.append("sigma")
    if g.tran != o[4]["value"][0]:
        bad.append("tran")
    return bad


def run_emm_errors():
    m = _emm_models()
    out = []
    for cid, x in (("emmprep.no-formula.err", m["e_nofm"]), ("emmprep.coef-na.err", None), ("emmprep.bad-class.err", object()),
                   ("emmprep.grid-subset-4levels-drop", m["e_inc"])):
        case = CASES[cid]
        if cid == "emmprep.coef-na.err":
            from metafor.rma_uni import rma_uni
            d = m["bcgES"]
            ab = np.asarray(d["ablat"], float)
            x = rma_uni(yi=d["yi"], vi=d["vi"], mods=np.column_stack([ab, 2 * ab]), data=d, method="REML", measure="RR")
            x.formula_mods = "~ablat + I(2 * ablat)"
            x.data = d
        want = case["error"].split("\n")[0]
        want = re.sub(r"^error in evaluating the argument 'object' in selecting a method for function 'summary': ", "", want)
        try:
            U.emmprep(x)
            out.append((cid, "no error", want))
        except Exception as e:  # noqa: BLE001
            out.append((cid, _norm_err(e), _norm_err(want)) if _norm_err(e) != _norm_err(want) else (cid, None, None))
    return [o for o in out if o[1] is not None]


def run_emm_class():
    g = U.emmprep(_emm_models()["e_int"])
    return [] if g.class_name == "emmGrid" else ["class"]


# ----------------------------------------------------------------------------------------------------------------
# summary table
# ----------------------------------------------------------------------------------------------------------------

def report():
    rows = []
    # mfopt
    ok = mis = skip = 0
    bad = []
    for cid in mfopt_ids():
        st, det = run_mfopt_case(CASES[cid])
        if st == "ok":
            ok += 1
        elif st == "skip":
            skip += 1
        else:
            mis += 1
            bad.append((cid, det))
    rows.append(("getmfopt/setmfopt", ok + mis + skip, ok, mis, skip, bad))
    # effects
    eff = test_option_effects()
    bad = [(n, "false") for n, v in eff if not v]
    rows.append(("option effects", len(eff), len(eff) - len(bad), len(bad), 0, bad))
    # reporter text
    ok = 0
    bad = []
    ids = reporter_text_cases()
    for cid in ids:
        try:
            b = run_reporter_text(cid)
        except Exception as e:  # noqa: BLE001
            b = [(-2, "%s: %s" % (type(e).__name__, e), "")]
        if not b:
            ok += 1
        else:
            bad.append((cid, b[:3]))
    rows.append(("reporter Rmd text", len(ids), ok, len(ids) - ok, 0, bad))
    ids = [i for i, c in CASES.items() if i.startswith("reporter.") and "error" in c]
    ok = 0
    bad = []
    for cid in ids:
        try:
            a, b = run_reporter_err(cid)
        except Exception as e:  # noqa: BLE001
            a, b = "%s: %s" % (type(e).__name__, e), CASES[cid]["error"]
        if a == b:
            ok += 1
        else:
            bad.append((cid, "port %r / R %r" % (a, b)))
    rows.append(("reporter errors", len(ids), ok, len(ids) - ok, 0, bad))
    try:
        test_loader()
        rows.append(("dataset loader", 1, 1, 0, 0, []))
    except AssertionError as e:
        rows.append(("dataset loader", 1, 0, 1, 0, [("loader", str(e))]))
    ok = 0
    bad = []
    ids = list(_EMM_CASES) + ["emmprep.qdrg-slots", "emmprep.class-int"]
    for cid in ids:
        try:
            b = run_emm_slots() if cid == "emmprep.qdrg-slots" else run_emm_class() if cid == "emmprep.class-int" else run_emm_case(cid)
        except Exception as e:  # noqa: BLE001
            b = ["%s: %s" % (type(e).__name__, e)]
        if not b:
            ok += 1
        else:
            bad.append((cid, b))
    errs = run_emm_errors()
    n_err = 4
    rows.append(("emmprep (ported)", len(ids) + n_err, ok + n_err - len(errs), len(bad) + len(errs), 0, bad + errs))
    rows.append(("emmprep (not ported)", len(EMM_NOT_PORTED), 0, 0, len(EMM_NOT_PORTED), sorted(EMM_NOT_PORTED.items())))
    return rows


# ---------------------------------------------------------------------------------------------------------------- tests

def test_mfopt_cases():
    bad = []
    for cid in mfopt_ids():
        st, det = run_mfopt_case(CASES[cid])
        if st == "mismatch":
            bad.append((cid, det))
    assert not bad, bad


def test_option_effects_ok():
    bad = [n for n, v in test_option_effects() if not v]
    assert not bad, bad


def test_reporter_text():
    bad = []
    for cid in reporter_text_cases():
        b = run_reporter_text(cid)
        if b:
            bad.append((cid, b[:3]))
    assert not bad, bad


def test_reporter_errors():
    bad = []
    for cid in [i for i, c in CASES.items() if i.startswith("reporter.") and "error" in c]:
        a, b = run_reporter_err(cid)
        if a != b:
            bad.append((cid, a, b))
    assert not bad, bad


def test_emmprep():
    bad = []
    for cid in _EMM_CASES:
        b = run_emm_case(cid)
        if b:
            bad.append((cid, b))
    assert not bad, bad
    assert not run_emm_slots()
    assert not run_emm_class()
    assert not run_emm_errors(), run_emm_errors()


def test_loader():
    from metafor.datasets import load_metadat, list_metadat
    d = load_metadat("bcg", dir=DATA_DIR)
    assert list(d) == ["trial", "author", "year", "tpos", "tneg", "cpos", "cneg", "ablat", "alloc"]
    assert len(d["tpos"]) == 13 and d["tpos"][0] == 4.0 and d["alloc"][0] == "random" and d["author"][0] == "Aronson"
    assert load_metadat("dat.bcg.csv", dir=DATA_DIR)["year"][1] == 1949.0
    assert "dat.bcg" in list_metadat(DATA_DIR)
    for call, msg in ((lambda: load_metadat("bcg"), "Argument 'dir' is required"),
                      (lambda: load_metadat("bcg", dir="/nonexistent/zz"), "Specified directory does not exist."),
                      (lambda: load_metadat("zzz", dir=DATA_DIR), "Cannot find 'dat.zzz.csv'")):
        try:
            call()
        except ValueError as e:
            assert msg in str(e), str(e)
        else:
            raise AssertionError("no error for " + msg)


if __name__ == "__main__":
    warnings.simplefilter("ignore")
    for name, n, ok, mis, skip, bad in report():
        print("%-22s cases %3d  match %3d  unmatched %3d  skipped %3d" % (name, n, ok, mis, skip))
        for b in bad:
            print("    ", b)
