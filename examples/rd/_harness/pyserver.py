"""One long-lived Python process that runs queued example scripts (keeps CPU use to one process).
Request: write the script path into _out/queue/py/<name>.req ; result: <name>.log and <name>.done."""
import contextlib, glob, importlib, io, os, runpy, sys, time, traceback
os.environ.setdefault("MPLBACKEND", "Agg")
Q = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "_out", "queue", "py")
os.makedirs(Q, exist_ok=True)
import metafor  # noqa: F401  (warm import)
import rdrec
print("pyserver ready", flush=True)
while True:
    reqs = sorted(glob.glob(os.path.join(Q, "*.req")))
    if not reqs:
        time.sleep(0.5); continue
    r = reqs[0]; name = r[:-4]
    path = open(r).read().strip(); os.remove(r)
    for f in (name + ".log", name + ".done"):
        if os.path.exists(f): os.remove(f)
    importlib.reload(rdrec)  # pick up harness edits
    buf = io.StringIO(); t0 = time.time(); status = "OK"
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        try:
            runpy.run_path(path, run_name="__main__")
        except BaseException:
            status = "FAIL"; traceback.print_exc(limit=6)
    rd = sys.modules.get("rdrec", rdrec)
    for t, (sp, fh) in list(rd._state.items()):
        fh.close()
    rd._state.clear()
    try:
        import matplotlib.pyplot as plt; plt.close("all")
    except Exception:
        pass
    open(name + ".log", "w").write(buf.getvalue()[-20000:])
    open(name + ".done", "w").write("%s %.1fs\n" % (status, time.time() - t0))
