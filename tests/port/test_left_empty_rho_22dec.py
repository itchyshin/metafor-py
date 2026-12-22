# SPDX-License-Identifier: GPL-2.0-only
"""rma_mv() with struct "GEN" and one inner term: R's rho is empty, and cooks_distance, rstudent, dfbetas, vif, profile and
confint read it.  R values: R metafor 5.3-4 on macOS arm64, hexadecimal doubles (script: rma_mv(yi, vi, mods = ~ x, random = ~ 0 + x | study,
struct = "GEN") on the 24 rows below, then the functions named in the keys; g2 is the same with two inner terms, a control)."""
import io
import platform
import warnings

import numpy as np
import pandas as pd
import pytest

import metafor as mf
import metafor._mv_optim as _mvo

ON_R_PLATFORM = bool(_mvo._R_LINALG) and platform.system() == "Darwin" and platform.machine() == "arm64"
RTOL = 1e-9

DATA = """study,x,grp,vi,yi
1,0.5,a,0.11,0.3
1,1,a,0.07,-0.1
1,2,a,0.2,0.8
2,0.5,a,0.05,0.2
2,1,a,0.13,0.5
2,2,a,0.09,1.1
3,0.5,a,0.1,-0.2
3,1,a,0.21,0.1
3,2,a,0.06,0.4
4,0.5,a,0.15,0.6
4,1,a,0.08,0.3
4,2,a,0.12,1.4
5,0.5,a,0.07,0.0
5,1,a,0.19,0.2
5,2,a,0.1,0.9
6,0.5,a,0.11,-0.3
6,1,a,0.06,0.4
6,2,a,0.14,0.7
7,0.5,a,0.09,0.5
7,1,a,0.17,0.1
7,2,a,0.05,1.2
8,0.5,a,0.13,0.2
8,1,a,0.08,0.6
8,2,a,0.1,0.3
"""
dat = pd.read_csv(io.StringIO(DATA))
st = dat["study"]
RV = {k: [float.fromhex(t) if t != "NA" else float("nan") for t in v.split()] for k, v in {'g1.cooks.TRUE': '0x1.606fc6ecaaf6fp-4 0x1.e9bf4a4a24ea1p-4 0x1.f9d43342828cap-2 0x1.a3ebf3125b457p-3 0x1.dac953d4db697p-5 0x1.6988d6d851053p-4 0x1.2fa8b1c52192fp-2 0x1.47abb6a751dbfp-2', 'g1.rstud.TRUE': '0x1.64be8aebc30c5p-3 -0x1.e0b78f5a7cbaep-2 -0x1.d0c36173638p-5 0x1.c31b29e67f55ep-4 0x1.6af4506d7cc4cp-3 0x1.3ee0e3b0fb7c4p-2 -0x1.5457923951238p-2 -0x1.2c075bc1ebaeap-2 -0x1.074d110329fcp-1 0x1.05aed8835c563p-1 -0x1.1531078428afp-6 0x1.410c1cab49e9ap-1 -0x1.07b33a44483b7p-3 -0x1.4306e2368fb82p-3 0x1.597068968f6ap-4 -0x1.bdf425eddfbcap-2 0x1.0debf292b97f8p-5 -0x1.0a8b3f2742bbp-3 0x1.a98124b6ce6dfp-2 -0x1.aeff27ea9ababp-3 0x1.c018944c14a58p-2 0x1.02a23e2ce3cafp-3 0x1.05f66f331bb6p-2 -0x1.2b92ab7cfb87ap-1 0x1.6825d42f300cep-2 0x1.35ac65daf9746p-2 0x1.0e1aacba619cep-1 0x1.045acc7a92cbap-2 0x1.8f42dae4e79acp-2 0x1.a6dd13597903bp-2 0x1.549703f852631p-2 0x1.e0496cbf5486ap-2 0x1.3a72e2f650357p-2 0x1.9ce28130c3d08p-2 0x1.406d1d23c9681p-2 0x1.b87eef8128a89p-2 0x1.2a517f6e5f18cp-2 0x1.db2150b51f352p-2 0x1.c3a13b7885958p-2 0x1.6961acb4c4268p-2 0x1.29cc3be88f70fp-2 0x1.ec20651083dfp-2 0x1.479a8caf5d942p-2 0x1.ba00a4524e416p-2 0x1.5367f7331758cp-2 0x1.842c4cdd2fd4p-2 0x1.471890ffe8726p-2 0x1.b478b5636f7e4p-2 0x1.fb295889f55eep-2 -0x1.8d65da8ef17e4p+0 -0x1.b87e8f898d70ep-4 0x1.bb8f98bd0a394p-2 0x1.d170f8c878cfcp-2 0x1.82187b2fd70e3p-1 -0x1.ffa0a033ef106p-1 -0x1.3fd6ec75b4d88p-1 -0x1.acb809c47e1a1p+0 0x1.44805bee062d3p+0 -0x1.baea9ef9b532ep-5 0x1.75296c1f149fbp+0 -0x1.c495cc53bc3bdp-2 -0x1.5c17f728b0022p-2 0x1.879d54b899524p-3 -0x1.3be908de9496cp+0 0x1.d012ac1a38728p-4 -0x1.154ec74693e6bp-2 0x1.4c80b610894e1p+0 -0x1.f340530a2109fp-2 0x1.51faf4a56daaep+0 0x1.552344871d958p-2 0x1.9a0c265ddae7fp-1 -0x1.5f697a723326dp+0 0x1.7a65785d0c611p+1 0x1.7b9f38a11849ap-1 0x1.f05a365cfaf8ep+1 0x1.de06d627907dep+1 0x1.87d6dd2b6a0e3p-2 0x1.ac87405b0feb4p+0 0x1.ea391741d1e87p+1 0x1.c199a083c8fc6p+1', 'g1.dfbetas.TRUE': '-0x1.b99607b929c51p-4 0x1.502d129729ca7p-4 -0x1.e0f80b57d98eep-6 0x1.aea30d8a9f06ep-5 -0x1.ec39719cbf0d1p-3 -0x1.163a16322d527p-2 0x1.2168b6ef1fb31p-4 0x1.f237c85b83f96p-2 -0x1.1d028c20bc0a2p-4 0x1.0334565cc796p-3 -0x1.9f7beb67fcdc7p-2 0x1.c2e7d9c7c368bp-3 0x1.8f9db6cd1cdbap-3 0x1.31e60bbe20487p-3 0x1.0acc9e4728e94p-2 -0x1.1df1b473897dap-1', 'g1.vif.': '0x1p+0', 'g1.profile.': '0x1.bac7f59d7b6a4p-9 0x1.a76fd9468574fp-5 0x1.999999999999ap-4 -0x1.9e4bfec35f1b2p+2 -0x1.c188edaebbf9dp+2 -0x1.08441c6e7bfep+3', 'g1.confint.tau.': '0x1.bac7f59d7b6a4p-7 0x1.dc2264bc3fc81p-4 0x0p+0 0x0p+0 0x1.6fa050f77102ep-4 0x1.32c6fd9c825ecp-2', 'g1.cooks.FALSE': 'NA NA NA NA NA NA NA NA', 'g1.rstud.FALSE': 'NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA NA', 'g1ML.cooks.TRUE': '0x1.7b3e18655033ap-4 0x1.118252ec071aap-3 0x1.42c1b8a1e5aecp-1 0x1.c57c42de82ed2p-3 0x1.d548a8f09549ap-5 0x1.75ffe119c2af3p-4 0x1.74682bd99e1c7p-2 0x1.52127bacd9b7dp-2', 'g1ML.rstud.TRUE': '0x1.63cd7fda41a6cp-3 -0x1.e101effccb452p-2 -0x1.d034181eb54ap-5 0x1.c4fae57ea152p-4 0x1.6a585eda2671p-3 0x1.3d071b87e9008p-2 -0x1.51f2735ae84e2p-2 -0x1.2d6be0df62c7ep-2 -0x1.0bc8f78dc5775p-1 0x1.05b89580b82bap-1 -0x1.23898455fc98p-6 0x1.3fa056fce660ep-1 -0x1.07883a408331fp-3 -0x1.440a616f01946p-3 0x1.52af6d34d01a8p-4 -0x1.be2314af405p-2 0x1.097f2cc689f28p-5 -0x1.0d21187ae417p-3 0x1.a81ee1bdc3b9ep-2 -0x1.aec45c9e55cafp-3 0x1.c3354b3091754p-2 0x1.025cab0db2bd8p-3 0x1.057bfa5ef74f3p-2 -0x1.2c27912b999b2p-1 0x1.666a644e00c8dp-2 0x1.2d9818cab4d99p-2 0x1.04c5b2fe5c11ep-1 0x1.01e829b36f4e5p-2 0x1.88ef574bb00ebp-2 0x1.8e5127a2cde89p-2 0x1.530f2f4a0422dp-2 0x1.dc010851cd61dp-2 0x1.1eedabc50f3a7p-2 0x1.9b9beee709205p-2 0x1.39df18fe239a4p-2 0x1.a514644e518a5p-2 0x1.27e0af914ed61p-2 0x1.d50b7acf16433p-2 0x1.a94ead68e5037p-2 0x1.676d5e93fa507p-2 0x1.203f1fc925317p-2 0x1.d4bbf853987b6p-2 0x1.45ccd4f64f6cdp-2 0x1.b4b272f56a286p-2 0x1.3698ea86a2c2ep-2 0x1.827d44165d679p-2 0x1.3f19c86da434dp-2 0x1.9bfe1e8ec8082p-2 0x1.fc447b23afe98p-2 -0x1.984a4cd3b490cp+0 -0x1.c7b5559c8278fp-4 0x1.c1a18063ddf79p-2 0x1.d824214a06a49p-2 0x1.9782979287ce8p-1 -0x1.fe5208c9655f4p-1 -0x1.443719461adddp-1 -0x1.ddd71961285a9p+0 0x1.458deeb87520ap+0 -0x1.db913f90aa16cp-5 0x1.84a402f876399p+0 -0x1.c8071fb1882b5p-2 -0x1.61b759234d0b7p-2 0x1.97b8a63b1c5ffp-3 -0x1.3dc231a2ae6ddp+0 0x1.d7972b5f9b791p-4 -0x1.25f88740abe3fp-2 0x1.4d41905b35a4ap+0 -0x1.f90c233b1212p-2 0x1.73e4df762b985p+0 0x1.56438dfcd4a5p-2 0x1.a38dcdc682caap-1 -0x1.7503a66d605b7p+0 0x1.8426ef12d566ep+1 0x1.afa9a11081837p-1 0x1.30b4c068d7598p+2 0x1.f659ee4d51d4bp+1 0x1.860273890563bp-2 0x1.b089aa8e634cep+0 0x1.0da4ea0abb01dp+2 0x1.cd5b73ba9e9bp+1', 'g1ML.profile.': '0x1.4620e0ef18f08p-9 0x1.a3caa0a112612p-5 0x1.999999999999ap-4 -0x1.866454c205aa8p+2 -0x1.cadf07d23fa47p+2 -0x1.15e6ff3e9c3ep+3', 'g2.cooks.TRUE': '0x1.4f9ea1f009f44p-4 0x1.d6234545459ap-4 0x1.f753bf5823cd8p-2 0x1.9dafce42ad7a5p-3 0x1.d0d3cadb29ebfp-5 0x1.597d52e3295a3p-4 0x1.298b773caa7f5p-2 0x1.57ff45fa91945p-2', 'g2.rstud.TRUE': '0x1.663f69abfce06p-3 -0x1.e02a59b83827ep-2 -0x1.cf8d503ec45ap-5 0x1.c27e9b6950052p-4 0x1.6acd17a4a38a4p-3 0x1.3ef455c24d4cep-2 -0x1.546464fde8237p-2 -0x1.2c03b2e9130bp-2 -0x1.073ac0f94e06bp-1 0x1.062b5a49fd805p-1 -0x1.0cd092f22f03p-6 0x1.40dc240bb6fd8p-1 -0x1.060f9a1f7141fp-3 -0x1.422b7ac6d563ep-3 0x1.580654a1917d8p-4 -0x1.bd2d4a2dfb7c7p-2 0x1.118da96eaebp-5 -0x1.0aed6501dbd7p-3 0x1.a98ff317bc0b8p-2 -0x1.aee73ccfccfa3p-3 0x1.c01ed8326e0b4p-2 0x1.05e3c3590e357p-3 0x1.072bf98c6a8b2p-2 -0x1.2b631e8d1a7d2p-1 0x1.6c84f9933d18dp-2 0x1.3aae7cd30ae4dp-2 0x1.0c51b9b2a7254p-1 0x1.09fff7c5ca6a3p-2 0x1.92e8cc9054efap-2 0x1.a24c13aebde39p-2 0x1.54299b0279a0dp-2 0x1.dffac42a2550fp-2 0x1.3b87c72cbbde5p-2 0x1.9f4d9548a6161p-2 0x1.438b548410bd9p-2 0x1.b59d6c18daap-2 0x1.3041fd6be4849p-2 0x1.dec2e93cd00c2p-2 0x1.be241ad8903a1p-2 0x1.6d12af02ae892p-2 0x1.2e353322715bfp-2 0x1.e8474d8696p-2 0x1.47cebbe4d0b4bp-2 0x1.ba27aea0a76ccp-2 0x1.53098e77a9fefp-2 0x1.91ad24a1e4a47p-2 0x1.55672727283b6p-2 0x1.aa646a23f3d41p-2 0x1.f730d854c10d7p-2 -0x1.869fe17ec3f8bp+0 -0x1.ba44e4e71434bp-4 0x1.b18f129e2fe5bp-2 0x1.cd083cc3f579fp-2 0x1.86674a01856e8p-1 -0x1.002c3e5654b73p+0 -0x1.40076f57ab36ap-1 -0x1.ab221a874a945p+0 0x1.433621d0dbf7p+0 -0x1.a9645be849d93p-5 0x1.77662ffb9333dp+0 -0x1.b8fdeb22d8d8fp-2 -0x1.58897256cd81cp-2 0x1.8acf32ed06711p-3 -0x1.382bd719aef78p+0 0x1.cf7424a8edbbdp-4 -0x1.17e5283c0eac6p-2 0x1.4c57579768823p+0 -0x1.f2f88bcf7c523p-2 0x1.525dcd18f0393p+0 0x1.4dd1e02466e29p-2 0x1.8aad5b940cdcbp-1 -0x1.677eef745b1d2p+0 0x1.771a350250cd9p+1 0x1.71e729d96970dp-1 0x1.f0920800ff9a4p+1 0x1.dbaf57fb9375ap+1 0x1.8289457fe80eep-2 0x1.a68db0bd6563ap+0 0x1.ea0760ceedd8ep+1 0x1.dde53ab33dda8p+1', 'g2.dfbetas.TRUE': '-0x1.b61210f8b32cp-4 0x1.2e2d05ae1199ap-4 -0x1.2c55be89ae6e2p-5 0x1.cef2256339c02p-5 -0x1.e5c272c06b5eap-3 -0x1.140ad0f8e87a1p-2 0x1.09154f37be375p-4 0x1.f1768796218dp-2 -0x1.1fc9d28790a34p-4 0x1.14871c214f5c6p-3 -0x1.980bde5e04a9cp-2 0x1.c1becdaf78dfap-3 0x1.9405755cbb598p-3 0x1.34ddf6cc6c158p-3 0x1.0f87f04dc23fap-2 -0x1.2e6b82b83e285p-1', 'g2.profile.': '0x1.384acb2d4f4bap-13 0x1.9a35beff30415p-5 0x1.999999999999ap-4 -0x1.860d191f8382p+2 -0x1.b019f17c754dp+2 -0x1.d65bbc859b016p+2'}.items()}
FITS = dict(
    g1=dict(random="~ 0 + x | study", struct="GEN"),
    g1ML=dict(random="~ 0 + x | study", struct="GEN", method="ML"),
    g2=dict(random="~ x | study", struct="GEN"),
)


