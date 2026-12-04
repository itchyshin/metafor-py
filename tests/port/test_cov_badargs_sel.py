# SPDX-License-Identifier: GPL-2.0-or-later
"""selmodel() argument validation, errors and warnings (every selection-model type, delta and tau2 bounds, optimiser controls) against what R 5.3-4 does with the same calls
(data/cov_badargs_sel.txt, data/cov_badargs_sel_R.json; see badargs_common.py).  Differences from R are in KNOWN (strict xfail)."""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import badargs_common as B  # noqa: E402
from metafor import rma_uni  # noqa: E402

CASES, NS, CODE = B.load("sel")
_bc = NS["bcg"]
NS["_extra"] = dict(
    resR=rma_uni(_bc["yi"], _bc["vi"], data=_bc, method="REML", slab=_bc["slab"]),
    resD=rma_uni(_bc["yi"], _bc["vi"], data=_bc, method="DL", slab=_bc["slab"]),
    resM=rma_uni(_bc["yi"], _bc["vi"], mods="~ ablat", data=_bc, method="REML", slab=_bc["slab"]),
)
KNOWN = {      # case name -> reason (the port differs from R; reported, not fixed)
    "sel.opt.hessian.bad": "control = list(hessianmethod = ...) is not a selmodel control: R warns 'unknown names in control', the port is silent",
    "sel.opt.nlminb.iter": "control = list(optcontrol = ...) is not a selmodel control: R warns 'unrecognized control element', the port is silent",
    "sel.opt.optim.fnscale": "control = list(optcontrol = ...) is not a selmodel control: R warns 'unknown names in control', the port is silent",
    "sel.opt.optim.lbfgsb": "optimizer = 'optim', optmethod = 'L-BFGS-B': R runs, the port raises NotImplementedInPort",
}
MSG_OK = {"sel.opt.bad", "sel.opt.optim.cg"}   # both raise (R: unknown optimizer list / optim CG not converged; the port: not available)   # both raise, wording differs   # cases where both raise but the wording differs


@pytest.mark.parametrize("name", sorted(set(CASES) - set(KNOWN)))
def test_sel_matches_r(name):
    B.check(name, CASES[name], CODE[name], NS, MSG_OK)


@pytest.mark.xfail(strict=True, reason="differs from R, see KNOWN")
@pytest.mark.parametrize("name", sorted(KNOWN))
def test_sel_known_divergence_from_r(name):
    B.check(name, CASES[name], CODE[name], NS)
