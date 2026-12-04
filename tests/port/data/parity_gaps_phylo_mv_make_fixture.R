library(ape); library(jsonlite)
set.seed(20261130)
nwk <- "(((((s1:0.001,s2:0.001):0.049,s3:0.05):0.45,(s4:0.002,s5:0.002):0.498):0.5,((s6:0.0005,s7:0.0005):0.4995,(s8:0.3,s9:0.3):0.2):0.5):0.0,s10:1.0);"
tr <- read.tree(text=nwk)
R <- vcv(tr, corr=TRUE)[paste0("s",1:10), paste0("s",1:10)]
cat("cond R:", kappa(R, exact=TRUE), " min eig:", min(eigen(R)$values), "\n")
## unbalanced: obs per species (s9 absent: R has a species the data never uses)
nper <- c(s1=4,s2=3,s3=1,s4=2,s5=1,s6=3,s7=2,s8=1,s9=0,s10=2)
species <- rep(names(nper), nper); k <- length(species)
vi <- round(runif(k, 0.02, 0.12), 4)
Lc <- t(chol(R)); 
sim <- function(s2u, s2o) { u <- as.vector(Lc %*% rnorm(10)) * sqrt(s2u); names(u) <- rownames(R)
  0.3 + u[species] + rnorm(k, 0, sqrt(s2o)) + rnorm(k, 0, sqrt(vi)) }
y0 <- round(sim(0, 0.03), 4)     # no phylogenetic signal: boundary
y1 <- round(sim(0.40, 0.03), 4)  # strong signal, near-singular R
phylo <- list(species=species, obs=seq_len(k), vi=vi, y0=y0, y1=y1, R=unname(R), Rnames=rownames(R))
## multivariate: 3 outcomes, unbalanced, strongly correlated true effects (rho .95)
ns <- 14; Sg <- matrix(.95,3,3); diag(Sg) <- 1; Sg <- Sg * outer(c(.30,.35,.25), c(.30,.35,.25))
Lm <- t(chol(Sg)); study <- c(); outc <- c(); yv <- c(); vv <- c()
for (s in 1:ns) { th <- as.vector(Lm %*% rnorm(3)) + c(.2,.4,.1)
  keep <- if (s %% 4 == 0) c(1,3) else if (s %% 5 == 0) 2 else 1:3
  v <- round(runif(3, .02, .10), 4)
  for (j in keep) { study <- c(study, s); outc <- c(outc, j); vv <- c(vv, v[j]); yv <- c(yv, round(th[j] + rnorm(1, 0, sqrt(v[j])), 4)) } }
mv <- list(study=study, outcome=paste0("o", outc), yi=yv, vi=vv)
write(toJSON(list(phylo=phylo, mv=mv, seed=20261130, note="simulated; seed 20261130; made by mkfix.R"), digits=NA, auto_unbox=TRUE, pretty=TRUE), "fixture.json")
