# Oracle for test_pyfix4.py in the folder above (metafor 5.3-4).
#   1. Default of 'add' in rma() / rma.uni(): 1/2, but 0 for AS, PHI, ZPHI, RTET, ZTET, IRSD, PAS, PFT, IRS and
#      IRFT unless the user gives 'add'.  Every 2x2 table, two-group rate, proportion and rate measure is run on
#      data with zero cells through escalc(), rma(), and (where they apply) rma.mh(), rma.peto() and rma.glmm(),
#      with 'add' not given, add=1/2 and add=0, and with to="only0", "all" and "if0all".
#   2. vif(sim=) with simulated design matrices whose refit fails: the proportions are means over the
#      refits that worked (mean(..., na.rm=TRUE)).
#   3. plot(profile(...)): the points are joined by lines (type="o").
# Run from this folder:  ORACLE_LIB=<R library holding metafor 5.3-4> Rscript make_pyfix4.R
# Writes pyfix4_add.json (part 1) and pyfix4.json (parts 2 and 3).  Takes about one minute.
.libPaths(c(Sys.getenv("ORACLE_LIB"), .libPaths()))
suppressMessages(library(metafor)); stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
suppressMessages(library(jsonlite))
vec <- function(v) lapply(as.list(unname(as.numeric(v))), function(z) if (is.nan(z)) "NaN" else if (is.na(z)) "NA" else if (z == Inf) "Inf" else if (z == -Inf) "-Inf" else z)
quiet <- function(expr) tryCatch(suppressWarnings(expr), error=function(e) list(error=conditionMessage(e)))

LI <- dat.li2007; EG <- dat.egger2001; NW <- dat.nielweise2007; N8 <- dat.nielweise2008
# two-group rates with zero counts: the first two studies of dat.nielweise2008 get an empty arm
N8z <- N8; N8z$x1i[1] <- 0; N8z$x2i[2] <- 0; N8z$x1i[5] <- 0; N8z$x2i[5] <- 0
D <- list(
  li = list(kind="tab", ai=LI$ai, n1i=LI$n1i, ci=LI$ci, n2i=LI$n2i),
  eg = list(kind="tab", ai=EG$ai, n1i=EG$n1i, ci=EG$ci, n2i=EG$n2i),
  nw = list(kind="tab", ai=NW$ai, n1i=NW$n1i, ci=NW$ci, n2i=NW$n2i),
  n8 = list(kind="rate2", x1i=N8z$x1i, t1i=N8z$t1i, x2i=N8z$x2i, t2i=N8z$t2i),
  pr = list(kind="prop", xi=c(NW$ai, 10, 25), ni=c(NW$n1i, 10, 25)),
  ir = list(kind="rate1", xi=N8z$x1i, ti=N8z$t1i))
for (n in names(D)) { d <- D[[n]]; cat(n, "k =", length(d[[2]]), "zero rows:",
  switch(d$kind, tab=sum(d$ai == 0 | d$ci == 0 | d$ai == d$n1i | d$ci == d$n2i), rate2=sum(d$x1i == 0 | d$x2i == 0),
         prop=sum(d$xi == 0 | d$xi == d$ni), rate1=sum(d$xi == 0)), "\n") }

MEAS <- list(
  tab   = c("RR","OR","PETO","RD","AS","PHI","ZPHI","YUQ","YUY","RTET","ZTET","PBIT","OR2D","OR2DN","OR2DL",
            "MPRD","MPRR","MPOR","MPORC","MPPETO"),
  rate2 = c("IRR","IRD","IRSD"),
  prop  = c("PR","PLN","PLO","PRZ","PAS","PFT"),
  rate1 = c("IR","IRLN","IRS","IRFT"))
VAR <- list(dflt=list(), half=list(add=1/2), zero=list(add=0), all=list(to="all"), if0all=list(to="if0all"),
            half_all=list(add=1/2, to="all"), tenth=list(add=0.1))
dargs <- function(d) d[setdiff(names(d), "kind")]

esc <- list(); uni <- list()
for (dn in names(D)) for (m in MEAS[[D[[dn]]$kind]]) for (vn in names(VAR)) {
  key <- paste(dn, m, vn, sep="|")
  a <- c(list(measure=m), dargs(D[[dn]]), VAR[[vn]])
  e <- quiet(do.call(escalc, a))
  esc[[key]] <- if (!is.null(e$error)) e else list(yi=vec(e$yi), vi=vec(e$vi))
  for (meth in c("DL", "EE")) {
    r <- quiet(do.call(rma, c(a, list(method=meth))))
    uni[[paste(key, meth, sep="|")]] <- if (!is.null(r$error)) r else
      list(add=r$add, to=r$to, k=r$k, yi=vec(r$yi), vi=vec(r$vi), beta=vec(r$beta), se=vec(r$se), tau2=vec(r$tau2), QE=vec(r$QE),
           not_na=as.list(unname(r$not.na)))
  }
}
cat("escalc cases", length(esc), "errors", sum(sapply(esc, function(z) !is.null(z$error))), "| rma cases", length(uni),
    "errors", sum(sapply(uni, function(z) !is.null(z$error))), "\n")

# rma.mh / rma.peto / rma.glmm: default and given add/to (two values: escalc() part, then the method itself)
V2 <- list(dflt=list(), half=list(add=1/2), zero=list(add=0), pair=list(add=c(1/2, 1/2), to=c("only0", "only0")),
           all=list(to="all"), pair_all=list(add=c(0.3, 0.1), to=c("all", "if0all")), nodrop=list(drop00=FALSE))
