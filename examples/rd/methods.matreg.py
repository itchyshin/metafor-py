# Examples of R help page coef.matreg (topic methods.matreg, metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step, data
import numpy as np
from metafor import matreg, confint, getmfopt
from metafor.tr_matreg_methods import confint_matreg, summary_matreg  # not exported at top level

# mtcars (R datasets package): exported to $METADAT_CSV_DIR/mtcars.csv with write.csv(mtcars, row.names=FALSE)
_cols = ["mpg", "cyl", "disp", "hp", "drat", "wt", "qsec", "vs", "am", "gear", "carb"]
_mtd = data("mtcars")
mtcars = np.column_stack([_mtd[c] for c in _cols])

# lines 10-19 of the R example fit the same model with lm(); the package has no lm(), so nothing to translate there.

### fit a regression model with lm() to the 'mtcars' dataset
### covariance matrix of the dataset
S = np.cov(mtcars, rowvar=False)

### fit the same regression model using matreg()
res = matreg("mpg ~ hp + wt + am", R=(S, _cols), cov=True, means=mtcars.mean(axis=0), n=mtcars.shape[0])
rec("L27", summary_matreg(res))
rec("L28", res.coef())
rec("L29", res.vcov())
rec("L30", np.sqrt(np.diag(res.vcov())))   # se(res)
rec("L31", res.sigma())
rec("L32", confint_matreg(res))
rec("L33", res.logLik())
rec("L34", res.AIC())
rec("L35", res.BIC())
