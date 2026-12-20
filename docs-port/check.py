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

ROOT = Path(__import__("os").environ.get("SITE_HTML", str(HERE / "_build" / "html")))   # SITE_HTML: check a build in another folder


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
    if "NOT VERIFIED against R" not in t and not _re0.search(r"<strong>(Measured\.|Measured, \d+ cases? set aside\.|No R counterpart\.|Matches R, tolerance not recorded\.|Partly matches R\.|Checked against R \(translation test, \d+ of \d+\)\.)</strong>", t):
        nolabel.append(n)
    if "Compared with Julia" in t or '<div class="same-elsewhere">' not in t:   # each function page links R and the Julia version in one box, and shows no Julia comparison
        nocross.append(n)

import re as _re, json as _json, inspect as _insp0
NAV_WANT = ["Getting started", "Reference", "Analysis examples", "Plots", "Function map", "Tips", "Tips and notes", "Recipes", "Datasets", "Help", "FAQ", "Features", "Compared with R", "How closely we match R", "Verification", "Limitations", "News", "Updates", "Credits and links"]
badnav, nogpl = [], []
for f in pages:
    t = f.read_text(encoding="utf-8")
    m = _re.search(r'<nav class="nav"[^>]*>(.*?)</nav>', t, _re.S)
    got = _re.findall(r">([^<]+)</a>", m.group(1)) if m else []
    if got != NAV_WANT:
        badnav.append(str(f.relative_to(ROOT)))
    if f.name != "search.html" and not ("GPL-2.0-only" in t and "Wolfgang Viechtbauer" in t):
        nogpl.append(str(f.relative_to(ROOT)))
    if "Copyright (C) Wolfgang Viechtbauer (original R package metafor). Copyright (C) 2026 Shinichi Nakagawa, Yefeng Yang and Wolfgang Viechtbauer (Python version). GPL-2.0-only." not in _re.sub(r"\s+", " ", t):
        nogpl.append(str(f.relative_to(ROOT)) + " (copyright footer)")
PK = _json.loads((HERE / "shared" / "pkgdown-0031b3e.json").read_text())
want_h2 = [s["title"] for s in PK["sections"]] + ["Python-side types and helpers"]
try:
    import gen  # noqa: E402
except BaseException as _genx:      # E2 (17 December 2026): a wiring file or module that gen.py needs is missing or broken: one clean claim line, no traceback
    print(f"  CLAIM gen.py cannot be imported ({type(_genx).__name__}: {str(_genx)[:300]}): a file it needs is missing or invalid")
    sys.exit(1)
want_h2 = [w for w in want_h2 if any(gen.section_of(n) == w and not _insp0.isclass(getattr(mp, n)) for n in names)]   # a section with no Python name is not shown
ids = [_re.sub(r"[^a-z0-9]+", "-", w.lower()) for w in want_h2]
badsec = [i for i in ids if f'id="{i}"' not in idx]
print(f"navbar order wrong on {len(badnav)} pages; pages without GPL notice and credit: {len(nogpl)}; reference sections missing: {badsec}; function pages without the 'Same function elsewhere' box (or still with a Julia section): {len(nocross)}")
for x in badnav[:5]:
    print("  NAV", x)

# ---- examples: every page exists, is linked from the Examples index, and every claimed match is backed by a number in the spec
import html as _html
import gen  # noqa: E402  (records, the status policy and the example specs as the site uses them; importing it writes nothing)
EXD = HERE / "examples"
# the specs as shown on the site: gen.py may only make an example label more cautious (EX_NV_ADD), never stronger
specs = {i: gen.EXAMPLES[i] for i in sorted(gen.EXAMPLES)}
for _sid in sorted(f.stem for f in EXD.glob("*.json")):
    _raw = _json.loads((EXD / f"{_sid}.json").read_text())
    if _sid not in specs:
        print(f"  EXAMPLE {_sid}: spec not used by the site")
    elif _raw["status"] == "partly measured" and specs[_sid]["status"] == "measured":
        print(f"  EXAMPLE {_sid}: the site shows a stronger label than the spec")
exidx_f = ROOT / "r-check" / "examples" / "index.html"      # the evidence index; the lesson index is examples/index.html
exidx = exidx_f.read_text(encoding="utf-8") if exidx_f.exists() else ""
ex_problems = []
if not specs:
    ex_problems.append("no example specs")
for sid, sp in specs.items():
    pg = ROOT / "r-check" / "examples" / f"{sid}.html"     # the evidence page keeps the R code, the R output and the comparison tables
    if not pg.exists():
        ex_problems.append(f"{sid}: evidence page missing")
        continue
    if f'href="{sid}.html"' not in exidx:
        ex_problems.append(f"{sid}: not linked from r-check/examples/index.html")
    # the lesson at the original address: Python only, linked both ways, listed on the lessons index
    _lp = ROOT / "examples" / f"{sid}.html"
    if not _lp.exists():
        ex_problems.append(f"{sid}: lesson page missing")
    else:
        _lt = _lp.read_text(encoding="utf-8")
        _lidx = (ROOT / "examples" / "index.html").read_text(encoding="utf-8")
        if f'href="{sid}.html"' not in _lidx:
            ex_problems.append(f"{sid}: lesson not linked from examples/index.html")
        if f'href="../r-check/examples/{sid}.html' not in _lt:
            ex_problems.append(f"{sid}: lesson does not link to its evidence page")
        if f'href="../../examples/{sid}.html' not in pg.read_text(encoding="utf-8"):
            ex_problems.append(f"{sid}: evidence page does not link back to the lesson")
        if 'class="tabs"' in _lt or "tabpanel" in _lt or 'class="language-r' in _lt or "highlight-r" in _lt:
            ex_problems.append(f"{sid}: lesson shows language tabs or R code")
        _ltxt = " ".join(_html.unescape(_re.sub(r"<[^>]+>", "", _lt)).split())
        _lcode = (HERE / "outputs" / f"examples-{sid}.py").read_text(encoding="utf-8")   # the lesson reads the data by name (load_dataset); the output must equal the spec's
        for key, want in (("python_code", _lcode), ("python_output", sp["python_output"])):
            if " ".join(want.split()) not in _ltxt:
                ex_problems.append(f"{sid}: lesson does not show {key} verbatim")
        if "<th>R</th>" in _lt or "Python minus R" in _lt:
            ex_problems.append(f"{sid}: lesson shows an R column")
    t = pg.read_text(encoding="utf-8")
    want_badge = ">example: fully compared</span>" if sp["status"] == "measured" else ">example: partly compared</span>"
    if want_badge not in t:
        ex_problems.append(f"{sid}: status badge '{want_badge}' missing")
    if sp["status"] != "measured" and ">example: fully compared</span>" in t:
        ex_problems.append(f"{sid}: page says measured but spec status is {sp['status']!r}")
    if f">{'example: fully compared' if sp['status'] == 'measured' else 'example: partly compared'}</span>" not in exidx.split(f'href="{sid}.html"')[-1].split("</tr>")[0]:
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
    _pre = _re.findall(r'<div class="tabpanel p-(?:py|r)"><pre><code>(.*?)</code></pre></div>', t, _re.S)   # one tab pair: Python first, R second
    if len(_pre) < 2 or _html.unescape(_pre[0]) != sp["python_code"] or _html.unescape(_pre[1]) != sp["r_code"]:
        ex_problems.append(f"{sid}: Python code block differs from the spec")
    for key in ("r_code", "python_code", "python_output"):    # the R console output is not repeated: the compared numbers are the evidence
        if _html.escape(sp[key], quote=True) not in t:
            ex_problems.append(f"{sid}: {key} not shown verbatim")
    if sp.get("julia_output") and sp["julia_output"] not in (sp["python_output"] + sp["r_output"]) and _html.escape(sp["julia_output"], quote=True) in t:
        ex_problems.append(f"{sid}: the Julia output is shown (this site shows Python and R)")
    if "data_access" in sp and _html.escape(sp["data_access"], quote=True) not in t:
        ex_problems.append(f"{sid}: data_access note missing")
    if not ("GPL-2.0-only" in t and "Wolfgang Viechtbauer" in t):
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
JARGON_ALL = _re.compile(r"\bW(?:1[0-6]|[1-9])\b|[A-Za-z0-9_]+-REPORT\.md|\b(?:FINDINGS|CHECKED|SPEC)\.md\b|batch2-plots|\bS[1-6]\b(?! (?:methods?|classes|class|generics?))|MORNING|W\d-REPORT|PROVENANCE-|\blanes?\b|\bthe lead\b|planning/|\bm2/|development streams?|\bledgers?\b|\bsecond[- ]person\b|\bproject team\b|\bPY(?:FIX|GAP)\d|\bJL(?:FIX|GAP)\d|POSSIBLE-R-ISSUES|LEDGER-(?:python|julia)")
jargon_all = []
for f in pages:
    # verbatim code blocks (the translated example scripts, kept with every comment as in the repository) are not page prose
    _h0 = _re.sub(r'<div class="rd-verbatim[^"]*">.*?</pre></div>\s*</div>', " ", f.read_text(encoding="utf-8"), flags=_re.S)
    m_ = JARGON_ALL.search(_html.unescape(_strip_all.sub(" ", _h0)))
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
    if "import metafor" not in tx:
        import_problems.append(nm_)
for n in names:
    tx = (ROOT / "reference" / f"{stem[n]}.html").read_text(encoding="utf-8")
    if "import metafor" not in tx:
        import_problems.append(f"reference/{n}")
print(f"pages missing 'import metafor': {len(import_problems)}")
# stricter, case-sensitive pass over the whole page including code blocks: lower-case or capitalised 'port' as a word
# (PORT, the optimizer name, is upper case and allowed)
_wholeport = []
for f in pages:
    _raw = _html.unescape(_re.sub(r"<script\b.*?</script>|<style\b.*?</style>|<[^>]+>", " ", f.read_text(encoding="utf-8"), flags=_re.S))
    if _re.search(r"(?<![\w/.-])(?:port|Port)(?![\w/.-])", _raw):
        _wholeport.append(str(f.relative_to(ROOT)))
portpages = sorted(set(portpages) | set(_wholeport))
print(f"pages with the word 'port' in page text: {len(portpages)}")
for x in portpages[:10]:
    print("  PORT", x)
# ---- lane-prefixed names anywhere in the built HTML, including code blocks, scripts and attributes: identifiers such as
# a lane letter, digit and underscore prefix, module names such as W4Influence, root file names such as PROVENANCE-W4-bias or W4-EXPORTS-bias,
# and lane names in prose ("wave 3", "lane W2", "W2-REPORT").  A local weight sum named W1 in shown math code is not matched
# W1 alone is not a pattern; a bare W2 to W6 is.
LANE_RX = _re.compile(r"(?<![A-Za-z0-9])_?[wW][1-6]_[A-Za-z0-9_]+|(?<![A-Za-z0-9])W[1-6][A-Z][a-z]\w*|"
                      r"PROVENANCE-W[1-6]|(?<![A-Za-z0-9])W[1-6]-(?:EXPORTS|REPORT)|(?<![A-Za-z])(?:wave|lane|slice)\s+W?[1-6]\b|"
                      r"\bW[1-6]\s+(?:lane|group|plots?\b)|planning/w[1-6]\b|(?<![A-Za-z0-9_])W[2-6](?![A-Za-z0-9_])")
lane_hits = []
for f in sorted(ROOT.rglob("*")):
    if f.suffix not in (".html", ".js", ".json", ".txt", ".py", ".R", ".jl", ".md", ".csv", ".svg", ".xml"):
        continue
    m_ = LANE_RX.search(f.read_text(encoding="utf-8", errors="replace"))
    if m_:
        lane_hits.append(f"{f.relative_to(ROOT)}: {m_.group(0)}")
print(f"files with lane-prefixed names (identifiers, modules, root file names, lane words) anywhere, code blocks included: {len(lane_hits)}")
for x in lane_hits[:20]:
    print("  LANE", x)
import extra_pages  # noqa: E402
extra_pages.ENTRY_LABEL = gen.entry_label_for

# ---- ONE status policy: the same function must carry the same label on every page ------------------------------------------
label_problems = []
SP_ = gen.SP
LABELS_SHOWN = set(SP_.DISPLAY.values()) - {SP_.DISPLAY["tr"]}     # plus "Checked against R (translation test, N of M)": SP_.is_label
ref_label, idx_label, ver_label = {}, {}, {}
_vt = (ROOT / "verification.html").read_text(encoding="utf-8")
for _m in _re.finditer(r'<tr id="([A-Za-z_0-9]+)" data-label="([a-z]+)">(.*?)</tr>', _vt, _re.S):
    _b = _re.search(r'<span class="badge [a-z]+">([^<]*)</span>', _m.group(3))
    ver_label[_m.group(1)] = _b.group(1) if _b else None
    if _b and _b.group(1) != SP_.DISPLAY[_m.group(2)] and not (_m.group(2) == "measured" and SP_.key_of_display(_b.group(1)) == "mk"):
        label_problems.append(f"verification: group {_m.group(1)} badge {_b.group(1)!r} is not the label for its key {_m.group(2)!r}")
for n in names:
    t = (ROOT / "reference" / f"{stem[n]}.html").read_text(encoding="utf-8")
    i0 = t.find('id="compared-with-r"')
    hm = _re.search(r'<div class="(?:status-ok|notice|status-nv|status-tr|status-py)"><p><strong>([^<]*)</strong>', t[i0:]) if i0 >= 0 else None
    head = hm.group(1).rstrip(".") if hm else None
    if head is None:
        label_problems.append(f"reference/{n}: no 'Compared with R' status block")
    elif not SP_.is_label(head):
        label_problems.append(f"reference/{n}: headline {head!r} is not one of the shared labels")
    ref_label[n] = head
    im = _re.search(r'<tr><td><a href="' + _re.escape(stem[n]) + r'\.html"><code>' + _re.escape(n) + r'</code></a>(?:(?!</tr>).)*?<span class="badge [a-z]+"[^>]*>([^<]*)</span>', idx, _re.S)
    idx_label[n] = im.group(1) if im else None
    if idx_label[n] != head:
        label_problems.append(f"{n}: reference page says {head!r} but the Reference index says {idx_label[n]!r}")
    for k in gen.ASSIGN[n][1]:
        if ver_label.get(k) is None:      # E2 (17 December 2026): a group with no Verification row (the pages were built from other wiring files than the ones read now) is a problem to report, not a crash
            label_problems.append(f"{n}: the Verification page has no row for group {k}")
            continue
        # a name of noise_wire.json (R-noise names, rule of 12 December 2026) may read Measured while the group rows that cover it read weaker; its page says so
        if ver_label.get(k) != head and not (n in gen.WIRED_NAMES and SP_.key_of_display(head) == "mk" and SP_.ORDER[SP_.key_of_display(ver_label.get(k))] < SP_.ORDER["measured"]
                                             and "The group result above is unchanged" in t) \
                and not (n in gen.OWN_GROUP_NAMES and head == SP_.DISPLAY["measured"] and SP_.ORDER[SP_.key_of_display(ver_label.get(k))] < SP_.ORDER["measured"]
                         and 'id="own-groups-note"' in t and "labelled from its own groups alone" in t):     # per-name rule of 14 December 2026: the group rows keep their label, the page says why
            label_problems.append(f"{n}: reference page says {head!r} but the Verification row {k} says {ver_label.get(k)!r}")
_cf = (ROOT / "compared-with-r.html").read_text(encoding="utf-8")
for _m in _re.finditer(r'<article class="cmp" id="([^"]+)">(.*?)</article>', _cf, _re.S):
    _lab = _re.search(r'<h3>.*?<span class="badge [a-z]+">([^<]*)</span>', _m.group(2), _re.S)
    _lab = _lab.group(1) if _lab else None
    _h3x = _re.search(r"<h3>(.*?)</h3>", _m.group(2), _re.S)
    if _h3x and len([b for b in _re.findall(r'<span class="badge [a-z]+">([^<]*)</span>', _h3x.group(1)) if b != "not confirmed yet"]) > 1:
        continue    # several heading badges: each is checked against its own names in the loop below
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
# every label shown for a function: Compared-with-R headings (each name's badge, or the one heading badge), Name-here badges and the Plots table
for _m in _re.finditer(r'<article class="cmp" id="([^"]+)">(.*?)</article>', _cf, _re.S):
    _h3 = _re.search(r"<h3>(.*?)</h3>", _m.group(2), _re.S).group(1)
    _hb = _re.findall(r'<span class="badge [a-z]+">([^<]*)</span>(?: <span class="small">\(([^)]*)\)</span>)?', _h3)
    _hb = [(l, n) for l, n in _hb if l != "not confirmed yet"]
    _named = {}
    for _l in _re.findall(r'href="reference/([^"]+)\.html"', _m.group(2)):
        _n = next((x for x in names if stem[x] == _l), None)
        if _n is not None:
            _named[_n] = ref_label.get(_n)
    if len(_hb) > 1:
        for _l, _ns in _hb:
            for _n in [x.strip() for x in _ns.split(",")]:
                if _named.get(_n) != _l:
                    label_problems.append(f"Compared with R entry {_m.group(1)}: heading shows {_l!r} for {_n}, its reference page says {_named.get(_n)!r}")
    elif _hb and _hb[0][0] not in (SP_.DISPLAY["nv"], "Not applicable"):
        for _n, _rl in _named.items():
            if _rl != _hb[0][0]:
                label_problems.append(f"Compared with R entry {_m.group(1)}: heading shows {_hb[0][0]!r}, the reference page of {_n} says {_rl!r}")
    for _n, _l in _re.findall(r'<span class="badge [a-z]+" data-name="([^"]+)">([^<]*)</span>', _m.group(2)):
        if ref_label.get(_n) != _l:
            label_problems.append(f"Compared with R entry {_m.group(1)}: Name here shows {_l!r} for {_n}, its reference page says {ref_label.get(_n)!r}")
    if _re.search(r"status in the heading is the weakest|status above can be weaker", _m.group(2)):
        label_problems.append(f"Compared with R entry {_m.group(1)}: carries a 'status can be weaker' disclaimer")
for _n, _l in _re.findall(r'<tr data-name="([^"]+)"><td>.*?</td><td><span class="badge [a-z]+"[^>]*>([^<]*)</span>', (ROOT / "plots.html").read_text(encoding="utf-8")):
    if ref_label.get(_n) != _l:
        label_problems.append(f"plots: {_n} shows {_l!r}, its reference page says {ref_label.get(_n)!r}")
if len(_re.findall(r'<tr data-name="', (ROOT / "plots.html").read_text(encoding="utf-8"))) != len(gen.PLOT_NAMES):
    label_problems.append("plots: not every plot function has a Status cell")
print(f"status-policy problems (same function, different label on different pages): {len(label_problems)}")
for x in label_problems[:30]:
    print("  LABEL", x)

# ---- blanket claims the site's own records contradict, and typed counts that must equal what the tables show ------------------
claim_problems = []
for _jb in gen.JSON_BAD:      # merge c: a pinned overlay or evidence file that is not valid JSON (gen.py read it as empty)
    claim_problems.append(f"{_jb}: not valid JSON (the file is pinned; it must stay on file unedited)")
BLANKET = [(r"Tolerances were not loosened|tolerances? (?:were|was) not loosened", "blanket 'tolerances not loosened'"),
           (r"[Pp]lots? look similar", "'plots look similar to R'"), (r"decimal places?", "'decimal places' (differences are relative; say significant digits)"),
           (r"about 1e-14 or smaller", "typed bound 'about 1e-14 or smaller'"), (r"\bMatched: all\b", "'Matched: all'")]
for pg in ("limitations.html", "verification.html", "compared-with-r.html", "base-functions.html", "plots.html", "index.html"):
    tx = _html.unescape(_strip_all.sub(" ", (ROOT / pg).read_text(encoding="utf-8")))
    for pat, what in BLANKET:
        if _re.search(pat, tx):
            claim_problems.append(f"{pg}: {what}")
_vtxt = _html.unescape(_strip_all.sub(" ", _vt))
_tw = (ROOT / "three-way.html").read_text(encoding="utf-8")      # the evidence-group pairs moved to the three-way page
_pm = _re.search(r"Pairs: (\d+); DIFFER: (\d+); SAME: (\d+) \((\d+) of these.*?NOT COMPARABLE: (\d+).*?TYPE VS FUNCTIONS: (\d+)", _html.unescape(_strip_all.sub(" ", _tw)))
_flags = _re.findall(r"<td><strong>(DIFFER|SAME NUMBERS \(groups differ\)|SAME|NOT COMPARABLE|TYPE VS FUNCTIONS)</strong>", _tw)
if not _pm:
    claim_problems.append("three-way: Julia pair summary sentence not found")
else:
    got = (len(_flags), _flags.count("DIFFER"), _flags.count("SAME") + _flags.count("SAME NUMBERS (groups differ)"), _flags.count("SAME NUMBERS (groups differ)"), _flags.count("NOT COMPARABLE"), _flags.count("TYPE VS FUNCTIONS"))
    if tuple(int(x) for x in _pm.groups()) != got:
        claim_problems.append(f"three-way: Julia pair summary {_pm.groups()} does not match the table {got}")
_nv_idx = sum(1 for n in names if SP_.key_of_display(idx_label.get(n)) in ("nv", "tr", "norc"))
_hm = _re.search(r"Against R: (\d+) of the (\d+) names", _html.unescape(_strip_all.sub(" ", (ROOT / "index.html").read_text(encoding="utf-8"))))
if not _hm or (int(_hm.group(1)), int(_hm.group(2))) != (len(names) - _nv_idx, len(names)):
    claim_problems.append(f"index: 'Against R' count {_hm.groups() if _hm else None} does not match the Reference index ({len(names) - _nv_idx} of {len(names)})")
for sid, sp in specs.items():
    pgt = (ROOT / "r-check" / "examples" / f"{sid}.html").read_text(encoding="utf-8")
    _rows = len(_re.findall(r"<tr><td><code>", pgt))
    _cm = _re.search(r"(\d+) compared quantities|(\d+) rows, (\d+) numeric comparisons", pgt)
    if _cm and int(_cm.group(1) or _cm.group(2)) != _rows:
        claim_problems.append(f"example {sid}: header says {_cm.group(0)!r} but the table has {_rows} rows")
    if sp["status"] != "measured":
        if "Why partly compared" not in pgt:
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
for _m in _re.finditer(r'<tr id="([A-Za-z_0-9]+)" data-label="measured">(.*?)</tr>', _vt, _re.S):
    if SP_.NOT_RECONCILED in _m.group(2) or "no tolerance is recorded" in _m.group(2):
        claim_problems.append(f"verification: row {_m.group(1)} is labelled Measured but its own text gives a reason against it")
