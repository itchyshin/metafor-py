"""cooks_distance/dfbetas/rstudent of rma.mv fits whose refits need R=, or a second (H) term.
Values from live R metafor 5.3-4."""
import numpy as np
import pytest

import metafor as mf


def close(a, b):
    np.testing.assert_allclose(np.asarray(a, dtype=float), [float(v) for v in b.split()], rtol=1e-6, atol=1e-8)


def vals(x):
    return list(x.values())


def test_refits_keep_R_matrix():
    yi = [1.41, 1.22, 1.05, 0.72, 0.63, 0.91, 0.05, 0.2, -0.42, -0.47, 0.16, 0.3, 0.75, 0.92, 1.5, 1.21]
    vi = [0.04, 0.09, 0.02, 0.11, 0.05, 0.07, 0.03, 0.12, 0.06, 0.04, 0.08, 0.02, 0.1, 0.05, 0.03, 0.07]
    sp = [s for s in "abcdefgh" for _ in range(2)]
    d = dict(yi=np.array(yi), vi=np.array(vi), sp=np.array(sp, dtype=object), obs=np.arange(1, 17))
    i = np.arange(8)
    A = 0.8 ** np.abs(i[:, None] - i[None, :])
    f = mf.rma_mv("yi", "vi", random=["~ 1 | sp", "~ 1 | obs"], R={"sp": (A, list("abcdefgh"))}, data=d)
    close(vals(mf.cooks_distance(f, cluster=d["sp"])),
          "0.0294408290006327 4.57961807802187e-05 0.000245488699471537 0.000227365878506133 0.00325295149777599 "
          "5.91658596567191e-06 1.03451786360367e-07 0.078748117417027")
    r = mf.rstudent(f, cluster=d["sp"])
    close(r["obs"]["z"],
          "0.451513435450996 0.280770663286956 0.0369655398380658 -0.238103359344709 -0.312284672659385 "
          "-0.0704573508295063 -0.8301570526038 -0.678393328595748 -1.54241615791522 -1.61338561098088 "
          "-0.707602529746517 -0.603088951615671 -0.211240378454901 -0.0701371635304319 0.632838769548882 "
          "0.356396365704975")
    close(r["cluster"]["X2"],
          "0.439684839942894 0.837735229414044 0.698872009657964 0.799760097812441 2.60668370776988 "
          "0.59037835945568 0.206866452205955 1.14782483462832")
    close(mf.dfbetas(f, cluster=d["sp"])["intrcpt"],
          "0.164849450112069 -0.00627848016646972 0.0147822265693863 -0.0141340725544818 -0.0669205535848193 "
          "-0.0022551901208459 0.000300065608359753 0.2880411519822")


def test_refits_keep_second_term_components():
    yi = [1.334, 1.389, 1.288, -0.233, -0.467, -0.196, 0.195, 0.382, 0.393, 0.56, -0.833, -0.849, -1.311, 0.336,
          -0.688, 0.412, 0.226, 0.416, -0.418, -0.617, -0.855, 0.888, 0.999, 0.01, -0.151, 0.543, -0.277, -0.843,
          0.866, -0.159]
    vi = [0.039, 0.025, 0.071, 0.09, 0.082, 0.084, 0.056, 0.053, 0.085, 0.068, 0.072, 0.048, 0.042, 0.099, 0.071,
          0.037, 0.03, 0.058, 0.094, 0.068, 0.098, 0.079, 0.049, 0.055, 0.032, 0.021, 0.077, 0.028, 0.056, 0.071]
    d = dict(yi=np.array(yi), vi=np.array(vi), study=np.repeat(np.arange(1, 11), 3),
             lab=np.tile(np.repeat(np.arange(1, 6), 3), 2), out=np.array(list("xyz") * 10, dtype=object))
    f = mf.rma_mv("yi", "vi", mods="~ out", random=["~ out | study", "~ out | lab"], struct=["CS", "CS"], data=d)
    close(vals(mf.cooks_distance(f, cluster=d["study"])),
          "0.197298038268914 0.0439073532325644 0.0812912705909038 0.533765903251557 0.380148163899897 "
          "0.152203332253491 0.0682864164180269 0.170376652868625 0.530712323595815 0.449980061824942")
    close(mf.rstudent(f, cluster=d["study"])["obs"]["z"],
          "2.13338914567517 1.82465173719489 2.17202897640592 -0.293245704799532 -0.928318901765686 "
          "-0.0790458798485305 0.170267525647448 0.0599968718074084 0.608566787428315 0.759933194267405 "
          "-1.58562794510504 -1.04193402325443 -1.92553349071136 0.0682253893620245 -0.82049872053861 "
          "0.344289919382612 -0.204465015189416 0.488963963939192 -0.576715730242558 -1.21390122540245 "
          "-1.00054038003321 1.14186542117865 0.948523221327519 0.112646688169471 -0.292095753675294 "
          "0.414607147132748 -0.154479705938542 -1.14126592286749 0.832638683677842 -0.0271736811492948")
    dfb = mf.dfbetas(f, cluster=d["study"])
    close(np.concatenate([np.asarray(dfb[n], dtype=float) for n in f.xnames]),
          "0.448377752670799 0.00413868922701041 -0.093692492208965 0.218980010146288 -0.515716699710174 "
          "-0.209343406707124 -0.126326954982146 0.265311280426804 -0.246986853096004 -0.200361915659106 "
          "-0.00521506301122542 -0.108125405618027 -0.00824448749146285 -0.738080195210321 0.733036462673804 "
          "-0.142412829843141 -0.0967246912199825 -0.0337498889171185 0.553640772857476 0.888095412570928 "
          "0.0211415260511449 0.100866680353527 0.225434590629712 -0.484876470385538 0.389668878698072 "
          "0.0558877226059341 -0.122321405051747 -0.33171286144885 0.342019333163045 0.466170806451511")
    close(vals(mf.cooks_distance(f, cluster=d["study"], reestimate=False)),
          "0.218544473429782 0.0480979050029159 0.0710646336059605 0.463749485299223 0.131889755990823 "
          "0.0783334757604056 0.0618405438859124 0.164512777120698 0.24787800215076 0.157036057423162")


