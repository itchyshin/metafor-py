"""Run every Python example of the built site exactly as a reader would copy it, and report the ones that stop.

    python docs-port/tools/run_page_examples.py <built html dir> <output dir> [--python /path/to/python]
                                                [--reuse <earlier output dir>] [--skip page ...]

The Python code blocks of the Examples section of every reference page (and help-topic page) are cut out of the HTML,
joined per page, and each distinct code is run once in its own process (one at a time, one thread).  The output dir gets
the code (<hash>.py), its output and errors, pages.json (hash -> pages) and status.tsv.  Exit status 1 if any stops.
With --reuse, a code block that ran without error in an earlier run (same text) is not run again; its result is copied.
"""
import hashlib
import html
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path


def page_code(p: Path) -> str | None:
    s = p.read_text(encoding="utf-8")
    m = re.search(r'<section id="examples">', s)
    if not m:
        return None
    j = m.end()
    k = re.search(r'<section id="|</section>', s[j:])
    ex = s[j:j + k.start()] if k else s[j:]
    codes = re.findall(r'<div class="rd-verbatim highlight-python[^"]*"><div class="highlight"><pre>(.*?)</pre>', ex, re.S)
    return "\n".join(html.unescape(re.sub(r"<[^>]+>", "", c)) for c in codes) if codes else None


def main():
    args = sys.argv[1:]
    py, skip = sys.executable, []
    if "--python" in args:
        i = args.index("--python")
        py = args[i + 1]
        del args[i:i + 2]
    reuse = None
    if "--reuse" in args:
        i = args.index("--reuse")
        reuse = Path(args[i + 1])
        del args[i:i + 2]
    if "--skip" in args:
        i = args.index("--skip")
        skip = args[i + 1:]
        del args[i:]
    site, out = Path(args[0]), Path(args[1])
    ref = site / "reference"
    out.mkdir(parents=True, exist_ok=True)
    cwd = out / "cwd"
    cwd.mkdir(exist_ok=True)
    codes: dict[str, dict] = {}
    for p in sorted(ref.glob("*.html")) + sorted((ref / "topics").glob("*.html")):
        name = ("topics/" if p.parent.name == "topics" else "") + p.stem
        code = page_code(p)
        if code:
            h = hashlib.md5(code.encode()).hexdigest()[:10]
            codes.setdefault(h, {"code": code, "pages": []})["pages"].append(name)
    (out / "pages.json").write_text(json.dumps({h: c["pages"] for h, c in codes.items()}, indent=1))
    env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1",
               MPLBACKEND="Agg", PYTHONPATH=str(Path(__file__).resolve().parent.parent.parent / "src"))
    env.pop("METADAT_CSV_DIR", None)
    bad, done = [], 0
    old = {}
    if reuse is not None and (reuse / "status.tsv").exists():
        old = {ln.split("\t")[0]: ln.rstrip("\n").split("\t") for ln in open(reuse / "status.tsv")}
    with open(out / "status.tsv", "w") as st:
        for h, c in codes.items():
            f = out / f"{h}.py"
            f.write_text(c["code"], encoding="utf-8")
            if any(s in c["pages"] for s in skip):
                st.write(f"{h}\tSKIPPED\t0\t{','.join(c['pages'])}\n")
                continue
            if old.get(h, ["", ""])[1] == "0" and (reuse / f"{h}.out").exists():
                (out / f"{h}.out").write_text((reuse / f"{h}.out").read_text())
                (out / f"{h}.err").write_text((reuse / f"{h}.err").read_text() if (reuse / f"{h}.err").exists() else "")
                st.write(f"{h}\t0\t{old[h][2]}\t{','.join(c['pages'])}\treused\n")
                continue
            t0 = time.time()
            try:
                r = subprocess.run([py, str(f)], cwd=cwd, env=env, capture_output=True, text=True, timeout=1800)
                rc, so, se = r.returncode, r.stdout, r.stderr
            except subprocess.TimeoutExpired:
                rc, so, se = -99, "", "TIMEOUT"
            (out / f"{h}.out").write_text(so)
            (out / f"{h}.err").write_text(se)
            st.write(f"{h}\t{rc}\t{time.time() - t0:.1f}\t{','.join(c['pages'])}\n")
            st.flush()
            done += 1
            if rc:
                bad.append((c["pages"], (se.strip().splitlines() or [""])[-1][:200]))
    npages = sum(len(c["pages"]) for c in codes.values())
    print(f"{len(codes)} distinct code blocks on {npages} pages; run now {done}, taken from the earlier run {len(codes) - done}; stopped {len(bad)}")
    for pages, err in bad:
        print("  STOPS:", ", ".join(pages[:6]), "|", err)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