for pg in ("limitations.html", "plots.html", "index.html", "compared-with-r.html"):
    if _re.search(r"Every status is copied|are copied from the project", _html.unescape(_strip_all.sub(" ", (ROOT / pg).read_text(encoding="utf-8")))):
        claim_problems.append(f"{pg}: says statuses or counts are 'copied', but the labels are derived by the site rule")
# ---- the one status rule, recomputed here from the structured records WITHOUT calling status_policy.policy() ----------------------
class _KD(dict):
    def get(self, k, d=None):
        return SP_.key_of_display(k) or d
_KEY_OF_DISPLAY = _KD()
def _rule(st):
    # Measured: tolerance, cases, passes == cases, no gaps.  Matches R, tolerance not recorded: the same without a tolerance.
    # Partly matches R: anything else that has a record (a failure, a gap, a missing count, more passes than cases, reports that disagree).
    # A group whose only unmatched cases are set aside as R numerical noise (st["set_aside"] of them, all the unmatched cases) reads Measured, but only with a recorded tolerance.
    sa = st.get("set_aside", 0)
    allm = (st["cases"] is not None and st["passes"] is not None and st["passes"] + sa == st["cases"] and not st.get("unrec") and not st["gaps"]
            and (sa == 0 or st["tol"] is not None))
    return "partly" if not allm else ("matches" if st["tol"] is None else "measured")
_rows = {m_.group(1): (m_.group(2), m_.group(3)) for m_ in _re.finditer(r'<tr id="([A-Za-z_0-9]+)" data-label="([a-z]+)">(.*?)</tr>', _vt, _re.S)}
for k, st in gen.STRUCT.items():
    want = _rule(st)
    if gen.REC_STATUS[k][0] != want:
        claim_problems.append(f"rule: group {k} has own status {gen.REC_STATUS[k][0]!r}, the stated rule gives {want!r}")
    if k not in _rows:
        claim_problems.append(f"rule: group {k} has no Verification row")
        continue
    lab, body = _rows[k]
    if SP_.ORDER[lab] > SP_.ORDER[want]:
        claim_problems.append(f"rule: Verification row {k} says {lab!r}, stronger than the rule gives ({want!r})")
    if lab != gen.final_labels()["key"][k]:
        claim_problems.append(f"rule: Verification row {k} says {lab!r}, the weakest-member label is {gen.final_labels()['key'][k]!r}")
    _tl = _re.search(r'<span class="small tol">Tolerance: ([^<]*)</span>', body)
    if not _tl:
        claim_problems.append(f"rule: Verification row {k} has no Tolerance line")
        continue
    _tline = _html.unescape(_tl.group(1))
    if ("no tolerance is recorded" in body or _tline == "none recorded") and lab == "measured":
        claim_problems.append(f"rule: Verification row {k} records no tolerance but is labelled {lab!r}")
    if lab == "partly" and not _re.search(r"[Mm]atched: \d+ of \d+ recorded R cases|number of R cases is not stated|" + SP_.NOT_RECONCILED, body):
        claim_problems.append(f"rule: Verification row {k} is {SP_.DISPLAY['partly']!r} but does not say how many of how many matched")
    if st["tol"] is None and not st.get("tol_part") and _tline != "none recorded" and not any(k in f[4] for f in gen.TOL_FAMILIES):
        claim_problems.append(f"rule: Verification row {k} shows a tolerance ({_tline!r}) the record does not give")
# No R counterpart: listed apart with one line each; never given to a name that any record, translation test or recorded entry covers.  Measured, K cases set aside: K ids listed, and K equals the set-aside ids of the record.
_norc_names = [n for n in names if SP_.key_of_display(ref_label.get(n)) == "norc"]
_vsec = _vt.split('id="no-r-counterpart"', 1)[-1].split("</table>", 1)[0] if 'id="no-r-counterpart"' in _vt else ""
for n in names:
    if (n in _norc_names) != (f'href="reference/{stem[n]}.html"><code>{n}</code>' in _vsec):
        claim_problems.append(f"verification: {n} is {'' if n in _norc_names else 'not '}labelled No R counterpart but {'is not ' if n in _norc_names else 'is '}in the list of names with no R counterpart")
    if n in _norc_names and (gen.NAMEMAP[n]["r_names"] or gen.ASSIGN[n][1] or gen._TR_OF.get(n)):
        claim_problems.append(f"{n}: labelled No R counterpart although it has R names, an evidence group or a translation test")
for n in names:
    if SP_.key_of_display(ref_label.get(n)) == "mk":
        _ids = [i for _g, i in gen.name_set_aside(n)]
        _kk = int(_re.search(r"Measured, (\d+) case", ref_label[n]).group(1))
        _pg = (ROOT / "reference" / f"{stem[n]}.html").read_text(encoding="utf-8")
        if _kk != len(_ids) or not _ids or any(f"<code>{i}</code>" not in _pg for i in _ids):
            claim_problems.append(f"{n}: label says {ref_label[n]!r} but the page does not list exactly its {len(_ids)} set-aside case ids {_ids}")
        if n not in gen.WIRED_NAMES and any(gen.final_labels()["key"][k] != "measured" for k in gen.ASSIGN[n][1]):
            claim_problems.append(f"{n}: Measured with cases set aside but a group of the name is weaker than Measured")
# Name-level wiring (noise_wire.json, 12 December; setaside_wire.json, owner's rules R1-R4 of 12 December 2026), recomputed here from FRESH without name_set_aside_detail():
# a wired name may read "Measured, K cases set aside" while a covering group is weaker only if every covering group has a known list of ALL its failing ids, a tolerance and
# agreeing counts, and every failing id is a noise-table case, a setaside_wire.json case or a case of the record's own set-aside list; each non-noise case is listed on the page
# in one item that names its rule in plain words.  A setaside_wire.json entry that cannot take effect (failing ids not known, or a case that is not a failing case) is a problem.
_SA_PLAIN = {r: v[0] for r, v in gen.SETASIDE_RULES.items()}
for n in sorted(gen.WIRED_NAMES):
    _wire = {k: {it["case"]: it["rule"] for it in its} for k, its in (gen.SETASIDE_WIRE.get(n) or {}).get("cases", {}).items()}
    for k, _cs in _wire.items():
        _fr = gen.FRESH.get(k) or {}
        _st = gen.STRUCT[k]
        _fi = _fr.get("failed_ids") if _fr.get("failed_ids") is not None else (_fr.get("set_aside") or None)
        if _fi is None or _st["cases"] is None or _st["passes"] is None or len(_fi) != _st["cases"] - _st["passes"]:
            claim_problems.append(f"setaside_wire.json: {n}/{k}: the record does not list all its failing case ids (failed_ids {'missing' if _fi is None else len(_fi)}), so the entry cannot take effect")
            continue
        for c in _cs:
            if c not in _fi:
                claim_problems.append(f"setaside_wire.json: {n}/{k}: case {c!r} is not a failing case of the record")
    if SP_.key_of_display(ref_label.get(n)) != "mk" or all(gen.final_labels()["key"][k] == "measured" for k in gen.ASSIGN[n][1]):
        continue
    _noise = gen._noise_rows(n) if n in gen.NOISE_WIRE else {}
    _pg = (ROOT / "reference" / f"{stem[n]}.html").read_text(encoding="utf-8")
    _li = {_html.unescape(m_.group(2)): (m_.group(1), m_.group(3)) for m_ in _re.finditer(r'<li class="setaside-case" data-rule="([^"]+)" data-case="([^"]+)">(.*?)</li>', _pg, _re.S)}
    _n_sa = 0
    for k in gen.ASSIGN[n][1]:
        _fr, _st = gen.FRESH.get(k) or {}, gen.STRUCT[k]
        if _st["cases"] is None or _st["passes"] is None or _st.get("unrec"):
            claim_problems.append(f"{n}: wired to Measured but group {k} has no agreeing counts")
            continue
        if _st["cases"] == _st["passes"]:
            if gen.REC_STATUS[k][0] != "measured":
                claim_problems.append(f"{n}: wired to Measured but group {k}, with no failing case, is {gen.REC_STATUS[k][0]!r}")
            continue
        _fi = _fr.get("failed_ids") if _fr.get("failed_ids") is not None else (_fr.get("set_aside") or None)
        if _fi is None or len(_fi) != _st["cases"] - _st["passes"] or not _st["tol"] or _fr.get("tol_issue"):
            claim_problems.append(f"{n}: wired to Measured but group {k} has unknown failing ids, no tolerance or a tolerance issue")
            continue
        for c in _fi:
            _n_sa += 1
            if c in (_fr.get("set_aside") or []) or c in _noise.get(k, set()):
                _src = "record" if c in (_fr.get("set_aside") or []) else "noise"
            elif c in _wire.get(k, {}):
                _src = _wire[k][c]
            else:
                claim_problems.append(f"{n}: wired to Measured but failing case {c!r} of group {k} is set aside under no rule")
                continue
            if _src in _SA_PLAIN and (c not in _li or _li[c][0] != _src or f"<strong>{_html.escape(_SA_PLAIN[_src])}</strong>" not in _li[c][1]
                                      or "Evidence:" not in _li[c][1] or "Note:" not in _li[c][1]):
                claim_problems.append(f"{n}: set-aside case {c!r} ({_src}) has no visible item naming its rule ({_SA_PLAIN[_src]}) with evidence and note on the page")
    if _n_sa != int(_re.search(r"Measured, (\d+) case", ref_label[n]).group(1)):
        claim_problems.append(f"{n}: label says {ref_label[n]!r} but its covering groups have {_n_sa} failing cases")
# Superseding entries (setaside_supersede_36fd8e7f.json): each replaces an earlier setaside_wire.json entry that stays on file unedited.  Recomputed here from the evidence TSV that the
# entry names: the note must EQUAL a template built from the TSV row (so a wrong figure, a wrong count or an added sentence fails), the evidence must name the commit of the TSV, the
# page must print the later note and NOT the earlier one, and setaside_wire.json must still be the file of e231a4a7 (SHA-256 pinned below, not read from the working file).
# Negative controls: a changed figure, a changed element count and an added sentence are each rejected.  Also: the figures were measured at 36fd8e7f, so `git diff 36fd8e7f <build commit>
# -- src tests` must be empty (skipped with a message when the clone lacks that commit).
import csv as _csv
import hashlib as _hl
# merge d (17 December 2026): the source and test files that differ at the build commit from the commits the older set-aside evidence was measured at, because of py-ranef-16dec (the columns of the ranef_mv tables are named
# as R names them in to_dict(); no value changes; tests/port/oracle_ranef_names, test_ranef_mv_rnames_live.py) and py-forest-16dec (a new live-R test of forest; no source change).  None of the three touches an anova,
# vif, L1 (bias-test, pf, plots-lane) or CM.EL figure: the lanes that carry them were re-run at the merged package with identical outcomes (py-ranef-16dec/lane-others: wp5, ri, mh identical).
# Follow-up (17 December 2026): the allowance is PINNED, not a list of paths.  A path counts as allowed only while its content at HEAD is the exact git object pinned here (blob id for a file, tree id for a folder) and
# the worktree copy has no uncommitted change; the source file in addition must differ from the older commits by exactly the pinned changed lines (SHA-256 of its "+" and "-" lines, identical against 36fd8e7f,
# d85341f4, cb36cd69, d4133665 and d6415bd8).  Any other edit of one of these files, committed or not, makes the three guards below (anova identity, vif, L1) report a claim problem again.
import subprocess as _sp
_MERGE_D_SRC = "src/metafor/tr_other_rma_mv_extractor_diagnostic_methods.py"
_MERGE_D_PINS = {_MERGE_D_SRC: "e109bab7fddbff3ad3a493c3547d3c7776239456", "tests/port/oracle_ranef_names": "3152b92e24cbbdf782a4308290d576ca234be9d3",
                 "tests/port/test_ranef_mv_rnames_live.py": "686f8b2e97dd6c01f746178191c9eaa5c4cb1720", "tests/port/test_forest_dots_na_live_r.py": "35484e8f90d97166e85210c73f8604411268560a"}
_MERGE_D_HUNK_SHA = "872ad4c4539443e8b9441d233edb76f63573d0cc2a3d9a9c3e6a69c122fd0528"
_MERGE_D_GIT = lambda *a: __import__("subprocess").run(["git", "-C", str(gen.HERE.parent), *a], capture_output=True, text=True)


def _merge_d_ok(f_, _oid=None):
    """True iff f_ is one of the pinned merge-d paths AND its pinned git object is what HEAD holds (and the worktree copy is unchanged).  _oid (a test hook for the negative control) replaces the object id read from HEAD."""
    for _p, _pin in _MERGE_D_PINS.items():
        if f_ == _p or f_.startswith(_p + "/"):
            _h = _oid if _oid is not None else _MERGE_D_GIT("rev-parse", f"HEAD:{_p}").stdout.strip()
            _st = _MERGE_D_GIT("status", "--porcelain", "--", _p)
            return _h == _pin and _st.returncode == 0 and not _st.stdout.strip()
    return False
# E2 (17 December 2026): the src/tests of the integrated package differ from the commits at which the vif, forest, L1 and anova figures were measured by the commits of py-dfo, py-nlopt, py-l8 and E1.  The allowance is PINNED:
# the changed lines of `git diff -U0 <measured commit> HEAD -- src tests` must hash to the value in e2_srcdiff_pins_17dec.json (itself pinned by SHA-256 in e2_pins_17dec.json), and the worktree of src and tests must be clean.
# This says the source is the pinned one; it does NOT say the port values are unchanged.  What was re-run at the integrated source is listed in NOTES.md of py-e2-16dec (lanes fits, pc, aw, pf, rp, ps, rt, us, ri, as, wp5, mh,
# pd, gl, infl bias part); the plots lane (forest f.mods2, labbe) and the L1 confint_selmodel groups were not re-run, so those entries rest on the pinned diff and on the R evidence only.
_E2_SRCDIFF_FILE = gen.HERE / "e2_srcdiff_pins_17dec.json"


def _e2_srcdiff_hash(_base, _head="HEAD"):
    _d = _MERGE_D_GIT("diff", "-U0", _base, _head, "--", "src", "tests")
    return _hl.sha256(_d.stdout.encode("utf-8")).hexdigest() if _d.returncode == 0 else None