def test_anova_ml_refit_keeps_R_matrix():
    yi = [1.41, 1.22, 1.05, 0.72, 0.63, 0.91, 0.05, 0.2, -0.42, -0.47, 0.16, 0.3, 0.75, 0.92, 1.5, 1.21]
    vi = [0.04, 0.09, 0.02, 0.11, 0.05, 0.07, 0.03, 0.12, 0.06, 0.04, 0.08, 0.02, 0.1, 0.05, 0.03, 0.07]
    d = dict(yi=np.array(yi), vi=np.array(vi), sp=np.array([s for s in "abcdefgh" for _ in range(2)], dtype=object),
             obs=np.arange(1, 17),
             x1=np.array([0.3, -1, 0.5, 1.2, -0.4, 0.8, 0.1, -0.9, 1.5, 0.2, -0.6, 0.7, -1.2, 0.4, 0.9, -0.1]))
    i = np.arange(8)
    kw = dict(random=["~ 1 | sp", "~ 1 | obs"], R={"sp": (0.8 ** np.abs(i[:, None] - i[None, :]), list("abcdefgh"))},
              data=d)
    f = mf.rma_mv("yi", "vi", mods="~ x1", **kw)
    f0 = mf.rma_mv("yi", "vi", **kw)
    a = mf.anova(f, f0, refit=True)
    close([a["LRT"], a["pval"]], "0.540220409911484 0.462341395798707")


def test_dfs_contain_counts_inner_outer_combinations():
    d = dict(yi=np.array([1.41, 1.22, 1.05, 0.72, 0.63, 0.91, 0.05, 0.2, -0.42, -0.47, 0.16, 0.3, 0.75, 0.92, 1.5, 1.21]),
             vi=np.array([0.04, 0.09, 0.02, 0.11, 0.05, 0.07, 0.03, 0.12, 0.06, 0.04, 0.08, 0.02, 0.1, 0.05, 0.03, 0.07]),
             study=np.repeat(np.arange(1, 9), 2), arm=np.array(["a", "b"] * 8, dtype=object),
             x1=np.repeat(np.array([1, -1, 2, 0, 3, 1, -2, 0.5]), 2))
    f = mf.rma_mv("yi", "vi", mods="~ x1 + arm", random="~ arm | study", struct="HCS", test="t", dfs="contain", data=d)
    assert list(f.ddf) == [5, 5, 13]
    close(list(f.pval) + [f.QMp], "0.0277298225235033 0.248643453875944 0.798432992813212 0.46205182002695")


@pytest.mark.parametrize("cast", [int, float])
def test_duplicated_slab_is_made_unique(cast):
    s = np.array([cast(v) for v in (1, 1, 2, 2, 3, 3)])
    d = dict(yi=np.array([0.1, 0.3, 0.2, 0.5, 0.4, 0.6]), vi=np.full(6, 0.02), s=s)
    want = ["1.1", "1.2", "2.1", "2.2", "3.1", "3.2"]   # R: .make.unique(); as.character(2) is "2"
    f = mf.rma_mv("yi", "vi", random="~ 1 | s", data=d, slab=s)
    assert [str(v) for v in f.slab] == want
    assert list(mf.weights_mv(f)) == want
    close(list(mf.residuals(f).values()), "-0.25 -0.05 -0.15 0.15 0.05 0.25")
    assert [str(v) for v in mf.rma_uni("yi", "vi", data=d, slab=s).slab] == want


@pytest.mark.parametrize("method, se", [("DL", 0.0), ("HE", np.inf), ("HS", 0.0), ("HSk", np.nan), ("SJ", np.inf)])
def test_saturated_fit_with_fixed_tau2(method, se):
    # R: rma(c(.1,.5,.2), c(.1,.2,.15), mods=~c(1,2,4)+c(0,1,0), tau2=0) fits (k == p); gosh() relies on it
    X = {"a": np.array([1.0, 2, 4]), "b": np.array([0.0, 1, 0])}
    r = mf.rma_uni(np.array([0.1, 0.5, 0.2]), np.array([0.1, 0.2, 0.15]), mods=X, tau2=0, method=method)
    np.testing.assert_equal(float(r.se_tau2), se)
    assert (r.QE, r.I2, r.H2) == (0, 0, 1)
    np.testing.assert_allclose(r.se, [0.4409586, 0.1666667, 0.5109903], rtol=1e-6)
