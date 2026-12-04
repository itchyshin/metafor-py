# SPDX-License-Identifier: GPL-2.0-or-later
"""R's matching of ``control`` names: ``con[pmatch(names(control), names(con))] <- control``.

R matches each name exactly, else by a unique partial match (``pmatch``).  Python users also write
the dotted R names with underscores (``tau2_init`` for ``tau2.init``), so '.' and '_' are treated as
the same character.  Names that match nothing are returned separately; the fitter decides what to
do with them (R passes them on to the optimizer, or drops them silently).
"""

__all__ = ["match_control"]


def _norm(name):
    return str(name).replace("_", ".")


def match_control(control, defaults):
    """Return ``(con, unmatched)``: ``con`` is ``defaults`` (a dict, keys in their own spelling) updated
    with the matched entries of ``control``; ``unmatched`` holds the other entries (user spelling)."""
    con = dict(defaults)
    unmatched = {}
    keys = list(defaults)
    normed = {_norm(k): k for k in keys}
    # R's pmatch: exact matches are resolved first (whatever the order of the names), then each remaining name
    # takes the one unused name it abbreviates; no match, an ambiguous one, or a duplicate gives NA
    items = list((control or {}).items())
    hits = [None] * len(items)
    used = set()
    for i, (key, _) in enumerate(items):
        hit = normed.get(_norm(key))
        if hit is not None and hit not in used:
            used.add(hit)
            hits[i] = hit
    for i, (key, _) in enumerate(items):
        nk = _norm(key)
        if hits[i] is not None or not nk or nk in normed:
            continue
        cands = [k for k in keys if k not in used and _norm(k).startswith(nk)]
        if len(cands) == 1:
            used.add(cands[0])
            hits[i] = cands[0]
    for (key, val), hit in zip(items, hits):
        if hit is None:
            unmatched[key] = val
        else:
            con[hit] = val
    return con, unmatched
