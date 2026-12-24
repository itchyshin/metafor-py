# Simulated data with the same structure as the three cases in Williams et al. (2026), "Meta-analysis with the glmmTMB R package",
# Research Synthesis Methods, doi 10.1017/rsm.2026.10128.  No row of dat.assink2016, dat.colditz1994 or the leaf-trait data is used.
# Run:  Rscript paper_equalto_make_fixture.R   (writes paper_equalto_fixture.json; seed 20261130)
suppressMessages({library(jsonlite); library(ape)})
set.seed(20261130)

# (1) assink-like: 17 studies, 100 effects, effects nested in studies, unequal cluster sizes
ns <- c(3,4,5,6,6,7,7,8,8,6,6,6,6,6,6,5,5); stopifnot(length(ns) == 17, sum(ns) == 100)
study <- rep(seq_along(ns), ns); id <- seq_along(study)
vi <- round(runif(100, 0.02, 0.15), 4)
yi <- round(0.35 + rnorm(17, 0, 0.40)[study] + rnorm(100, 0, 0.30) + rnorm(100, 0, sqrt(vi)), 4)
A <- list(study = study, id = id, yi = yi, vi = vi)

# (2) BCG-like bivariate long data: 13 studies x 2 groups (vaccinated, control), correlated study effects
G <- c("vacc", "ctrl"); k <- 13
Sg <- matrix(c(0.30, 0.8 * sqrt(0.30 * 0.45), 0.8 * sqrt(0.30 * 0.45), 0.45), 2)
u <- matrix(rnorm(2 * k), k) %*% chol(Sg)
vb <- round(runif(2 * k, 0.05, 0.4), 4)
Bt <- data.frame(study = rep(1:k, each = 2), group = rep(G, k))
Bt$vi <- vb
Bt$yi <- round(rep(c(-1.0, 0.6), k) + as.vector(t(u)) + rnorm(2 * k, 0, sqrt(vb)), 4)
B <- as.list(Bt)

# (3) phylogeny-like: 24 species, 5 random terms (experiment, ACC, species, phylo, id) with Nfixing moderator
sp <- paste0("sp", 1:24); tr <- rcoal(24, tip.label = sp); tr$edge.length <- tr$edge.length / max(node.depth.edgelength(tr))
Rm <- vcv(tr, corr = TRUE)[sp, sp]
nobs <- 72; spi <- sample(sp, nobs, replace = TRUE)
acc <- sample(paste0("a", 1:9), nobs, replace = TRUE)
exper <- sample(paste0("e", 1:14), nobs, replace = TRUE)
Nf <- ifelse(rep(sp, length.out = 24) %in% sample(sp, 12), "yes", "no")[match(spi, sp)]
uphy <- as.vector(t(chol(0.5 * Rm)) %*% rnorm(24)); names(uphy) <- sp
usp <- setNames(rnorm(24, 0, 0.25), sp); uacc <- setNames(rnorm(9, 0, 0.2), paste0("a", 1:9)); uexp <- setNames(rnorm(14, 0, 0.3), paste0("e", 1:14))
vp <- round(runif(nobs, 0.03, 0.2), 4)
yp <- round(ifelse(Nf == "yes", 0.4, 0.1) + uphy[spi] + usp[spi] + uacc[acc] + uexp[exper] + rnorm(nobs, 0, 0.35) + rnorm(nobs, 0, sqrt(vp)), 4)
P <- list(yi = yp, vi = vp, species = spi, phylo = spi, ACC = acc, experiment = exper, Nfixing = Nf, id = seq_len(nobs),
          Rnames = sp, R = unname(as.list(as.data.frame(t(Rm)))))
P$R <- lapply(seq_len(24), function(i) as.numeric(Rm[i, ]))
write(toJSON(list(assink = A, bcg = B, phylo = P), digits = NA, auto_unbox = TRUE, pretty = TRUE), "paper_equalto_fixture.json")
