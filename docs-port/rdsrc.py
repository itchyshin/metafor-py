"""Read R metafor's own help files (the pinned man/*.Rd) so that the generator and the checker compare against the Rd
source itself, not against our translation in rd/*.json.

The pinned tree is R metafor 5.3-4 at commit 0031b3e; set METAFOR_RD_MAN to another copy of its man/ folder."""
import os
import re
from pathlib import Path

MAN = Path(os.environ.get("METAFOR_RD_MAN", str(Path(os.environ.get("METAFOR_PINNED", str(Path(os.environ.get("METAFOR_WORK", "~/metafor-work")).expanduser() / "pinned-metafor-0031b3e" / "metafor-0031b3ea9d76a38fde69961af957a3fe16f40c1a"))) / "man")))
_SKIP = {"name", "alias", "keyword", "concept", "encoding", "docType", "title", "Rdversion", "method", "S3method", "format", "source"}


def available() -> bool:
    return MAN.is_dir()


def _strip_comments(s: str) -> str:
    out = []
    for line in s.split("\n"):
        i, res = 0, ""
        while i < len(line):
            c = line[i]
            if c == "\\" and i + 1 < len(line):
                res += line[i:i + 2]
                i += 2
                continue
            if c == "%":
                break
            res += c
            i += 1
        out.append(res)
    return "\n".join(out)


def _match(s: str, i: int) -> int:
    d, j = 0, i
    while j < len(s):
        c = s[j]
        if c == "\\":
            j += 2
            continue
        if c == "{":
            d += 1
        elif c == "}":
            d -= 1
            if d == 0:
                return j
        j += 1
    raise ValueError("unbalanced braces")


def _blocks(s: str, names=None):
    """Top-level \\name{...}{...} blocks of an Rd body (one argument, two for \\section and \\subsection)."""
    out, i = [], 0
    while i < len(s):
        m = re.match(r"\\([A-Za-z]+)", s[i:])
        if m and (names is None or m.group(1) in names):
            name, j, args = m.group(1), i + len(m.group(0)), []
            while j < len(s) and s[j] == "{":
                k = _match(s, j)
                args.append(s[j + 1:k])
                j = k + 1
                if name not in ("section", "subsection", "item") or len(args) == 2:
                    break
            out.append((name, args))
            i = j
            continue
        if s[i] == "{":
            i = _match(s, i) + 1     # do not descend
            continue
        i += 1
    return out


def text(topic: str) -> str:
    return _strip_comments((MAN / f"{topic}.Rd").read_text(encoding="utf-8"))


def toplevel(topic: str):
    return _blocks(text(topic))


def plain(x: str) -> str:
    """Rd markup to plain words (for titles and argument names)."""
    x = re.sub(r"\\(?:mjseqn|mjeqn|mjteqn|mjdeqn|mjsdeqn)\{((?:[^{}]|\{[^{}]*\})*)\}(\{(?:[^{}]|\{[^{}]*\})*\})?", r"\1", x)
    for _ in range(4):
        x = re.sub(r"\\link\[[^\]]*\]\{([^{}]*)\}", r"\1", x)
        x = re.sub(r"\\[A-Za-z]+\{([^{}]*)\}", r"\1", x)
    x = x.replace("\\dots", "...").replace("\\ldots", "...")
    return re.sub(r"\s+", " ", x).strip()


def section_order(topic: str) -> list[str]:
    """R's top-level sections in file order: 'description', 'usage', ..., 'section:<Title>', ..., 'seealso', 'examples'."""
    out = []
    for n, a in toplevel(topic):
        if n in _SKIP:
            continue
        out.append("section:" + plain(a[0]) if n == "section" else n)
    return out


def section_body(topic: str, key: str) -> str | None:
    for n, a in toplevel(topic):
        if (n == "section" and key == "section:" + plain(a[0])) or (n != "section" and n == key):
            return a[-1]
    return None


