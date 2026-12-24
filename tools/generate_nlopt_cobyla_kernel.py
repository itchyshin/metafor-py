"""Generate src/metafor/_nlopt_cobyla_kernel.py from NLopt 2.10.1's src/algs/cobyla/cobyla.c.

Usage (from the repository root; needs pycparser and clang, neither is a runtime or test dependency):

    python tools/generate_nlopt_cobyla_kernel.py /path/to/nlopt-2.10.1/src/algs/cobyla/cobyla.c [output.py]

The C file is not kept in this repository.  The kernel in the repository was generated from the copy with
SHA-256 7e0de84b9d9e646c1721fe9e5e02979d86c2ec5fbd95cbe6ac507da2ef8dba62 (NLopt v2.10.1, commit
9e44e525370646def8152e73bb5c53a6531f6f7e as recorded by the lane that made it).  The MIT notice of cobyla.c
(Powell 1992, Roy 2004) is copied to the head of the generated file."""
from pathlib import Path
import subprocess
import sys

from pycparser import c_ast as A, c_parser


SOURCE = Path(sys.argv[1]).read_text()
OUTPUT = Path(sys.argv[2] if len(sys.argv) > 2 else "src/metafor/_nlopt_cobyla_kernel.py")
START = SOURCE.index("static nlopt_result cobylb(int *n, int *m, int *mpp,\n")
PRELUDE = """#define ENFORCE_BOUNDS 1
#define MIN2(a,b) ((a) <= (b) ? (a) : (b))
#define MAX2(a,b) ((a) >= (b) ? (a) : (b))
typedef int nlopt_result;
typedef int uint32_t;
typedef int nlopt_stopping;
typedef int cobyla_function;
typedef int func_wrap_state;
"""
source = subprocess.run(["clang", "-E", "-P", "-x", "c", "-"], check=True,
                        input=PRELUDE + SOURCE[START:], text=True, capture_output=True).stdout
ast = c_parser.CParser().parse(source)


def walk(node):
    yield node
    for _, ch in node.children():
        yield from walk(ch)