def fit(name):
    return mf.rma_mv("yi", "vi", mods="~ x", data=dat, **FITS[name])


def got(name, what, re_=True):
    f = fit(name)
    if what == "cooks":
        return mf.cooks_distance(f, cluster=st, reestimate=re_)
    if what == "rstud":
        r = mf.rstudent(f, cluster=st, reestimate=re_)
        return np.concatenate([np.ravel(np.asarray(r["obs"][c], float)) for c in ("resid", "se", "z")] +
                              [np.ravel(np.asarray(r["cluster"]["X2"], float))])
    if what == "dfbetas":
        d = mf.dfbetas(f, cluster=st, reestimate=True)
        return np.concatenate([np.ravel(np.asarray(d[c], float)) for c in ("intrcpt", "x")])
    if what == "vif":
        return mf.vif(f).vifs
    if what == "confint.tau":
        return mf.confint(f, tau2=1).random
    if what == "profile":
        p = mf.profile(f, tau2=1, steps=3, plot=False, progbar=False)
        return np.concatenate([np.ravel(p["tau2"]), np.ravel(p["ll"])])
    raise KeyError(what)


@pytest.mark.skipif(not ON_R_PLATFORM, reason="R values were made on macOS arm64; compared there only")
@pytest.mark.parametrize("key", sorted(RV))
def test_empty_rho_readers_as_in_r(key):
    name = key.split(".")[0]
    what = key[len(name) + 1:]
    re_ = not what.endswith(".FALSE")
    what = what.replace(".TRUE", "").replace(".FALSE", "").rstrip(".")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        g = np.ravel(np.asarray(got(name, what, re_), float), order="F")
    ref = np.array(RV[key])
    assert g.shape == ref.shape
    assert np.array_equal(np.isnan(g), np.isnan(ref))
    ok = ~np.isnan(ref)
    assert np.all(np.abs(g[ok] - ref[ok]) <= RTOL * np.maximum(np.abs(ref[ok]), 1e-300)), (g, ref)


def test_profile_and_confint_of_rho_stop_as_in_r():
    f = fit("g1")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        with pytest.raises(Exception, match="Cannot set 'xlim' automatically. Please set this argument manually."):
            mf.profile(f, rho=1, steps=3, plot=False, progbar=False)
        with pytest.raises(Exception, match="Cannot set 'xlim' automatically. Please set this argument manually."):
            mf.profile(f, steps=3, plot=False, progbar=False)
        with pytest.raises(Exception, match="missing value where TRUE/FALSE needed"):
            mf.confint(f, rho=1)
        with pytest.raises(Exception, match="missing value where TRUE/FALSE needed"):
            mf.confint(f)


def test_dfbetas_without_reestimation_stops_as_in_r():
    # R: with the stored (empty) rho every refit fails, rbind() of the NA results is an n x 1 matrix and colnames<- stops
    f = fit("g1")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        with pytest.raises(Exception, match=r"length of 'dimnames' \[2\] not equal to array extent"):
            mf.dfbetas(f, cluster=st, reestimate=False)