def _subs(body: str) -> list[str]:
    out = []
    i = 0
    while True:
        k = body.find("\\subsection{", i)
        if k < 0:
            return out
        j = k + len("\\subsection")
        e = _match(body, j)
        out.append(plain(body[j + 1:e]))
        i = e + 1


def subsections(topic: str, key: str = "details") -> list[str]:
    """Titles of every \\subsection (nested ones included) of a section, in file order."""
    b = section_body(topic, key)
    return _subs(b) if b else []


def arg_names(topic: str) -> list[str]:
    b = section_body(topic, "arguments")
    out = []
    for n, a in (_blocks(b, {"item"}) if b else []):
        if len(a) == 2:
            for x in plain(a[0]).split(","):
                if x.strip():
                    out.append(x.strip())
    return out


def examples(topic: str) -> str:
    return section_body(topic, "examples") or ""


def dontrun(topic: str) -> list[str]:
    """The code of each \\dontrun{...} block of the examples, as R code."""
    ex = examples(topic)
    out = []
    for m in re.finditer(r"\\dontrun\{", ex):
        j = m.end() - 1
        k = _match(ex, j)
        out.append(ex[j + 1:k].replace("\\%", "%").strip("\n"))
    return out


def section_id(key: str) -> str:
    """The id Sphinx gives the page section of an Rd section key."""
    k = {"seealso": "see also"}.get(key, key)
    k = k.split(":", 1)[1] if k.startswith("section:") else k
    return re.sub(r"[^a-z0-9]+", "-", k.lower()).strip("-")


def section_title(key: str) -> str:
    return key.split(":", 1)[1] if key.startswith("section:") else {"seealso": "See Also"}.get(key, key[:1].upper() + key[1:])


# ---- Rd markup to the site's text form (backticks for code, $...$ for math), for R's own prose: Value, Author -------------
_KEEP_INNER = {"emph", "bold", "strong", "pkg", "samp", "var", "file", "env", "option", "command", "acronym", "abbr", "dfn", "cite",
               "kbd", "verb", "email", "url", "special", "preformatted"}


def _args_at(s: str, j: int, n: int):
    """Up to n brace arguments starting at s[j] (whitespace between them allowed for the second)."""
    args = []
    while len(args) < n and j < len(s) and s[j] == "{":
        k = _match(s, j)
        args.append(s[j + 1:k])
        j = k + 1
    return args, j


def rd_text(s: str, code: bool = False) -> str:
    """R's Rd markup as plain text: \\code{x} becomes `x`, math becomes $...$, links keep their text."""
    out, i = [], 0
    while i < len(s):
        c = s[i]
        if c == "\\" and i + 1 < len(s):
            m = re.match(r"\\([A-Za-z]+)", s[i:])
            if not m:
                nx = s[i + 1]
                out.append(nx if nx in "%{}\\&_#$" else "\\" + nx)
                i += 2
                continue
            name, j = m.group(1), i + len(m.group(0))
            if name in ("dots", "ldots"):
                out.append("...")
                i = j + (2 if s[j:j + 2] == "{}" else 0)
                continue
            if name == "R":
                out.append("R")
                i = j + (2 if s[j:j + 2] == "{}" else 0)
                continue
            if name == "cr":
                out.append("\n")
                i = j
                continue
            if name in ("mjseqn", "mjeqn", "mjteqn", "eqn", "mjdeqn", "mjsdeqn", "mjtdeqn", "deqn"):
                a, j = _args_at(s, j, 3 if name.startswith("mjt") else 2 if name in ("mjeqn", "mjdeqn", "eqn", "deqn") else 1)
                d = "$$" if "deqn" in name else "$"
                out.append(d + re.sub(r"\s+", " ", (a[0] if a else "")).strip() + d)
                i = j
                continue
            if name == "link":
                if j < len(s) and s[j] == "[":
                    j = s.index("]", j) + 1
                a, j = _args_at(s, j, 1)
                out.append(rd_text(a[0], code) if a else "")
                i = j
                continue
            if name == "code":
                a, j = _args_at(s, j, 1)
                inner = rd_text(a[0], True) if a else ""
                out.append(inner if code else "`" + inner + "`")
                i = j
                continue
            if name in ("sQuote", "dQuote"):
                a, j = _args_at(s, j, 1)
                q = "'" if name == "sQuote" else '"'
                out.append(q + rd_text(a[0], code) + q if a else "")
                i = j
                continue
            if name == "href":
                a, j = _args_at(s, j, 2)
                out.append(rd_text(a[1], code) + " (" + a[0] + ")" if len(a) == 2 else "")
                i = j
                continue
            if name == "enc":
                a, j = _args_at(s, j, 2)
                out.append(rd_text(a[0], code) if a else "")
                i = j
                continue
            a, j = _args_at(s, j, 1)
            out.append(rd_text(a[0], code) if a else "")
            i = j
            continue
        if c in "{}":
            i += 1
            continue
        out.append(c)
        i += 1
    return "".join(out)


