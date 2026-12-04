#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Run every Python test suite and print one table: suite, passed, failed, skipped, seconds.

Usage, from the repository root:

    python tools/run_all_tests.py                 # all suites, one at a time
    python tools/run_all_tests.py --jobs 2        # two at a time
    python tools/run_all_tests.py --out FILE.md   # also save the table
    python tools/run_all_tests.py s1 rma_uni       # only suites whose name contains these

Each test file runs as its own pytest process, single-threaded (OPENBLAS_NUM_THREADS=1 and
friends), so the whole run uses about --jobs cores (default 1). A suite that runs longer than
--timeout seconds (default 3600) is stopped and reported as failed; no external `timeout`
command is needed. "failed" counts failed tests plus errors; a suite that runs no tests counts
as 1 failure, and test_*.py files that define no tests (helper modules) are not run. Full output for each suite is kept
in a log folder printed at the end. The package is imported from ./src, so no install is needed.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
THREAD_VARS = ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
               "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS")


def find_suites(filters: list[str]) -> list[tuple[str, Path]]:
    files = sorted((ROOT / "tests").glob("test_*.py")) + sorted((ROOT / "tests" / "port").glob("test_*.py"))
    # A file with no test functions or classes is a helper module (e.g. tests/port/test_glmm_cmp.py), not a suite.
    has_tests = re.compile(r"^\s*(async\s+)?def test_|^class Test", re.M)
    files = [f for f in files if has_tests.search(f.read_text(errors="replace"))]
    suites = [(str(f.relative_to(ROOT / "tests")).removesuffix(".py"), f) for f in files]
    if filters:
        suites = [s for s in suites if any(p in s[0] for p in filters)]
    return suites


def run_suite(name: str, path: Path, logdir: Path, timeout: float) -> dict:
    tag = name.replace("/", "_")
    log, xml = logdir / f"{tag}.log", logdir / f"{tag}.xml"
    env = dict(os.environ)
    env.update({v: "1" for v in THREAD_VARS})
    env["JULIA_NUM_THREADS"] = "2"
    env["PYTHONPATH"] = os.pathsep.join([str(ROOT / "src"), env.get("PYTHONPATH", "")]).rstrip(os.pathsep)
    env.setdefault("MPLBACKEND", "Agg")
    cmd = [sys.executable, "-m", "pytest", str(path), "-q", "-p", "no:cacheprovider",
           f"--junitxml={xml}", "-o", "junit_family=xunit2"]
    t0 = time.time()
    note = ""
    with open(log, "w") as fh:
        try:
            subprocess.run(cmd, cwd=ROOT, env=env, stdout=fh, stderr=subprocess.STDOUT, timeout=timeout)
        except subprocess.TimeoutExpired:
            note = f"stopped after {timeout:.0f} s"
    secs = time.time() - t0
    try:
        root = ET.parse(xml).getroot()
        ts = root if root.tag == "testsuite" else root.find("testsuite")
        total, fail, err, skip = (int(ts.get(k, 0)) for k in ("tests", "failures", "errors", "skipped"))
    except (OSError, ET.ParseError, AttributeError):
        return dict(name=name, passed=0, failed=1, skipped=0, seconds=secs,
                    note=note or "did not finish, see log", log=log)
    if total == 0:  # a suite that runs no tests has checked nothing: count it as failed
        return dict(name=name, passed=0, failed=1, skipped=0, seconds=secs,
                    note=(note + "; " if note else "") + "ran no tests", log=log)
    if err:
        note = (note + "; " if note else "") + f"{err} error(s)"
    return dict(name=name, passed=total - fail - err - skip, failed=fail + err, skipped=skip,
                seconds=secs, note=note, log=log)


def table(rows: list[dict]) -> str:
    lines = ["| suite | passed | failed | skipped | seconds | note |", "|---|---:|---:|---:|---:|---|"]
    for r in rows:
        lines.append(f"| {r['name']} | {r['passed']} | {r['failed']} | {r['skipped']} | {r['seconds']:.1f} | {r['note']} |")
    tot = {k: sum(r[k] for r in rows) for k in ("passed", "failed", "skipped", "seconds")}
    lines.append(f"| **total** | {tot['passed']} | {tot['failed']} | {tot['skipped']} | {tot['seconds']:.1f} | |")
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("filters", nargs="*", help="run only suites whose name contains one of these")
    ap.add_argument("--jobs", type=int, default=1, help="suites run at the same time (default 1)")
    ap.add_argument("--timeout", type=float, default=3600, help="seconds allowed per suite (default 3600)")
    ap.add_argument("--out", help="also write the table to this Markdown file")
    a = ap.parse_args()
    for v in THREAD_VARS:  # cap this process too
        os.environ[v] = "1"

    suites = find_suites(a.filters)
    jobs = max(1, a.jobs)
    logdir = Path(tempfile.mkdtemp(prefix="metafor-tests-"))
    print(f"Running {len(suites)} suites, {jobs} at a time, 1 thread each.", flush=True)
    t0 = time.time()

    def one(s):
        r = run_suite(*s, logdir, a.timeout)
        print(f"{r['name']:<50}{'ok    ' if r['failed'] == 0 else 'FAILED'} {r['seconds']:7.1f} s", flush=True)
        return r

    with ThreadPoolExecutor(max_workers=jobs) as ex:
        rows = list(ex.map(one, suites))
    wall = time.time() - t0
    txt = table(rows)
    print("\n" + txt)
    print(f"Wall-clock time: {wall:.1f} s. Logs: {logdir}")
    if a.out:
        args = " ".join(sys.argv[1:])
        with open(a.out, "w") as fh:
            fh.write(f"# Python test run, {datetime.now():%Y-%m-%d %H:%M}\n\n")
            fh.write(f"Command: `python tools/run_all_tests.py{' ' + args if args else ''}`  \n")
            fh.write(f"Python {sys.version.split()[0]}; {jobs} suites at a time; 1 thread each.  \n")
            fh.write(f"Wall-clock time: {wall:.1f} s.\n\n{txt}\n")
            fh.write('"failed" counts failed tests plus errors. "skipped" counts tests pytest skipped.\n')
        print(f"Table saved to {a.out}")
    return 1 if any(r["failed"] for r in rows) else 0


if __name__ == "__main__":
    sys.exit(main())