class Lower:
    def __init__(self, fn):
        self.refs = {n.expr.name for n in walk(fn) if isinstance(n, A.UnaryOp)
                     and n.op == "&" and isinstance(n.expr, A.ID)}
        self.blocks = {}
        self.fn = fn

    def expr(self, n):
        if isinstance(n, A.ID):
            return n.name + "[0]" if n.name in self.refs else n.name
        if isinstance(n, A.Constant):
            return n.value.rstrip("f") if n.type in ("float", "double") else n.value
        if isinstance(n, A.BinaryOp):
            if n.op == "/":
                return f"_div({self.expr(n.left)}, {self.expr(n.right)})"
            op = {"&&": "and", "||": "or"}.get(n.op, n.op)
            return f"({self.expr(n.left)} {op} {self.expr(n.right)})"
        if isinstance(n, A.ExprList):
            return "(" + ", ".join(self.expr(x) for x in n.exprs) + ")[-1]"
        if isinstance(n, A.Assignment) and n.op == "=" and isinstance(n.lvalue, A.ID):
            return f"({self.expr(n.lvalue)} := {self.expr(n.rvalue)})"
        if isinstance(n, A.TernaryOp):
            return f"({self.expr(n.iftrue)} if {self.expr(n.cond)} else {self.expr(n.iffalse)})"
        if isinstance(n, A.Cast):
            t = n.to_type.type.type.names
            x = self.expr(n.expr)
            return f"({x} & 0xffffffff)" if t == ["uint32_t"] else f"{t[0]}({x})"
        if isinstance(n, A.StructRef):
            return f"{self.expr(n.name)}.{n.field.name}"
        if isinstance(n, A.ArrayRef):
            return f"{self.expr(n.name)}[{self.expr(n.subscript)}]"
        if isinstance(n, A.UnaryOp):
            op, x = n.op, self.expr(n.expr)
            if op == "*":
                return x + "[0]"
            if op == "&":
                return (n.expr.name if isinstance(n.expr, A.ID)
                        else f"{self.expr(n.expr.name)}.advance({self.expr(n.expr.subscript)})")
            return f"({'not ' if op == '!' else op}{x})"
        if isinstance(n, A.FuncCall):
            f = n.name.name
            return f"{f}({', '.join(self.expr(x) for x in n.args.exprs)})"
        raise TypeError(n)

    def simple(self, n):
        if n is None:
            return []
        if isinstance(n, A.ExprList):
            return sum((self.simple(x) for x in n.exprs), [])
        if isinstance(n, A.Decl):
            if n.name in self.refs:
                val = self.expr(n.init) if n.init else "0.0"
                return [f"{n.name} = _Array([{val}])"]
            return [f"{n.name} = {self.expr(n.init)}"] if n.init else []
        if isinstance(n, A.Return):
            return [f"return {self.expr(n.expr)}"]
        if isinstance(n, A.Assignment):
            target, value = self.expr(n.lvalue), self.expr(n.rvalue)
            if n.op == "/=":
                return [f"{target} = _div({target}, {value})"]
            return [f"{target} {n.op} {value}"]
        if isinstance(n, A.UnaryOp) and n.op in ("p++", "p--", "++", "--"):
            return [f"{self.expr(n.expr)} {'+=' if '+' in n.op else '-='} 1"]
        if isinstance(n, A.FuncCall):
            return [] if n.name.name == "fprintf" else [self.expr(n)]
        raise TypeError(n)

    def structured(self, n):
        if n is None:
            return []
        if isinstance(n, A.Compound):
            return sum((self.structured(x) for x in n.block_items or []), [])
        if isinstance(n, A.If):
            yes, no = self.structured(n.iftrue), self.structured(n.iffalse)
            if not yes and not no:
                return []
            lines = [f"if {self.expr(n.cond)}:", *indent(yes or ["pass"])]
            return [*lines, "else:", *indent(no)] if no else lines
        if isinstance(n, A.For):
            body = self.structured(n.stmt) + self.simple(n.next)
            return [*self.simple(n.init), f"while {self.expr(n.cond)}:", *indent(body or ["pass"])]
        if isinstance(n, A.Continue):
            raise TypeError("unexpected continue")
        return self.simple(n)

    def block(self, n, lines, dest):
        key = n if isinstance(n, str) else f"B{len(self.blocks)}"
        tail = [] if dest is None else [f"pc = {dest!r}", "continue"]
        self.blocks[key] = lines + tail
        return key

    def lower(self, n, dest, break_to=None, continue_to=None):
        if n is None:
            return dest
        if isinstance(n, A.Compound):
            for statement in reversed(n.block_items or []):
                dest = self.lower(statement, dest, break_to, continue_to)
            return dest
        if isinstance(n, A.Label):
            return self.block(n.name, [], self.lower(n.stmt, dest, break_to, continue_to))
        if isinstance(n, A.Goto):
            return n.name
        if isinstance(n, A.Return):
            return self.block(n, self.simple(n), None)
        if isinstance(n, A.Break):
            return break_to
        if isinstance(n, A.Continue):
            return continue_to
        if not any(isinstance(x, (A.Label, A.Goto, A.Break, A.Continue)) for x in walk(n)):
            lines = self.structured(n)
            return self.block(n, lines, dest) if lines else dest
        if isinstance(n, A.If):
            yes = self.lower(n.iftrue, dest, break_to, continue_to)
            no = self.lower(n.iffalse, dest, break_to, continue_to)
            return self.block(n, [f"pc = {yes!r} if {self.expr(n.cond)} else {no!r}", "continue"], None)
        if isinstance(n, A.For):
            top = self.block(n, [], None)
            iteration = self.block(n.next, self.simple(n.next), top)
            yes = self.lower(n.stmt, iteration, dest, iteration)
            self.blocks[top] = [f"pc = {yes!r} if {self.expr(n.cond)} else {dest!r}", "continue"]
            return self.block(n.init, self.simple(n.init), top)
        raise TypeError(n)

    def compact(self, entry):
        # Inline contiguous statements into one dispatch block while retaining source labels.
        import ast as pyast
        from collections import Counter
        while True:
            jumps = {}
            for key, lines in self.blocks.items():
                targets = []
                for line in lines:
                    if line.startswith("pc = "):
                        targets.extend(x.value for x in pyast.walk(pyast.parse(line).body[0].value)
                                       if isinstance(x, pyast.Constant) and isinstance(x.value, str)
                                       and x.value in self.blocks)
                jumps[key] = targets
            incoming = Counter(x for dests in jumps.values() for x in dests)
            for key, lines in self.blocks.items():
                if len(lines) < 2 or len(jumps[key]) != 1:
                    continue
                dest, = jumps[key]
                if (dest == key or dest == entry or not dest.startswith("B") or incoming[dest] != 1
                        or lines[-2:] != [f"pc = {dest!r}", "continue"]):
                    continue
                self.blocks[key] = lines[:-2] + self.blocks.pop(dest)
                break
            else:
                return

    def emit(self):
        entry = self.lower(self.fn.body, None)
        self.compact(entry)
        decl = self.fn.decl
        args = ", ".join(p.name for p in decl.type.args.params)
        out = [f"def {decl.name}({args}):", f"    pc = {entry!r}", "    while True:"]
        for i, (label, lines) in enumerate(reversed(list(self.blocks.items()))):
            out.extend([f"        {'if' if i == 0 else 'elif'} pc == {label!r}:", *indent(lines, 12)])
        out.extend(['        else:', '            raise RuntimeError(f"invalid COBYLA state: {pc}")'])
        return "\n".join(out)


def indent(lines, width=4):
    return [" " * width + line for line in lines]


license_text = SOURCE.split("/*", 3)[2].split("*/", 1)[0]
header = "\n".join("#" + line[2:].rstrip() if line.startswith(" *") else "#" for line in license_text.splitlines())
text = "\n\n".join(Lower(fn).emit() for fn in ast.ext if isinstance(fn, A.FuncDef))
OUTPUT.write_text(
    f"{header}\n\n# Mechanical control-flow translation of NLopt 2.10.1 cobyla.c.\n"
    "# Powell COBYLA2 (cobylb and trstlp). Regenerate with tools/generate_nlopt_cobyla_kernel.py.\n"
    "from ._nlopt_cobyla_support import (\n"
    "    HUGE_VAL, NLOPT_FORCED_STOP, NLOPT_FTOL_REACHED, NLOPT_MAXEVAL_REACHED,\n"
    "    NLOPT_MAXTIME_REACHED, NLOPT_MINF_MAX_REACHED, NLOPT_ROUNDOFF_LIMITED,\n"
    "    NLOPT_SUCCESS, NLOPT_XTOL_REACHED, _Array, _div, fabs, lcg_urand,\n"
    "    nlopt_isinf, nlopt_stop_evals, nlopt_stop_forced, nlopt_stop_ftol, nlopt_stop_time, sqrt,\n"
    ")\n\n"
    f"{text}\n")
