"""col2rgb() takes every name of R's colors() (R 4.6.0: 657 names; table written by col2rgb(colors()) into data/r13_colors_R_4.6.0.txt).
The port knew 20 names, so plot_gosh(col = 'darkgreen') and similar stopped with 'unsupported colour'."""
import os

import pytest

from metafor.r_graphics_funs import col2rgb

HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = [ln.rsplit(" ", 3) for ln in open(os.path.join(HERE, "data", "r13_colors_R_4.6.0.txt")).read().splitlines()]


def test_every_r_colour_name_matches_r():
    bad = [(n, tuple(map(int, rest)), col2rgb(n)) for n, *rest in ROWS if tuple(col2rgb(n)) != tuple(map(int, rest))]
    assert not bad, bad[:5]


def test_darkgreen():
    assert tuple(col2rgb("darkgreen")) == (0, 100, 0)
