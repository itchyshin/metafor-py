# SPDX-License-Identifier: GPL-2.0-or-later
# Supplemental escalc() oracle: a systematic option sweep over every measure of R metafor 5.3-4.
#
# The W1 oracle (planning/w1/oracle-escalc.json) already exercises all 90 measure codes. This file adds a
# grid that W1 does not guarantee cell by cell, on fresh simulated inputs:
#   (a) every measure x every vtype code (14) x correct = TRUE/FALSE   (errors are recorded too)
#   (b) a per-study vtype vector cycling through the vtypes R accepted in (a), when there are >= 2
#   (c) every count-based measure x add {0, 0.5, 1} x to {only0, all, if0all, none} x drop00 {FALSE, TRUE}
#   (d) MPORM with pi instead of ri
# Inputs are simulated (set.seed below) and include zero cells, a double-zero table, boundary
# proportions and one missing value per family.
#
# Run (from the repository root):
#   Rscript tests/port/oracle_escalc_more/gen_oracle.R
# Writes tests/port/oracle_escalc_more/oracle_escalc_more.json

.libPaths(c("/Users/z3437171/metafor-work/Rlib-5.3-4", .libPaths()))
suppressPackageStartupMessages(library(metafor))
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
library(jsonlite)

set.seed(20261128)
k <- 8

### simulated inputs, one list per input family ------------------------------------------------------------

n1 <- sample(20:60, k, replace=TRUE); n2 <- sample(20:60, k, replace=TRUE)
ai <- rbinom(k, n1, 0.3); ci <- rbinom(k, n2, 0.2)
ai[3] <- 0                              # one zero cell
ai[4] <- 0; ci[4] <- 0                  # double-zero table
ci[6] <- n2[6]                          # di = 0
bi <- n1 - ai; di <- n2 - ci
ci[7] <- NA                             # one missing value
tab <- list(ai=ai, bi=bi, ci=ci, di=di)

t1 <- round(runif(k, 50, 400), 1); t2 <- round(runif(k, 50, 400), 1)
x1 <- rpois(k, t1 * 0.05); x2 <- rpois(k, t2 * 0.03)
x1[3] <- 0; x1[4] <- 0; x2[4] <- 0; t2[7] <- NA
pt <- list(x1i=x1, x2i=x2, t1i=t1, t2i=t2)

m1 <- round(rnorm(k, 12, 2), 3); m2 <- round(rnorm(k, 10, 2), 3)
s1 <- round(runif(k, 1.5, 4), 3); s2 <- round(runif(k, 1.5, 4), 3)
m1[7] <- NA
cont <- list(m1i=m1, m2i=m2, sd1i=s1, sd2i=s2, n1i=n1, n2i=n2)
pomp2 <- c(cont, list(mini=rep(0, k), maxi=rep(25, k)))

cles <- list(ai=round(c(runif(7, 0.3, 0.85), NA), 4), n1i=n1, n2i=n2)

rr <- round(runif(k, -0.6, 0.8), 3); nn <- c(5, 6, sample(10:150, k-2, replace=TRUE)); rr[8] <- NA
corr <- list(ri=rr, ni=nn)

pc <- list(ri=round(runif(k, -0.4, 0.6), 3), mi=sample(1:4, k, replace=TRUE), ni=sample(30:200, k, replace=TRUE))
pc$ri[5] <- NA
spc <- c(pc, list(r2i=round(runif(k, 0.4, 0.7), 3)))

r2 <- list(r2i=round(runif(k, 0.05, 0.6), 3), mi=sample(1:5, k, replace=TRUE), ni=sample(30:200, k, replace=TRUE))
r2$r2i[6] <- NA

np <- sample(15:80, k, replace=TRUE); xp <- rbinom(k, np, 0.25)
xp[2] <- 0; xp[5] <- np[5]; np[8] <- NA
prop <- list(xi=xp, ni=np)

ti <- round(runif(k, 20, 300), 1); xi <- rpois(k, ti * 0.04); xi[2] <- 0; ti[8] <- NA
irate <- list(xi=xi, ti=ti)

mn <- list(mi=round(runif(k, 5, 20), 3), sdi=round(runif(k, 1, 5), 3), ni=sample(10:90, k, replace=TRUE))
mn$sdi[4] <- NA
pompmn <- c(mn, list(mini=rep(0, k), maxi=rep(30, k)))
sdln <- list(sdi=mn$sdi, ni=mn$ni)

nc <- sample(10:80, k, replace=TRUE)
chg <- list(m1i=round(rnorm(k, 14, 2), 3), m2i=round(rnorm(k, 11, 2), 3), sd1i=round(runif(k, 2, 5), 3),
            sd2i=round(runif(k, 2, 5), 3), ni=nc, ri=round(runif(k, 0.2, 0.8), 3))
chg$ri[3] <- NA
pompmc <- c(chg, list(mini=rep(0, k), maxi=rep(30, k)))
smcr <- chg[c("m1i","m2i","sd1i","ni","ri")]
vrc <- chg[c("sd1i","sd2i","ni","ri")]

alpha <- list(ai=round(runif(k, 0.55, 0.92), 3), mi=sample(3:20, k, replace=TRUE), ni=sample(40:400, k, replace=TRUE))
alpha$ai[6] <- NA

nh <- sample(60:300, k, replace=TRUE); pa <- runif(k, 0.2, 0.6)
reh_ai <- rbinom(k, nh, pa^2); reh_ci <- rbinom(k, nh - reh_ai, 0.5); reh_bi <- nh - reh_ai - reh_ci
reh_bi[5] <- NA
reh <- list(ai=reh_ai, bi=reh_bi, ci=reh_ci)

