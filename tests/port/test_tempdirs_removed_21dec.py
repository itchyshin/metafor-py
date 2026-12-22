# SPDX-License-Identifier: GPL-2.0-or-later
"""Temporary folders made by the tests are removed again (21 December 2026).

The live-R fixtures wrote R's output into a folder made with tempfile.mkdtemp() and never removed it; one run of
test_forest_dots_na_live_r.py and its copy left two folders of about 330 MB each.  Two checks, neither needs R:

1. every tempfile.mkdtemp() call under tests/ is a statement of its own that is followed at once by try / finally with shutil.rmtree()
   in the finally part (so the folder goes when the code returns, skips or fails);
2. every fixture that makes such a folder is run here with a stand-in for subprocess.run that (a) writes a small result, (b) reports a
   failed R run, (c) raises; after each the folder is gone.  The fixture's code is taken from the file's source, so the test module itself
   is not imported and no model is fitted."""
import ast
import builtins
import json
import os
import pathlib
import shutil
import subprocess
import tempfile
import types
from unittest import mock

import pytest

TESTS = pathlib.Path(__file__).resolve().parent.parent
ME = pathlib.Path(__file__).resolve()


def _is_call(node, name):
    return isinstance(node, ast.Call) and (getattr(node.func, "attr", None) == name or getattr(node.func, "id", None) == name)


def _has_call(node, name):
    return any(_is_call(n, name) for n in ast.walk(node))


def _scan():
    """(files with mkdtemp, the calls that are not followed by try / finally: rmtree, the fixtures that call mkdtemp)."""
    files, bad, fixtures = [], [], []
    for path in sorted(TESTS.rglob("*.py")):
        if path == ME:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if "mkdtemp" not in text:
            continue
        tree = ast.parse(text)
        calls = {id(n): n.lineno for n in ast.walk(tree) if _is_call(n, "mkdtemp")}
        if not calls:
            continue
        rel = str(path.relative_to(TESTS.parent))
        files.append(rel)
        for node in ast.walk(tree):
            for field in ("body", "orelse", "finalbody"):
                stmts = getattr(node, field, None)
                if not isinstance(stmts, list):
                    continue
                for i, st in enumerate(stmts):
                    if not isinstance(st, (ast.Assign, ast.AnnAssign, ast.Expr)):
                        continue
                    nxt = stmts[i + 1] if i + 1 < len(stmts) else None
                    if isinstance(nxt, ast.Try) and any(_has_call(f, "rmtree") for f in nxt.finalbody):
                        for n in ast.walk(st):
                            calls.pop(id(n), None)
        bad += ["%s:%d" % (rel, ln) for ln in sorted(calls.values())]
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and _has_call(node, "mkdtemp") and any("fixture" in ast.unparse(d) for d in node.decorator_list):
                fixtures.append("%s::%s" % (rel, node.name))
    return files, bad, fixtures


FILES, BAD, FIXTURES = _scan()


def test_every_mkdtemp_is_followed_by_try_finally_rmtree():
    assert len(FILES) >= 15, FILES          # the 13 live-R fixtures, tests/parity/smoke_lib.py and tests/test_parity_gaps_phylo_mv.py
    assert not BAD, "tempfile.mkdtemp() without try / finally: shutil.rmtree() right after it: " + ", ".join(BAD)


class _Names(dict):
    """Globals for a fixture taken out of its module: a name the module would define (CASES, R_SCRIPT, RLIB ...) is a stand-in."""

    def __missing__(self, key):
        if hasattr(builtins, key):
            raise KeyError(key)
        return mock.MagicMock(name=key)


def _fixture_function(fid):
    rel, name = fid.split("::")
    tree = ast.parse((TESTS.parent / rel).read_text(encoding="utf-8"))
    fn = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == name][0]
    fn.decorator_list = []
    ns = _Names(json=types.SimpleNamespace(dumps=lambda *a, **k: "{}", loads=json.loads, load=json.load), pytest=pytest,
                os=os, pathlib=pathlib, shutil=shutil, subprocess=subprocess, tempfile=tempfile,
                RSCRIPT="Rscript", RLIB="/nonexistent", HERE=str(TESTS / "port"), R_CODE="", R_SCRIPT="")
    exec(compile(ast.Module(body=[fn], type_ignores=[]), rel, "exec"), ns)
    return ns[name]


@pytest.mark.parametrize("how", ["returns", "r-fails", "raises"])
@pytest.mark.parametrize("fid", FIXTURES)
def test_fixture_leaves_no_folder(fid, how, tmp_path, monkeypatch):
    made = []

    def mkdtemp(*a, **k):
        d = tmp_path / ("made%d" % len(made))
        d.mkdir()
        made.append(d)
        return str(d)

    def run(cmd, *a, env=None, **k):
        if how == "raises":
            raise subprocess.TimeoutExpired(cmd, 1)
        if how == "returns":
            out = (env or {}).get("PORT_ORACLE_OUT") or [c for c in cmd if str(c).endswith(".json")][-1]
            pathlib.Path(out).write_text('{"cases": {"a": 1}}')
        return types.SimpleNamespace(returncode=0 if how == "returns" else 1, stdout="", stderr="stand-in")

    monkeypatch.setattr(tempfile, "mkdtemp", mkdtemp)
    monkeypatch.setattr(subprocess, "run", run)
    fn = _fixture_function(fid)
    if how == "returns":
        assert fn() in ({"a": 1}, {"cases": {"a": 1}})
    else:
        with pytest.raises(BaseException) as ei:       # pytest.skip(), a failed assert on the return code, or the timeout
            fn()
        assert isinstance(ei.value, (pytest.skip.Exception, AssertionError, subprocess.TimeoutExpired)), repr(ei.value)
    assert len(made) == 1
    assert not made[0].exists(), "%s left its folder (%s)" % (fid, how)
