# SPDX-License-Identifier: GPL-2.0-or-later
"""w5r12 (py-B): result-object details that R 5.3-4 has and the port lacked or got wrong: warning category, resolved
digits, the chksum*/version elements, cumul() data and slab, confint error classes, the arc.res point count of
radial(), the 'class' element of anova(), and str() of permutest results.  Expected values come from R 4.6.0 / metafor 5.3-4."""
import warnings

import numpy as np
import pytest

import metafor as mf
from metafor import MetaforWarning

YI = [.1, .3, .2, .5, .4]
VI = [.1, .1, .1, .2, .15]
X = [1., 2., 3., 5., 4.]
DAT = {"yi": np.array(YI), "vi": np.array(VI), "x": np.array(X)}
CELLS = dict(ai=[5, 6, 7, 8, 4], bi=[50, 40, 30, 45, 50], ci=[8, 9, 10, 11, 5], di=[45, 44, 40, 39, 52])


def test_warning_category_is_metaforwarning():
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        mf.rma_uni(yi=YI, vi=[.1, .1, .1, .2, .15], foo=1)
        mf.rma_mh(foo=1, **CELLS)
    assert w and all(issubclass(x.category, MetaforWarning) for x in w)


def test_every_warnings_warn_call_names_a_category():
    import ast
    import glob
    import os
    src = os.path.join(os.path.dirname(mf.__file__), "*.py")
    for f in glob.glob(src):
        if f.endswith("_warn.py"):
            continue
        for n in ast.walk(ast.parse(open(f).read())):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "warn" \
                    and getattr(n.func.value, "id", "") == "warnings":
                assert any(isinstance(a, ast.Name) and a.id == "MetaforWarning" for a in n.args), (f, n.lineno)


def test_digits_stored_resolved():
    names = ["est", "se", "test", "pval", "ci", "var", "sevar", "fit", "het"]
    for fit in (mf.rma_uni(yi=YI, vi=VI), mf.rma_mh(**CELLS), mf.rma_peto(**CELLS)):
        assert list(fit.digits) == names and set(fit.digits.values()) == {4}
    assert set(mf.rma_uni(yi=YI, vi=VI, digits=3).digits.values()) == {3}
    assert list(mf.predict(mf.rma_uni(yi=YI, vi=VI)).digits) == names
    R = np.array([[1, .3], [.3, 1.]])
    assert mf.matreg(y=1, x=[2], R=R, n=20).digits == 4


def test_chksum_and_version_match_r():
    m = mf.rma_uni(yi="yi", vi="vi", data=DAT)
    assert m.chksumyi == "3c54f7741d55ae957bd85a0045c15342"
    assert m.chksumvi == "00cabe15d6f36daf092cc03f01ef609d"
    assert m.chksumX == "1a36c835364b348c58214b0f949b6ebe"
    assert m.version == "5.3.4"
    assert mf.rma_uni(yi="yi", vi="vi", mods="~ x", data=DAT).chksumX == "b90dd8ee40c9436cc3442c30582130f4"


def test_chksum_with_missing_value_drops_the_row_name():
    d = {k: v.copy() for k, v in DAT.items()}
    d["yi"][1] = np.nan
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        m = mf.rma_uni(yi="yi", vi="vi", mods="~ x", data=d)
    assert m.chksumyi == "46015378af7385444745f3737f448bcf"
    assert m.chksumX == "b47d0660797017dcccfcde14a69e26be"


def test_chksum_mv_and_mh():
    mv = mf.rma_mv(yi="yi", V="vi", random="~ 1 | x", data=DAT)
    assert (mv.chksumyi, mv.chksumV, mv.chksumX) == (
        "3c54f7741d55ae957bd85a0045c15342", "99f5d5bb7bc76ec9bc05416395233597", "1a36c835364b348c58214b0f949b6ebe")
    mh = mf.rma_mh(**CELLS)
    assert (mh.chksumyi, mh.chksumvi) == ("2718414aabf4c58a2ce0e786840717c1", "43beb11458232d4091fa05c837b2803b")
    assert not hasattr(mh, "chksumX") and not hasattr(mv, "chksumvi")


def test_cumul_keeps_data_and_integer_slab():
    pd = pytest.importorskip("pandas")
    df = pd.DataFrame(DAT)
    m = mf.rma_uni(yi="yi", vi="vi", data=df)
    c = mf.cumul(m, order=[3, 1, 2, 5, 4])
    assert list(c.data.index) == [1, 2, 0, 4, 3]
    assert c.slab.tolist() == [2, 3, 1, 5, 4]
    p = mf.rma_peto(**CELLS)
    assert np.issubdtype(np.asarray(mf.cumul(p).slab).dtype, np.integer)


def test_confint_character_index():
    mv = mf.rma_mv(yi="yi", V="vi", random="~ 1 | x", data=DAT)
    with pytest.raises(mf.ConfintMvError, match="No such 'sigma2' component in the model."):
        mf.confint(mv, sigma2="a")


@pytest.mark.parametrize("level", [101, -5, [90, 95]])
def test_confint_mv_level_error_class(level):
    mv = mf.rma_mv(yi="yi", V="vi", random="~ 1 | x", data=DAT)
    with pytest.raises(mf.ConfintMvError):
        mf.confint(mv, level=level)


def test_radial_arc_res_rounds_up():
    m = mf.rma(yi="yi", vi="vi", data=DAT)
    t = mf.radial(m, arc_res=50, draw=False)["trace"].to_json()
    assert [len(e["args"]["x"]) for e in t if e["fn"] == "lines"][-1] == 13


def test_anova_has_class_element_and_permutest_str():
    m = mf.rma_uni(yi="yi", vi="vi", mods="~ x", data=DAT)
    a = mf.anova(m)
    assert "class" in a.keys() and "class_" not in a.keys() and a["class"] is a.class_
    s = str(mf.permutest(m, exact=True))
    assert s.startswith("\nTest of Moderators (coefficient 2):") and "p-values based on permutation testing" in s
