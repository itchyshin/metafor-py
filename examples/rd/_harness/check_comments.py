"""Check that every comment of the R example is kept, in order, in examples/rd/<topic>.py and .jl.
usage: python3 check_comments.py [topic ...]   (no topics: all).  Prints missing comments per topic and file.
Matching is fuzzy (>= 60% of the comment's words, in order), so R names may be translated to native ones."""
import os, re, sys
RD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.expanduser(os.environ.get("METAFOR_WORK", "~/metafor-work"))   # folder that holds the sibling checkouts and the R library
SRC = os.path.join(RD, "_r_outputs", "src")
JL = WORK + "/Metafor.jl-m2/examples/rd"
W = re.compile(r"[a-z0-9]+")


def r_comments(topic):
    out, started, dontrun = [], False, False
    for ln in open(os.path.join(SRC, topic + ".R")):
        s = ln.strip()
        if s.startswith("### ** Examples"):
            started = True; continue
        if not started:
            continue
        if s.startswith("## Not run:"):
            dontrun = True; continue
        if s.startswith("## End(Not run)"):
            dontrun = False; continue
        if dontrun:
            continue
        m = re.search(r"(^|\s)#+\s*(.*)$", s)
        if m and m.group(2).strip():
            out.append(m.group(2).strip())
    return out


def words(s):
    return [w for w in W.findall(s.lower().replace("_", " ").replace(".", " ")) if len(w) > 1]


def comments(path, cmark):
    res = []
    for ln in open(path):
        i = ln.find(cmark)
        if i >= 0:
            res.append(set(words(ln[i:])))
    return res


def check(topic, path, cmark):
    if not os.path.exists(path):
        return ["(file missing)"]
    have = comments(path, cmark); j = 0; miss = []
    for c in r_comments(topic):
        w = words(c)
        if not w:
            continue
        k = j
        while k < len(have) and len(set(w) & have[k]) < 0.6 * len(set(w)):
            k += 1
        if k < len(have):
            j = k + 1
        else:
            miss.append(c)
    return miss


topics = sys.argv[1:] or sorted(f[:-2] for f in os.listdir(SRC) if f.endswith(".R"))
bad = 0
for t in topics:
    for path in (os.path.join(RD, t + ".py"), os.path.join(JL, t + ".jl")):
        m = check(t, path, "#")
        if m:
            bad += 1
            print("%s  %s: %d missing" % (t, os.path.basename(path), len(m)))
            for c in m[:50]:
                print("    - " + c)
print("files with missing comments: %d" % bad)
