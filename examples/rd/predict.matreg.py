# Examples of R help page predict.matreg (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step, data
import numpy as np
from metafor import matreg
from metafor.tr_matreg_methods import predict_matreg  # not exported at top level

# mtcars (R datasets package): exported to $METADAT_CSV_DIR/mtcars.csv with write.csv(mtcars, row.names=FALSE)
_cols = ["mpg", "cyl", "disp", "hp", "drat", "wt", "qsec", "vs", "am", "gear", "carb"]
_mtd = data("mtcars")
mtcars = np.column_stack([_mtd[c] for c in _cols])

# the lm() fit and predict(lm, ..., interval="confidence") (R line 12) have no counterpart in the package.

### fit a regression model with lm() to the 'mtcars' dataset
### obtain a predicted value
### covariance matrix of the dataset
S = np.cov(mtcars, rowvar=False)
### fit the same regression model using matreg()
res = matreg("mpg ~ hp + wt + am", R=(S, _cols), cov=True, means=mtcars.mean(axis=0), n=mtcars.shape[0])

### obtain the same predicted value (named vector newmods=c(hp=120, wt=4.2, am=1))
### obtain the same predicted value
rec("L22", predict_matreg(res, newmods=[120, 4.2, 1], names=["hp", "wt", "am"]))
