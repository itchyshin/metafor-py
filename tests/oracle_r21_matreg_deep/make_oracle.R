# Oracle for tests/test_r21_matreg_deep.py: matreg(nearpd=TRUE) on an ill-conditioned R[x,x], and Matrix::nearPD(corr=TRUE).
# Run: R_LIBS_SITE= R_LIBS=/Users/z3437171/metafor-work/Rlib-5.3-4 Rscript make_oracle.R
suppressMessages({library(metafor); library(jsonlite); library(Matrix)})
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
R <- matrix(c(1, 0.99, -0.99, 0.152869919477087,
              0.99, 1, 0.99, 0.0858593729809046,
              -0.99, 0.99, 1, 0.285653114564722,
              0.152869919477087, 0.0858593729809046, 0.285653114564722, 1), 4, byrow=TRUE)
nm <- c("y", "x1", "x2", "x3"); dimnames(R) <- list(nm, nm)
h <- function(v) sprintf("%a", as.vector(v))
Rxx <- R[2:4, 2:4]
np <- nearPD(Rxx, corr=TRUE)
set.seed(1); V <- crossprod(matrix(rnorm(36), 6)) / 600 + diag(0.001, 6)
fn <- suppressWarnings(suppressMessages(matreg(y=1, x=2:4, R=R, n=100, nearpd=TRUE)))
fv <- suppressWarnings(suppressMessages(matreg(y=1, x=2:4, R=R, V=V, nearpd=TRUE)))
out <- list(Rmat=h(R), V=h(V), nearpd_mat=h(as.matrix(np$mat)), nearpd_iter=np$iterations,
            n_beta=h(fn$tab$beta), n_se=h(fn$tab$se), n_vb=h(fn$vb), n_R2=h(fn$R2),
            v_beta=h(fv$tab$beta), v_vb=h(fv$vb), v_QM=h(fv$QM))
write_json(out, "oracle.json", auto_unbox=TRUE, pretty=TRUE)
