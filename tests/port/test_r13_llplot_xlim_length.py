"""llplot(xlim=) of length 3 stops in R's plot() with "invalid 'xlim' value" (R 4.6.0, metafor 5.3-4); of length 1 R stops in seq() with
"'to' must be a finite number"; of length 2 (either order) it completes.  The port completed for length 3."""
import matplotlib
matplotlib.use("Agg")
import numpy as np
import pytest

import metafor as mf

T = dict(ai=np.array([4, 6, 3, 62, 33, 180, 8.]), bi=np.array([119, 300, 228, 13536, 5036, 1361, 2537.]),
         ci=np.array([11, 29, 11, 248, 47, 372, 10.]), di=np.array([128, 274, 209, 12619, 5761, 1079, 619.]))


@pytest.mark.parametrize("xlim,msg", [([1.0, 2.0, 3.0], "invalid 'xlim' value"), ([1.0], "'to' must be a finite number")])
def test_llplot_bad_xlim_length(xlim, msg):
    with pytest.raises(ValueError) as e:
        mf.llplot(measure="OR", xlim=xlim, xvals=50, draw=False, **T)
    assert str(e.value) == msg


def test_llplot_xlim_two_either_order_completes():
    assert mf.llplot(measure="OR", xlim=[2.0, 1.0], xvals=50, draw=False, **T) is not None
