# SPDX-License-Identifier: GPL-3.0-or-later
"""metafor-estmeansd: optional add-on for the metafor Python package.

Translation of the estimators qe.mean.sd(), bc.mean.sd() and mln.mean.sd() of the R package estmeansd (version
1.0.1, Sean McGrath and co-authors; GPL >= 3).  metafor's ``conv_fivenum(method="qe" | "bc" | "mln")`` imports this
package when it is installed.  Licence: GPL-3.0-or-later (see LICENSE and NOTICE).
"""

from ._estmeansd import EstmeansdError, bc_mean_sd, mln_mean_sd, qe_mean_sd

__all__ = ["qe_mean_sd", "bc_mean_sd", "mln_mean_sd", "EstmeansdError"]
