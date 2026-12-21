# SPDX-License-Identifier: MIT
# Adapted from NLopt v2.10.1 (src/api and src/util).
# Copyright (c) 2007-2014 Massachusetts Institute of Technology
#
# Permission is hereby granted, free of charge, to any person obtaining
# a copy of this software and associated documentation files (the
# "Software"), to deal in the Software without restriction, including
# without limitation the rights to use, copy, modify, merge, publish,
# distribute, sublicense, and/or sell copies of the Software, and to
# permit persons to whom the Software is furnished to do so, subject to
# the following conditions:
#
# The above copyright notice and this permission notice shall be
# included in all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
# EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF
# MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND
# NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE
# LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION
# OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION
# WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
#

"""Storage and stopping helpers for the pinned NLopt COBYLA translation."""

from math import copysign, fabs, inf as HUGE_VAL, isinf, isnan, sqrt as _sqrt
from time import monotonic

NLOPT_SUCCESS = 1
NLOPT_MINF_MAX_REACHED = 2
NLOPT_FTOL_REACHED = 3
NLOPT_XTOL_REACHED = 4
NLOPT_MAXEVAL_REACHED = 5
NLOPT_MAXTIME_REACHED = 6
NLOPT_ROUNDOFF_LIMITED = -4
NLOPT_FORCED_STOP = -5


class _Array:
    """A pointer-like view over storage shared by the Fortran-style work arrays."""

    def __init__(self, storage, offset=0):
        self.storage = storage
        self.offset = offset

    def advance(self, count):
        return _Array(self.storage, self.offset + count)

    def __getitem__(self, index):
        return self.storage[self.offset + index]

    def __setitem__(self, index, value):
        self.storage[self.offset + index] = value

    def __isub__(self, count):
        return self.advance(-count)


def lcg_urand(seed, a, b):
    seed[0] = (seed[0] * 1103515245 + 12345) & 0xFFFFFFFF
    return a + seed[0] * (b - a) / 0xFFFFFFFF


def nlopt_isinf(value):
    return isinf(value)


def nlopt_stop_forced(stop):
    return stop.force_stop is not None and stop.force_stop()


def nlopt_stop_evals(stop):
    return stop.maxeval > 0 and stop.nevals_p[0] >= stop.maxeval


def nlopt_stop_time(stop):
    return stop.maxtime > 0 and monotonic() - stop.start >= stop.maxtime


def nlopt_stop_ftol(stop, new, old):
    return not isinf(old) and (abs(new - old) < stop.ftol_abs
                               or abs(new - old) < stop.ftol_rel * (abs(new) + abs(old)) * 0.5
                               or (stop.ftol_rel > 0 and old == new))

def _div(num, den):
    if den != 0.0:
        return num / den
    if num == 0.0 or isnan(num):
        return float("nan")
    return copysign(HUGE_VAL, copysign(1.0, num) * copysign(1.0, den))


def sqrt(value):
    return float("nan") if value < 0.0 else _sqrt(value)