def _e2_diff_ok(_base, _pins=None, _hash=None):
    """True iff the changed lines of src and tests against _base are exactly the pinned ones and the worktree of src and tests is clean.  _pins/_hash: hooks for the negative controls."""
    try:
        _p = _pins if _pins is not None else _json.loads(_E2_SRCDIFF_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    _h = _hash if _hash is not None else _e2_srcdiff_hash(_base)
    _st = _MERGE_D_GIT("status", "--porcelain", "--", "src", "tests")
    _clean = _st.returncode == 0 and not _st.stdout.strip()
    if bool(_h) and _p.get(_base) == _h and _clean:
        return True
    # p100 (20 December 2026, py-merge-p100-20dec): a second pinned allowance for the merge head, p100_srcdiff_pins_20dec.json (itself pinned in p100_pins_20dec.json), read only when the e2 pins are the
    # ones on file (the controls that pass their own pins never reach it).  Same rule: the changed lines must hash to the pinned value and src and tests must be clean.  What was re-run at the source of the
    # merge head is listed in planning/w5/py-merge-p100-20dec/NOTES.md (the lane comparisons of py-p100-a, 4465222c; the E2b package values re-measured at the merge head).
    if _pins is None:
        try:
            _p2 = _json.loads((gen.HERE / "p100_srcdiff_pins_20dec.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return False
        if bool(_h) and _p2.get(_base) == _h and _clean:
            return True
        # py-p100-profile2-20dec (20 December 2026): a third pinned allowance for the head of that lane, pp2_srcdiff_pins_20dec.json (itself pinned in pp2_pins_20dec.json, read by check_pp2.py).  Same rule.
        # What was run at that source (the E2b package values again, equal to the bit; the 59 profile cases; the rma_mv cases of the fits comparison): planning/w5/py-p100-profile2-20dec/NOTES.md.
        try:
            _p3 = _json.loads((gen.HERE / "pp2_srcdiff_pins_20dec.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return False
        return bool(_h) and _p3.get(_base) == _h and _clean
    return False


_SUP_BASE_SHA = "c071a55dddf093e4cbba8523367cdfd645e9dea7af6f93992d3949157f037573"      # git show e231a4a7:docs-port/setaside_wire.json | shasum -a 256
_SUP_BASE_BYTES = (gen.HERE / "setaside_wire.json").read_bytes()
if _hl.sha256(_SUP_BASE_BYTES).hexdigest() != _SUP_BASE_SHA:
    claim_problems.append("setaside_wire.json is not the file of e231a4a7 (SHA-256 differs from the pinned value): the earlier set-aside entries must stay on file unedited")
_SUP_BASE = _json.loads(_SUP_BASE_BYTES.decode("utf-8"))
_SUP_MOVE = "gap_port_vs_R (abs, tightest element)"
_SUP_R = "R_max_move_over_20_seeds (same element)"
_SUP_RATIO = "min_over_failing_elements(move/gap)"
_SUP_NA = "R_NA_seeds (max over failing elements)"
_SUP_VERD = "R1_verdict_at_36fd8e7f"


def _sup_template(_r):
    """The note the TSV row supports, word for word (None for a verdict that is neither NOISE nor NA-POSITION)."""
    _n = _r["n_failing_elements"]
    _head = f"Measured at commit {_r['port']} of this package (14 December 2026): "
    if _r[_SUP_VERD].startswith("NOISE"):
        _cnt = "the failing element" if _n == "1" else "both failing elements" if _n == "2" else f"all {_n} failing elements"
        return (_head + f"R moves at least the gap at {_cnt} over 20 seeds (smallest move/gap {_r[_SUP_RATIO]}; at the tightest element {_r['tightest_element']} the gap is {_r[_SUP_MOVE]} "
                f"and R's largest move is {_r[_SUP_R]}); R is never NA at those elements. This replaces the figures of the earlier note on file, which were measured on an earlier source.")
    if _r[_SUP_VERD].startswith("NA-POSITION"):
        return (_head + f"this package returns NA where R returns a number, at {_n} element{'s' if _n != '1' else ''} ({_r['tightest_element']}); R itself is NA in {_r[_SUP_NA]} of 20 seeds. "
                "The numeric move-to-gap rule is not defined at a position where one side is NA, so this case rests on the NA clause of R1 alone. "
                "The owner accepted the NA clause for these cases on 14 December 2026.")
    return None


def _sup_problems(_n, _k, _c, _it, _old):
    _ps = []
    _m = _re.search(r"file (\S+\.tsv) in the repository", _it["evidence"])
    _f = gen.HERE / _m.group(1) if _m else None
    if not _f or not _f.exists():
        return [f"{_n}/{_k}/{_c}: the evidence file {_m.group(1) if _m else None!r} is not in the documentation folder"]
    _rows = {(_r["record_group"], _r["case_id"]): _r for _r in _csv.DictReader(_f.open(encoding="utf-8"), delimiter="\t")}
    _r = _rows.get((_k, _c))
    if _r is None:
        return [f"{_n}/{_k}/{_c}: no row in {_f.name}"]
    _t = _it["note"]
    if f"commit {_r['port']}" not in _it["evidence"]:
        _ps.append(f"{_n}/{_k}/{_c}: evidence must name commit {_r['port']}")
    _tp = _sup_template(_r)
    if _tp is None:
        _ps.append(f"{_n}/{_k}/{_c}: TSV verdict {_r[_SUP_VERD]!r} is neither NOISE nor NA-POSITION")
    elif _t != _tp:
        _ps.append(f"{_n}/{_k}/{_c}: the note differs from the note the TSV row supports")
    elif _r[_SUP_VERD].startswith("NOISE") and not (float(_r[_SUP_RATIO]) >= 1 and _r[_SUP_NA] == "0"):
        _ps.append(f"{_n}/{_k}/{_c}: the numeric R1 claim does not follow from the TSV row")
    if _r["valid_seeds/seeds"] != "20/20" or _r["seed0_vs_stored_R_maxrel"] != "0" or "20 seeds" not in _it["evidence"]:
        _ps.append(f"{_n}/{_k}/{_c}: TSV does not show 20 valid seeds with seed 0 reproducing the stored R value")
    _b = [x for x in _SUP_BASE[_n]["cases"][_k] if x["case"] == _c]
    if _b != [_old]:
        _ps.append(f"{_n}/{_k}/{_c}: the earlier entry is no longer on file unedited in setaside_wire.json")
    return _ps


_sup_real = 0
_sup_live = {_x: _y for _x, _y in gen.SETASIDE_SUPERSEDED.items() if _x not in gen.SETASIDE_RETIRED}      # 17 December 2026 (E2): a superseding note whose case now matches is retired (setaside_retired_e2_17dec.json) and no longer on the page
for (_n, _k, _c), _old in sorted(_sup_live.items()):
    _it = next(x for x in gen.SETASIDE_WIRE[_n]["cases"][_k] if x["case"] == _c)
    _spp = _sup_problems(_n, _k, _c, _it, _old)
    _sup_real += len(_spp)
    claim_problems += _spp
    _pg = (ROOT / "reference" / f"{stem[_n]}.html").read_text(encoding="utf-8")
    _li = {_html.unescape(m_.group(1)): _html.unescape(m_.group(2)) for m_ in _re.finditer(r'<li class="setaside-case" data-rule="[^"]+" data-case="([^"]+)">(.*?)</li>', _pg, _re.S)}
    if gen.local_commits(_it["note"]) not in _li.get(_c, "") or gen.local_commits(_old["note"]) in _li.get(_c, "") or gen.local_commits(_old["evidence"]) in _li.get(_c, ""):     # pages name commits as local commits (gen.local_commits)
        claim_problems.append(f"{_n}/{_k}/{_c}: the page must print the superseding note and evidence and not the earlier ones")
_sup_items = sorted(_sup_live.items())
_sup_ctl = []
for _slab, _sfn in (("changed figure", lambda _t: _re.sub(r"\d\.\d{4}|(\d+) of 20", "9.9999", _t, count=1)),
                  ("changed element count", lambda _t: _re.sub(r"the failing element|both failing elements|all \d+ failing elements|at \d+ element", lambda m: "all 9 failing elements" if m.group(0).startswith(("the", "both", "all")) else "at 9 element", _t, count=1)),
                  ("added sentence", lambda _t: _t + " R was NA in no seed of any other case.")):
    _shit = 0
    for (_n, _k, _c), _old in _sup_items:
        _it = next(x for x in gen.SETASIDE_WIRE[_n]["cases"][_k] if x["case"] == _c)
        _bad = dict(_it, note=_sfn(_it["note"]))
        _shit += bool(_bad["note"] != _it["note"] and _sup_problems(_n, _k, _c, _bad, _old))
    _sup_ctl.append((_slab, _shit))
    if _shit != len(_sup_items):
        claim_problems.append(f"negative control failed: '{_slab}' rejected for {_shit} of {len(_sup_items)} superseding notes")
print(f"negative controls (superseding notes): {_sup_ctl}; real notes -> {_sup_real} problem(s)")
print(f"superseding set-aside entries: {len(gen.SETASIDE_SUPERSEDED)} on file, {len(_sup_live)} live ({len(gen.SETASIDE_SUPERSEDED) - len(_sup_live)} retired in E2)")
_gitroot = gen.HERE.parent
_chk = lambda *a: _sp.run(["git", "-C", str(_gitroot), *a], capture_output=True, text=True)
# 15 December 2026 (docs-wire-py-15dec): src changed after 36fd8e7f (commits up to d85341f4: trimfill, rma_mv R order, glmm exact arithmetic).  The port side of the 7 anova
# cases was run again at d85341f4 (full-lane reruns of the fits, pc and argsweep comparisons) and every value is identical to the 36fd8e7f values the TSV figures were computed from
# (the R side, 20 jittered R runs, does not depend on the package).  The guard therefore accepts either an empty `git diff 36fd8e7f <build>` or an empty `git diff d85341f4 <build>`
# together with the identity file below listing all 7 cases as identical.
_ANOVA_ID = gen.HERE / "records" / "setaside-evidence-15dec" / "anova-port-d85341f4" / "anova-identity-d85341f4.json"
_ANOVA_CASES = {"fits:anova/att-ls", "fits:lsanova/bcg-att", "pc:l_1/anova/att2", "pc:l_1/anova/Z", "pc:l_3/anova/att2", "aw:anova.rma/ls/att", "aw:anova.rma/ls/Z"}
if not _sup_live:
    print("src/tests unchanged since 36fd8e7f: SKIPPED (E2: every superseding anova note is retired, so no anova figure rests on that commit)")
elif _chk("cat-file", "-e", "36fd8e7f^{commit}").returncode != 0 or _chk("rev-parse", "HEAD").returncode != 0:
    print("src/tests unchanged since 36fd8e7f: SKIPPED (this checkout has no commit 36fd8e7f or no git history)")
else:
    _shead = _chk("rev-parse", "HEAD").stdout.strip()
    _sdd = _chk("diff", "--stat", "36fd8e7f", _shead, "--", "src", "tests")
    print(f"git diff 36fd8e7f {_shead[:8]} -- src tests: {'empty' if _sdd.returncode == 0 and not _sdd.stdout.strip() else 'NOT EMPTY'}")
    if _sdd.returncode != 0 or _sdd.stdout.strip():
        _vp_allowed = ("src/metafor/tr_r_style_printing_of_bias_heterogeneity_influence_results.py", "tests/port/test_vif_ls_print_16dec.py", "tests/port/oracle_vif_print_16dec/")     # 16 December 2026: the print path of vif for rma.ls fits (and its tests) cannot change an anova value
        _ok_ref = None
        for _ref, _idf in (("d6415bd8", gen.HERE / "records" / "setaside-evidence-16dec" / "anova-port-d6415bd8" / "anova-identity-d6415bd8.json"), ("d4133665", gen.HERE / "records" / "setaside-evidence-16dec" / "anova-port-d4133665" / "anova-identity-d4133665.json"), ("d85341f4", _ANOVA_ID)):
            _sdd2 = _chk("diff", "--stat", _ref, _shead, "--", "src", "tests") if _chk("cat-file", "-e", f"{_ref}^{{commit}}").returncode == 0 else None
            _sdd2n = _chk("diff", "--name-only", _ref, _shead, "--", "src", "tests") if _sdd2 is not None else None
            _sdd2_only_vp = _sdd2n is not None and _sdd2n.returncode == 0 and all(f_.startswith(_vp_allowed) or _merge_d_ok(f_) for f_ in _sdd2n.stdout.split())
            _idj = _json.loads(_idf.read_text(encoding="utf-8")) if _idf.exists() else {}
            _id_ok = set(_idj) == _ANOVA_CASES and all(v.get("identical") is True for v in _idj.values())
            print(f"git diff {_ref} {_shead[:8]} -- src tests: {'empty' if _sdd2 is not None and _sdd2.returncode == 0 and not _sdd2.stdout.strip() else ('only the vif print path' if _sdd2_only_vp else 'NOT EMPTY or commit absent')}; "
                  f"anova port values at {_ref} identical to 36fd8e7f: {sum(v.get('identical') is True for v in _idj.values())} of {len(_ANOVA_CASES)}")
            if _sdd2 is not None and _sdd2.returncode == 0 and (not _sdd2.stdout.strip() or _sdd2_only_vp) and _id_ok:
                _ok_ref = _ref
                break
        if _ok_ref is None:
            claim_problems.append(f"src or tests differ between 36fd8e7f (where the anova figures were measured) and the build commit {_shead[:8]}, and the identity of the anova port values is not shown for it: rerun the anova evidence")
# Pinned merge-d allowance (follow-up of 17 December 2026): the changed lines of the source file against an older commit must be exactly the pinned ones; negative controls: an edited source file, an edited test file and a path
# that is not pinned must each be refused by _merge_d_ok (the edit is simulated by the git object id of the edited content, so nothing on disk changes; an uncommitted edit of the real file is refused through git status).
_md_ctl = []
if _chk("cat-file", "-e", "d85341f4^{commit}").returncode == 0 and _chk("rev-parse", "HEAD").returncode == 0:
    import hashlib as _hl2
    _md_d = _MERGE_D_GIT("diff", "-U0", "d85341f4", "HEAD", "--", _MERGE_D_SRC)
    _md_lines = [l_ for l_ in _md_d.stdout.splitlines() if l_[:1] in "+-" and not l_.startswith(("+++", "---"))]
    _md_sha = _hl2.sha256(("\n".join(_md_lines) + "\n").encode()).hexdigest()
    if _md_d.returncode != 0 or _md_sha != _MERGE_D_HUNK_SHA:
        claim_problems.append(f"{_MERGE_D_SRC}: the lines changed against d85341f4 are not the pinned change (SHA-256 {_md_sha[:12]}, pinned {_MERGE_D_HUNK_SHA[:12]})")
    for _p in _MERGE_D_PINS:
        if not _merge_d_ok(_p + ("/x" if _p.endswith("ranef_names") else "")):
            claim_problems.append(f"{_p}: not the content pinned for merge d (git object at HEAD) or has uncommitted changes")
    _src_txt = (gen.HERE.parent / _MERGE_D_SRC).read_text(encoding="utf-8")
    def _oid_of(t_):
        return _sp.run(["git", "hash-object", "--stdin"], input=t_, capture_output=True, text=True, cwd=str(gen.HERE.parent)).stdout.strip()
    _md_ctl.append(("edited source file", not _merge_d_ok(_MERGE_D_SRC, _oid=_oid_of(_src_txt + "\n# edit\n"))))
    _md_ctl.append(("edited source file, one character changed in the pinned change", not _merge_d_ok(_MERGE_D_SRC, _oid=_oid_of(_src_txt.replace("pi.lb", "pi.lx", 1)))))
    _md_ctl.append(("edited live-R test", not _merge_d_ok("tests/port/test_ranef_mv_rnames_live.py", _oid=_oid_of("changed"))))
    _md_ctl.append(("path that is not pinned", not _merge_d_ok("src/metafor/rma_mv.py")))
    if not all(x[1] for x in _md_ctl):
        claim_problems.append(f"negative control (pinned merge-d allowance): not every edit was refused: {_md_ctl}")
    print(f"pinned merge-d allowance: changed lines of {_MERGE_D_SRC} vs d85341f4 = pinned ({_md_sha[:12]}); negative controls refused: {sum(x[1] for x in _md_ctl)} of {len(_md_ctl)}")
else:
    print("pinned merge-d allowance: SKIPPED (no git history or no commit d85341f4)")
# Retired set-aside entries (setaside_retired_d85341f4.json, 15 December 2026): recomputed here from the pinned setaside_wire.json bytes (not gen's pruned copy), FRESH and the record file:
# each retired entry is an entry on file (same case and rule), its case is not among the group's failing ids (which are known and complete), the record read now lists it as changed
# to matched in its 15 December rerun, and the name's page does not list it as set aside.  Negative control: retiring a case that still fails (one per name that still has one) is rejected.
def _ret_problems(_n, _k, _it):
    _ps = []
    _on = [x for x in (((_SUP_BASE.get(_n) or {}).get("cases") or {}).get(_k) or []) if x["case"] == _it["case"]]
    if len(_on) != 1 or _on[0]["rule"] != _it["rule"]:
        _ps.append(f"retired {_n}/{_k}/{_it['case']}: not one entry of the same case and rule on file in setaside_wire.json")
    _fr, _st = gen.FRESH.get(_k) or {}, gen.STRUCT[_k]
    _fi = _fr.get("failed_ids")
    if _fi is None or _st["cases"] is None or _st["passes"] is None or len(_fi) != _st["cases"] - _st["passes"]:
        _ps.append(f"retired {_n}/{_k}/{_it['case']}: the failing ids of the group are not known")
    elif _it["case"] in _fi:
        _ps.append(f"retired {_n}/{_k}/{_it['case']}: the case still fails")
    _rf = gen.FR.DIR / _it["record"]
    _rj = _json.loads(_rf.read_text(encoding="utf-8")) if _rf.exists() else {}
    _fl = {"to_matched": list((_rj.get("rerun_15dec_flips") or {}).get("to_matched") or []) + list((_rj.get("rerun_16dec_flips") or {}).get("to_matched") or []) + list((_rj.get("rerun_17dec_flips") or {}).get("to_matched") or [])}
    if _it["case"] not in (_fl.get("to_matched") or []) or (_it["record"] != gen.FR._F.get(_fr.get("file_id")) and gen._RETIRE_REC_ALIAS.get(_it["record"]) != gen.FR._F.get(_fr.get("file_id"))):
        _ps.append(f"retired {_n}/{_k}/{_it['case']}: the record read now does not show the case changed to matched in its 15 December rerun")
    return _ps


_ret = {}
for _RET_FILE in (gen.HERE / "setaside_retired_d85341f4.json", gen.HERE / "setaside_retired_r21_16dec.json", gen.HERE / "setaside_retired_merge_c_16dec.json", gen.HERE / "setaside_retired_e2_17dec.json"):
    for _rn, _rw in (gen._jload(_RET_FILE) if _RET_FILE.exists() else {}).items():
        for _rk, _ri in _rw["cases"].items():
            _ret.setdefault(_rn, {"cases": {}})["cases"].setdefault(_rk, []).extend(_ri)
_ret_n = 0
for _n, _w in sorted(_ret.items()):
    _pg = (ROOT / "reference" / f"{stem[_n]}.html").read_text(encoding="utf-8")
    _listed = {_html.unescape(m_.group(1)) for m_ in _re.finditer(r'<li class="setaside-case" data-rule="[^"]+" data-case="([^"]+)">', _pg)}
    for _k, _its in _w["cases"].items():
        for _it in _its:
            _ret_n += 1
            claim_problems += _ret_problems(_n, _k, _it)
            if _it["case"] in _listed:
                claim_problems.append(f"retired {_n}/{_k}/{_it['case']}: the page still lists the case as set aside")
            if (_n, _k, _it["case"]) not in gen.SETASIDE_RETIRED:
                claim_problems.append(f"retired {_n}/{_k}/{_it['case']}: gen.py did not retire it")
_ret_ctl = []
for _n, _w in sorted(_SUP_BASE.items()):
    for _k, _its in _w["cases"].items():
        _fi = (gen.FRESH.get(_k) or {}).get("failed_ids") or []
        _still = [x for x in _its if x["case"] in _fi]
        if _still and _n in _ret:
            _bad = dict(case=_still[0]["case"], rule=_still[0]["rule"], record=gen.FR._F.get((gen.FRESH.get(_k) or {}).get("file_id")), note="x")
            _ret_ctl.append((_n, _k, _bad["case"], bool(_ret_problems(_n, _k, _bad))))
if not _ret_ctl or not all(x[3] for x in _ret_ctl):
    claim_problems.append(f"negative control (retired entries): a still-failing case was not rejected, or no control could be made: {_ret_ctl}")
print(f"retired set-aside entries: {_ret_n} (gen retired {len(gen.SETASIDE_RETIRED)}); negative control, still-failing case rejected: {sum(x[3] for x in _ret_ctl)} of {len(_ret_ctl)}")
# Added entries (setaside_add_vif_16dec.json, 16 December 2026): the 12 failing cases of the name vif, set aside under R1 on the 20-seed R jitter run of 16 December 2026.  Recomputed here from
# the evidence TSV: the note must EQUAL a template built from the TSV row (a wrong figure, count or an added sentence fails); the TSV row must show 20 valid seeds, seed 0 reproducing the stored R
# value, and a NOISE verdict that follows from its own figures (smallest move/gap >= 1) or an NA-POSITION verdict; the case must be a failing case of its group; both files are pinned by SHA-256;
# setaside_wire.json stays the pinned file of e231a4a7; the figures were measured at d85341f4, so `git diff d85341f4 <build commit> -- src tests` must be empty (skipped when the clone lacks the commit).
# Negative controls: a changed figure, an added sentence, a case that is not failing and a TSV row of verdict NOT NOISE are each rejected.
_ADD_FILE = gen.HERE / "setaside_add_vif_16dec.json"
_ADD_TSV = gen.HERE / "records" / "setaside-evidence-16dec" / "vif-r1" / "vif-r1-16dec.tsv"
_ADD_PINS = {_ADD_FILE: "b467310bfce485766dbb0de0f351debcbc2c1a6d0f6b181677f4f1070390e7a7", _ADD_TSV: "f9e3c4002f59be607617444b14d1a3c74f683820d8fb81b6dfb91da2eb00e037"}
for _f, _sha in _ADD_PINS.items():
    if not _f.exists() or _hl.sha256(_f.read_bytes()).hexdigest() != _sha:
        claim_problems.append(f"{_f.name}: missing or not the file pinned for the 16 December 2026 vif entries (SHA-256)")
_ADD_EV = ("file records/setaside-evidence-16dec/vif-r1/vif-r1-16dec.tsv in the repository's documentation folder (R metafor 5.3-4, 20 seeds, run 16 Dec 2026 against this package at commit "
           "d85341f4; seed 0 reproduces the stored R value in every case)")


def _add_template(_r):
    _n = _r["n_failing_elements"]
    _head = f"Measured at commit {_r['port']} of this package (16 December 2026): "
    _v = _r[_SUP_VERD]
    if _v.startswith("NOISE"):
        _cnt = "the failing element" if _n == "1" else "both failing elements" if _n == "2" else f"all {_n} failing elements"
        _s = (_head + f"R moves at least the gap at {_cnt} over 20 seeds (smallest move/gap {_r[_SUP_RATIO]}; at the tightest element {_r['tightest_element']} the gap is {_r[_SUP_MOVE]} "
              f"and R's largest move is {_r[_SUP_R]}); ")
        return _s + ("R is never NA at those elements." if _r[_SUP_NA] == "0" else f"R is also NA at an element in {_r[_SUP_NA]} of the 20 seeds, which is R1's own condition that R's result turns NA.")
    if _v.startswith("NA-POSITION"):
        return (_head + f"this package returns NA where R returns a number, at {_n} element{'s' if _n != '1' else ''} ({_r['tightest_element']}); R itself is NA in {_r[_SUP_NA]} of 20 seeds. "
                "The numeric move-to-gap rule is not defined at a position where one side is NA, so this case rests on the NA clause of R1 alone. "
                "The NA clause was accepted for the anova cases on 14 December 2026; by the user's ruling of 16 December 2026 it is extended to this one vif case, and to no other.")
    return None


_ADD_ROWS = {(_r["record_group"], _r["case_id"]): _r for _r in _csv.DictReader(_ADD_TSV.open(encoding="utf-8"), delimiter="\t")} if _ADD_TSV.exists() else {}


def _add_problems(_n, _k, _it, _rows=None):
    _ps = []
    _rows = _ADD_ROWS if _rows is None else _rows
    _c = _it["case"]
    _fi = (gen.FRESH.get(_k) or {}).get("failed_ids") or []
    if _c not in _fi:
        _ps.append(f"{_n}/{_k}/{_c}: not a failing case of the record")
    _r = _rows.get((_k, _c))
    if _r is None:
        return _ps + [f"{_n}/{_k}/{_c}: no row in the evidence TSV"]
    if _it["evidence"] != _ADD_EV or _it["rule"] != "R1":
        _ps.append(f"{_n}/{_k}/{_c}: evidence text or rule is not the pinned one")
    _tp = _add_template(_r)
    if _tp is None:
        _ps.append(f"{_n}/{_k}/{_c}: TSV verdict {_r[_SUP_VERD]!r} is neither NOISE nor NA-POSITION")
    elif _it["note"] != _tp:
        _ps.append(f"{_n}/{_k}/{_c}: the note differs from the note the TSV row supports")
    elif _r[_SUP_VERD].startswith("NOISE") and not float(_r[_SUP_RATIO]) >= 1:
        _ps.append(f"{_n}/{_k}/{_c}: the numeric R1 claim does not follow from the TSV row")
    if _r["valid_seeds/seeds"] != "20/20" or _r["seed0_vs_stored_R_maxrel"] != "0" or _r["port"] != "d85341f4":
        _ps.append(f"{_n}/{_k}/{_c}: TSV does not show 20 valid seeds with seed 0 reproducing the stored R value at d85341f4")
    return _ps


_add_n = 0
_add_json = gen._jload(_ADD_FILE) if _ADD_FILE.exists() else {}
for _n, _w in sorted(_add_json.items()):
    _pg = (ROOT / "reference" / f"{stem[_n]}.html").read_text(encoding="utf-8")
    _listed = {_html.unescape(m_.group(1)) for m_ in _re.finditer(r'<li class="setaside-case" data-rule="[^"]+" data-case="([^"]+)">', _pg)}
    for _k, _its in _w["cases"].items():
        for _it in _its:
            if (_n, _k, _it["case"]) in gen.SETASIDE_RETIRED_E2:      # E2: retired because the case now matches (setaside_retired_overlay_e2_17dec.json, checked below)
                continue
            _add_n += 1
            claim_problems += _add_problems(_n, _k, _it)
            if _it["case"] not in _listed:
                claim_problems.append(f"added {_n}/{_k}/{_it['case']}: the page does not list the case as set aside under R1")
            if _html.escape(gen.local_commits(_it["note"]), quote=False) not in _pg and gen.local_commits(_it["note"]) not in _html.unescape(_pg):
                claim_problems.append(f"added {_n}/{_k}/{_it['case']}: the page does not print the note")
    if sum(1 for _kk, _xs in _w["cases"].items() for _x in _xs if (_n, _kk, _x["case"]) not in gen.SETASIDE_RETIRED_E2) != sum(1 for (_a, _b, _c) in gen.SETASIDE_ADDED if _a == _n):
        claim_problems.append(f"added {_n}: gen.py did not take every entry")
_NA_ROWS = [k_ for k_, v_ in _ADD_ROWS.items() if v_[_SUP_VERD].startswith("NA-POSITION")]
if _NA_ROWS != [("biasall_vif", "lsNA_c/vif/sim=10,seed=42/dist")]:
    claim_problems.append(f"the NA clause is extended by the user's ruling of 16 December 2026 to exactly one vif case (lsNA_c/vif/sim=10,seed=42/dist); the evidence table has: {_NA_ROWS}")
_ADD_CTL = []
if _add_json:
    _n0, _k0, _it0 = next((_a, _b, dict(_x)) for _a in sorted(_add_json) for _b in sorted(_add_json[_a]["cases"]) for _x in _add_json[_a]["cases"][_b] if (_a, _b, _x["case"]) not in gen.SETASIDE_RETIRED_E2)
    _num = _re.search(r"smallest move/gap ([0-9.]+)", _it0["note"])
    _ADD_CTL.append(("changed figure", bool(_add_problems(_n0, _k0, dict(_it0, note=_it0["note"].replace(_num.group(1), "9.9999"))) if _num else True)))
    _ADD_CTL.append(("added sentence", bool(_add_problems(_n0, _k0, dict(_it0, note=_it0["note"] + " This is certainly noise.")))))
    _ADD_CTL.append(("case not failing", bool(_add_problems(_n0, _k0, dict(_it0, case="vif-bcg2-noSuchCase")))))
    _rows_bad = {k_: dict(v_) for k_, v_ in _ADD_ROWS.items()}
    if (_k0, _it0["case"]) in _rows_bad:
        _rows_bad[(_k0, _it0["case"])][_SUP_VERD] = "NOT NOISE"
        _ADD_CTL.append(("NOT NOISE row", bool(_add_problems(_n0, _k0, _it0, _rows_bad))))
    else:
        _ADD_CTL.append(("NOT NOISE row (no row for the first entry in the evidence table)", False))
if not _add_json or not all(x[1] for x in _ADD_CTL):
    claim_problems.append(f"negative control (added entries): not every bad entry was rejected: {_ADD_CTL}")
_ADD_BASE = "d85341f4"
_ADD_DIFF = _sp.run(["git", "diff", "--name-only", _ADD_BASE, "HEAD", "--", "src", "tests"], cwd=str(gen.HERE.parent), capture_output=True, text=True)
# the only source change since d85341f4 is the print path of vif for rma.ls fits (16 December 2026, owner ruling: copy R's 1-digit p column) and its tests; it does not touch any number the entries rest on
_ADD_ALLOWED = ("src/metafor/tr_r_style_printing_of_bias_heterogeneity_influence_results.py", "tests/port/test_vif_ls_print_16dec.py", "tests/port/oracle_vif_print_16dec/") + ("src/metafor/glmm_cm.py", "src/metafor/rma_glmm.py", "src/metafor/PROVENANCE.md", "tests/port/test_cmel_accurate_hessian.py", "tests/port/test_glmm.py", "tests/test_r20_numderiv_glmm.py", "tests/port/data/glmm_known_gaps_cmel_16dec.json", "tests/port/oracle_cmel_16dec/") + ("src/metafor/rma_uni.py", "src/metafor/influence_diagnostics.py", "src/metafor/_rlinalg.py", "tests/test_r21_infl.py", "tests/oracle_r21_infl/")   # 16 December 2026: plus the CM.EL default Hessian; plus the scoped R-order arithmetic of d6415bd8 (off by default; bias-tests rerun at d6415bd8 equals record-r7b-bt) of rma_glmm (d4133665), which does not touch rma.ls fits or any vif figure
_ADD_EXTRA = [f_ for f_ in _ADD_DIFF.stdout.split() if not (f_.startswith(_ADD_ALLOWED) or _merge_d_ok(f_))] if _ADD_DIFF.returncode == 0 else []
if _ADD_EXTRA and not _e2_diff_ok(_ADD_BASE):
    claim_problems.append(f"added entries measured at {_ADD_BASE}, but src/tests differ at the build commit beyond the vif print path: {_ADD_EXTRA[:5]}")
print(f"added set-aside entries (vif, 16 December): {_add_n}; negative controls rejected: {sum(x[1] for x in _ADD_CTL)} of {len(_ADD_CTL)}; src/tests diff vs {_ADD_BASE}: {'skipped (commit missing)' if _ADD_DIFF.returncode else ('only the vif print path (' + str(len(_ADD_DIFF.stdout.split())) + ' files)') if not _ADD_EXTRA else 'BEYOND the vif print path'}")
# Added entry of forest (setaside_add_f16_17dec.json, merge d, 17 December 2026): case f.mods2 of the group plots_forest, set aside under the EXISTING rule R1 on a 20-seed run of live R 5.3-4 against the merged
# package.  Same checks as the vif entries, with their own pins: both files pinned by SHA-256; the note must EQUAL a template built from the TSV row (a wrong figure, a count or an added sentence fails); the row must
# show 20 valid seeds, seed 0 reproducing the stored R value, no NA, and a NOISE verdict that follows from its own smallest move/gap >= 1; the case must be a failing case of its group in the record read now;
# no other forest entry may be added by this file; `git diff <measured commit> HEAD -- src tests` must be empty (skipped when the clone lacks the commit).  Negative controls: a changed figure, an added sentence,
# a case that is not failing, a NOT NOISE row and a row with move/gap below 1 are each rejected.  No rule is extended: R1 is used as it stands.
_F16_FILE = gen.HERE / "setaside_add_f16_17dec.json"
_F16_TSV = gen.HERE / "records" / "setaside-evidence-16dec" / "forest" / "f16-evidence-16dec.tsv"
_F16_PINS = {_F16_FILE: "c514eb71e575c20e4afbae9f582a241a9a7fc0004e115c7b3f43de17f5259a14", _F16_TSV: "1bde92ab3eee75ce868e92a37e37f8adaa5bf7dffdbe25331b299d41fbbda378"}
for _f, _sha in _F16_PINS.items():
    if not _f.exists() or _hl.sha256(_f.read_bytes()).hexdigest() != _sha:
        claim_problems.append(f"{_f.name}: missing or not the file pinned for the 17 December 2026 forest entry (SHA-256)")
_F16_BASE = "6ca38417"
_F16_EV = ("file records/setaside-evidence-16dec/forest/f16-evidence-16dec.tsv in the repository's documentation folder (R metafor 5.3-4, live R, 20 seeds, run 17 Dec 2026 against this package at commit "
           f"{_F16_BASE}; a random relative 1e-12 change of every non-integer input of the R call; seed 0 reproduces the stored R value in every case; the package side ran on macOS arm64 with Python 3.13.2, NumPy 2.3.3 and SciPy 1.16.2)")


def _f16_template(_r):
    _n = _r["n_failing_elements"]
    if not _r[_SUP_VERD].startswith("NOISE"):
        return None
    return (f"Measured at commit {_r['port']} of this package (17 December 2026): the confidence-band polygon coordinates of the moderator model with the uncentred year (case f.mods2) differ from R at {_n} elements "
            f"(largest absolute gap 4.5e-11). R moves at least the gap at all {_n} failing elements over 20 seeds (smallest move/gap {_r[_SUP_RATIO]}; at the tightest element {_r['tightest_element']} the gap is "
            f"{_r[_SUP_MOVE]} and R's largest move is {_r[_SUP_R]}); " + ("R is never NA at those elements." if _r[_SUP_NA] == "0" else "R is also NA at an element in some seeds."))


def _f16_read_rows():
    """The rows of the evidence TSV; a file that is missing, unreadable or without the expected columns gives no rows (and so a claim problem, never a traceback)."""
    if not _F16_TSV.exists():
        return {}
    try:
        _rd = list(_csv.DictReader(_F16_TSV.open(encoding="utf-8"), delimiter="\t"))
    except (OSError, UnicodeDecodeError, _csv.Error):
        return {}
    _need = {"record_group", "case_id", "port", "n_failing_elements", "tightest_element", _SUP_MOVE, _SUP_R, _SUP_RATIO, "valid_seeds/seeds", "seed0_vs_stored_R_maxrel", _SUP_NA, _SUP_VERD}
    if not _rd or any(not _need <= {k_ for k_ in _r_ if k_ is not None} or None in _r_ for _r_ in _rd):
        return {}
    return {(_r["record_group"], _r["case_id"]): _r for _r in _rd}


_F16_ROWS = _f16_read_rows()


def _f16_problems(_n, _k, _it, _rows=None):
    _ps = []
    _rows = _F16_ROWS if _rows is None else _rows
    _c = _it["case"]
    if _c not in ((gen.FRESH.get(_k) or {}).get("failed_ids") or []):
        _ps.append(f"{_n}/{_k}/{_c}: not a failing case of the record")
    _r = _rows.get((_k, _c))
    if _r is None:
        return _ps + [f"{_n}/{_k}/{_c}: no row in the evidence TSV"]
    if _it["evidence"] != _F16_EV or _it["rule"] != "R1":
        _ps.append(f"{_n}/{_k}/{_c}: evidence text or rule is not the pinned one")
    _tp = _f16_template(_r)
    if _tp is None:
        _ps.append(f"{_n}/{_k}/{_c}: TSV verdict {_r[_SUP_VERD]!r} is not NOISE")
    elif _it["note"] != _tp:
        _ps.append(f"{_n}/{_k}/{_c}: the note differs from the note the TSV row supports")
    try:
        if not float(_r[_SUP_RATIO]) >= 1:
            _ps.append(f"{_n}/{_k}/{_c}: the numeric R1 claim does not follow from the TSV row (move/gap below 1)")
    except ValueError:
        _ps.append(f"{_n}/{_k}/{_c}: the move/gap of the TSV row is not a number")
    if _r["valid_seeds/seeds"] != "20/20" or _r["seed0_vs_stored_R_maxrel"] != "0" or _r[_SUP_NA] != "0" or _r["port"] != _F16_BASE:
        _ps.append(f"{_n}/{_k}/{_c}: TSV does not show 20 valid seeds, no NA and seed 0 reproducing the stored R value at {_F16_BASE}")
    return _ps


_f16_n = 0
_f16_json = gen._jload(_F16_FILE) if _F16_FILE.exists() else {}
if set(_f16_json) != {"forest"} or {_k: [x["case"] for x in _v] for _k, _v in _f16_json.get("forest", {}).get("cases", {}).items()} != {"plots_forest": ["f.mods2"]}:
    claim_problems.append("forest entry file: it must hold exactly forest / plots_forest / f.mods2")
for _n, _w in sorted(_f16_json.items()):
    _pg = (ROOT / "reference" / f"{stem[_n]}.html").read_text(encoding="utf-8")
    _listed = {_html.unescape(m_.group(1)) for m_ in _re.finditer(r'<li class="setaside-case" data-rule="[^"]+" data-case="([^"]+)">', _pg)}
    for _k, _its in _w["cases"].items():
        for _it in _its:
            _f16_n += 1
            claim_problems += _f16_problems(_n, _k, _it)
            if _it["case"] not in _listed:
                claim_problems.append(f"forest entry {_n}/{_k}/{_it['case']}: the page does not list the case as set aside under R1")
            if _html.escape(gen.local_commits(_it["note"]), quote=False) not in _pg and gen.local_commits(_it["note"]) not in _html.unescape(_pg):
                claim_problems.append(f"forest entry {_n}/{_k}/{_it['case']}: the page does not print the note")
    if sum(len(x) for x in _w["cases"].values()) != sum(1 for (_a, _b, _c) in gen.SETASIDE_ADDED_F16 if _a == _n):
        claim_problems.append(f"forest entry {_n}: gen.py did not take every entry")
_F16_CTL = []
if _f16_json:
    _n0, _k0 = "forest", "plots_forest"
    _it0 = dict(_f16_json[_n0]["cases"][_k0][0])
    _num = _re.search(r"smallest move/gap ([0-9.]+)", _it0["note"])
    _F16_CTL.append(("changed figure", bool(_f16_problems(_n0, _k0, dict(_it0, note=_it0["note"].replace(_num.group(1), "9.9999"))) if _num else True)))
    _F16_CTL.append(("added sentence", bool(_f16_problems(_n0, _k0, dict(_it0, note=_it0["note"] + " This is certainly noise.")))))
    _F16_CTL.append(("case not failing", bool(_f16_problems(_n0, _k0, dict(_it0, case="f.noSuchCase")))))
    _rows_bad = {k_: dict(v_) for k_, v_ in _F16_ROWS.items()}
    if (_k0, _it0["case"]) in _rows_bad:
        _rows_bad[(_k0, _it0["case"])][_SUP_VERD] = "NOT NOISE"
        _F16_CTL.append(("NOT NOISE row", bool(_f16_problems(_n0, _k0, _it0, _rows_bad))))
        _rows_lo = {k_: dict(v_) for k_, v_ in _F16_ROWS.items()}
        _rows_lo[(_k0, _it0["case"])][_SUP_RATIO] = "0.9500"
        _F16_CTL.append(("move/gap below 1", bool(_f16_problems(_n0, _k0, _it0, _rows_lo))))
    else:
        _F16_CTL.append(("NOT NOISE row (no row for the entry in the evidence table)", False))
if not _f16_json or not all(x[1] for x in _F16_CTL):
    claim_problems.append(f"negative control (forest entry): not every bad entry was rejected: {_F16_CTL}")
_F16_DIFF = _sp.run(["git", "diff", "--name-only", _F16_BASE, "HEAD", "--", "src", "tests"], cwd=str(gen.HERE.parent), capture_output=True, text=True)
if _F16_DIFF.returncode == 0 and _F16_DIFF.stdout.strip() and not _e2_diff_ok(_F16_BASE):
    claim_problems.append(f"forest entry measured at {_F16_BASE}, but src/tests differ at the build commit: {_F16_DIFF.stdout.split()[:5]}")
print(f"added set-aside entry (forest f.mods2, 17 December): {_f16_n}; negative controls rejected: {sum(x[1] for x in _F16_CTL)} of {len(_F16_CTL)}; src/tests diff vs {_F16_BASE}: {'skipped (commit missing)' if _F16_DIFF.returncode else 'empty' if not _F16_DIFF.stdout.strip() else 'NOT EMPTY'}")
# CM.EL set-asides under rule R2 (setaside_cmel_16dec.json, owner ruling of 16 December 2026): pinned bytes, independent recomputation of the guard, listing on the page, negative controls.
def _cmel_r2_block():
    import csv as _csv
    _CM_PINS = {'setaside_cmel_16dec.json': '7be2a9b0a46bba110c34b3bc92d39ba4848dbd3b3aec70ea83feefbbfe3f0449', 'records/setaside-evidence-16dec/cmel/cmel-r2-evidence-R.tsv': '2807b886c1181a21915f4f1fcff97da7d7b5b396b80d7af95fa0a1dcdd174ff1', 'records/setaside-evidence-16dec/cmel/cmel-r2-evidence-port.tsv': '84f69c2532e0b461b86ed79337bf2368310484e4c8f0f32dd5a988ed345b31b0', 'records/setaside-evidence-16dec/cmel/case-elements.json': '47010acb76be536769d6fbbee7b91608c37ec21bced70b032a75274cc807cfcd'}
    def _cm_pin_problems(_root):
        _pp = []
        for _rel, _sha in _CM_PINS.items():
            _fp = _root / _rel
            if not _fp.is_file():
                _pp.append(f"{_rel} is missing: the pinned evidence and the entries of the CM.EL R2 wiring must stay on file")
            elif _hl.sha256(_fp.read_bytes()).hexdigest() != _sha:
                _pp.append(f"{_rel} is not the pinned file of the CM.EL R2 wiring (SHA-256 differs): the evidence and the entries must stay on file unedited")
        return _pp
    import tempfile as _tf
    with _tf.TemporaryDirectory() as _empty:
        _cm_miss_ctl = len(_cm_pin_problems(Path(_empty))) == len(_CM_PINS)      # negative control: every pinned file missing gives one clean problem each, no traceback
        import cmel16 as _c16
        _old_dir = _c16.DIR
        try:
            _c16.DIR = Path(_empty)
            try:
                _c16.load()
                _cm_miss_ctl = False
            except FileNotFoundError:
                pass
        finally:
            _c16.DIR = _old_dir
    if not _cm_miss_ctl:
        claim_problems.append("negative control (CM.EL R2): a missing pinned or evidence file was not reported cleanly")
    _cm_pp = _cm_pin_problems(gen.HERE)
    claim_problems.extend(_cm_pp)
    if gen.CMEL_MISSING:
        claim_problems.append(f"CM.EL R2 evidence file(s) missing: {gen.CMEL_MISSING}; the entries were not loaded")
    if _cm_pp or gen.CMEL_MISSING:
        print(f"CM.EL R2 entries: not checked ({len(_cm_pp)} pinned file problem(s), {len(gen.CMEL_MISSING)} evidence file(s) missing); negative control for a missing file: {_cm_miss_ctl}")
        return
    _CM_V = {}
    for _fn in ("cmel-r2-evidence-R.tsv", "cmel-r2-evidence-port.tsv"):
        with (gen.HERE / "records" / "setaside-evidence-16dec" / "cmel" / _fn).open(encoding="utf-8") as _fh:
            for _r in _csv.DictReader(_fh, delimiter="\t"):
                _CM_V[(_r["data"], _r["method"], _r["setting"], _r["quantity"])] = (float("nan") if _r["value"] == "NA" else float(_r["value"]))
    _cm_close = lambda a, b: abs(a - b) <= 1e-8 + 1e-6 * abs(b)


    def _cm_guard(d, m, q, port=None, dflt_key="default"):
        """True when, for the quantity q of data set d (method m): the package value matches R under a non-default setting within kind B, and R's default does not and is outside their range."""
        pv = _CM_V[(d, m, "port", q)] if port is None else port
        nd = [_CM_V[(d, m, s, q)] for s in ("r4", "r8", "pracma", "calculus")]
        df = _CM_V[(d, m, dflt_key, q)]
        sl = 1e-8 + 1e-6 * max(abs(min(nd)), abs(max(nd)))
        return any(_cm_close(pv, x) for x in nd) and not _cm_close(pv, df) and (df < min(nd) - sl or df > max(nd) + sl)


    _cm_file = gen._jload(gen.HERE / "setaside_cmel_16dec.json")
    _cm_el = gen._jload(gen.HERE / "records" / "setaside-evidence-16dec" / "cmel" / "case-elements.json")
    _cm_n, _cm_listed, _cm_ctl = 0, 0, []
    for _n, _w in sorted(_cm_file.items()):
        _pg = (ROOT / "reference" / f"{stem[_n]}.html").read_text(encoding="utf-8")
        _lst = {_html.unescape(m_.group(1)) for m_ in _re.finditer(r'<li class="setaside-case" data-rule="R2" data-case="([^"]+)">', _pg)}
        for _k, _its in _w["cases"].items():
            for _it in _its:
                _cm_n += 1
                _m = _re.match(r"cmel16:([^:]+):([^:]+):([^;]+);", _it["evidence"])
                _qs = _m.group(3).split(",") if _m else []
                _e = _cm_el.get(f"{_n}/{_k}/{_it['case']}")
                if _it["rule"] != "R2" or not _m or _e is None or sorted(_e["elements"]) != sorted(_qs) or (_e["data"], _e["method"]) != (_m.group(1), _m.group(2)):
                    claim_problems.append(f"CM.EL R2 {_n}/{_k}/{_it['case']}: the quantities of the entry are not the failing elements of the case")
                    continue
                if _it["case"] not in (gen.group_failed_ids(_k) or []):
                    claim_problems.append(f"CM.EL R2 {_n}/{_k}/{_it['case']}: not a failing case of the record read now")
                for _q in _qs:
                    if not _cm_guard(_m.group(1), _m.group(2), _q):
                        claim_problems.append(f"CM.EL R2 {_n}/{_k}/{_it['case']}: the guard fails for {_q}")
                if (_n, _k, _it["case"]) not in gen.SETASIDE_CMEL:
                    claim_problems.append(f"CM.EL R2 {_n}/{_k}/{_it['case']}: gen.py did not load it")
                _on_page = _it["case"] in _lst
                _cm_listed += _on_page
                if _on_page != bool(gen.name_noise_set_aside(_n)):
                    claim_problems.append(f"CM.EL R2 {_n}/{_k}/{_it['case']}: listed on the page = {_on_page}, but the name {'is' if gen.name_noise_set_aside(_n) else 'is not'} Measured with cases set aside")
                # negative controls: the R default as the package value, a package value moved by 1e-3 (relative), and a quantity whose R default lies inside the non-default range
                _d, _mm = _m.group(1), _m.group(2)
                for _q in _qs[:1]:
                    _cm_ctl.append(("default-as-port", not _cm_guard(_d, _mm, _q, port=_CM_V[(_d, _mm, "default", _q)])))
                    _cm_ctl.append(("moved-1e-3", not _cm_guard(_d, _mm, _q, port=_CM_V[(_d, _mm, "port", _q)] * 1.001)))
    for _d, _mm in sorted({(x[0], x[1]) for x in _CM_V}):
        if (_d, _mm, "default", "beta") in _CM_V:
            _cm_ctl.append(("beta (R default inside the range)", not _cm_guard(_d, _mm, "beta")))
    if not _cm_ctl or not all(x[1] for x in _cm_ctl):
        claim_problems.append(f"negative control (CM.EL R2): the guard accepted a case it must reject: {[x for x in _cm_ctl if not x[1]]}")
    print(f"CM.EL R2 entries: {_cm_n} (gen loaded {len(gen.SETASIDE_CMEL)}), listed on a page: {_cm_listed}; negative controls rejected: {sum(x[1] for x in _cm_ctl)} of {len(_cm_ctl)}")


_cmel_r2_block()

# Added entries (setaside_add_l1_16dec.json, 16 December 2026): cases of the names dfbetas, trimfill, render_fsn, render_regtest (R3), hettest, render_hettest, confint_selmodel (R1), labbe (R2).
# Recomputed here from the evidence table: the note must EQUAL the template of l1_notes.py applied to the TSV row (a changed figure or an added sentence fails); the case must be a failing case of its
# group; both files are pinned by SHA-256; setaside_wire.json and the vif file stay as pinned above; the figures were measured at the local commit cb36cd69, so `git diff cb36cd69 HEAD -- src tests`
# must be empty (skipped when the clone lacks the commit).  R3 rows need a value case that matches R, seed 0 reproducing the stored R text, and a differing token of one kind that R itself prints
# in at least one of the 20 seeds; R1 rows need seed 0 to reproduce the stored R result and R to turn NA (or move) in at least one seed; the R2 row needs R's legend call to hold more items than this package's.
# Negative controls: a changed figure, an added sentence, a case that is not failing, an R3 row whose value case fails and an R3 row that R never prints are each rejected.
import l1_notes as _L1
_L1_FILE = gen.HERE / "setaside_add_l1_16dec.json"
_L1_TSV = gen.HERE / "records" / "setaside-evidence-16dec" / "l1" / "l1-evidence-16dec.tsv"
_L1_PINS = {_L1_FILE: "1fb9ba95572e135968802c595b779bd88e8a37f73096c6c8f27d64bf061a815b", _L1_TSV: "06615ed92408c4ef787d0dab3dfd926fab7685eaa2be8a31fb4230ae68bc13c1"}
for _f, _sha in _L1_PINS.items():
    if not _f.exists() or _hl.sha256(_f.read_bytes()).hexdigest() != _sha:
        claim_problems.append(f"{_f.name}: missing or not the file pinned for the 16 December 2026 L1 entries (SHA-256)")
_L1_EV = ("file records/setaside-evidence-16dec/l1/l1-evidence-16dec.tsv in the repository's documentation folder (R metafor 5.3-4, live R; for the R1 and R3 cases 20 seeds of a random relative 1e-12 change of "
          "every non-integer input, run 16 Dec 2026 against this package at its local commit cb36cd69; seed 0 reproduces the stored R result in every case)")
_L1_SUPERSEDE = {("hettest", "biasall_hettest", "uk2_REML/hettest/boot=False"), ("hettest", "biasall_hettest", "uk2_REML/hettest/boot=False,test=wald")}
_L1_WIRED = {"trimfill", "render_fsn", "render_regtest", "hettest", "render_hettest", "confint_selmodel", "labbe"}
_L1_ROWS = {(_r["record_group"], _r["case_id"]): _r for _r in _csv.DictReader(_L1_TSV.open(encoding="utf-8"), delimiter="\t")} if _L1_TSV.exists() else {}


def _l1_problems(_n, _k, _it, _rows=None, _assume_failing=False):
    """_assume_failing (E2, 17 December 2026): the negative controls feed entries whose case matches now (retired); they must still be rejected for the figure, the rule or the row, not for being a passing case"""
    _ps = []
    _rows = _L1_ROWS if _rows is None else _rows
    _c = _it["case"]
    _fi = (gen.FRESH.get(_k) or {}).get("failed_ids") or []
    if _c not in _fi and not _assume_failing:
        _ps.append(f"{_n}/{_k}/{_c}: not a failing case of the record")
    _r = _rows.get((_k, _c))
    if _r is None:
        return _ps + [f"{_n}/{_k}/{_c}: no row in the evidence TSV"]
    if _r["name"] != _n or _it["evidence"] != _L1_EV or _it["rule"] != _r["rule"] or _r["port"] != "cb36cd69":
        _ps.append(f"{_n}/{_k}/{_c}: name, evidence text, rule or measured commit is not the pinned one")
    try:
        if _it["note"] != _L1.note(_r):
            _ps.append(f"{_n}/{_k}/{_c}: the note differs from the note the TSV row supports")
    except Exception as _e:
        _ps.append(f"{_n}/{_k}/{_c}: the TSV row does not fit its kind ({_e!r})")
    _kd = _r["kind"]
    if _kd == "R3-TOKEN":
        if (_r["value_case_outcome"] != "PASS" or _r["seed0_ok"] != "1" or _r["seeds"] != "20/20" or _r["token_kind"] not in _L1.KT or not _r["seeds_lo"].isdigit() or int(_r["seeds_lo"]) < 1
                or _r["rule"] != "R3"):
            _ps.append(f"{_n}/{_k}/{_c}: R3 needs a passing value case, seed 0 reproducing R's text, 20 seeds, one printed kind of difference and a token that R itself prints in at least one seed")
    elif _kd == "R1-NA":
        if (_r["seed0_ok"] != "1" or _r["seeds"] != "20/20" or int(_r["r_na_seeds"]) < 1 or int(_r["r_status_equal_seeds"]) < 1 or _r["rule"] != "R1"
                or (_r["pkg_result"] == "a number" and not (_r["value_case_maxabs"] and float(_r["value_case_maxabs"]) <= 0))):
            _ps.append(f"{_n}/{_k}/{_c}: R1 (NA) needs seed 0 reproducing R, R turning NA in at least one of 20 seeds, and R's status equal to this package's in at least one seed")
    elif _kd == "R1-PRINT":
        if _r["seed0_ok"] != "1" or _r["seeds"] != "20/20" or int(_r["text_seeds"]) < 1 or _r["rule"] != "R1":
            _ps.append(f"{_n}/{_k}/{_c}: R1 (printed text) needs seed 0 reproducing R's text and R printing this package's text in at least one of 20 seeds")
    elif _kd == "R2-LEGEND":
        if _r["rule"] != "R2" or not (int(_r["n_legend_r_lty3"]) > int(_r["n_legend_pkg_lty3"]) and int(_r["n_legend_na"]) >= 1 and int(_r["n_legend_r_default"]) == int(_r["n_legend_pkg_lty3"])):
            _ps.append(f"{_n}/{_k}/{_c}: R2 needs R's legend call to hold more items (NA ones) than this package's, which equals R's default count")
    else:
        _ps.append(f"{_n}/{_k}/{_c}: unknown kind {_kd!r}")
    return _ps


_l1_n = 0
_l1_json_all = gen._jload(_L1_FILE) if _L1_FILE.exists() else {}
_l1_json = {_n: _w for _n, _w in _l1_json_all.items() if _n not in gen.L1_WITHDRAWN}      # merge c: the withdrawn names are checked in the block below, not as wired entries
if set(_l1_json) != _L1_WIRED:
    claim_problems.append(f"setaside_add_l1_16dec.json wires {sorted(_l1_json)}; the lane wires exactly {sorted(_L1_WIRED)}")
for _n, _w in sorted(_l1_json.items()):
    _pg = (ROOT / "reference" / f"{stem[_n]}.html").read_text(encoding="utf-8")
    _listed = {_html.unescape(m_.group(2)): m_.group(1) for m_ in _re.finditer(r'<li class="setaside-case" data-rule="([^"]+)" data-case="([^"]+)">', _pg)}
    for _k, _its in _w["cases"].items():
        for _it in _its:
            if (_n, _k, _it["case"]) in gen.SETASIDE_RETIRED_E2:      # E2: retired because the case now matches
                continue
            _l1_n += 1
            claim_problems += _l1_problems(_n, _k, _it)
            if _listed.get(_it["case"]) != _it["rule"]:
                claim_problems.append(f"added {_n}/{_k}/{_it['case']}: the page does not list the case as set aside under {_it['rule']}")
            if _html.escape(gen.local_commits(_it["note"]), quote=False) not in _pg and gen.local_commits(_it["note"]) not in _html.unescape(_pg):
                claim_problems.append(f"added {_n}/{_k}/{_it['case']}: the page does not print the note")
    if sum(1 for _kk, _xs in _w["cases"].items() for _x in _xs if (_n, _kk, _x["case"]) not in gen.SETASIDE_RETIRED_E2) != sum(1 for (_a, _b, _c) in gen.SETASIDE_ADDED_L1 if _a == _n):
        claim_problems.append(f"added {_n}: gen.py did not take every entry")
if set(gen.SETASIDE_SUPERSEDED_L1) | {_x for _x in gen.SETASIDE_RETIRED_E2 if _x[2] in {_y[2] for _y in _L1_SUPERSEDE}} != _L1_SUPERSEDE:
    claim_problems.append(f"L1 entries replace entries of setaside_wire.json for {sorted(gen.SETASIDE_SUPERSEDED_L1)}; only the two hettest cases (hold released on 16 December 2026) may be replaced")
if set(gen.HELD_NAMES):
    claim_problems.append(f"held names: {sorted(gen.HELD_NAMES)}; the hold on hettest is released (owner's ruling of 16 December 2026) and no other name is held")
_L1_CTL = []
if _l1_json and all((_k, _it["case"]) in _L1_ROWS for _w in _l1_json.values() for _k, _its in _w["cases"].items() for _it in _its):      # merge c: a missing or short evidence table is reported above (pin and "no row" problems), not as a KeyError here
    _byk = {}
    for _n, _w in _l1_json.items():
        for _k, _its in _w["cases"].items():
            for _it in _its:
                _byk.setdefault(_L1_ROWS[(_k, _it["case"])]["kind"], (_n, _k, _it))      # E2: retired entries serve as control material too (_assume_failing)
    _n0, _k0, _it0 = _byk["R3-TOKEN"]
    _num = _re.search(r"in (\d+)( to \d+)? of the 20 seeds", _it0["note"])
    _L1_CTL.append(("unchanged entry accepted (case assumed failing)", not _l1_problems(_n0, _k0, _it0, None, True)))
    _L1_CTL.append(("changed figure", bool(_l1_problems(_n0, _k0, dict(_it0, note=_it0["note"].replace(_num.group(0), "in 20 of the 20 seeds")), None, True))))
    _L1_CTL.append(("added sentence", bool(_l1_problems(_n0, _k0, dict(_it0, note=_it0["note"] + " This is certainly a flip."), None, True))))
    _L1_CTL.append(("case not failing", bool(_l1_problems(_n0, _k0, dict(_it0, case="uk2_DL/noSuchCase/print")))))
    _rb = {k_: dict(v_) for k_, v_ in _L1_ROWS.items()}
    _rb[(_k0, _it0["case"])]["value_case_outcome"] = "FAIL"
    _L1_CTL.append(("R3 row whose value case fails", bool(_l1_problems(_n0, _k0, _it0, _rb, True))))
    _rb = {k_: dict(v_) for k_, v_ in _L1_ROWS.items()}
    _rb[(_k0, _it0["case"])]["seeds_lo"] = "0"
    _rb[(_k0, _it0["case"])]["seeds_hi"] = "0"
    _L1_CTL.append(("R3 row that R never prints", bool(_l1_problems(_n0, _k0, _it0, _rb, True))))
if not _l1_json or not all(x[1] for x in _L1_CTL):
    claim_problems.append(f"negative control (L1 entries): not every bad entry was rejected: {_L1_CTL}")
_L1_BASE = "cb36cd69"
# merge c (16 December 2026): the package at the build commit differs from cb36cd69 by exactly the source of two later commits, d4133665 (CM.EL accurate Hessian) and d6415bd8 (scoped R-order arithmetic of the
# influence functions).  The bias-test and pf cases of the L1 entries were re-run at the merged package (evidence file below): outputs of the bias-test lane identical, R evidence reproduced.
_L1_DIFF = _sp.run(["git", "diff", "--name-only", _L1_BASE, "HEAD", "--", "src", "tests"], cwd=str(gen.HERE.parent), capture_output=True, text=True)
_L1_LATER = [_sp.run(["git", "show", "--name-only", "--format=", _c, "--", "src", "tests"], cwd=str(gen.HERE.parent), capture_output=True, text=True) for _c in ("d4133665", "d6415bd8")]
if _L1_DIFF.returncode == 0 and all(_x.returncode == 0 for _x in _L1_LATER):
    _L1_EXTRA = sorted(set(_L1_DIFF.stdout.split()) - set(_L1_LATER[0].stdout.split()) - set(_L1_LATER[1].stdout.split()))
    _L1_EXTRA = [f_ for f_ in _L1_EXTRA if not _merge_d_ok(f_)]      # merge d: the ranef_mv column names and the live-R tests (pinned, see _merge_d_ok)
    if _L1_EXTRA and not _e2_diff_ok(_L1_BASE):
        claim_problems.append(f"L1 entries measured at {_L1_BASE}, but src/tests differ at the build commit beyond the two later commits d4133665 and d6415bd8: {_L1_EXTRA[:5]}")
print(f"added set-aside entries (L1, 16 December): {_l1_n}; negative controls rejected: {sum(x[1] for x in _L1_CTL)} of {len(_L1_CTL)}; src/tests diff vs {_L1_BASE}: {'skipped (commit missing)' if _L1_DIFF.returncode or any(_x.returncode for _x in _L1_LATER) else 'only the files of d4133665 and d6415bd8' if not _L1_EXTRA else 'EXTRA FILES'}")
# L1 entries withdrawn at the merged package (l1_withdrawn_merge_c_16dec.json): the cases pass there, so they are no longer cases to set aside.  Both files pinned; every row recomputed.
_WD_FILE = gen.HERE / "l1_withdrawn_merge_c_16dec.json"
_WD_TSV = gen.HERE / "records" / "setaside-evidence-16dec" / "merge-c" / "remeasure-merged-16dec.tsv"
_WD_SUM = gen.HERE / "records" / "setaside-evidence-16dec" / "merge-c" / "remeasure-merged-16dec-summary.json"
_WD_PINS = {_WD_FILE: "4f631fee29a9d5cbea992b6742f12190217fb408132009a3586e49351b0cd731", _WD_TSV: "fe3f0f9c683ade83593796b692710316f96046469730d44fc349daba1395af2f", _WD_SUM: "ca9546b4055e534fc5555c6fdc3aa9a30c708d45963b04beac8793a20a3dd92f"}
for _f, _sha in _WD_PINS.items():
    if not _f.exists() or _hl.sha256(_f.read_bytes()).hexdigest() != _sha:
        claim_problems.append(f"{_f.name}: missing or not the file pinned for the withdrawn L1 entries of merge c (SHA-256)")


def _wd_problems(_wd, _rows, _overlay):
    """The withdrawn entries must be exactly the overlay's entries of those names, each a case that failed at cb36cd69 (record) and that passes at the merged package with R's own text (seed 0 of the stored R result)."""
    _ps = []
    for _n, _gs in _wd.items():
        _o = {_k: sorted(x["case"] for x in _v) for _k, _v in (_overlay.get(_n) or {}).get("cases", {}).items()}
        if _o != {_k: sorted(_v) for _k, _v in _gs.items()}:
            _ps.append(f"withdrawn {_n}: not exactly the cases of the overlay entry")
        for _k, _cs in _gs.items():
            for _c in _cs:
                _r = _rows.get((_k, _c))
                if _r is None:
                    _ps.append(f"withdrawn {_n}/{_k}/{_c}: no row in the re-measurement table")
                elif not (_r["outcome_cb36cd69"] == "FAIL" and _r["outcome_merged"] == "PASS" and _r["text_equals_stored_R_merged"] == "1"):
                    _ps.append(f"withdrawn {_n}/{_k}/{_c}: the table does not show a case that fails at cb36cd69 and passes at the merged package with R's text")
                if _c in ((gen.FRESH.get(_k) or {}).get("failed_ids") or []) or (gen.FRESH.get(_k) or {}).get("failed_ids") is None:
                    _ps.append(f"withdrawn {_n}/{_k}/{_c}: still a failing case (or no failing-case list) in the record read now; a withdrawn L1 entry must name a case that matches R there")
    return _ps


if _WD_FILE.exists() and _WD_TSV.exists():
    _wd_rows = {(_r["record_group"], _r["case_id"]): _r for _r in _csv.DictReader(_WD_TSV.open(encoding="utf-8"), delimiter="\t")}
    _wd = gen._jload(_WD_FILE)
    _wd_p = _wd_problems(_wd, _wd_rows, _l1_json_all)
    claim_problems.extend(_wd_p)
    if set(gen.L1_WITHDRAWN) != set(_wd):
        claim_problems.append("withdrawn L1 entries: gen.py and the pinned file disagree")
    for _n in _wd:
        if _n in gen.SETASIDE_WIRE and any(_x for _x in (gen.SETASIDE_WIRE[_n].get("cases") or {}).values()):
            claim_problems.append(f"withdrawn {_n}: set-aside entries are still wired for the name")
    _wd_ctl = []
    if not _wd:
        claim_problems.append("withdrawn L1 entries: the pinned file is empty or not valid JSON; the negative controls were not run")
    if _wd:
        _bad = {k_: dict(v_) for k_, v_ in _wd_rows.items()}
        _k0 = next(iter(_bad)); _bad[_k0]["outcome_merged"] = "FAIL"
        _wd_ctl.append(("case that still fails at the merged package", bool(_wd_problems(_wd, _bad, _l1_json_all))))
        _bad = {k_: dict(v_) for k_, v_ in _wd_rows.items()}; _bad[_k0]["text_equals_stored_R_merged"] = "0"
        _wd_ctl.append(("text not R's", bool(_wd_problems(_wd, _bad, _l1_json_all))))
        _bad = {k_: v_ for k_, v_ in _wd_rows.items() if k_ != _k0}
        _wd_ctl.append(("row missing", bool(_wd_problems(_wd, _bad, _l1_json_all))))
        _fk = next(iter(_wd[next(iter(_wd))]))
        _saved = gen.FRESH[_fk]["failed_ids"]
        try:
            gen.FRESH[_fk]["failed_ids"] = list(_saved) + [c_ for c_ in _wd[next(iter(_wd))][_fk]]
            _wd_ctl.append(("case failing in the record read now", bool(_wd_problems(_wd, _wd_rows, _l1_json_all))))
        finally:
            gen.FRESH[_fk]["failed_ids"] = _saved
        _wd_ctl.append(("a name that is not withdrawn by the overlay", bool(_wd_problems({"trimfill": {"biasall_trimfill": ["x"]}}, _wd_rows, _l1_json_all))))
    if not all(x[1] for x in _wd_ctl):
        claim_problems.append(f"negative control (withdrawn L1 entries): {_wd_ctl}")
    print(f"withdrawn L1 entries: {sorted(_wd)} ({sum(len(v) for g_ in _wd.values() for v in g_.values())} cases); negative controls rejected: {sum(x[1] for x in _wd_ctl)} of {len(_wd_ctl)}")
else:
    claim_problems.append("withdrawn L1 entries: the file or the re-measurement table is missing")
# A name that reads "Measured, K cases set aside" has no hand-written Compared with R entry of its own that is weaker than Measured.  An entry that gen.py supersedes for the name's
# label (it records a lower label of its own but does not join the name's group) never decides the name's label; the supersede rule is recomputed here from the entry list and FRESH.
_cmp_items = extra_pages.load_comparison(HERE)


def _weak_own_entries(_n, _supersede=True, _inject=()):
    """[(entry r_name, key)] of the entries that name an exported name _n, are weaker than Measured, are not 'not verified' / 'not applicable', and are not superseded.
    _inject: synthetic entries (r_name, key, [exported names it covers]) added to the list (used only by the negative control below)."""
    _out = []
    _all = [(_e["r_name"], gen._ENTRY_KEY[extra_pages.eff(_e)[0]], extra_pages.ref_targets(_e, gen.EXPORTS, gen.NAMEMAP)) for _f, _e in _cmp_items] + list(_inject)
    for _r, _k, _tg in _all:
        if _n not in _tg or _k in ("nv", "na"):
            continue
        _sup = bool(_supersede and _tg and all(gen.ASSIGN[x][1] and all(g in gen.FRESH for g in gen.ASSIGN[x][1]) for x in _tg))
        if not _sup and SP_.ORDER[_k] < SP_.ORDER["measured"]:
            _out.append((_r, _k))
    return _out


_mk_names = [n for n in names if SP_.key_of_display(ref_label.get(n)) == "mk"]
for n in _mk_names:
    if _weak_own_entries(n):
        claim_problems.append(f"{n}: reads {ref_label[n]!r} but a Compared with R entry of its own that is not superseded is weaker than Measured: {_weak_own_entries(n)}")
# negative control: a synthetic weak entry that covers a wired Measured-with-set-aside name AND a name with no record (so it cannot be superseded) must be reported; the same call without it must not
_nc_name = next((n for n in _mk_names if n in gen.WIRED_NAMES), None)
_nc_other = next((x for x in names if not gen.ASSIGN[x][1] and x != _nc_name), None)
# 16 December 2026 (py-l1-16dec): summary_rma was the last exported name without a record; once every name has one, the synthetic entry covers only _nc_name and the control
# switches supersession off (_supersede=False), so it still tests that a weak non-superseded entry is reported and that the real entries give none
_nc_hit = (_weak_own_entries(_nc_name, _inject=[("synthetic weak entry", "partly", [_nc_name, _nc_other])]) if _nc_other else
           _weak_own_entries(_nc_name, _supersede=False, _inject=[("synthetic weak entry", "partly", [_nc_name])])) if _nc_name else []
_nc_clean = _weak_own_entries(_nc_name) if _nc_name else None
print(f"negative control: {_nc_name} with an injected non-superseded weak entry -> {_nc_hit}; without it -> {_nc_clean}")
if not _nc_hit or _nc_clean:
    claim_problems.append(f"negative control failed: injected weak entry gave {_nc_hit}, the real entries gave {_nc_clean}")
# held names (owner's ruling of 14 December 2026): they stay Partly matches R and say why on their page
for n in sorted(gen.HELD_NAMES):
    _hp = (ROOT / "reference" / f"{stem[n]}.html").read_text(encoding="utf-8")
    if ref_label.get(n) != SP_.DISPLAY["partly"] or 'id="held-note"' not in _hp or "Held at Partly matches R" not in _hp:
        claim_problems.append(f"{n}: held name must read {SP_.DISPLAY['partly']!r} and carry its held note, the page says {ref_label.get(n)!r}")
# Per-name rule of 14 December 2026 (gen.OWN_GROUP_NAMES): a listed name reads Measured only if EVERY case of EVERY one of its own groups matched, recomputed here from FRESH and STRUCT
# (not from gen.REC_STATUS or gen.own_group_label); its page says why it reads Measured although a merged group does not; and no other name reads Measured while a group of its
# merge is weaker, so the list is the only way in.  Negative control: the same recomputation must reject a name with a failing own group (se) and a listed name whose group is
# given one extra failing case.
_RJ: dict = {}


def _rjson(_fid):
    """The record file of a group's file id, read from disk here (not through gen's helpers)."""
    if _fid not in _RJ:
        _RJ[_fid] = _json.loads((gen.FR.DIR / gen.FR._F[_fid]).read_text(encoding="utf-8"))
    return _RJ[_fid]


def _own_fn(_n):
    """The one R function a name stands for, read from by_name[name]["r_functions"] of the records of its own groups (None when the records do not give exactly one)."""
    _fs = set()
    for _k in gen.ASSIGN[_n][1]:
        _b = _rjson(gen.FRESH[_k]["file_id"]).get("by_name", {}).get(_n)
        if _b:
            _fs |= set(_b.get("r_functions") or [])
    return next(iter(_fs)) if len(_fs) == 1 else None


def _merged_groups(_n):
    """Every group merged with the own groups of _n: the closure over exported names that share a group, plus the component that gen.final_labels() built (entries included)."""
    _seen = set(gen.ASSIGN[_n][1])
    _ch = True
    while _ch:
        _ch = False
        for _m, _v in gen.ASSIGN.items():
            if set(_v[1]) & _seen and not set(_v[1]) <= _seen:
                _seen |= set(_v[1])
                _ch = True
    for _k in gen.ASSIGN[_n][1]:
        _seen |= set(gen.final_labels()["comp_groups"][_k])
    return sorted(_seen)


def _own_all_matched(_n, _bump=None, _inject=None):
    """True when every own group of exported name _n has cases == passes > 0, a recorded tolerance, agreeing counts and no recorded gap, AND (guard) no failing case of any group
    merged with it is a call to the name's own R function (or has no R function in its record), AND the name's own R function has no case that did not pass in those records.
    _bump: a group key whose pass count is lowered by one (negative control).  _inject: [(group key, case id, R function)] failing cases added to the merged groups (negative control)."""
    _ks = gen.ASSIGN[_n][1]
    if not _ks:
        return False
    for _k in _ks:
        _fr = gen.FRESH.get(_k)
        if not _fr or _fr.get("count_issues") or _fr.get("tol_issue") or not _fr["tol"] or _fr["gaps"]:
            return False
        _p = _fr["passes"] - (1 if _k == _bump else 0)
        if not _fr["cases"] or _p != _fr["cases"] or _fr.get("set_aside"):
            return False
    _own = _own_fn(_n)
    if _own is None:
        return False
    _fids = set()
    for _k in _merged_groups(_n):
        _fr = gen.FRESH.get(_k) or {}
        _ids = _fr.get("failed_ids")
        if _ids is None or _fr.get("file_id") is None:
            return False                                           # the failing cases of a merged group are not all listed: nothing can be shown about them
        _fids.add(_fr["file_id"])
        _fn_of = {_f["id"]: _f.get("fn") for _f in (_rjson(_fr["file_id"]).get("failures") or [])}
        for _i in _ids:
            if not _fn_of.get(_i) or _fn_of[_i] == _own:
                return False
    for _k, _i, _fn in (_inject or []):
        if _k in _merged_groups(_n) and (not _fn or _fn == _own):
            return False
    for _fid in _fids:
        _bf = _rjson(_fid).get("by_function", {}).get(_own)
        if _bf and (_bf["failed"] or _bf.get("skipped", 0) or _bf["passed"] != _bf["cases"]):
            return False
    return True


for n in sorted(gen.OWN_GROUP_NAMES):
    _pg = (ROOT / "reference" / f"{stem[n]}.html").read_text(encoding="utf-8")
    if not _own_all_matched(n):
        claim_problems.append(f"{n}: listed in OWN_GROUP_NAMES but not every case of every own group matched (recomputed from FRESH)")
    if ref_label.get(n) != SP_.DISPLAY["measured"]:
        claim_problems.append(f"{n}: every own group matched, so it must read {SP_.DISPLAY['measured']!r}; the page says {ref_label.get(n)!r}")
    if 'id="own-groups-note"' not in _pg or "Measured for this name alone" not in _pg or "labelled from its own groups alone" not in _pg:
        claim_problems.append(f"{n}: reads Measured by the per-name rule but its page does not say why")
    _ogt = " ".join(_html.unescape(_strip_all.sub(" ", _pg)).split())
    for _ogph in ("Every case of the groups assigned to this name matched", "and so did this function's own cases inside the merged groups",
                  "every failing case in the merged groups is a call to another function", "Those gaps are recorded for the other functions' cases, not for this name's own cases"):
        if _ogph not in _ogt:
            claim_problems.append(f"{n}: the own-groups note lacks {_ogph!r}")
    if "Every recorded case of every group that covers this name matched" in _ogt:
        claim_problems.append(f"{n}: the own-groups note still carries the retired sentence 'Every recorded case of every group that covers this name matched'")
    _ogown = _own_fn(n)
    if _ogown != gen.OWN_R_FUNCTION.get(n):
        claim_problems.append(f"{n}: the records give the own R function {_ogown!r}, gen.OWN_R_FUNCTION gives {gen.OWN_R_FUNCTION.get(n)!r}")
    # the other functions named on the page are exactly the functions of the failing cases of the merged groups, read here from the records
    _ogfl = {}
    for _ogk in _merged_groups(n):
        _ogmap = {_ogf["id"]: _ogf.get("fn") for _ogf in (_rjson(gen.FRESH[_ogk]["file_id"]).get("failures") or [])}
        if gen.FRESH[_ogk]["failed_ids"] is None:
            claim_problems.append(f"{n}: the failing cases of the merged group {_ogk} are not all listed in its record")
        for _ogi in (gen.FRESH[_ogk]["failed_ids"] or []):
            _ogfl[(gen.FRESH[_ogk]["file_id"], _ogi)] = _ogmap.get(_ogi)
    for _ogfn in sorted(set(_ogfl.values()), key=str):
        if _ogfn is None or _ogfn == _ogown or _ogfn not in _ogt:
            claim_problems.append(f"{n}: a failing case of a merged group has function {_ogfn!r} (own function {_ogown!r}) and the page does not name it as another function")
    if all(gen.final_labels()["key"][k] == "measured" for k in gen.ASSIGN[n][1]):
        claim_problems.append(f"{n}: listed in OWN_GROUP_NAMES but its merged groups are all Measured, so the entry has no effect; remove it")
for n in names:
    if n not in gen.OWN_GROUP_NAMES and ref_label.get(n) == SP_.DISPLAY["measured"] and any(gen.final_labels()["key"][k] != "measured" for k in gen.ASSIGN[n][1]):
        claim_problems.append(f"{n}: reads Measured while a group of its merge is weaker, and it is not in OWN_GROUP_NAMES")
    if n in gen.OWN_GROUP_NAMES and 'id="own-groups-note"' not in (ROOT / "reference" / f"{stem[n]}.html").read_text(encoding="utf-8"):
        claim_problems.append(f"{n}: no own-groups note")
    if n not in gen.OWN_GROUP_NAMES and 'id="own-groups-note"' in (ROOT / "reference" / f"{stem[n]}.html").read_text(encoding="utf-8"):
        claim_problems.append(f"{n}: carries an own-groups note but is not in OWN_GROUP_NAMES")
if not gen.OWN_GROUP_NAMES:      # E2 (17 December 2026): the list is empty (every merged group matched); the per-name rule keeps its code, and its controls are taken on the names the rule held before
    _oc_name, _oc_bump = "se_default", gen.ASSIGN["se_default"][1][0]
else:
    _oc_name = sorted(gen.OWN_GROUP_NAMES)[0]
    _oc_bump = gen.ASSIGN[_oc_name][1][0]
_oc_hit = (_own_all_matched("se"), _own_all_matched(_oc_name, _bump=_oc_bump))
_oc_clean = _own_all_matched(_oc_name)
print(f"negative control (per-name rule): se -> {_oc_hit[0]}; {_oc_name} with one failing case injected in {_oc_bump} -> {_oc_hit[1]}; {_oc_name} real -> {_oc_clean}")
if _oc_hit != (False, False) or not _oc_clean:
    claim_problems.append(f"negative control failed (per-name rule): se {_oc_hit[0]}, injected {_oc_hit[1]}, real {_oc_clean}")
# negative control of the guard: a failing case of the name's OWN R function injected into a merged group must be rejected; the same injected case with another function must not
for _ogn in sorted(gen.OWN_GROUP_NAMES):
    _ogkk = next((k for k in _merged_groups(_ogn) if k not in gen.ASSIGN[_ogn][1] and gen.FRESH[k]["failed_ids"]), None)      # a merged group that has a failing case now (17 December 2026, E2: the reruns left some names without one)
    if _ogkk is None:
        _ogkk = next((k for k in _merged_groups(_ogn) if k not in gen.ASSIGN[_ogn][1]), None)
        if _ogkk is None:
            print(f"negative control (guard): {_ogn} has no merged group that is not its own: skipped")
            continue
    _ogof = _own_fn(_ogn)
    _ogr = (_own_all_matched(_ogn), _own_all_matched(_ogn, _inject=[(_ogkk, "INJECTED-case", _ogof)]), _own_all_matched(_ogn, _inject=[(_ogkk, "INJECTED-case", "some.other.function")]))
    print(f"negative control (guard): {_ogn} real -> {_ogr[0]}; failing case of {_ogof} injected in merged group {_ogkk} -> {_ogr[1]}; failing case of another function injected -> {_ogr[2]}")
    if _ogr != (True, False, True):
        claim_problems.append(f"negative control failed (guard): {_ogn}: real {_ogr[0]}, own-function injection {_ogr[1]}, other-function injection {_ogr[2]}")
# cooks_distance_mv and cooks_distance share a real group with failing rma_mv cases and keep the merged label
# 16 December 2026 (py-r21-16dec): derived instead of fixed.  The name is Partly iff a group that covers it (or its merged group) still has a failing case.
_cd_groups = lambda n_: [k_ for k_ in gen.ASSIGN[n_][1]] + (["infl_cooks_distance"] if n_ == "cooks_distance_mv" else [])
_cd_fail = lambda n_, inj=(): any((gen.FRESH.get(k_) or {}).get("failed_ids") or k_ in inj for k_ in _cd_groups(n_))
for n in ("cooks_distance_mv", "cooks_distance"):
    _want = SP_.DISPLAY["partly"] if _cd_fail(n) else None
    _got = ref_label.get(n)
    if (_want is not None and _got != _want) or (_want is None and not str(_got).startswith("Measured")):
        claim_problems.append(f"{n}: the derived rule says {'Partly' if _want else 'Measured'} (failing cases in its groups: {_cd_fail(n)}), the page says {_got!r}")
_cd_ctl = (_cd_fail("cooks_distance", inj=("infl_cooks_distance",)), _cd_fail("cooks_distance"), _cd_fail("cooks_distance_mv"))
print(f"cooks_distance / cooks_distance_mv label derived from the failing cases of their groups; negative control (failing case injected -> Partly): {_cd_ctl[0]}; real: {_cd_ctl[1:]}")
if _cd_ctl[0] is not True:
    claim_problems.append("negative control (cooks_distance derived rule) failed")
# a group that sets cases aside has every unmatched case in the set-aside list (the rule is recomputed above from passes + set_aside == cases)
for k, r in gen.FRESH.items():
    if r.get("set_aside") and (r["passes"] + len(r["set_aside"]) != r["cases"] or r["gaps"] or not r["tol"]):
        claim_problems.append(f"group {k}: cases are set aside but its counts, gaps or tolerance do not allow it")
# every tolerance the paragraph lists is shown on the row(s) it belongs to, and no such row says 'no tolerance is recorded' without qualification
for _n, _t, _e, _m, _keys in gen.TOL_FAMILIES:
    for k in _keys:
        _tl = _re.search(r'<span class="small tol">Tolerance: ([^<]*)</span>', _rows.get(k, ("", ""))[1])
        if not _tl or _t not in _html.unescape(_tl.group(1)):
            claim_problems.append(f"tolerance paragraph lists {_n!r} ({_t!r}) but row {k} does not show it")
        if "no tolerance is recorded" in _rows.get(k, ("", ""))[1] and "for the whole group" not in _rows.get(k, ("", ""))[1]:
            claim_problems.append(f"row {k} says 'no tolerance is recorded' although the tolerance paragraph lists {_n!r}")
# BLAS statement (14 December 2026): printed on the Verification page, in full, naming R 4.6.0, vecLib, NumPy's library and the order of the gap, and not claiming a confirmed cause
_vtxt = " ".join(_html.unescape(_strip_all.sub(" ", (ROOT / "verification.html").read_text(encoding="utf-8"))).split())
if " ".join(gen.local_commits(gen.BLAS_NOTE.split(". ", 1)[1]).split()) not in _vtxt:
    claim_problems.append("verification.html: the BLAS statement (gen.BLAS_NOTE) is not printed")
for _w in ("R 4.6.0", "vecLib", "libBLAS.dylib", "Most comparison records do not name the BLAS", "Python 3.13.2", "NumPy 2.3.3", "SciPy 1.16.2", "Python 3.14.8", "NumPy 2.5.5", "SciPy 1.18.1",
           "documentation environment", "Accelerate", "OpenBLAS", "was not recorded", "Last-bit differences in matrix products and solves are possible",
           "possible cause, not a confirmed cause", "none of the Python-against-R comparisons on this site was repeated with another BLAS",
           "so the effect of the library on these comparisons has not been measured", "three-way comparison page", "R compared with itself on a different BLAS"):
    if _w not in gen.BLAS_NOTE:
        claim_problems.append(f"BLAS_NOTE: lacks {_w!r}")
for _w in ("do not name the BLAS", "1e-10", "uncentred", "ill-conditioned", "order of", "used for these comparisons are linked", "comparison builds",
           "no comparison was repeated with another BLAS", "so the effect of the library has not been measured", "a few records state"):
    if _w in gen.BLAS_NOTE.replace("Most comparison records do not name the BLAS", ""):
        claim_problems.append(f"BLAS_NOTE: carries the retired or unsupported wording {_w!r}")
# the records that name R's BLAS (libBLAS.dylib) are exactly the four GLMM records (the sentence says "most records do not name it")
_ogblas = sorted(f.name for f in (gen.FR.DIR).glob("record-*.json") if "BLAS libBLAS.dylib" in f.read_text(encoding="utf-8"))
if set(_ogblas) != {"record-glmm-links-py-fresh.json", "record-glmm-links-py-fresh-r2.json", "record-r12-gl.json", "record-r14-gl.json", "record-r7-gl.json", "record-e2-gl.json"}:     # record-r7-gl.json added 15 December 2026; record-e2-gl.json (the rerun of 17 December 2026, E2: the glmm links lane names R's BLAS in the same words) added 17 December 2026
    claim_problems.append(f"BLAS statement: the records that name R's BLAS are not exactly the six GLMM link records: {_ogblas}")
# the Python-stack counts of the BLAS paragraph, recomputed here from the record files by this script's own code (the brief expects 141 / 108 / 8 / 5 / 28)
_pe = {"records": 0, "py313": 0, "scipy313": 0, "py314": 0, "none": 0}
for _f in sorted((gen.FR.DIR).glob("record-*.json")):
    _t = _f.read_text(encoding="utf-8")
    _a = ("Python 3.13.2" in _t or "python 3.13.2" in _t.lower()) and "numpy 2.3.3" in _t.lower()
    _b = "3.14.8" in _t and "numpy 2.5.5" in _t.lower()
    if _a and _b:
        claim_problems.append(f"{_f.name}: states both Python stacks")
    _pe["records"] += 1; _pe["py313"] += bool(_a); _pe["scipy313"] += bool(_a and "scipy 1.16.2" in _t.lower()); _pe["py314"] += bool(_b); _pe["none"] += not (_a or _b)
if (_pe["records"], _pe["py313"], _pe["scipy313"], _pe["py314"], _pe["none"]) != (178, 135, 27, 12, 31):     # E2, 17 December 2026: 16 new record-e2-<key>.json files (the rerun of 17 December on the integrated source: 10 state Python 3.13.2 and NumPy 2.3.3, 2 of them also SciPy 1.16.2; 3 state Python 3.14.8; 3 state no stack), on top of 162 / 125 / 25 / 9 / 28 of merge d; recomputed by this script from the files     # 17 December 2026 (merge d: record-r7d-fits.json of py-ranef-16dec, Python 3.13.2 with SciPy 1.16.2, one more record on that stack)
       # 16 December 2026 (merge c: record-r7c-infl.json of py-r21-16dec and record-r7c-wp5.json of py-l1-16dec, both Python 3.13.2 with SciPy, on top of the 158 / 121 / 21 / 9 / 28 of merge b -> 160 / 123 / 23 / 9 / 28); 16 December 2026: record-r8-mh.json added (Python 3.13.2 with SciPy); record-r7b-bt.json added (Python 3.13.2 with SciPy); record-r7b-rt.json added (Python 3.14.8); 15 December 2026: 14 r7 records added (11 on 3.13.2 with SciPy, 3 on 3.14.8); was 141 / 108 / 8 / 5 / 28
    claim_problems.append(f"BLAS statement: the Python-stack counts in the records are {_pe}, not 178 / 135 / 27 / 12 / 31 (the statement prints the counts of the build; update the brief's numbers)")
_sent = (f"Of the {_pe['records']} comparison records, {_pe['py313']} state Python 3.13.2 and NumPy 2.3.3 ({_pe['scipy313']} also give SciPy 1.16.2), in a separate development worktree or, for the reruns of 13 and 15 December 2026, on an export of a commit; "
         f"{_pe['py314']} state the Python 3.14.8 / NumPy 2.5.5 / SciPy 1.18.1 stack; {_pe['none']} state no Python or NumPy version.")
if _sent not in gen.BLAS_NOTE or " ".join(gen.local_commits(_sent).split()) not in _vtxt:
    claim_problems.append("BLAS statement: the sentence on the Python versions in the records is missing or does not match the counts recomputed from the record files")
# 15 December 2026: every r7 record states Accelerate for NumPy and SciPy, as the statement says, and their number is the one printed
_r7f = sorted((gen.FR.DIR).glob("record-r7-*.json"))
if not _r7f or any("Apple Accelerate" not in _json.loads(_f.read_text(encoding="utf-8")).get("run_stack", {}).get("stated", "") for _f in _r7f) or f"the {len(_r7f)} records of the post-fix rerun of 15 December 2026" not in gen.BLAS_NOTE:
    claim_problems.append("BLAS statement: the 15 December records do not all state Accelerate, or their number is not the one printed")
# the NumPy of the documentation environment, as the statement says, is the one that is imported here
if "NumPy " + __import__("numpy").__version__ not in gen.BLAS_NOTE:
    claim_problems.append("BLAS_NOTE: the NumPy version of the documentation environment is not the one that runs here")
for pg in ("verification.html", "compared-with-r.html"):
    if " ".join(SP_.RULE.split()) not in " ".join(_html.unescape(_strip_all.sub(" ", (ROOT / pg).read_text(encoding="utf-8"))).split()):
        claim_problems.append(f"{pg}: the stated status rule (status_policy.RULE) is not printed")
# an entry that covers several exported names is never stronger than the weakest of their reference pages (NOT VERIFIED included)
for _m in _re.finditer(r'<article class="cmp" id="([^"]+)">(.*?)</article>', _cf, _re.S):
    _lab = _re.search(r'<h3>.*?<span class="badge [a-z]+">([^<]*)</span>', _m.group(2), _re.S)
    _lk = _KEY_OF_DISPLAY.get(_lab.group(1)) if _lab else None
    if _lk is None:
        continue
    for _l in _re.findall(r'href="reference/([^"]+)\.html"', _m.group(2)):
        _n = next((x for x in names if stem[x] == _l), None)
        _rk = _KEY_OF_DISPLAY.get(ref_label.get(_n)) if _n else None
        if _rk is not None and SP_.ORDER[_lk] > SP_.ORDER[_rk]:
            claim_problems.append(f"Compared with R entry {_m.group(1)} says {_lab.group(1)!r}, stronger than the reference page of {_n} ({ref_label.get(_n)!r})")
# 15 December 2026 (docs-wire-py-15dec-c): the Mac-only notice is printed on Verification and on the page of every listed name; and no per-function group of the rma_mv methods comparisons
# for ranef, anova, confint, residuals or weights is counted for the generic name (they belong to the _mv name the generic dispatches to)
for _n in gen.MAC_ONLY_NAMES:
    if 'id="mac-only-note"' not in (ROOT / "reference" / f"{stem[_n]}.html").read_text(encoding="utf-8"):
        claim_problems.append(f"reference/{_n}: the Mac-only notice is missing")
if 'id="mac-only-note"' not in (ROOT / "verification.html").read_text(encoding="utf-8"):
    claim_problems.append("verification: the Mac-only notice is missing")
# 16 December 2026: vif is listed (its Measured label rests on three bias_vif cases that changed to matched only in the 15 December run on macOS arm64 with the rma_mv R-order path on:
# docs-wire-py-15dec-c/infl/FLIPS-15dec.json).  Negative control: the notice test must reject a page that has none (a name outside the list), and the list must name exactly the names
# whose label changed on the macOS-only runs.
_mac_has = lambda _n_: 'id="mac-only-note"' in (ROOT / "reference" / f"{stem[_n_]}.html").read_text(encoding="utf-8")
_mac_ctl = [("vif page has the notice", "vif" in gen.MAC_ONLY_NAMES and _mac_has("vif")), ("a page outside the list is rejected", not _mac_has("escalc") and "escalc" not in gen.MAC_ONLY_NAMES)]
if not all(x[1] for x in _mac_ctl):
    claim_problems.append(f"Mac-only notice: vif is missing or the negative control failed: {_mac_ctl}")
print(f"Mac-only notice listed names: {len(gen.MAC_ONLY_NAMES)}; vif listed and printed; negative control (page without notice rejected): {_mac_ctl[1][1]}")
# 17 December 2026 (E2, defect of merge d): the headline line "Measured on macOS arm64 only." must stay in every built page that carries a Mac-only notice (the pages of the listed names
# and Verification, and every other built page that has the notice id).  The old test looked only for the id.  Negative controls: the same page text with the headline removed, with the
# headline reworded, and with the notice emptied is rejected; the unedited text is accepted.
_MAC_HEAD = "<strong>Measured on macOS arm64 only.</strong>"


def _mac_headline_ok(html: str) -> bool:
    """True when every element with id="mac-only-note" in the page opens with the headline (and has a body after it)."""
    parts = html.split('id="mac-only-note"')
    if len(parts) < 2:
        return False
    for tail in parts[1:]:
        m = _re.match(r'>\s*(?:<p>)?\s*' + _re.escape(_MAC_HEAD) + r'\s+\S', tail) or _re.match(r'>\s*<p>\s*' + _re.escape(_MAC_HEAD) + r'\s+\S', tail)
        if not m:
            return False
    return True


_mac_pages = sorted(p_ for p_ in ROOT.rglob("*.html") if 'id="mac-only-note"' in p_.read_text(encoding="utf-8"))
_mac_head_bad = [str(p_.relative_to(ROOT)) for p_ in _mac_pages if not _mac_headline_ok(p_.read_text(encoding="utf-8"))]
for _b in _mac_head_bad:
    claim_problems.append(f"{_b}: the Mac-only notice has no headline line 'Measured on macOS arm64 only.'")
_mac_names_missing_head = [_n for _n in gen.MAC_ONLY_NAMES if (ROOT / "reference" / f"{stem[_n]}.html") not in _mac_pages]
for _n in _mac_names_missing_head:
    claim_problems.append(f"reference/{_n}: a listed name has no Mac-only notice with the headline")
_mac_sample = (ROOT / "reference" / f"{stem['vif']}.html").read_text(encoding="utf-8")
_mac_neg = [("unedited page accepted", _mac_headline_ok(_mac_sample)),
            ("headline removed is rejected", not _mac_headline_ok(_mac_sample.replace(_MAC_HEAD + " ", ""))),
            ("headline reworded is rejected", not _mac_headline_ok(_mac_sample.replace(_MAC_HEAD, "<strong>Measured on Mac.</strong>"))),
            ("notice emptied is rejected", not _mac_headline_ok(_re.sub(r'(id="mac-only-note"><p>' + _re.escape(_MAC_HEAD) + r')[^<]*', r"\1", _mac_sample))),
            ("page with no notice is rejected", not _mac_headline_ok("<html></html>"))]
if not all(x[1] for x in _mac_neg):
    claim_problems.append(f"Mac-only headline check: a control failed: {_mac_neg}")
print(f"Mac-only headline check: {len(_mac_pages)} pages carry the notice, {len(_mac_head_bad)} without the headline; negative controls {sum(x[1] for x in _mac_neg)} of {len(_mac_neg)}")
for _g, _m in gen.FR._MV_OF.items():
    for _k in gen.ASSIGN[_g][1]:
        if _k.startswith(("meth_mv_", "fits_mv_m_")):
            claim_problems.append(f"{_g}: the rma_mv group {_k} is counted for the generic name, not for {_m}")
    for _k in (f"meth_mv_{_g}", f"fits_mv_m_{_g}"):
        if _k in gen.REC and _k not in gen.ASSIGN[_m][1]:
            claim_problems.append(f"{_m}: the rma_mv group {_k} is not counted for it")
print(f"rma_mv per-function groups moved to the _mv names: {sorted(gen.FR._MV_REMAPPED)}")
# the fit-statistic siblings tell one story
_story = " ".join(extra_pages.FIT_STORY.split())
for _n in ("fitstats", "logLik", "deviance", "AIC", "BIC", "nobs", "df_residual", "fitted"):
    if _story not in " ".join(_html.unescape(_strip_all.sub(" ", (ROOT / "reference" / f"{stem[_n]}.html").read_text(encoding="utf-8"))).split()):
        claim_problems.append(f"reference/{_n}: the shared fit-statistics account is missing")
if _story not in " ".join(_vtxt.split()):
    claim_problems.append("verification: the shared fit-statistics account is missing")
# page-wide arithmetic and wording rules
for f in pages:
    _t = " ".join(_html.unescape(_strip_all.sub(" ", f.read_text(encoding="utf-8"))).split())
    _rel = str(f.relative_to(ROOT))
    for _mm in _re.finditer(r"(\d+) match, (\d+) unmatched, (\d+) R errors", _t):
        _sum = sum(int(x) for x in _mm.groups())
        if f"= {_sum}, which is" not in _t:
            claim_problems.append(f"{_rel}: Julia parts {_mm.group(0)!r} add up to {_sum}, but the page does not state the remainder")
    if _re.search(r"\b4 not implemented\b", _t) and "counts R cases" not in _t and "counts these 4 R cases" not in _t:
        claim_problems.append(f"{_rel}: '4 not implemented' without saying it counts R cases, not optimisers")
    if _re.search(r"\b\d+ of 89\b|\b89 (?:checks|gates)\b|gate scripts", _t):
        claim_problems.append(f"{_rel}: release-checklist count that nothing shipped can verify")
    if _rel != "news.html" and _re.search(r"[Ss]tatus(?:es)? (?:is|are) copied|[Ee]very status is copied", _t):
        claim_problems.append(f"{_rel}: says statuses are copied; they are derived by the stated rule")
_pl = (ROOT / "plots.html").read_text(encoding="utf-8")
if _re.search(r"(?:table|list) below", _html.unescape(_strip_all.sub(" ", _pl))) or 'href="verification.html' not in _pl:
    claim_problems.append("plots.html: gaps must be cited on the Verification page (with a link), not 'below'")
_it = " ".join(_html.unescape(_strip_all.sub(" ", (ROOT / "index.html").read_text(encoding="utf-8"))).split())
_cm3 = _re.search(r"(\d+) exported names: (\d+) functions, (\d+) constants and (\d+) types", _it)
if not _cm3 or tuple(int(x) for x in _cm3.groups()) != (len(names), _fn, len(names) - _fn - _cls, _cls):
    claim_problems.append(f"index: typed name counts {_cm3.groups() if _cm3 else None} do not match the package")
for _mm in _re.finditer(r"\b(\d+) functions\b", _it):
    if int(_mm.group(1)) not in (_fn,):
        claim_problems.append(f"index: '{_mm.group(0)}' but the package has {_fn} functions")
_bf = " ".join(_html.unescape(_strip_all.sub(" ", (ROOT / "base-functions.html").read_text(encoding="utf-8"))).split())
if "_simplex" in _bf and "R's Nelder-Mead option for selection models is a different thing" not in _bf:
    claim_problems.append("base-functions: the optim Nelder-Mead row does not say it differs from the selection-model optimiser")
# round-2 audit rules: no label that claims a match where the record does not establish one; no stray or repeated reason text
_allt = {str(f.relative_to(ROOT)): " ".join(_html.unescape(_strip_all.sub(" ", f.read_text(encoding="utf-8"))).split()) for f in pages}
for _rel, _t in _allt.items():
    if _re.search(r"Recorded as matching R", _t):
        claim_problems.append(f"{_rel}: old label 'Recorded as matching R' (the record does not establish a match)")
    if _re.search(r'<span class="small">\s*; also\b', (ROOT / _rel).read_text(encoding="utf-8")):
        claim_problems.append(f"{_rel}: a reason line starts with a stray '; also'")
    if "itemised the Julia suite" in _t:
        claim_problems.append(f"{_rel}: broken grammar 'itemised the Julia suite'")
    for _mm in _re.finditer(r"Why the label is not plain Measured: ([^.]*(?:\.\d[^.]*)*)\.", _t):
        _rs = [x.strip() for x in _mm.group(1).split(";")]
        if len(_rs) != len(set(_rs)):
            claim_problems.append(f"{_rel}: a reason is repeated in 'Why the label is not plain Measured'")
for _rel in [r for r in _allt if r.startswith("reference/")]:
    _t = _allt[_rel]
    if "Numbers: NOT COMPARABLE" in _t and "DIFFER means" in _t and "Numbers: DIFFER" not in _t:
        claim_problems.append(f"{_rel}: says NOT COMPARABLE and then explains DIFFER")
for _rel in [r for r in _allt if r.startswith("reference/")]:
    _h = (ROOT / _rel).read_text(encoding="utf-8")
    _jb = _h.split("Compared with Julia", 1)[-1]
    if "<th>Matched by metafor for Python</th>" in _jb:
        claim_problems.append(f"{_rel}: the Compared-with-Julia table labels the Julia column 'Matched by metafor for Python'")
_bf2 = _allt.get("base-functions.html", "")
if 'na.last="keep" (an NA stays NA)' in _bf2 and "default is na.last=TRUE" not in _bf2:
    claim_problems.append("base-functions: R's rank() default is na.last=TRUE, not 'keep'")
_ex_idx = _allt.get("r-check/examples/index.html", "")
for _sid, _sp in specs.items():
    _call = _sp["r_functions"].split("; ")[0]
    if _call.count("(") == _call.count(")") and _call not in _ex_idx:
        claim_problems.append(f"examples index: the R call of {_sid} is not shown in full")
    _pt = _allt.get(f"r-check/examples/{_sid}.html", "")
    if _re.search(r"\b[a-z]+_[a-z0-9_]+\b", " ".join(_re.findall(r"<th>([^<]*)</th>", (ROOT / "r-check" / "examples" / f"{_sid}.html").read_text(encoding="utf-8")))):
        claim_problems.append(f"example {_sid}: a table column header is a raw field name")
    if "None recorded in the spec" in _pt or "list near the end of this page" in _pt:
        claim_problems.append(f"example {_sid}: internal wording about the spec / the NOT VERIFIED list")
if "15 significant digits of the reference values" in _allt.get("r-check/examples/escalc-smd-normand.html", ""):
    claim_problems.append("example escalc-smd-normand: claims 15 significant digits, the table shows relative differences up to 2e-12")
if "clearly harmful" in _allt.get("r-check/examples/rma-reml-confint-predict-bcg.html", ""):
    claim_problems.append("example rma-reml: 'clearly harmful' overstates a prediction interval whose upper limit is RR 1.55")
_pl2 = _allt.get("plots.html", "")
if "Compared with R page records no tolerance" in _pl2:
    claim_problems.append("plots: the Tolerance lines are on Verification, not Compared with R")
_qq = _pl2.split("qqnorm", 1)[-1][:2000] if "qqnorm" in _pl2 else ""
if "qqnorm" in _pl2 and "envelope" in _qq.split("Called with", 2)[1 if "Called with" in _qq else 0][:600] and "the default call fails" not in _pl2:
    claim_problems.append("plots: qqnorm's default call fails but the page does not say so")
for _n in ("hatvalues", "cumul"):
    _t = _allt.get(f"reference/{stem[_n]}.html", "")
    if "matched influence group (reports of 689" in _t:
        claim_problems.append(f"reference/{_n}: attributes the 689 / 692 suite totals to rma.mv hatvalues")
if "matched influence group (reports of 689" in _allt.get("limitations.html", ""):
    claim_problems.append("limitations: attributes the 689 / 692 suite totals to rma.mv hatvalues")
# merge c (16 December 2026): no page may say that the scoped R-order arithmetic is used by only rstandard, rstudent, cooks_distance and influence (dfbetas and the other functions built on influence use it too)
_RO_BAD = _re.compile(r"only\s+rstandard,\s+rstudent,\s+cooks_distance\s+and\s+influence|rstandard,\s+rstudent,\s+cooks_distance\s+and\s+influence\b|used\s+by\s+no\s+other\s+function")
_ro_hits = []
for _pf in sorted(ROOT.rglob("*.html")):
    _tx = " ".join(_html.unescape(_re.sub(r"<[^>]+>", " ", _pf.read_text(encoding="utf-8"))).split())
    if _RO_BAD.search(_tx):
        _ro_hits.append(_pf.name)
_ro_ctl = [bool(_RO_BAD.search(s_)) for s_ in ("a path that only rstandard, rstudent, cooks_distance and influence use", "that rstandard, rstudent, cooks_distance and influence use", "used by no other function")] + [not _RO_BAD.search("rstandard, rstudent, cooks_distance, influence and the functions built on influence (such as dfbetas) use")]
if _ro_hits:
    claim_problems.append(f"R-order arithmetic: {len(_ro_hits)} page(s) say it is used by only some functions of the influence family ({_ro_hits[:5]}); dfbetas and the functions built on influence use it too")
if not all(_ro_ctl):
    claim_problems.append(f"negative control (R-order wording): {_ro_ctl}")
print(f"R-order wording: pages with the old 'only ... use' phrasing: {len(_ro_hits)}; negative controls rejected: {sum(_ro_ctl)} of {len(_ro_ctl)}")

# E2 (17 December 2026): the checks of the new wiring files of py-e2-16dec (check_e2.py; same namespace).  A failure inside it is reported as a claim problem, never as a traceback.
try:
    exec(compile((gen.HERE / "check_e2.py").read_text(encoding="utf-8"), "check_e2.py", "exec"))
except Exception as _e2x:      # pragma: no cover
    claim_problems.append(f"check_e2.py stopped at {__import__('traceback').extract_tb(_e2x.__traceback__)[-1].filename.split('/')[-1]}:{__import__('traceback').extract_tb(_e2x.__traceback__)[-1].lineno}: {type(_e2x).__name__}: {_e2x}")
# E2b (19 December 2026): the checks of the E2b wiring (check_e2b.py; same namespace, after check_e2.py).  A failure inside it is reported as a claim problem, never as a traceback.
try:
    exec(compile((gen.HERE / "check_e2b.py").read_text(encoding="utf-8"), "check_e2b.py", "exec"))
except Exception as _e2bx:      # pragma: no cover
    claim_problems.append(f"check_e2b.py stopped at {__import__('traceback').extract_tb(_e2bx.__traceback__)[-1].filename.split('/')[-1]}:{__import__('traceback').extract_tb(_e2bx.__traceback__)[-1].lineno}: {type(_e2bx).__name__}: {_e2bx}")
# p100 (20 December 2026): the checks of the p100 wiring (check_p100.py; same namespace, after check_e2b.py).  A failure inside it is reported as a claim problem, never as a traceback.
try:
    exec(compile((gen.HERE / "check_p100.py").read_text(encoding="utf-8"), "check_p100.py", "exec"))
except Exception as _p100x:      # pragma: no cover
    claim_problems.append(f"check_p100.py stopped at {__import__('traceback').extract_tb(_p100x.__traceback__)[-1].filename.split('/')[-1]}:{__import__('traceback').extract_tb(_p100x.__traceback__)[-1].lineno}: {type(_p100x).__name__}: {_p100x}")
# py-na-20dec (20 December 2026): the checks of the intended-difference set-aside (check_na.py; same namespace, after check_p100.py).
try:
    exec(compile((gen.HERE / "check_na.py").read_text(encoding="utf-8"), "check_na.py", "exec"))
except Exception as _nax:      # pragma: no cover
    claim_problems.append(f"check_na.py stopped: {type(_nax).__name__}: {_nax}")
# py-p100-profile2-20dec (20 December 2026): the checks of the new profile comparison (check_pp2.py; same namespace, after check_na.py).
try:
    exec(compile((gen.HERE / "check_pp2.py").read_text(encoding="utf-8"), "check_pp2.py", "exec"))
except Exception as _pp2x:     # noqa: BLE001
    claim_problems.append(f"check_pp2.py stopped: {type(_pp2x).__name__}: {_pp2x}")
print(f"claim and count problems: {len(claim_problems)}")
for x in claim_problems[:30]:
    print("  CLAIM", x)
# ---- R help pages, checked against R's own Rd files (the pinned man/*.Rd), not against our translation in rd/*.json ----
# Every topic page and every function page with a help topic shows exactly R's top-level sections, in the Rd file's order
# (R's \section{...} blocks stay top-level, in R's position); sub-headings are R's \subsection titles, exactly; everything the
# site adds (the status against R and Julia included) sits in the one "Notes for Python users" box.  Usage: one entry per
# entry of R's \usage, each the live signature.  Arguments: one row per R argument, live defaults, no rows for names that are
# not parameters, R-name cells only R's argument names, one wording for Python-only and passed-through-... arguments.  Value:
# R's items in R's order and R's own paragraphs.  Author: R's own text.  No sentence about the Python version in R's prose.
# Examples: every \dontrun block is shown (translated, marked "not run by default (as in R)"); a call of R's example missing
# from the translation is named.
import rdsrc  # noqa: E402
rd_problems = []
if not rdsrc.available():
    rd_problems.append(f"pinned R help files not found at {rdsrc.MAN} (set METAFOR_RD_MAN)")
_H2 = _re.compile(r'<section id="([a-z0-9-]+)">\s*<h2>')
_ex_ok = _re.compile(r'class="rd-verbatim|examples-missing')
_norm = lambda s: _re.sub(r"[^a-z0-9]", "", _html.unescape(_re.sub(r"<[^>]+>", "", s)).lower())  # noqa: E731
_BAD_ARG_WORDS = _re.compile(r"Python: Python:|Native argument|Native-only|Only in Python|Python-specific|Argument not in|Arguments not in|Python and Julia only|"
                             r"Python only argument|Python-only argument|Explicit argument of|Given through \*\*ddd|the other keyword arguments", _re.I)
_PY_BOX = 'class="py-notes"'
_STATUS_IDS = ["compared-with-r", "same-function-elsewhere"]     # the site's status sections: top level, after R's sections, on function pages
_txt = lambda s: _re.sub(r"\s+", " ", _html.unescape(_re.sub(r"<[^>]+>", "", s))).strip()  # noqa: E731
_INTERNAL = _re.compile(r"\bW\d+Result\b|\bPlotData\b|\bW\d\b(?= (?:influence|one|version|pair))|(?<![\w.])(?:" + "|".join(sorted(gen._HIDDEN_IMPL)) + r")\b")


def _is_s3(ln):
    return ln.startswith("# S3 method for class ") or ln == "# Default S3 method"


def _box_of(h):
    return h.split(_PY_BOX, 1)[1].split('<section id="', 1)[0] if _PY_BOX in h else ""


def _usage_ok(line):
    """A Usage line is the live signature of an export, of a generic with one of its methods, or of a result object's method."""
    if line in _LIVE_CALLS:
        return True
    m = _re.match(r"^(\w+)\.(\w+)(\(.*\))$", line)
    return bool(m) and any(_insp.isclass(getattr(mp, c)) and callable(getattr(getattr(mp, c), m.group(2), None))
                           and gen.method_sig(getattr(mp, c), m.group(2)) == m.group(3) for c in names)


_LIVE_CALLS = {gen.live_call(n) for n in names if callable(getattr(mp, n)) and not _insp.isclass(getattr(mp, n))} | \
    {gen.live_call(g, gen._impl(mod, fn)) for g, ents in gen.DISPATCH.items() for _mt, mod, fn, _w in ents}


def _txt_pre(body):
    """Lines of the code blocks in ``body``; a call that gen.wrap_sig broke over several lines (hanging indent, a line
    break after an argument's comma, the closing parenthesis on its own line) is joined back into one line first."""
    out = []
    for m in _re.finditer(r"<pre>(.*?)</pre>", body, _re.S):
        for ln in _html.unescape(_re.sub(r"<[^>]+>", "", m.group(1))).splitlines():
            if out and (ln.startswith(" ") or ln.startswith(")")) and out[-1].count("(") > out[-1].count(")"):
                out[-1] += ("" if out[-1].endswith("(") or ln.startswith(")") else " ") + ln.strip()
            else:
                out.append(ln)
    return out


def _sec_body(h, sid):
    m = _re.search(r'<section id="' + _re.escape(sid) + r'">(.*?)(?=<section id="[a-z0-9-]+">\s*<h2>|</article>|<footer|$)', h, _re.S)
    return m.group(1) if m else ""


def _rd_page_checks(where, h, t, fn=None):
    want = [rdsrc.section_id(k) for k in rdsrc.section_order(t)]
    got = _H2.findall(h)
    # a function with an example of its own (docs-port/own_examples.py) shows it under Examples also when R's help page has none
    own_ex = fn is not None and gen.own_example(fn) is not None
    extra_ex = ["examples"] if own_ex and "examples" not in want else []
    want_page = want + extra_ex + (_STATUS_IDS if fn is not None else [])
    if got != want_page:
        rd_problems.append(f"{where}: sections {got} differ from R's Rd file {t}.Rd {want} plus the status sections {_STATUS_IDS if fn is not None else []}")
    if gen.RD[t]["rd_sections"] != rdsrc.section_order(t):
        rd_problems.append(f"{where}: rd/{t}.json section order is not the Rd file's")
    for sid in want:
        if not _re.sub(r"<[^>]+>|\s", "", _sec_body(h, sid).split("</h2>", 1)[-1]):
            rd_problems.append(f"{where}: R's section {sid!r} is empty")
    subs = {_re.sub(r"\s+", " ", x).replace("$", "") for k in rdsrc.section_order(t) for x in rdsrc.subsections(t, k)}
    for k in rdsrc.section_order(t):
        body = _sec_body(h, rdsrc.section_id(k))
        if _re.search(r"<h[1-6][^>]*class=\"[^\"]*rd-method", body):
            rd_problems.append(f"{where}: a method heading in R's section {k} (method tables belong in the Python box)")
        if k not in ("arguments", "usage", "examples") and gen.PY_ADD.search(_txt(_re.sub(r"<pre\b.*?</pre>|<span class=\"small\">Python:.*?</span>|<p class=\"small py-credit\">.*?</p>", " ", body, flags=_re.S))):
            rd_problems.append(f"{where}: R's section {k} speaks about the Python version "
                               f"({gen.PY_ADD.search(_txt(_re.sub(r'<pre.*?</pre>|<span class=.small.>Python:.*?</span>|<p class=.small py-credit.>.*?</p>', ' ', body, flags=_re.S))).group(0)!r}); that belongs in the Python box")
        if k == "arguments":
            continue
        for hd in _re.findall(r'<h[34] class="rd-sub">(.*?)</h[34]>', body, _re.S):
            if _txt(hd).replace("$", "") not in subs:
                rd_problems.append(f"{where}: heading {_txt(hd)!r} in {k} is not an R \\subsection of {t}.Rd (exactly)")
    _box = _box_of(h)
    if _re.search(r'id="compared-with-(?:r|julia)"', _box):
        rd_problems.append(f"{where}: the status against R or Julia sits in the Python box (it is a top-level section after R's sections)")
    if "author" not in want and gen.PY_CREDIT not in _html.unescape(_box):
        rd_problems.append(f"{where}: the Python box does not say who made the Python version")
    if "usage" in want:
        _ul = [ln for ln in _txt_pre(_sec_body(h, "usage")) if ln.strip() and not _is_s3(ln)]
        _ue = rdsrc.usage_entries(t)
        if len(_ul) != len(_ue):
            rd_problems.append(f"{where}: Usage has {len(_ul)} entries, R's \\usage in {t}.Rd has {len(_ue)}")
        for ln in _ul:
            if not ln.startswith(gen.USAGE_NA) and not _usage_ok(ln):
                rd_problems.append(f"{where}: Usage line {ln[:70]!r} is not a live signature")
                break
        _s3 = [ln for ln in _txt_pre(_sec_body(h, "usage")) if _is_s3(ln)]
        if _s3 != [gen.s3_label(c) for _r, _g, c, _a in _ue if c]:
            rd_problems.append(f"{where}: Usage does not introduce R's S3 methods as R does")
    if "value" in want:
        _vb = _sec_body(h, "value")
        _vi = [_html.unescape(x) for x in _re.findall(r"<tr><td><code>[^<]*</code></td><td><code>([^<]*)</code></td>", _vb)]
        if _vi != rdsrc.value_items(t):
            rd_problems.append(f"{where}: Value lists {_vi[:4]}... but R's \\value items of {t}.Rd are {rdsrc.value_items(t)[:4]}... (in order)")
        if _re.search(r"<td><code>_+</code></td>", _vb):
            rd_problems.append(f"{where}: a Value field reads '___'")
        _vp = [_txt(x) for x in _re.findall(r"<p>(.*?)</p>", _vb, _re.S)]
        _rp = [_txt(gen.rd_inline(x[1])) for x in rdsrc.value_parts(t) if x[0] == "text"]
        if _vp != _rp:
            rd_problems.append(f"{where}: the Value text is not R's own ({(_vp or [''])[0][:50]!r})")
    if "author" in want:
        _ab = _sec_body(h, "author")
        if [_txt(x) for x in _re.findall(r"<p>(.*?)</p>", _ab, _re.S)] != [_txt(gen.rd_inline(x)) for x in rdsrc.author_text(t)]:
            rd_problems.append(f"{where}: the Author section does not start with R's own text")
        if 'class="small py-credit"' not in _ab or gen.PY_CREDIT not in _html.unescape(_ab):
            rd_problems.append(f"{where}: the Author section does not carry the Python and Julia author line after R's text")
    _pt = _html.unescape(_strip_all.sub(" ", _re.sub(r'<div class="same-elsewhere">.*?</div>', " ", h, flags=_re.S)))   # the Julia names in the link box may differ
    if _INTERNAL.search(_pt):
        rd_problems.append(f"{where}: an internal name in page text ({_INTERNAL.search(_pt).group(0)!r})")
    if _re.search(r"draw=False|_harness|\\dontrun|helper functions", _html.unescape(_re.sub(r"<[^>]+>", " ", _box.split('class="py-notes-h">Examples', 1)[-1].split('class="py-notes-h', 1)[0] if 'py-notes-h">Examples' in _box else ""))):
        rd_problems.append(f"{where}: the Examples note in the Python box describes the test run, not the shown code")
    if h.count(_PY_BOX) > 1:
        rd_problems.append(f"{where}: more than one 'Notes for Python users' box")
    if _PY_BOX in h and "Notes for Python users" not in h:
        rd_problems.append(f"{where}: the Python box is not labelled")
    _ag = _sec_body(h, "arguments") if "arguments" in want else (h.split(_PY_BOX, 1)[-1] if _PY_BOX in h else "")
    first = _ag.split('rd-method"', 1)[0]
    rset = set(_html.unescape(x) for x in _re.findall(r'data-r="([^"]*)"', first))
    _rargs = set(rdsrc.arg_names(t))
    if rset - _rargs - {""}:
        rd_problems.append(f"{where}: R-name cells {sorted(rset - _rargs - {''})} are not arguments in {t}.Rd")
    for a in rdsrc.arg_names(t):
        if a not in rset:
            rd_problems.append(f"{where}: R argument {a!r} of {t}.Rd has no row")
    if _BAD_ARG_WORDS.search(_html.unescape(_re.sub(r"<[^>]+>", " ", _ag))):
        rd_problems.append(f"{where}: an argument label outside the one wording ({_BAD_ARG_WORDS.search(_html.unescape(_re.sub(r'<[^>]+>', ' ', _ag))).group(0)!r})")
    for cells in _re.findall(r"<tr data-args=\"[^\"]*\" data-r=\"[^\"]*\"><td>.*?</td><td>.*?</td><td>(.*?)</td>", _ag, _re.S):
        v = _html.unescape(_re.sub(r"<[^>]+>", "", cells)).strip()
        if v in ("", "none", "(none)", "nothing", "None (required)", "(required)", "not set"):
            rd_problems.append(f"{where}: a Default cell reads {v!r}")
            break
    if "examples" in want:
        ex = _sec_body(h, "examples")
        if not _ex_ok.search(ex):
            rd_problems.append(f"{where}: Examples section shows no example")
        nd = len(rdsrc.dontrun(t))
        shown = _html.unescape(_re.sub(r"<[^>]+>", "", ex.split("The same example in R")[0]))
        if shown.count("not run by default (as in R)") < nd:
            rd_problems.append(f"{where}: R's example has {nd} \\dontrun block(s); {shown.count('not run by default (as in R)')} shown as not run by default")
        rex = gen.reader_example(t)
        if rex is not None and gen.r_example_code(t) and "The same example in R" not in ex:
            rd_problems.append(f"{where}: translated example shown without R's example")
        if rex is not None:
            for ln in rex.splitlines():
                if ln.strip() and ln.strip() not in shown:
                    rd_problems.append(f"{where}: a line of the translated example is not shown ({ln.strip()[:60]!r})")
                    break
            miss = gen.missing_calls(t, rex)
            note = ex.split("examples-missing", 1)[-1].split("</p>", 1)[0] if "examples-missing" in ex else ""
            for f_ in miss:
                if f"<code>{_html.escape(f_)}()</code>" not in note:
                    rd_problems.append(f"{where}: R's example calls {f_}() but the translation does not, and the page does not say so")
            if _re.search(r"_harness|from rdrec|\brec\(\"|example server|\bw\d_\w+\.|^\s*from metafor import \w+ as _", rex, _re.M):
                rd_problems.append(f"{where}: the shown example still carries test-run lines or internal module names")
    elif "examples" in got and not extra_ex:
        rd_problems.append(f"{where}: an Examples section although {t}.Rd has none")
    if own_ex:
        code = gen.own_example(fn)
        ex = _html.unescape(_re.sub(r"<[^>]+>", "", _sec_body(h, "examples")))
        if any(ln.strip() and ln.strip() not in ex for ln in code.splitlines()):
            rd_problems.append(f"{where}: the function's own example is not shown in full")
        if not _re.search(r"(?<![\w.])" + _re.escape(fn) + r"\(", "\n".join(ln.split("#", 1)[0] for ln in code.splitlines())):
            rd_problems.append(f"{where}: the function's own example never calls {fn}()")


for t in gen.RD:
    pg = ROOT / "reference" / "topics" / f"{t}.html"
    if not pg.exists():
        rd_problems.append(f"topic {t}: page missing")
        continue
    h = pg.read_text(encoding="utf-8")
    if (rdsrc.MAN / f"{t}.Rd").exists():
        _rd_page_checks(f"topic {t}", h, t)
    else:
        rd_problems.append(f"topic {t}: no Rd file {t}.Rd in the pinned R source")
    if f'href="topics/{t}.html"' not in idx:
        rd_problems.append(f"topic {t}: not linked from the Reference index")
n_fn_topic = 0
for n in names:
    obj = getattr(mp, n)
    if _insp.isclass(obj) or not callable(obj):
        continue
    h = (ROOT / "reference" / f"{stem[n]}.html").read_text(encoding="utf-8")
    ids = _H2.findall(h)
    _area = _sec_body(h, "arguments") if "arguments" in ids else (h.split(_PY_BOX, 1)[-1] if _PY_BOX in h else "")
    if not _area:
        rd_problems.append(f"reference/{n}: no arguments table")
    else:
        have = set(" ".join(_re.findall(r'data-args="([^"]*)"', _area)).split())
        try:
            want = [q.name for q in _insp.signature(obj).parameters.values()]
        except (TypeError, ValueError):
            want = []
        miss = [q for q in want if q not in have]
        if miss:
            rd_problems.append(f"reference/{n}: Arguments lacks {miss} of its signature")
        live = set(want) | {p.name for _mt, f_, _fn, _w in gen._dispatch(n) for p in (gen._sig_params(f_) or [])}
        extra_ = sorted(have - live)
        if extra_:
            rd_problems.append(f"reference/{n}: argument rows for names that are not parameters: {extra_}")
    if gen.TOPIC[n] and n in gen.SHORT_REF:      # a transformation function: short page, R's sections are on the help page (checked above as a topic)
        n_fn_topic += 1
        _want_s = ["arguments"] + (["examples"] if gen.own_example(n) else []) + _STATUS_IDS
        if _H2.findall(h) != _want_s:
            rd_problems.append(f"reference/{n}: short page sections {_H2.findall(h)} differ from {_want_s}")
        if f'href="topics/{gen.TOPIC[n]}.html#{n}"' not in h:
            rd_problems.append(f"reference/{n}: no link to its entry on the help page {gen.TOPIC[n]}")
        _tp = (ROOT / "reference" / "topics" / f"{gen.TOPIC[n]}.html").read_text(encoding="utf-8")
        if f'id="{n}"' not in _tp:
            rd_problems.append(f"topic {gen.TOPIC[n]}: no entry (id={n}) for the function")
    elif gen.TOPIC[n]:
        n_fn_topic += 1
        _rd_page_checks(f"reference/{n}", h, gen.TOPIC[n], n)
        if f'href="topics/{gen.TOPIC[n]}.html"' not in h:
            rd_problems.append(f"reference/{n}: no link to its help page {gen.TOPIC[n]}")
        if "No R function of this name" in h:
            rd_problems.append(f"reference/{n}: says there is no R function although its help page is {gen.TOPIC[n]}")
        for mt, *_r in gen.DISPATCH.get(n, []):
            if mt != gen.TOPIC[n] and f'href="topics/{mt}.html"><code>{mt}</code></a> (used when' not in _box_of(h):
                rd_problems.append(f"reference/{n}: the arguments of its method {mt} are not in the Python box")
    elif gen.NO_RD_FN not in h:
        rd_problems.append(f"reference/{n}: no help page and no '{gen.NO_RD_FN}' note")
for n in names:
    if _insp.isclass(getattr(mp, n)) and gen.NO_RD_TYPE not in (ROOT / "reference" / f"{stem[n]}.html").read_text(encoding="utf-8"):
        rd_problems.append(f"reference/{n}: type page lacks the '{gen.NO_RD_TYPE}' note")
# site-wide: one availability wording, math is typeset, no internal module names or build-environment notes in reader text
for f in pages:
    h = f.read_text(encoding="utf-8")
    rel = str(f.relative_to(ROOT))
    if "Python: Python:" in _html.unescape(_re.sub(r"<[^>]+>", " ", h)).replace("  ", " "):
        rd_problems.append(f"{rel}: doubled 'Python: Python:'")
    txt = _html.unescape(_strip.sub(" ", h))
    if _re.search(r"\$[^$\s][^$]*\$", txt) and "mathjax" not in h.lower():
        rd_problems.append(f"{rel}: math in the text but no math renderer is loaded")
    if _re.search(r"\bmetafor\.w\d_\w+|\bw\d_[a-z]+\.(?:py\b|[a-z_]+\()", txt):
        rd_problems.append(f"{rel}: an internal module name in page text ({_re.search(r'metafor\.w\d_\w+|w\d_[a-z]+\.[a-z_(]+', txt).group(0)})")
    if _re.search(r"example server|not installed in the [\w ]*venv", _html.unescape(_re.sub(r"<[^>]+>", " ", h))):
        rd_problems.append(f"{rel}: a note about the build environment")
    if "pkgdown section: <a" in h and "Python-side types and helpers</a> (R metafor" in h:
        rd_problems.append(f"{rel}: calls this site's own group a section of R's _pkgdown.yml")
    if "(its text is shown on this page)" in h:
        rd_problems.append(f"{rel}: claims R's text is shown verbatim")
_ds = _re.search(r"(No dataset is bundled\.|contains dataset files)", (ROOT / "index.html").read_text(encoding="utf-8"))
if _ds and (gen.N_DATA_FILES > 0) != (_ds.group(1) == "contains dataset files"):
    rd_problems.append("footer: the dataset line does not match this build of the package")
# the Compared-with-Julia Status row: the Python cell is this page's own label; the Julia cell uses the same vocabulary (no other site's wording)
for n in names:
    h = (ROOT / "reference" / f"{stem[n]}.html").read_text(encoding="utf-8")
    m_ = _re.search(r'<tr class="status-row"><th>Status</th><td data-py-label="([^"]*)">(.*?)</td><td>(.*?)</td></tr>', h, _re.S)
    if "<th>Status</th>" in h and not m_:
        rd_problems.append(f"reference/{n}: Compared-with-Julia Status row not in the shared form")
        continue
    if m_:
        if _html.unescape(m_.group(1)) != ref_label.get(n):
            rd_problems.append(f"reference/{n}: Compared-with-Julia Status row says {m_.group(1)!r}, the page says {ref_label.get(n)!r}")
        _jb = _re.findall(r'<span class="badge [a-z]+">([^<]*)</span>', m_.group(3))
        if m_.group(3).strip() and (not _jb or not SP_.is_label(_html.unescape(_jb[0]))):
            rd_problems.append(f"reference/{n}: Julia Status cell {m_.group(3)[:60]!r} is not one of this site's labels")
        if "Julia site wording" in m_.group(3) or "group result)" in m_.group(3):
            rd_problems.append(f"reference/{n}: Julia Status cell uses the other site's wording")
# one distinct badge colour per status label, and every badge of a label uses its colour
if len(set(v for k, v in SP_.CSS.items() if k != "mk")) != len([k for k in SP_.CSS if k != "mk"]) or SP_.CSS["mk"] != SP_.CSS["measured"]:     # Measured, K cases set aside keeps the Measured colour
    rd_problems.append(f"status_policy.CSS: two labels share a badge colour {SP_.CSS}")
_css = (HERE / "_theme" / "pydata_like" / "static" / "pydata-like.css").read_text(encoding="utf-8")
for _k, _c in SP_.CSS.items():
    if f".badge.{_c} " not in _css:
        rd_problems.append(f"theme: no badge colour for {_k} (.badge.{_c})")
for f in pages:
    h = f.read_text(encoding="utf-8")
    for _c, _l in _re.findall(r'<span class="badge ([a-z]+)"[^>]*>([^<]*)</span>', h):
        _k = SP_.key_of_display(_html.unescape(_l))
        if _k is not None and SP_.CSS[_k] != _c:
            rd_problems.append(f"{f.relative_to(ROOT)}: badge {_l!r} has colour class {_c!r}, not {SP_.CSS[_k]!r}")
            break
    if "\u2014" in _html.unescape(_strip_all.sub(" ", h)):
        rd_problems.append(f"{f.relative_to(ROOT)}: an em dash in page text")
# a translation-test label only where the test record shows a passing group
for n in names:
    k_ = SP_.key_of_display(ref_label.get(n))
    if k_ == "tr":
        g_ = gen.TR_GROUPS.get(gen._TR_OF.get(n))
        if not g_ or g_["fail"] or not g_["passes"] or ref_label[n] != SP_.tr_label(g_["passes"], g_["cases"]):
            rd_problems.append(f"reference/{n}: label {ref_label[n]!r} is not backed by a passing translation test in the test record")
        if "has not yet been compared with R" in (ROOT / "reference" / f"{stem[n]}.html").read_text(encoding="utf-8"):
            rd_problems.append(f"reference/{n}: translation-test page still says it has not been compared with R")
# an internal module imported in a shown example (e.g. a data loader that is not exported yet): reported, not fatal, while
# the package lanes still move names between modules; the example code comes from examples/rd/, outside this site
_imp_warn = sorted({m.group(0) for t in gen.RD for m in [_re.search(r"(?m)^\s*from metafor\.\w+ import [^\n#]+", gen.reader_example(t) or "")] if m})
for _w in _imp_warn:
    print(f"  WARN a shown example imports from an internal module: {_w.strip()}")
import ast as _ast  # noqa: E402
# a correction of a shown example (docs-port/example_fixes.py) whose text is no longer found: the fix it made may be undone
for _t, _what in sorted(set(gen.example_fixes.STALE)):
    rd_problems.append(f"topic {_t}: a correction of the shown example no longer applies ({_what!r})")
# the shown examples carry no call that only the test harness defines
for _t in gen.RD:
    _rex = gen.reader_example(_t) or ""
    _code = "\n".join(ln.split("#", 1)[0] for ln in _rex.splitlines())
    if _re.search(r"(?<![\w.])(?:rec|data|step)\(", _code):
        rd_problems.append(f"topic {_t}: the shown example still calls a helper of the test run (rec, data, step)")
    try:
        _bad_kw = [k.arg for nd in _ast.walk(_ast.parse(_rex)) if isinstance(nd, _ast.Call) and isinstance(nd.func, _ast.Name)
                   and nd.func.id == "print" for k in nd.keywords if k.arg not in ("sep", "end", "file", "flush")]
    except SyntaxError as _e:
        rd_problems.append(f"topic {_t}: the shown example is not valid Python ({_e})")
        _bad_kw = []
    if _bad_kw:
        rd_problems.append(f"topic {_t}: a print() call of the shown example has arguments that print() does not take {_bad_kw}")
# ---- one site per version: Python and R only. The other version is named only on three-way.html, in links, in the
# 'Same function elsewhere' box of a function page and in the 'Also available' box of the home page.
_OTHER = _re.compile(r"\bJulia\b|\bMetafor\.jl\b|(?<![\w/])\w+\.jl\b|\bMakie\b|\bCairoMakie\b|\bMixedModels\b|\bDataFrames\.jl\b")
_ALLOWED_BOX = _re.compile(r'<div class="(?:same-elsewhere|also-available)">.*?</div>', _re.S)
other_pages = []
for f in pages:
    _rel = str(f.relative_to(ROOT))
    if _rel in ("three-way.html", "search.html"):
        continue
    _h = f.read_text(encoding="utf-8")
    _h = _re.sub(r"<(script|style)\b.*?</\1>", " ", _h, flags=_re.S)
    _h = _ALLOWED_BOX.sub(" ", _h)
    _h = _re.sub(r"<a\b[^>]*>.*?</a>", " ", _h, flags=_re.S)                # link text may name the other version
    _m = _OTHER.search(_html.unescape(_re.sub(r"<[^>]+>", " ", _h)))
    if _m:
        _tx = _html.unescape(_re.sub(r"<[^>]+>", " ", _h))
        other_pages.append(f"{_rel}: names the other version: ...{' '.join(_tx[max(0, _m.start() - 50):_m.end() + 40].split())}...")
print(f"pages that name the Julia version outside three-way.html, links and the two link boxes: {len(other_pages)}")
for x in other_pages[:40]:
    print("  OTHER", x)
# ---- cross links: well-formed, and each points at a page that exists (local file test, no network)
sys.path.insert(0, str(guide_pages_dir := (Path(__import__("os").environ.get("METAFOR_WORK", "~/metafor-work")).expanduser() / "content-shared" / "_tools")))
import links as _links  # noqa: E402
_ls = _links.settings()
_jl_bases = {_ls["sites"]["julia"]["public"], _ls["sites"]["julia"]["local"]}
_rd_stems = {x.stem for x in _links.R_MAN.glob("*.Rd")}
_rref = _re.compile(_re.escape(_ls["r"]["reference_page"]).replace(_re.escape("{rd}"), r"([^/\"#?]+)") + "$")
link_problems = []
for f in pages:
    _rel = str(f.relative_to(ROOT))
    for _u in _re.findall(r'href="([^"]+)"', f.read_text(encoding="utf-8")):
        _u = _html.unescape(_u)
        if "<code>" in _u or "%3Ccode" in _u:
            link_problems.append(f"{_rel}: an address with code formatting inside it: {_u[:80]}")
        for _b in _jl_bases:
            if _u.startswith(_b):
                _path = _u[len(_b):].split("#")[0] or "index.html"
                if not _re.match(r"^[\w./-]+\.html$", _path):
                    link_problems.append(f"{_rel}: malformed link into the Julia site: {_u}")
                elif not (_links.JL_HTML / _path).is_file():
                    link_problems.append(f"{_rel}: the Julia site has no page {_path}")
        if _u.startswith("https://wviechtb.github.io/metafor/reference/") and not _u.endswith("/reference/index.html"):
            _mm = _rref.match(_u.split("#")[0])
            if not _mm or _mm.group(1) not in _rd_stems:
                link_problems.append(f"{_rel}: link to an R function page that R metafor 5.3-4 does not have: {_u}")
        if "metafor-project.org" in _u and not (_u.rstrip("/") == "https://www.metafor-project.org" or _u.startswith("https://www.metafor-project.org/")):
            link_problems.append(f"{_rel}: malformed metafor-project.org address: {_u}")
_bad_links = sorted(set(link_problems))
print(f"cross links (Julia site, R function pages, metafor-project.org): problems: {len(_bad_links)}")
for x in _bad_links[:30]:
    print("  XLINK", x)
print(f"R help pages: {len(gen.RD)} topics, {n_fn_topic} function pages with a help page; problems: {len(rd_problems)}")
for x in rd_problems[:(None if __import__("os").environ.get("CHECK_ALL") else 40)]:
    print("  RD", x)
extra_problems = extra_pages.check(ROOT, HERE, names, stem, _json.loads((HERE / "shared" / "name-map.json").read_text())["names"])
import plots_pages
plot_problems = plots_pages.check(ROOT, HERE, stem)
print(f"plot pages: {len(plots_pages.PLOTS)} expected, problems: {len(plot_problems)}")
for x in plot_problems[:30]:
    print("  PLOT", x)
import guide_pages
guide_problems = guide_pages.check(ROOT, HERE)
print(f"analysis examples, function map, features, tips, cheat sheet: problems: {len(guide_problems)}")
for x in guide_problems[:40]:
    print("  GUIDE", x)
print(f"base-functions / compared-with-r problems: {len(extra_problems)}")
for x in extra_problems[:30]:
    print("  EXTRA", x)

# ---- badge counts: the numbers in a lesson's badge are the numbers its R check page prints (one count, one data source)
badge_problems = []
_nbadge = 0
for _f in sorted(ROOT.rglob("*.html")):
    _rel = str(_f.relative_to(ROOT))
    if _rel.startswith(("r-check/", "reference/", "_")):
        continue
    _lt = _re.sub(r"\s+", " ", _html.unescape(_re.sub(r"<[^>]+>", "", _f.read_text(encoding="utf-8"))))
    _bm = _re.search(r"Checked against R metafor 5\.3-4: (\d+) values?(?:, (\d+) of them above the tolerance of the check \(largest difference ([0-9]+(?:\.[0-9]+)?(?:e[+-]?[0-9]+)?)\)|, largest difference ([0-9]+(?:\.[0-9]+)?(?:e[+-]?[0-9]+)?))", _lt)
    if not _bm:
        continue
    _nbadge += 1
    _bn, _bb, _bbig = int(_bm.group(1)), int(_bm.group(2) or 0), _bm.group(3) or _bm.group(4)
    _tw = ROOT / "r-check" / _rel
    if not _tw.exists():
        badge_problems.append(f"{_rel}: badge but no R check page")
        continue
    _th = _tw.read_text(encoding="utf-8")
    _cm = _re.search(r'class="count-line" data-n="(\d+)" data-big="([^"]+)" data-bad="(\d+)"', _th)
    if not _cm:
        badge_problems.append(f"r-check/{_rel}: no count line (the page the badge links to must print the same counts)")
        continue
    if (int(_cm.group(1)), _cm.group(2), int(_cm.group(3))) != (_bn, _bbig, _bb):
        badge_problems.append(f"{_rel}: badge says {_bn} values, largest {_bbig}, {_bb} above; the R check page says {_cm.group(1)}, {_cm.group(2)}, {_cm.group(3)}")
    _rows = 0
    for _tb in _re.findall(r"<table\b.*?</table>", _th, _re.S):
        _hd = [_re.sub(r"<[^>]+>", "", x).strip() for x in _re.findall(r"<th[^>]*>(.*?)</th>", _tb, _re.S)]
        _di = next((i for i, x in enumerate(_hd) if x.startswith("Python minus R")), None)
        if _di is None:
            continue
        for _tr in _re.findall(r"<tr[^>]*>(.*?)</tr>", _tb, _re.S):
            _cc = [_re.sub(r"<[^>]+>", "", x).strip() for x in _re.findall(r"<td[^>]*>(.*?)</td>", _tr, _re.S)]
            try:
                float(_cc[_di])
                _rows += 1
            except (ValueError, IndexError):
                pass
    if _rows and _rows != _bn:
        badge_problems.append(f"{_rel}: badge says {_bn} values; the tables of its R check page have {_rows} rows with a difference")
print(f"lesson badges compared with their R check page: {_nbadge}; problems: {len(badge_problems)}")
for x in badge_problems[:30]:
    print("  BADGE", x)

# ---- sitemap.xml and canonical links: every sitemap address exists in the build, every page (lessons and R check pages included) is listed and indexable
sitemap_problems = []
_base = __import__("os").environ.get("METAFOR_SITE_URL", "https://itchyshin.github.io/metafor-py").rstrip("/")
_sm = ROOT / "sitemap.xml"
if not _sm.exists():
    sitemap_problems.append("sitemap.xml missing")
else:
    _locs = _re.findall(r"<loc>([^<]+)</loc>", _sm.read_text(encoding="utf-8"))
    for _l in _locs:
        if not _l.startswith(_base + "/"):
            sitemap_problems.append(f"sitemap address outside the base: {_l}")
            continue
        _rel = _l[len(_base) + 1:] or "index.html"
        if not (ROOT / _rel).exists():
            sitemap_problems.append(f"sitemap address not in the build: {_l}")
    _have = {(_l[len(_base) + 1:] or "index.html") for _l in _locs}
    for _f in ROOT.rglob("*.html"):
        _r = str(_f.relative_to(ROOT))
        if _r == "search.html" or _r.startswith("_"):
            continue
        _t = _f.read_text(encoding="utf-8")
        if _r not in _have:
            sitemap_problems.append(f"page not in the sitemap: {_r}")
        _cu = _base + "/" + ("" if _r == "index.html" else _r)
        if f'<link rel="canonical" href="{_cu}">' not in _t:
            sitemap_problems.append(f"{_r}: canonical link missing or wrong")
        if _re.search(r'noindex', _t):
            sitemap_problems.append(f"{_r}: noindex")
print(f"sitemap and canonical links: {len(_locs) if _sm.exists() else 0} addresses; problems: {len(sitemap_problems)}")
for x in sitemap_problems[:20]:
    print("  SITEMAP", x)
print(f"html pages: {len(pages)} (reference pages: {sum(1 for f in pages if f.parent.name == 'reference' and f.name != 'index.html')})")
print(f"exports: {len(names)}; without page: {len(nopage)}; not in reference index: {len(noidx)}; without status label: {len(nolabel)}")
print(f"links: internal {internal} (with fragment {frag}), external {external} (not fetched); broken internal: {len(bad)}")
for b in bad[:30]:
    print("  BROKEN", b)
for lst, nm in ((nopage, "no page"), (noidx, "not in index"), (nolabel, "no label")):
    if lst:
        print(nm, lst)
_exit_lists = {"other_pages": other_pages, "_bad_links": _bad_links, "bad": bad, "nopage": nopage, "noidx": noidx, "nolabel": nolabel, "nocross": nocross, "badnav": badnav, "nogpl": nogpl, "badsec": badsec, "ex_problems": ex_problems,
               "portpages": portpages, "jargon_pages": jargon_pages, "jargon_all": jargon_all, "import_problems": import_problems, "defn_problems": defn_problems, "extra_problems": extra_problems, "plot_problems": plot_problems,
               "label_problems": label_problems, "claim_problems": claim_problems, "rd_problems": rd_problems, "lane_hits": lane_hits, "guide_problems": guide_problems, "sitemap_problems": sitemap_problems, "badge_problems": badge_problems}
print("exit status lists that are not empty:", [k_ for k_, v_ in _exit_lists.items() if v_] or "none")
sys.exit(1 if (other_pages or _bad_links or bad or nopage or noidx or nolabel or nocross or badnav or nogpl or badsec or ex_problems or portpages or jargon_pages or jargon_all or import_problems or defn_problems or extra_problems or plot_problems or label_problems or claim_problems or rd_problems or lane_hits or guide_problems or sitemap_problems or badge_problems) else 0)