mporm_ri <- c(tab, list(ri=round(runif(k, 0.1, 0.7), 3)))
mporm_pi <- c(tab, list(pi=round(runif(k, 0.05, 0.4), 3)))

### measure -> input family ---------------------------------------------------------------------------------

fam <- list()
for (m in c("RR","OR","PETO","RD","AS","PHI","ZPHI","YUQ","YUY","RTET","ZTET","PBIT","OR2D","OR2DN","OR2DL",
            "MPRD","MPRR","MPOR","MPORC","MPPETO")) fam[[m]] <- tab
fam[["MPORM"]] <- mporm_ri
for (m in c("IRR","IRD","IRSD")) fam[[m]] <- pt
for (m in c("MD","SMD","SMDH","SMD1H","ROM","CVR","RPB","ZPB","RBIS","ZBIS","D2OR","D2ORN","D2ORL","CLESN","AUCN"))
   fam[[m]] <- cont
fam[["POMPMD"]] <- pomp2
fam[["SMD1"]] <- cont[c("m1i","m2i","sd2i","n1i","n2i")]
fam[["VR"]] <- cont[c("sd1i","sd2i","n1i","n2i")]
for (m in c("CLES","AUC")) fam[[m]] <- cles
for (m in c("COR","UCOR","ZCOR")) fam[[m]] <- corr
for (m in c("PCOR","ZPCOR")) fam[[m]] <- pc
for (m in c("SPCOR","ZSPCOR")) fam[[m]] <- spc
for (m in c("R2","ZR2","R2F","ZR2F")) fam[[m]] <- r2
for (m in c("PR","PLN","PLO","PRZ","PAS","PFT")) fam[[m]] <- prop
for (m in c("IR","IRLN","IRS","IRFT")) fam[[m]] <- irate
for (m in c("MN","SMN","MNLN","CVLN")) fam[[m]] <- mn
fam[["POMPMN"]] <- pompmn
fam[["SDLN"]] <- sdln
for (m in c("MC","SMCC","SMCRH","SMCRP","SMCRPH","CLESCN","AUCCN","ROMC","CVRC")) fam[[m]] <- chg
fam[["POMPMC"]] <- pompmc
fam[["SMCR"]] <- smcr
fam[["VRC"]] <- vrc
for (m in c("ARAW","AHW","ABT")) fam[[m]] <- alpha
fam[["REH"]] <- reh

count_measures <- c("RR","OR","PETO","RD","AS","PHI","ZPHI","YUQ","YUY","RTET","ZTET","PBIT","OR2D","OR2DN","OR2DL",
                    "MPRD","MPRR","MPOR","MPORC","MPPETO","MPORM","IRR","IRD","IRSD",
                    "PR","PLN","PLO","PRZ","PAS","PFT","IR","IRLN","IRS","IRFT")

vtypes <- c("UB","LS","LS2","LS3","HO","ST","CS","AV","AV2","AVHO","H0","H0a","H0b","MAX")

### run one case --------------------------------------------------------------------------------------------

cases <- list()
run <- function(id, measure, args, opts) {
   res <- tryCatch(
      withCallingHandlers(do.call(escalc, c(list(measure=measure), args, opts)),
                          warning=function(w) invokeRestart("muffleWarning")),
      error=function(e) e)
   case <- list(id=id, measure=measure, args=args, opts=opts)
   if (inherits(res, "error")) {
      case$error <- conditionMessage(res)
   } else {
      case$yi <- as.numeric(res$yi)
      case$vi <- as.numeric(res$vi)
   }
   cases[[length(cases) + 1]] <<- case
   !inherits(res, "error")
}

for (m in names(fam)) {
   ok <- character(0)
   for (vt in vtypes) {
      for (cr in c(TRUE, FALSE)) {
         if (run(sprintf("%s-vt%s-cor%s", m, vt, cr), m, fam[[m]], list(vtype=vt, correct=cr)) && cr)
            ok <- c(ok, vt)
      }
   }
   if (length(ok) >= 2) {
      vv <- rep(ok, length.out=k)
      run(sprintf("%s-vtvec", m), m, fam[[m]], list(vtype=vv))
   }
   if (m %in% count_measures) {
      for (ad in c(0, 0.5, 1)) for (to in c("only0","all","if0all","none")) for (d0 in c(FALSE, TRUE))
         run(sprintf("%s-add%s-%s-d0%s", m, ad, to, d0), m, fam[[m]], list(add=ad, to=to, drop00=d0))
   }
}
for (vt in c("LS","AV","H0"))
   run(sprintf("MPORM-pi-vt%s", vt), "MPORM", mporm_pi, list(vtype=vt))
for (ad in c(0, 0.5)) for (to in c("only0","all")) for (d0 in c(FALSE, TRUE))
   run(sprintf("MPORM-pi-add%s-%s-d0%s", ad, to, d0), "MPORM", mporm_pi, list(add=ad, to=to, drop00=d0))

meta <- list(R=R.version.string, metafor=as.character(packageVersion("metafor")), seed=20261128, k=k,
             note="Supplemental escalc option sweep; NA is null; error = R condition message (warnings muffled).")
out <- "tests/port/oracle_escalc_more/oracle_escalc_more.json"
writeLines(toJSON(list(meta=meta, cases=cases), auto_unbox=TRUE, digits=NA, na="null", null="null"), out)
nerr <- sum(vapply(cases, function(x) !is.null(x$error), logical(1)))
cat(sprintf("%d cases (%d R errors) written to %s\n", length(cases), nerr, out))
