#!/usr/bin/env python3
"""Link and coverage check for docs-port/_build/html.
Run: PYTHONPATH=src python3 docs-port/check.py   (any python with metafor importable)
Checks: every internal href/src resolves to a file; every #fragment exists as an id in its target;
every exported name has a page and is linked from reference/index.html; every page carries either a quoted
source (measured) or the words NOT VERIFIED against R. External links are counted, not fetched.
"""
import re as _re0
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse, unquote

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
sys.path.insert(0, str(HERE))
import metafor as mp  # noqa: E402

ROOT = HERE / "_build" / "html"


class P(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.ids = [], set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        if tag == "a" and a.get("name"):
            self.ids.add(a["name"])
        for k in ("href", "src"):
            if tag in ("a", "link", "script", "img") and a.get(k):
                self.links.append(a[k])


pages = {}
for f in ROOT.rglob("*.html"):
    p = P()
    p.feed(f.read_text(encoding="utf-8"))
    pages[f] = p

bad, internal, external, frag = [], 0, 0, 0
for f, p in pages.items():
    for l in p.links:
        u = urlparse(l)
        if u.scheme in ("http", "https"):
            external += 1
            continue
        if u.scheme in ("mailto", "javascript") or l.startswith("data:"):
            continue
        internal += 1
        tgt = f if not u.path else (f.parent / unquote(u.path)).resolve()
        if tgt.is_dir():
            tgt = tgt / "index.html"
        if not tgt.exists():
            bad.append((str(f.relative_to(ROOT)), l, "missing file"))
            continue
        if u.fragment:
            frag += 1
            tp = pages.get(tgt) or pages.get(Path(tgt))
            if tgt.suffix == ".html" and tp is not None and u.fragment not in tp.ids:
                bad.append((str(f.relative_to(ROOT)), l, "missing fragment"))

sys.path.insert(0, str(HERE))
import importlib.util
spec = importlib.util.spec_from_file_location("gen", HERE / "gen.py")
# stems are recomputed the same way gen.py does (case-insensitive collision rule)
names = list(mp.__all__)
low = {}
for n in names:
    low[n.lower()] = low.get(n.lower(), 0) + 1
stem = {n: (n if (low[n.lower()] == 1 or n == n.lower()) else n + "-class") for n in names}
idx = (ROOT / "reference" / "index.html").read_text(encoding="utf-8")
nopage, noidx, nolabel, nocross = [], [], [], []
for n in names:
    pg = ROOT / "reference" / f"{stem[n]}.html"
    if not pg.exists():
        nopage.append(n)
        continue
    if f'href="{stem[n]}.html"' not in idx:
        noidx.append(n)
    t = pg.read_text(encoding="utf-8")
    if "NOT VERIFIED against R" not in t and not _re0.search(r"<strong>(Measured\.|Measured with gaps\.|Recorded as matching R \(details below\)\.)</strong>", t):
        nolabel.append(n)
    if "Compared with Julia" not in t:
        nocross.append(n)

import re as _re, json as _json
NAV_WANT = ["Home", "Getting started", "Examples", "Reference", "Verification", "Compared with R", "Base functions", "Plots", "Limitations", "News"]
badnav, nogpl = [], []
for f in pages:
    t = f.read_text(encoding="utf-8")
    m = _re.search(r'<nav class="nav"[^>]*>(.*?)</nav>', t, _re.S)
    got = _re.findall(r">([^<]+)</a>", m.group(1)) if m else []
    if got != NAV_WANT:
        badnav.append(str(f.relative_to(ROOT)))
    if f.name != "search.html" and not ("GPL-2.0-or-later" in t and "Wolfgang Viechtbauer" in t):
        nogpl.append(str(f.relative_to(ROOT)))
PK = _json.loads((HERE / "shared" / "pkgdown-0031b3e.json").read_text())
want_h2 = [s["title"] for s in PK["sections"]] + ["Python-side types and helpers"]
ids = [_re.sub(r"[^a-z0-9]+", "-", w.lower()) for w in want_h2]
badsec = [i for i in ids if f'id="{i}"' not in idx]
print(f"navbar order wrong on {len(badnav)} pages; pages without GPL notice and credit: {len(nogpl)}; reference sections missing: {badsec}; pages without cross-port block: {len(nocross)}")
for x in badnav[:5]:
    print("  NAV", x)

# ---- examples: every page exists, is linked from the Examples index, and every claimed match is backed by a number in the spec
import html as _html
EXD = HERE / "examples"
specs = {f.stem: _json.loads(f.read_text()) for f in sorted(EXD.glob("*.json"))}
exidx_f = ROOT / "examples" / "index.html"
exidx = exidx_f.read_text(encoding="utf-8") if exidx_f.exists() else ""
ex_problems = []
if not specs:
    ex_problems.append("no example specs")
for sid, sp in specs.items():
    pg = ROOT / "examples" / f"{sid}.html"
    if not pg.exists():
        ex_problems.append(f"{sid}: page missing")
        continue
    if f'href="{sid}.html"' not in exidx:
        ex_problems.append(f"{sid}: not linked from examples/index.html")
    t = pg.read_text(encoding="utf-8")
    want_badge = ">measured</span>" if sp["status"] == "measured" else ">partly measured</span>"
    if want_badge not in t:
        ex_problems.append(f"{sid}: status badge '{want_badge}' missing")
    if sp["status"] != "measured" and ">measured</span>" in t:
        ex_problems.append(f"{sid}: page says measured but spec status is {sp['status']!r}")
    if f">{'measured' if sp['status'] == 'measured' else 'partly measured'}</span>" not in exidx.split(f'href="{sid}.html"')[-1][:600]:
        ex_problems.append(f"{sid}: Examples index badge does not match spec status")
    if sp["status"] == "measured":
        if any("5.0-1" in str(r_.get("r_provenance", "")) for r_ in sp["comparison"]):
            ex_problems.append(f"{sid}: says measured but a row's r_provenance contains 5.0-1")
        if sp["not_verified"]:
            ex_problems.append(f"{sid}: says measured but not_verified is non-empty ({len(sp['not_verified'])} items)")
    for r_ in sp["comparison"]:
        if not r_.get("r_provenance"):
            ex_problems.append(f"{sid}: row {r_.get('quantity')} has no r_provenance")
    if "R values are from the real R metafor 5.3-4 output" in t:
        ex_problems.append(f"{sid}: blanket R 5.3-4 sentence still present")
    if "R metafor 5.3-4 reference output</h2>" in t and not all(str(r_["r_provenance"]).startswith("5.3-4") for r_ in sp["comparison"]):
        ex_problems.append(f"{sid}: heading claims 5.3-4 reference output but some rows are not 5.3-4")
    _pre = _re.findall(r'<pre class="code">(.*?)</pre>', t, _re.S)
    if len(_pre) < 2 or _html.unescape(_pre[1]) != sp["python_code"]:
        ex_problems.append(f"{sid}: Python code block differs from the spec")
    for key in ("r_code", "python_code", "r_output", "python_output", "julia_output"):
        if _html.escape(sp[key], quote=True) not in t:
            ex_problems.append(f"{sid}: {key} not shown verbatim")
    if "data_access" in sp and _html.escape(sp["data_access"], quote=True) not in t:
        ex_problems.append(f"{sid}: data_access note missing")
    if not ("GPL-2.0-or-later" in t and "Wolfgang Viechtbauer" in t):
        ex_problems.append(f"{sid}: GPL notice or credit missing")
    for nvtxt in sp["not_verified"]:
        if _html.escape(nvtxt, quote=True) not in t and nvtxt not in _html.unescape(_re.sub(r"</?code>", "", t)):
            ex_problems.append(f"{sid}: NOT VERIFIED item not shown")
    # every claimed match must be backed by numbers in the spec, and the shown abs diff must be |python - r|
    if sp["status"] == "measured":
        def _fmt(x):
            return "[" + ", ".join("NA" if v is None else f"{v:.15g}" for v in x) + "]" if isinstance(x, list) else f"{x:.15g}"
        def _vec(x):
            return x if isinstance(x, list) else [x]
        for c_ in sp["comparison"]:
            r_, p_ = _vec(c_["r"]), _vec(c_["python"])
            if all(v is None for v in r_) and all(v is None for v in p_):
                continue            # NA in both: no match is claimed (the page says so)
            if not all(isinstance(v, (int, float)) for v in r_ + p_) or len(r_) != len(p_) or not isinstance(c_.get("abs_diff_python"), (int, float)):
                ex_problems.append(f"{sid}: {c_['quantity']} claimed without numbers")
                continue
            d_ = max(abs(a - b) for a, b in zip(p_, r_))
            if abs(d_ - c_["abs_diff_python"]) > 1e-12 + 1e-6 * d_:
                ex_problems.append(f"{sid}: {c_['quantity']} abs_diff_python {c_['abs_diff_python']} != max|python-r| {d_}")
            for v in (c_["r"], c_["python"]):
                if _fmt(v) not in t:
                    ex_problems.append(f"{sid}: {c_['quantity']} value not on the page")
                    break
    elif sp["status"] == "partly measured":
        # a partly measured example carries comparison rows for what WAS compared, and must list what was not
        if not sp["comparison"]:
            ex_problems.append(f"{sid}: partly measured but carries no comparison rows")
        if not sp["not_verified"]:
            ex_problems.append(f"{sid}: partly measured but lists nothing under NOT VERIFIED")
    elif sp["comparison"]:
        ex_problems.append(f"{sid}: NOT VERIFIED example must not carry a comparison")
print(f"examples: {len(specs)} specs; problems: {len(ex_problems)}")
for x in ex_problems[:30]:
    print("  EXAMPLE", x)

# ---- wording: the word 'port' never appears in page text (code, preformatted blocks and verbatim quotes excluded)
_strip = _re.compile(r"<pre\b.*?</pre>|<code\b.*?</code>|<script\b.*?</script>|<style\b.*?</style>|<[^>]+>", _re.S)
portpages = []
for f in pages:
    txt = _html.unescape(_strip.sub(" ", f.read_text(encoding="utf-8")))
    if _re.search(r"(?<![A-Za-z])ports?(?![A-Za-z])|(?<![A-Za-z])ported", txt, _re.I):
        portpages.append(str(f.relative_to(ROOT)))
JARGON = _re.compile(r"\b(oracle|lanes?|W[2-6]|arc-loop|slice|guardian)\b", _re.I)
jargon_pages = []
for f in pages:
    if f.parent.name == "examples" or f.name in ("getting-started.html",):
        txt = _html.unescape(_strip.sub(" ", f.read_text(encoding="utf-8")))
        if JARGON.search(txt):
            jargon_pages.append(f"{f.relative_to(ROOT)}: {JARGON.search(txt).group(0)}")
print(f"example and getting-started pages with internal jargon: {len(jargon_pages)}")
for x in jargon_pages[:10]:
    print("  JARGON", x)
# ---- wording: no internal work-stream jargon anywhere in page text (all pages; quotes included, scripts and styles excluded)
_strip_all = _re.compile(r"<script\b.*?</script>|<style\b.*?</style>|<[^>]+>", _re.S)
JARGON_ALL = _re.compile(r"\b[WS][1-6]\b|MORNING|W\d-REPORT|PROVENANCE-|\blanes?\b|\bthe lead\b|planning/|\bm2/|development streams?")
jargon_all = []
for f in pages:
    m_ = JARGON_ALL.search(_html.unescape(_strip_all.sub(" ", f.read_text(encoding="utf-8"))))
    if m_:
        jargon_all.append(f"{f.relative_to(ROOT)}: {m_.group(0)}")
print(f"pages with internal work-stream jargon in page text: {len(jargon_all)}")
for x in jargon_all[:10]:
    print("  JARGON-ALL", x)
defn_problems = []
for _pg in ("index.html", "limitations.html"):
    _t = _html.unescape(_strip_all.sub(" ", (ROOT / _pg).read_text(encoding="utf-8")))
    if "NOT VERIFIED" not in _t or "not yet compared with R" not in _t and "has not yet been compared" not in _t and "have not yet compared" not in _t:
        defn_problems.append(_pg)
_gs_t = (ROOT / "getting-started.html").read_text(encoding="utf-8")
for _need in ("on PyPI", "PYTHONPATH=src python", "Reading this"):
    if _need not in _gs_t:
        defn_problems.append(f"getting-started.html lacks {_need!r}")
print(f"plain-language definition problems: {len(defn_problems)} {defn_problems}")
gs = (ROOT / "getting-started.html").read_text(encoding="utf-8")
ri = (ROOT / "reference" / "index.html").read_text(encoding="utf-8")
import_problems = []
for nm_, tx in (("getting-started", gs), ("reference/index", ri)):
    if "import metafor" not in tx or "using Metafor" not in tx:
        import_problems.append(nm_)
for n in names:
    tx = (ROOT / "reference" / f"{stem[n]}.html").read_text(encoding="utf-8")
    if "import metafor" not in tx or "using Metafor" not in tx:
        import_problems.append(f"reference/{n}")
print(f"pages missing 'import metafor' / 'using Metafor': {len(import_problems)}")
print(f"pages with the word 'port' in page text: {len(portpages)}")
for x in portpages[:10]:
    print("  PORT", x)
import extra_pages  # noqa: E402
import gen  # noqa: E402  (records and the status policy; importing it writes nothing)
extra_pages.ENTRY_LABEL = gen.entry_label_for

# ---- ONE status policy: the same function must carry the same label on every page ------------------------------------------
label_problems = []
SP_ = gen.SP
LABELS_SHOWN = set(SP_.DISPLAY.values())
ref_label, idx_label, ver_label = {}, {}, {}
_vt = (ROOT / "verification.html").read_text(encoding="utf-8")
for _m in _re.finditer(r'<tr id="([a-z_0-9]+)" data-label="([a-z]+)">(.*?)</tr>', _vt, _re.S):
    _b = _re.search(r'<span class="badge [a-z]+">([^<]*)</span>', _m.group(3))
    ver_label[_m.group(1)] = _b.group(1) if _b else None
    if _b and _b.group(1) != SP_.DISPLAY[_m.group(2)]:
        label_problems.append(f"verification: group {_m.group(1)} badge {_b.group(1)!r} is not the label for its key {_m.group(2)!r}")
for n in names:
    t = (ROOT / "reference" / f"{stem[n]}.html").read_text(encoding="utf-8")
    i0 = t.find("Measured against R")
    hm = _re.search(r'<div class="(?:status-ok|notice|status-nv)"><p><strong>([^<]*)</strong>', t[i0:]) if i0 >= 0 else None
    head = hm.group(1).rstrip(".") if hm else None
    if head is not None and head not in LABELS_SHOWN:
        label_problems.append(f"reference/{n}: headline {head!r} is not one of the shared labels")
    ref_label[n] = head
    im = _re.search(r'<tr><td><a href="' + _re.escape(stem[n]) + r'\.html"><code>' + _re.escape(n) + r'</code></a>(?:(?!</tr>).)*?<span class="badge [a-z]+"[^>]*>([^<]*)</span>', idx, _re.S)
    idx_label[n] = im.group(1) if im else None
    if idx_label[n] != head:
        label_problems.append(f"{n}: reference page says {head!r} but the Reference index says {idx_label[n]!r}")
    for k in gen.ASSIGN[n][1]:
        if ver_label.get(k) != head:
            label_problems.append(f"{n}: reference page says {head!r} but the Verification row {k} says {ver_label.get(k)!r}")
_cf = (ROOT / "compared-with-r.html").read_text(encoding="utf-8")
for _m in _re.finditer(r'<article class="cmp" id="([^"]+)">(.*?)</article>', _cf, _re.S):
    _lab = _re.search(r'<h3>.*?<span class="badge [a-z]+">([^<]*)</span>', _m.group(2), _re.S)
    _lab = _lab.group(1) if _lab else None
    for _l in _re.findall(r'href="reference/([^"]+)\.html"', _m.group(2)):
        _n = next((x for x in names if stem[x] == _l), None)
        if _n is None or _lab in (SP_.DISPLAY["nv"], "Not applicable") or ref_label.get(_n) == SP_.DISPLAY["nv"]:
            continue
        if _lab != ref_label.get(_n):
            label_problems.append(f"{_n}: Compared with R entry {_m.group(1)} says {_lab!r}, its reference page says {ref_label.get(_n)!r}")
# the "not reconciled" groups carry the one standard sentence on the Verification row and on every reference page of the group
for k in gen.REC:
    if gen.unreconciled(k):
        _row = _re.search(r'<tr id="' + k + r'" data-label.*?</tr>', _vt, _re.S)
        if not _row or SP_.NOT_RECONCILED not in _row.group(0):
            label_problems.append(f"verification: group {k} has counts that disagree but no 'Counts not reconciled' sentence")
        for n in names:
            if k in gen.ASSIGN[n][1] and SP_.NOT_RECONCILED not in (ROOT / "reference" / f"{stem[n]}.html").read_text(encoding="utf-8"):
                label_problems.append(f"reference/{n}: group {k} has counts that disagree but the page lacks the 'Counts not reconciled' sentence")
print(f"status-policy problems (same function, different label on different pages): {len(label_problems)}")
for x in label_problems[:30]:
    print("  LABEL", x)

# ---- blanket claims the site's own records contradict, and typed counts that must equal what the tables show ------------------
claim_problems = []
BLANKET = [(r"Tolerances were not loosened|tolerances? (?:were|was) not loosened", "blanket 'tolerances not loosened'"),
           (r"[Pp]lots? look similar", "'plots look similar to R'"), (r"decimal places?", "'decimal places' (differences are relative; say significant digits)"),
           (r"about 1e-14 or smaller", "typed bound 'about 1e-14 or smaller'"), (r"\bMatched: all\b", "'Matched: all'")]
for pg in ("limitations.html", "verification.html", "compared-with-r.html", "base-functions.html", "plots.html", "index.html"):
    tx = _html.unescape(_strip_all.sub(" ", (ROOT / pg).read_text(encoding="utf-8")))
    for pat, what in BLANKET:
        if _re.search(pat, tx):
            claim_problems.append(f"{pg}: {what}")
_vtxt = _html.unescape(_strip_all.sub(" ", _vt))
_pm = _re.search(r"Pairs: (\d+); DIFFER: (\d+); SAME: (\d+) \((\d+) of these.*?NOT COMPARABLE: (\d+)", _vtxt)
_flags = _re.findall(r"<td><strong>(DIFFER|SAME NUMBERS \(groups differ\)|SAME|NOT COMPARABLE)</strong>", _vt)
if not _pm:
    claim_problems.append("verification: Julia pair summary sentence not found")
else:
    got = (len(_flags), _flags.count("DIFFER"), _flags.count("SAME") + _flags.count("SAME NUMBERS (groups differ)"), _flags.count("SAME NUMBERS (groups differ)"), _flags.count("NOT COMPARABLE"))
    if tuple(int(x) for x in _pm.groups()) != got:
        claim_problems.append(f"verification: Julia pair summary {_pm.groups()} does not match the table {got}")
_nv_idx = sum(1 for n in names if idx_label.get(n) == SP_.DISPLAY["nv"])
_hm = _re.search(r"Against R: (\d+) of the (\d+) names", _html.unescape(_strip_all.sub(" ", (ROOT / "index.html").read_text(encoding="utf-8"))))
if not _hm or (int(_hm.group(1)), int(_hm.group(2))) != (len(names) - _nv_idx, len(names)):
    claim_problems.append(f"index: 'Against R' count {_hm.groups() if _hm else None} does not match the Reference index ({len(names) - _nv_idx} of {len(names)})")
for sid, sp in specs.items():
    pgt = (ROOT / "examples" / f"{sid}.html").read_text(encoding="utf-8")
    _rows = len(_re.findall(r"<tr><td><code>", pgt))
    _cm = _re.search(r"(\d+) compared quantities|(\d+) rows, (\d+) numeric comparisons", pgt)
    if _cm and int(_cm.group(1) or _cm.group(2)) != _rows:
        claim_problems.append(f"example {sid}: header says {_cm.group(0)!r} but the table has {_rows} rows")
    if sp["status"] != "measured":
        if "Why partly measured" not in pgt:
            claim_problems.append(f"example {sid}: partly measured but the page gives no reasons")
    _flat = " ".join(_html.unescape(_strip_all.sub(" ", pgt)).split())
    if "r_live" not in sp or " ".join(sp["r_live"].split()) not in _flat:
        claim_problems.append(f"example {sid}: the R-version statement (which R was run live) is missing")
    if "5.0-1" in " ".join(sp["not_verified"]) + sp["notes"] + sp["r_source"] and "5.0-1" not in sp.get("r_live", ""):
        claim_problems.append(f"example {sid}: the record mentions R 5.0-1 but the R-version statement does not")
import inspect as _insp
_ri = " ".join(_html.unescape(_strip_all.sub(" ", idx)).split())
_cm2 = _re.search(r"(\d+) exported names of metafor for Python \((\d+) functions, (\d+) constants, (\d+) types\)", _ri)
_cls = sum(1 for n in names if _insp.isclass(getattr(mp, n)))
_fn = sum(1 for n in names if callable(getattr(mp, n)) and not _insp.isclass(getattr(mp, n)))
if not _cm2 or tuple(int(x) for x in _cm2.groups()) != (len(names), _fn, len(names) - _fn - _cls, _cls):
    claim_problems.append(f"reference index: typed name counts {_cm2.groups() if _cm2 else None} do not match the package ({len(names)}, {_fn}, {len(names) - _fn - _cls}, {_cls})")
for _m in _re.finditer(r'<tr id="([a-z_0-9]+)" data-label="measured">(.*?)</tr>', _vt, _re.S):
    if SP_.NOT_RECONCILED in _m.group(2) or "no tolerance is recorded" in _m.group(2):
        claim_problems.append(f"verification: row {_m.group(1)} is labelled Measured but its own text gives a reason against it")
for pg in ("limitations.html", "plots.html", "index.html", "compared-with-r.html"):
    if _re.search(r"Every status is copied|are copied from the project", _html.unescape(_strip_all.sub(" ", (ROOT / pg).read_text(encoding="utf-8")))):
        claim_problems.append(f"{pg}: says statuses or counts are 'copied', but the labels are derived by the site rule")
print(f"claim and count problems: {len(claim_problems)}")
for x in claim_problems[:30]:
    print("  CLAIM", x)
extra_problems = extra_pages.check(ROOT, HERE, names, stem, _json.loads((HERE / "shared" / "name-map.json").read_text())["names"])
print(f"base-functions / compared-with-r problems: {len(extra_problems)}")
for x in extra_problems[:30]:
    print("  EXTRA", x)
print(f"html pages: {len(pages)} (reference pages: {sum(1 for f in pages if f.parent.name == 'reference' and f.name != 'index.html')})")
print(f"exports: {len(names)}; without page: {len(nopage)}; not in reference index: {len(noidx)}; without status label: {len(nolabel)}")
print(f"links: internal {internal} (with fragment {frag}), external {external} (not fetched); broken internal: {len(bad)}")
for b in bad[:30]:
    print("  BROKEN", b)
for lst, nm in ((nopage, "no page"), (noidx, "not in index"), (nolabel, "no label")):
    if lst:
        print(nm, lst)
sys.exit(1 if (bad or nopage or noidx or nolabel or nocross or badnav or nogpl or badsec or ex_problems or portpages or jargon_pages or jargon_all or import_problems or defn_problems or extra_problems or label_problems or claim_problems) else 0)