mh <- list()
for (dn in c("li", "eg", "nw", "n8")) for (m in if (D[[dn]]$kind == "tab") c("OR", "RR", "RD") else c("IRR", "IRD")) for (vn in names(V2)) {
  r <- quiet(do.call(rma.mh, c(list(measure=m), dargs(D[[dn]]), V2[[vn]])))
  mh[[paste(dn, m, vn, sep="|")]] <- if (!is.null(r$error)) r else
    list(add=vec(r$add), to=as.list(r$to), k=r$k, yi=vec(r$yi), vi=vec(r$vi), beta=vec(r$beta), se=vec(r$se), QE=vec(r$QE))
}
peto <- list()
for (dn in c("li", "eg", "nw")) for (vn in names(V2)) {
  r <- quiet(do.call(rma.peto, c(dargs(D[[dn]]), V2[[vn]])))
  peto[[paste(dn, vn, sep="|")]] <- if (!is.null(r$error)) r else
    list(add=vec(r$add), to=as.list(r$to), k=r$k, yi=vec(r$yi), vi=vec(r$vi), beta=vec(r$beta), se=vec(r$se), QE=vec(r$QE))
}
glmm <- list()
G <- list(list("nw", "OR", "UM.FS"), list("li", "OR", "UM.FS"), list("n8", "IRR", "UM.FS"), list("pr", "PLO", NULL), list("ir", "IRLN", NULL))
for (g in G) for (vn in c("dflt", "half", "zero", "all")) {
  a <- c(list(measure=g[[2]]), dargs(D[[g[[1]]]]), VAR[[vn]]); if (!is.null(g[[3]])) a$model <- g[[3]]
  r <- quiet(do.call(rma.glmm, a))
  glmm[[paste(g[[1]], g[[2]], vn, sep="|")]] <- if (!is.null(r$error)) r else
    list(add=r$add, to=r$to, k=r$k, yi=vec(r$yi), vi=vec(r$vi), beta=vec(r$beta), se=vec(r$se), tau2=vec(r$tau2))
}
cat("mh", length(mh), "peto", length(peto), "glmm", length(glmm), "errors",
    sum(sapply(c(mh, peto, glmm), function(z) !is.null(z$error))), "\n")

data <- lapply(D, function(d) lapply(dargs(d), vec))
write_json(list(data=data, kind=lapply(D, function(d) d$kind), esc=esc, uni=uni, mh=mh, peto=peto, glmm=glmm),
           "pyfix4_add.json", auto_unbox=TRUE, digits=NA, null="null")

## ---------------------------------------------------------------- 2. vif(sim=) with failed refits
# control=list(maxiter=) is passed on to every refit: with few Fisher scoring iterations some of the refits with
# permuted moderators do not converge (R: try-error, a row of NA in $sim)
B <- escalc(measure="RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg)
vifcase <- function(maxiter, sim, seed, ...) {
  r <- rma(yi, vi, mods = ~ ablat + year + alloc, data=B, control=list(maxiter=maxiter))
  v <- vif(r, sim=sim, seed=seed, progbar=FALSE, ...)
  cat("vif maxiter", maxiter, "failed refits", sum(is.na(v$sim[,1])), "of", sim, "prop", v$prop, "\n")
  list(maxiter=maxiter, sim=sim, seed=seed, vifs=vec(sapply(v$vif, function(z) z$vif)), prop=vec(v$prop),
       nfail=sum(is.na(v$sim[,1])), simmat=lapply(seq_len(ncol(v$sim)), function(j) vec(v$sim[,j])))
}
vifs <- list(m8=vifcase(8, 200, 11), m6=vifcase(6, 200, 11), m7=vifcase(7, 150, 4321),
             m6btt=c(vifcase(6, 120, 77, btt=list(2:3, 4:5)), list(btt=TRUE)))

## ---------------------------------------------------------------- 3. plot(profile(...)): points joined by lines
source("../fap_trace_lib.R"); E <- mk_env()
tplot <- E$plot
E$plot <- function(x, ...) if (!missing(x) && inherits(x, "profile.rma")) E$plot.profile.rma(x, ...) else tplot(x, ...)
prof <- list()
padd <- function(name, f) {
  E$.trace <- list(); pdf(NULL); suppressWarnings(f()); dev.off()
  pts <- Filter(function(r) r$fn == "points", E$.trace)
  prof[[name]] <<- lapply(pts, function(r) list(x=vec(r$args$x), y=vec(r$args$y), type=r$args$type, pch=r$args$pch))
  cat(sprintf("%-12s %d points() calls, type %s\n", name, length(pts), paste(sapply(pts, function(r) r$args$type), collapse=" ")))
}
rB  <- rma(yi, vi, data=B)
K2  <- dat.konstantopoulos2011[25:56,]
mvK <- rma.mv(yi, vi, random = ~ 1 | district/school, data=K2)
pB  <- profile(rB, plot=FALSE, progbar=FALSE, steps=9)
pK  <- profile(mvK, plot=FALSE, progbar=FALSE, steps=4)
padd("uni",       function() E$plot.profile.rma(pB))
padd("uni.cline", function() E$plot.profile.rma(pB, cline=TRUE, pch=21))
padd("mv",        function() E$plot.profile.rma(pK))

write_json(list(vif=vifs, profile=prof), "pyfix4.json", auto_unbox=TRUE, digits=NA, null="null")
