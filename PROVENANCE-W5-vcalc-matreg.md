# PROVENANCE, W5: vcalc (extended) and matreg (new), Python

Ground truth: real R metafor 5.3.4, oracles `planning/w5/oracle-w5-vcalc.json` (32 cases) and `oracle-w5-matreg.json` (23 cases),
generators `make-w5-vcalc.R`, `make-w5-matreg.R`.

## vcalc (src/metafor_port/vcalc.py)
Added to the S3 pilot: matrix and list forms of `rho` (a tuple `(matrix, labels)` stands for an R matrix with dimnames; a list
holds two such elements), `nearpd=True` (`_nearpd_corr`, a port of Matrix::nearPD(corr=TRUE): Higham alternating projections with
Dykstra's correction, eigenvalue floor; code written from the algorithm, not copied from the Matrix package), and `sparse=True`
(accepted; the values equal R's, the return type is a dense ndarray, not a sparse matrix).
Result: 32 of 32 oracle cases match R at rtol 1e-10 (24 matrices, 8 error cases, where R and the port both raise). Includes R's
quirk that `vcalc(vi, cluster)` with no `obs`/`type` makes all effects of a cluster perfectly correlated (R: rho = list(0, 0)
gives a 1 x 1 matrix of ones), and that `w1` given without `grp2` is accepted.

## matreg (src/metafor_port/w5_matreg.py, new)
Ported from matreg.r and methods.matreg.r: n branch (t tests, F test, ML and REML fit statistics), V branch (z tests, QM),
`cov`, `means`, `ztor`, `nearpd`, `level`, y/x by index, name (pmatch) or formula, coef/vcov/sigma/logLik/AIC/BIC.
Result: 23 of 23 oracle cases match R at rtol 1e-10 (16 fits, 7 error cases). R's NaN with warnings for a non positive
definite R (cases cor-nearpd, cor-bad-nonpd) is reproduced. NOT ported, NOT VERIFIED: print/summary text, confint.matreg, predict.matreg.
The nearpd branch of matreg itself is not exercised by the oracle (R's Cholesky succeeded in both nearpd cases).
