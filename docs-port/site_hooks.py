"""Sphinx hooks for the metafor-py site (loaded from source/conf.py).

- Reference pages get a sidebar grouped by the sections of the Reference index (source/_ref_groups.json, written by
  gen.py); the template opens only the group of the current page.
- Every page gets a canonical link and the build writes sitemap.xml; the base address is METAFOR_SITE_URL (default https://itchyshin.github.io/metafor-py).
- Plain-text powers in prose (tau^2, sigma^2, I^2, H^2, R^2) are shown as real superscripts (τ², σ², I², H², R²) in
  headings, the sidebar, the page title and the text; code, literal blocks and math are left exactly as written.
- A plain note (<div class="note">) becomes a titled admonition: its leading bold phrase ("Start here.") becomes the
  title, and a note without one gets the title "Note".
"""
import json
import os
import re
from pathlib import Path

_NOTE_TITLED = re.compile(r'<div class="note"><p><strong>([^<]{1,80}?)[.:]?</strong>\s*')
_NOTE_PLAIN = re.compile(r'<div class="note">')


_POWER = re.compile(r"(?<!\\)\b(tau|sigma|rho|I|H|R)\^([23])\b")   # not \tau^2: that is TeX inside $...$, which MathJax typesets (\τ² would be an undefined command)
_GREEK = {"tau": "\u03c4", "sigma": "\u03c3", "rho": "\u03c1"}
_SUPER = {"2": "\u00b2", "3": "\u00b3"}
_KEEP_AS_WRITTEN = ("literal", "literal_block", "math", "math_block", "doctest_block", "FixedTextElement")


def superscripts(text: str) -> str:
    """tau^2 -> \u03c4\u00b2, I^2 -> I\u00b2 (also sigma, rho, H, R; squares and cubes only)."""
    return _POWER.sub(lambda m: _GREEK.get(m.group(1), m.group(1)) + _SUPER[m.group(2)], text)


# raw HTML: change only the text between tags, never tag attributes (alt, href, title) and never <pre>, <code>, <script>, <style>
_RAW_SKIP = re.compile(r"<(pre|code|script|style)\b.*?</\1\s*>|</?[A-Za-z!][^>]*>", re.S | re.I)   # a bare "<" in text ("p < .001") is not a tag


def superscripts_html(html: str) -> str:
    out, last = [], 0
    for m in _RAW_SKIP.finditer(html):
        out.append(superscripts(html[last:m.start()]))
        out.append(m.group(0))
        last = m.end()
    out.append(superscripts(html[last:]))
    return "".join(out)


def _superscript_doctree(app, doctree):
    """Rewrite the powers in text nodes before Sphinx collects page titles, so the heading, the sidebar and the
    browser title agree with the body.  Anchors are already made, so links keep working."""
    from docutils import nodes
    for node in list(doctree.findall(nodes.Text)):
        text = str(node)
        if "^" not in text:
            continue
        keep = False
        parent = node.parent
        if isinstance(parent, nodes.raw):   # raw HTML (the breadcrumb line) carries the same heading text as the title
            if "html" not in parent.get("format", "").split():
                continue
            new = superscripts_html(text)   # tags, attributes and <pre>/<code> blocks inside the raw HTML stay as written
            if new != text:
                parent.replace(node, nodes.Text(new))
            continue
        while parent is not None:
            if type(parent).__name__ in _KEEP_AS_WRITTEN or isinstance(parent, (nodes.literal, nodes.literal_block, nodes.math, nodes.math_block, nodes.FixedTextElement)):
                keep = True
                break
            parent = parent.parent
        if keep:
            continue
        new = superscripts(text)
        if new != text:
            node.parent.replace(node, nodes.Text(new))


def _groups(app):
    if not hasattr(app, "_mf_ref_groups"):
        p = Path(app.srcdir) / "_ref_groups.json"
        app._mf_ref_groups = json.loads(p.read_text(encoding="utf-8")) if p.exists() else []
    return app._mf_ref_groups


SITE_URL = os.environ.get("METAFOR_SITE_URL", "https://itchyshin.github.io/metafor-py").rstrip("/")


def _url(pagename: str) -> str:
    return SITE_URL + "/" + ("" if pagename == "index" else pagename + ".html")


def _page_context(app, pagename, templatename, context, doctree):
    if pagename != "search" and doctree is not None:
        context["canonical_url"] = _url(pagename)   # every page is indexable: lessons and R check pages included, no noindex anywhere
    if pagename.startswith("reference/"):
        context["ref_groups"] = _groups(app)
    body = context.get("body")
    if body:
        body = _NOTE_TITLED.sub(lambda m: f'<div class="note admonition"><p class="admonition-title">{m.group(1)}</p><p>', body)
        body = _NOTE_PLAIN.sub('<div class="note admonition"><p class="admonition-title">Note</p>', body)
        context["body"] = body


def _sitemap(app, exception):
    if exception is not None or app.builder.name != "html":
        return
    docs = sorted(d for d in app.env.found_docs if d != "search")
    rows = "".join(f"<url><loc>{_url(d)}</loc></url>" for d in docs)
    (Path(app.outdir) / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + rows + "</urlset>\n", encoding="utf-8")


def setup(app):
    app.connect("doctree-read", _superscript_doctree, priority=100)
    app.connect("html-page-context", _page_context)
    app.connect("build-finished", _sitemap)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