def value_parts(topic: str) -> list[tuple]:
    """R's \\value section in file order: ("text", paragraph) and ("item", R name, description) parts."""
    b = section_body(topic, "value") or ""
    out, i, buf = [], 0, []

    def flush():
        txt = rd_text("".join(buf))
        for p in re.split(r"\n\s*\n", txt):
            p = re.sub(r"\s+", " ", p).strip()
            if p:
                out.append(("text", p))
        buf.clear()
    while i < len(b):
        if b.startswith("\\item", i) and i + 5 < len(b) and b[i + 5] in "{ \n\t":
            j = i + 5
            while j < len(b) and b[j] in " \t\n":
                j += 1
            a, j = _args_at(b, j, 2)
            if len(a) == 2:
                flush()
                out.append(("item", re.sub(r"\s+", " ", rd_text(a[0], True)).strip(), re.sub(r"\s+", " ", rd_text(a[1])).strip()))
                i = j
                continue
        if b[i] == "{" and (i == 0 or b[i - 1] != "\\"):
            k = _match(b, i)
            buf.append(b[i:k + 1])
            i = k + 1
            continue
        buf.append(b[i])
        i += 1
    flush()
    return out


def value_items(topic: str) -> list[str]:
    return [p[1] for p in value_parts(topic) if p[0] == "item"]


def author_text(topic: str) -> list[str]:
    b = section_body(topic, "author") or ""
    return [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\n\s*\n", rd_text(b)) if p.strip()]


def usage_entries(topic: str) -> list[tuple]:
    """R's \\usage in file order: (R name, generic, class or None, R argument text) per call; \\method{g}{c} gives g.c."""
    b = section_body(topic, "usage") or ""
    out, i = [], 0
    while i < len(b):
        m = re.match(r"\\(?:method|S3method|S4method)\{([^{}]+)\}\{([^{}]+)\}\s*\(", b[i:]) or re.match(r"([A-Za-z.][\w.]*)\s*\(", b[i:])
        if m and (i == 0 or not re.match(r"[\w.\\]", b[i - 1])):
            j = i + m.end() - 1
            d, k = 0, j
            while k < len(b):
                c = b[k]
                if c == "(":
                    d += 1
                elif c == ")":
                    d -= 1
                    if d == 0:
                        break
                elif c in "\"'":
                    q = c
                    k += 1
                    while k < len(b) and b[k] != q:
                        k += 2 if b[k] == "\\" else 1
                k += 1
            meth = m.re.pattern.startswith("\\\\")
            g = m.group(1)
            if meth and re.match(r"\s*<-", b[k + 1:]):
                g += "<-"                                       # \method{$}{escalc}(x, name) <- value is R's $<-.escalc
            out.append((g + "." + m.group(2) if meth else g, g, m.group(2) if meth else None, re.sub(r"\s+", " ", plain(b[j + 1:k]))))
            i = k + 1
            continue
        i += 1
    return out
