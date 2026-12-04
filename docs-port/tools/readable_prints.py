"""Find the print() calls of the shown examples whose object prints no values, and write docs-port/example_prints.json.

Some result types print as a one-line summary (RDataFrame(...; nrow=4), RFrame(names=[...]), a raw dict of a named vector,
<permutest.rma.uni ...>).  A reader who copies such an example sees no numbers.  This script runs every shown example
once with print() watched, notes which print(<one argument>) calls received such an object, and records how to show it
instead (example_fixes.WRAP): gen.py then shows print(x.to_pandas()), print(x.format()) or print(render_permutest(x)).

Run it again when examples/rd/ or the printing of a result type changes (one example at a time, one thread):

    PYTHONPATH=src python docs-port/tools/readable_prints.py [--python /path/to/python-with-matplotlib] [topic ...]

With topics given, only their entries are replaced.  Objects that print no values and have no accessor are listed at
the end and left alone.
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

STUB = r'''
import builtins, json, re, sys
code = open(sys.argv[1], encoding="utf-8").read()
recs = []
_orig = builtins.print

def classify(o):
    try:
        s = str(o)
    except Exception:
        return None
    tn = type(o).__name__
    if re.match(r"^(RDataFrame|RFrame)\(", s):
        if callable(getattr(o, "to_pandas", None)):
            try:
                o.to_pandas()
                return "pandas"
            except Exception:
                pass
        if callable(getattr(o, "format", None)):
            try:
                if isinstance(o.format(), str):
                    return "format"
            except Exception:
                pass
        return "?"
    if tn == "NamedVec" and callable(getattr(o, "format", None)):
        return "format"
    if s.startswith("<permutest.rma.uni"):
        return "permutest"
    if s.startswith("<ListRma"):
        try:
            import metafor
            if isinstance(metafor.format_list_anova(o), str):
                return "list_anova"
        except Exception:
            pass
        try:
            if sorted(o.keys()) == ["names", "values"]:
                return "values"
        except Exception:
            pass
        return "?"
    if "\n" not in s.strip() and re.match(r"^<.*>$", s.strip()):
        return "?"
    if type(o) is dict:
        return "?"
    return None

def hook(*a, **k):
    f = sys._getframe(1)
    if f.f_code.co_filename == "<example>" and len(a) == 1 and not k:
        kind = classify(a[0])
        if kind:
            recs.append([f.f_lineno, kind, type(a[0]).__name__])
    return _orig(*a, **k)

builtins.print = hook
try:
    exec(compile(code, "<example>", "exec"), {"__name__": "__main__"})
finally:
    json.dump(recs, open(sys.argv[2], "w"))
'''


def main():
    args = sys.argv[1:]
    py = sys.executable
    if "--python" in args:
        i = args.index("--python")
        py = args[i + 1]
        del args[i:i + 2]
    import gen
    import example_fixes
    gen.READABLE_PRINTS = False
    out_file = HERE / "example_prints.json"
    result = json.loads(out_file.read_text(encoding="utf-8")) if (args and out_file.exists()) else {}
    env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1",
               MPLBACKEND="Agg", PYTHONPATH=str(HERE.parent / "src"))
    unknown, failed = [], []
    with tempfile.TemporaryDirectory() as td:
        stub = Path(td) / "stub.py"
        stub.write_text(STUB, encoding="utf-8")
        for t in sorted(gen.RD):
            if args and t not in args:
                continue
            code = gen.reader_example(t)
            if not code:
                continue
            src, rec = Path(td) / "ex.py", Path(td) / "rec.json"
            src.write_text(code, encoding="utf-8")
            rec.write_text("[]")
            r = subprocess.run([py, str(stub), str(src), str(rec)], cwd=td, env=env, capture_output=True, text=True)
            if r.returncode:
                failed.append((t, (r.stderr.strip().splitlines() or [""])[-1][:160]))
            by_line: dict[int, set] = {}
            for ln, kind, tn in json.loads(rec.read_text()):
                by_line.setdefault(ln, set()).add((kind, tn))
            seen: dict[str, int] = {}
            entries = []
            for arg, _b0, _b1, ln in example_fixes.print_calls(code):
                n = seen.get(arg, 0)
                seen[arg] = n + 1
                kinds = by_line.get(ln)
                if not kinds:
                    continue
                if len(kinds) > 1 or next(iter(kinds))[0] == "?":
                    unknown.append((t, ln, arg[:70], sorted(kinds)))
                    continue
                entries.append([arg, n, next(iter(kinds))[0]])
            result.pop(t, None)
            if entries:
                result[t] = entries
            print(f"{t}: {len(entries)} print call(s) rewritten", flush=True)
    out_file.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\nwrote {out_file}: {sum(len(v) for v in result.values())} print calls in {len(result)} topics")
    if unknown:
        print("\nprint() of an object that shows no values and has no accessor (left as it is):")
        for u in unknown:
            print("  ", u)
    if failed:
        print("\nexamples that stopped (their later print calls were not seen):")
        for f in failed:
            print("  ", f)


if __name__ == "__main__":
    main()
