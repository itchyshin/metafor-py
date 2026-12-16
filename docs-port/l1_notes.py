"""Notes of the L1 set-aside entries (16 December 2026): one sentence frame per kind of evidence row, every figure read from the row of the evidence table.
check.py builds the same note from the TSV row and requires the entry in setaside_add_l1_16dec.json to be equal to it."""

KT = {"one-unit": "one unit in the last printed digit", "sign-of-zero": "the sign of a printed zero"}
HEAD = "Measured against this package's local commit (16 December 2026): "


def _ofs(lo, hi):
    return f"{lo} of the 20 seeds" if lo == hi else f"{lo} to {hi} of the 20 seeds, depending on the token"


def note(r):
    k = r["kind"]
    if k == "R3-TOKEN":
        n = int(r["n_tokens"])
        where = "at the one differing printed token" if n == 1 else f"at the {n} differing printed tokens"
        mx = f", by at most {r['value_case_maxabs']} (absolute)" if r["value_case_maxabs"] else ""
        return (HEAD + f"the printed text differs from R's only in {KT[r['token_kind']]} {where} ({r['token_pairs']}). The value case behind it, {r['value_case']}, matches R within the record's "
                f"tolerance (kind {r['value_case_kind']}){mx}. Under a random relative 1e-12 change of every non-integer input of the R call (seeds 1 to 20; seed 0 reproduces R's stored text), "
                f"R itself prints this package's token in {_ofs(r['seeds_lo'], r['seeds_hi'])}.")
    if k == "R1-NA":
        pk = r["pkg_result"]
        tail = ("Where R and this package both return numbers they agree within the record's tolerance." if r["pkg_result"] == "a number" else "")
        return (HEAD + f"this package returns {'NA where R returns a number' if pk == 'NA' else 'a number where R returns NA'} at {r['n_elements']} elements ({r['element']}). "
                f"Under a random relative 1e-12 change of every non-integer input of the R call (seeds 1 to 20; seed 0 reproduces R's stored result), R's own result turns NA in {r['r_na_seeds']} of the 20 seeds "
                f"and is a number in {r['r_number_seeds']}; R's NA or number status is this package's in {r['r_status_equal_seeds']} of the 20 seeds. {tail} "
                "R1 covers a result of R that turns NA under this change; the numeric move-to-gap rule is not defined at a position where one side is NA. "
                "By the owner's ruling of 16 December 2026 the hold on hettest is released and these two k = 2 REML cases are set aside under R1.").replace("  ", " ")
    if k == "R1-PRINT":
        return (HEAD + f"the printed line differs: R prints \"{r['r_line']}\" and this package prints \"{r['pkg_line']}\". The value behind the line is case {r['value_case']}, set aside under R1 "
                f"because R's own value turns NA or moves under the jitter. Under a random relative 1e-12 change of every non-integer input of the R call (seeds 1 to 20; seed 0 reproduces R's stored text), "
                f"R itself prints this package's text in {r['text_seeds']} of the 20 seeds.")
    if k == "R2-LEGEND":
        return (HEAD + "labbe(pi = TRUE, ci = TRUE, legend = TRUE) with a three-element lty. R's labbe.rma builds sel <- c(lty != \"blank\" & lty != 0, ci, pi), which is five entries long for "
                f"four legend items, so R's legend call receives {r['n_legend_r_lty3']} items, {r['n_legend_na']} of them NA (live R 5.3-4; the default two-element lty gives {r['n_legend_r_default']} items). "
                f"This package draws {r['n_legend_pkg_lty3']} items and does not copy the fault. By the owner's ruling of 16 December 2026 this R2 case is set aside.")
    raise ValueError(k)
