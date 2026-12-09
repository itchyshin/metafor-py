"""R's match.arg() error in a UTF-8 locale quotes the choices with curly double quotes: 'arg' should be one of “no”, “snow”, “multicore”
(oracle: planning/w5 py-w2-plot-data-legacy out-r.json, gosh/err/parallel and plotgosh/*/err-het; R 4.6.0, metafor 5.3-4)."""
import numpy as np
import pytest

import metafor as mf

U = dict(yi=np.array([.1, .3, .2, .5, .4]), vi=np.array([.04, .05, .04, .06, .05]))


def test_gosh_parallel_message_matches_r():
    u = mf.rma(method="DL", **U)
    with pytest.raises(ValueError) as e:
        mf.gosh(u, parallel="foo", progbar=False)
    assert str(e.value) == "'arg' should be one of “no”, “snow”, “multicore”"


def test_plot_gosh_het_message_matches_r():
    u = mf.rma(method="DL", **U)
    g = mf.gosh(u, progbar=False)
    with pytest.raises(ValueError) as e:
        mf.plot_gosh(g, het="foo", draw=False)
    assert str(e.value) == ("'arg' should be one of “QE”, “I2”, “I^2”, “H2”, “H^2”, "
                            "“tau2”, “tau^2”, “tau”")
