"""py-w2-r-containers: assign every failing id of compare-details.json one class and one repro group (written after the first compare;
analysis only: no result is changed).  Classes as in TOLERANCE.md.  G numbers refer to repro-R.R / repro-py.py."""
import collections
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, "compare-details.json")))
PB, RF, HF, RN = "port bug", "R fault", "harness fault", "R numerical noise"
RULES = [  # (regex on id, class, group, cause)
    (r"^Factor/f_big/", PB, "G01", "as.character of a double: R gives '1e+05' for 100000 (15 significant digits, shorter of fixed and scientific); reshape.Factor gives '100000'"),
    (r"^(Factor|RFactor)/f_nan/", PB, "G02", "R keeps NaN as a level ('NaN') and only NA as missing; the port turns NaN into NA (RFactor also keeps float levels, G04)"),
    (r"^(Factor|RFactor)/f_duplev/", PB, "G03", "R stops on duplicated levels; the port accepts them"),
    (r"^RFactor/f_num/", PB, "G04", "_rhelp.RFactor keeps the levels of a numeric factor as floats (1.0, 2.0); R levels are character ('1', '2') and print without '.0'"),
    (r"^RFactor/f_zero/format", PB, "G05", "zero-length factor prints 'factor()' in R 4.6; the port prints 'factor(0)'"),
    (r"^RFactor/f_case/", PB, "G06", "level order: R sorts with the locale collation (en_AU: _x 1 a A b B); _rhelp.RFactor sorts by code point (1 A B _x a b). reshape.Factor matches R"),
    (r"^RFactor/f_manylev/format", PB, "G07", "R truncates a long 'Levels:' line ('40 Levels: ... level39'); the port prints all levels"),
    (r"^RDataFrame/.*/len$", PB, "G08", "by design: len(RDataFrame) is the number of rows; R length(df) is the number of columns (RFrame follows R)"),
    (r"^RFrame/rf_sci/format", PB, "G09", "print of a column holding 1e-10, 1, 2: R switches the column to scientific (1e-10 1e+00 2e+00); the port prints 0 1 2"),
    (r"^RFrame/.*/take:", PB, "G10", "R makes repeated row names unique ('2', '2.1'); RFrame.take keeps '2', '2'"),
    (r"^RFrame/rf_dup/(select|set_col)", PB, "G11", "R makes duplicated column names unique on df[pos] and df[[col]] <- (n, n.1); RFrame keeps n, n"),
    (r"^RFrame/.*/copy_semantics", PB, "G12", "RFrame.copy() is shallow: changing an element of a column of the copy changes the original (R: value semantics; RDataFrame.copy() is deep and matches)"),
    (r"^RList/rl_zero/format", PB, "G13", "a zero-length character vector in a list prints 'character(0)' in R; the port prints 'numeric(0)' (an empty object array has no element to type)"),
    (r"^RArray/a_03/format", PB, "G14", "zero-row matrix: header indentation differs"),
    (r"^RArray/a_na/format", PB, "G14", "NaN in a matrix prints as 'NaN' in R; the port prints 'NA'"),
    (r"^RArray/a_chr/format", PB, "G14", "character matrix: R left-aligns quoted strings and their column headers; the port right-aligns"),
    (r"^RArray/.*/subset:mask", PB, "G16", "by construction: numpy boolean indexing is row-major, R logical subsetting is column-major"),
    (r"^RArray/.*/subset:", PB, "G15", "by construction: RArray drops dimnames on [ , .T and arithmetic (no __array_finalize__ / __getitem__); R keeps them"),
    (r"^RStrVec/.*/str$", PB, "G17", "RStrVec.__str__ is minimal: NA printed as None, no padding to a common width, no line wrap with [11] prefixes, zero length printed as '[1]', names and matrix layout not printed"),
    (r"^RSparse/sp_blsplit_ties/", RF, "G18", "R's blsplit() stops ('Argument x must be a matrix.') on the ddiMatrix that R's own vcalc(sparse = TRUE) returns when rho = 0; the dense and dgCMatrix versions work. The port returns the blocks"),
    (r"^NamedVector/nv_short_names/", PB, "G19", "R pads short names with NA; NamedVector raises"),
    (r"^NamedVec/v_nan/format", PB, "G20", "NaN prints as 'NaN' in R; NamedVec.format prints 'NA'"),
    (r"^NamedVec/v_zero/format", PB, "G20", "zero-length vector: R prints 'numeric(0)'; NamedVec.format raises ValueError (max() of an empty sequence)"),
    (r"^NamedVec/.*/getitem_slice", PB, "G20", "x[0:2] returns a plain array: names dropped; R keeps them"),
    (r"^NamedVec/.*/arith:gt0", PB, "G20", "x > 0 returns a plain bool array: names dropped (and NA > 0 is False, R: NA)"),
    (r"^AttrArray/.*/round2", PB, "G21", "np.round(x, 2) drops ni / slab / measure; R round() keeps them"),
    (r"^AttrArray/.*/(gt0|sum|mean|sort)$", PB, "G21", "by construction: x > 0, x.sum(), x.mean(), np.sort(x) keep ni / slab / measure (__array_finalize__ copies them); R drops them"),
    (r"^NA/na/print:as_character$", PB, "G28", "the port's NA is the float NaN, and format_real prints NaN as 'NaN' since local commit b466f04c (owner ruling of 13 December 2026: NaN prints NaN, None prints NA); R prints NA_real_ as 'NA'"),  # py-merge-p100-20dec: rule added for the new failure of the rerun of 20 December 2026
    (r"^NA/na/compare:", PB, "G22", "by construction: NA is a float NaN, comparisons give False / True (IEEE); R gives NA"),
    (r"^new_escalc/ne_dup/print", PB, "G23", "R prints a duplicated column name as 'yi.1'; format_escalc prints 'yi'"),
    (r"^new_escalc/ne_dfonly/print", PB, "G23", "new_escalc(cls=('data.frame',)) builds an object that format_escalc refuses; R prints it as a data frame"),
    (r"^escalc_info/ei_subset/rows", PB, "G24", "escalc(subset=) renumbers the rows 1..k and marks them automatic; R keeps the original row names 2, 4, 5 (not automatic)"),
    (r"^escalc_info/ei_factor/(kinds|levels)", PB, "G25", "a factor column of data cannot pass through escalc: every input type tried (reshape.Factor, RFactor, pandas.Categorical) comes out 'character' with no levels"),
    (r"^escalc_info/ei_factor/(frame|rows)", HF, "G25", "adapter passed reshape.Factor in data=, a type escalc does not accept (it silently builds a 1-row object); with pandas.Categorical nrow and row names equal R"),
    (r"^register_escalc_methods/g_gen/present:head", HF, "G26", "spec error: metafor has no head.escalc (head() reaches [.escalc through head.data.frame); the three head result cases match R"),
    (r"^register_escalc_methods/.*/result:sub_col_yi", PB, "G27", "dat[:, 'yi'] drops ni / slab / measure; R dat[, 'yi'] keeps them (dat['yi'] keeps them)"),
]
out = []
for x in d:
    if x["outcome"] != "FAIL":
        continue
    hit = [(k, g, c) for rx, k, g, c in RULES if re.search(rx, x["id"])]
    assert hit, x["id"]
    k, g, c = hit[0]
    # R numerical noise is only possible for a jit case with numeric-only differences
    if x["jit"] and x["numeric_only"] and x["jitter_move"] is not None and x["jitter_move"] >= x["max_gap"]:
        k = RN
    out.append({"id": x["id"], "name": x["name"], "kind": x["kind"], "klass": k, "group": g, "by_construction": c.startswith("by construction") or c.startswith("by design"),
                "cause": c, "first_reason": x["reasons"][0][:300] if x["reasons"] else None})
json.dump(out, open(os.path.join(HERE, "classify-details.json"), "w"), indent=1)
cl = collections.Counter(o["klass"] for o in out)
print("failing", len(out), dict(cl), "by construction / by design:", sum(o["by_construction"] for o in out))
for g, n in sorted(collections.Counter((o["group"], o["klass"]) for o in out).items()):
    print(g, n)
with open(os.path.join(HERE, "FAILING-IDS.txt"), "w") as f:
    for o in out:
        f.write("%s\t%s\t%s\t%s\n" % (o["id"], o["klass"], o["group"], o["cause"]))
