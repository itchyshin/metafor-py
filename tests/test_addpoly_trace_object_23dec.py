"""addpoly(trace=) takes the object that forest() returns as well as its trace."""
import numpy as np
import pytest

mpl = pytest.importorskip("matplotlib")
mpl.use("Agg")

import metafor as mf  # noqa: E402


@pytest.mark.parametrize("call", [lambda fit, t: mf.addpoly(fit, row=-2, trace=t, draw=False),
                                  lambda fit, t: mf.addpoly(mf.predict(fit), rows=-2, trace=t, draw=False),
                                  lambda fit, t: mf.addpoly([-1.0], sei=[0.2], rows=-2, trace=t, draw=False)])
def test_plot_object_and_its_trace_give_the_same_calls(call):
    fit = mf.rma(np.array([-0.9, -1.6, -1.3, -1.4]), np.array([0.3, 0.2, 0.4, 0.02]))
    p, q = mf.forest(fit, draw=False), mf.forest(fit, draw=False)
    before = len(p["trace"])
    call(fit, p)
    call(fit, q["trace"])
    assert len(p["trace"]) == len(q["trace"]) > before
    assert [c["fn"] for c in p["trace"]] == [c["fn"] for c in q["trace"]]
