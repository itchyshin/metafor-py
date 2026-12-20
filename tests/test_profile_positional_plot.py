# SPDX-License-Identifier: GPL-2.0-only
import pytest

import metafor


def test_profile_plot_flag_accepts_positional_and_keyword_arguments():
    fit = metafor.rma_uni([-0.1, 0.2, 0.8, -0.2], [0.1, 0.2, 0.1, 0.15], method="DL")
    options = (None, None, 3, 0.001, False, "no", 1, None)

    by_keyword = metafor.profile(fit, *options, plot=True, draw=False)
    by_position = metafor.profile(fit, *options, True, draw=False)

    assert by_position["plot"]["trace"].to_json() == by_keyword["plot"]["trace"].to_json()
    assert "plot" not in metafor.profile(fit, *options, False)
    assert "plot" not in metafor.profile(fit, *options)
    with pytest.raises(TypeError, match="multiple values for argument 'plot'"):
        metafor.profile(fit, *options, True, plot=False)
