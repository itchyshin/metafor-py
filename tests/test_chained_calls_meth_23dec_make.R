# Oracle of tests/test_chained_calls_meth_23dec.py: live R metafor 5.3-4 (clubSandwich, emmeans, metadat).
# Rscript test_chained_calls_meth_23dec_make.R > test_chained_calls_meth_23dec.txt
# One line per result: key, then the values, separated by tabs.
pdf(NULL)
suppressPackageStartupMessages({library(metafor); library(emmeans)})
out <- function(key, ...) {
   v <- unlist(list(...), use.names=FALSE)
   if (is.factor(v)) v <- as.character(v)
   if (is.numeric(v)) v <- ifelse(is.na(v), "NA", sprintf("%.17g", v))
   if (is.logical(v)) v <- ifelse(is.na(v), "NA", as.character(v))
   cat(key, v, sep="\t"); cat("\n")
}
W <- character(0)
run <- function(expr) {      # value or "ERROR: ..."; the warnings go to W
   W <<- character(0)
   withCallingHandlers(tryCatch(expr, error=function(e) paste("ERROR:", conditionMessage(e))),
      warning=function(w) { W <<- c(W, conditionMessage(w)); invokeRestart("muffleWarning") })
}
at <- function(x) sort(names(attributes(x)))

d <- dat.bcg
es <- escalc("RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=d, slab=author)

### attributes of yi after chained data steps
out("slab.summary", rma(yi, vi, data=summary(es))$slab)
out("slab.rows", rma(yi, vi, data=es[3:8,])$slab)
rb <- rbind(es[1:3,], es[4:6,]); out("slab.rbind", rma(yi, vi, data=rb)$slab)
out("slab.vector", rma(es$yi, es$vi)$slab)
sm <- summary(es); out("slab.vector.summary", rma(sm$yi, sm$vi)$slab)
out("slab.subset", rma(yi, vi, data=summary(es), subset=2:5)$slab)
e2 <- es; e2$yi <- as.numeric(e2$yi); out("slab.plain", rma(yi, vi, data=e2)$slab)
out("slab.formula", rma(yi ~ ablat, vi, data=es)$slab)
r <- rma(yi ~ ablat, vi, data=es); out("measure.formula", r$measure); out("ni.formula", length(r$ni))
r <- rma.mv(yi ~ ablat, vi, data=es, random=~1|trial); out("mv.formula", r$measure, r$slab[1], length(r$ni))
out("mv.slab.summary", rma.mv(yi, vi, data=summary(es), random=~1|trial)$slab)
r <- rma.mv(es$yi, es$vi, random=~1|trial, data=es); out("mv.vector", r$measure, r$slab[1:2], r$ni[1:3])
out("mv.slab.plain", rma.mv(yi, vi, data=e2, random=~1|trial)$slab)

e <- escalc("RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=d, slab=author, var.names=c("y1","v1"))
e <- escalc("OR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=e, var.names=c("y2","v2"), slab=paste("s", 1:13))
r <- rma(y1, v1, data=e); out("two.y1", r$measure, r$slab[1:2], r$ni[1:2])
r <- rma(y2, v2, data=e); out("two.y2", r$measure, r$slab[1:2], r$ni[1:2])
r <- rma.mv(y1, v1, data=e, random=~1|trial); out("two.mv.y1", r$measure, r$slab[1:2], r$ni[1:2])
out("two.attrs", at(e$y1), attr(e$y1, "measure"))
out("two.print", capture.output(print(e[1:2, c("trial","y1","v1","y2","v2")])))
es3 <- es[1:4,]; es4 <- escalc("GEN", yi=yi, vi=vi, data=es, var.names=c("ya","va"))
out("gen.attrs", at(es4$ya), attr(es4$ya, "measure"), at(es4$yi), attr(es4$yi, "measure"))

### conv.wald / conv.delta
d2 <- data.frame(or=c(.5,.8,1.2), lb=c(.3,.5,.7), ub=c(.83,1.28,2.06), n=c(100,200,300))
cw <- conv.wald(out=or, ci.lb=lb, ci.ub=ub, n=n, data=d2, transf=log)
s <- summary(cw); out("cw.class", class(cw)); out("cw.names", names(s)); out("cw.sei", s$sei); out("cw.zi", s$zi); out("cw.pval", s$pval)
out("cw.print", capture.output(print(cw))); out("cw.dim", length(cw), nrow(cw))
r <- rma(yi, vi, data=cw[2:3,]); out("cw.rows", r$measure, r$ni, r$beta)
out("cw.rbind", dim(rbind(cw, cw)))
s <- summary(conv.wald(out=or, ci.lb=lb, ci.ub=ub, n=n, data=d2, transf=log, append=FALSE)); out("cw.noappend", names(s)); out("cw.noappend.sei", s$sei)
s <- summary(conv.wald(out=c(.1,.2), ci.lb=c(0,.1), ci.ub=c(.2,.3))); out("cw.nodata", names(s)); out("cw.nodata.sei", s$sei)

pr <- escalc("PR", xi=xi, ni=ni, data=dat.pritz1997, slab=authors)
cd <- conv.delta(yi=yi, vi=vi, data=pr, transf=transf.logit)
out("cd.attrs", at(cd$yi), attr(cd$yi, "measure")); out("cd.ni", attr(cd$yi, "ni"))
r <- rma(yi, vi, data=cd); out("cd.regtest", regtest(r, predictor="ni")$zval); out("cd.slab", r$slab)
out("cd.slab.vector", rma(cd$yi, cd$vi)$slab)
out("cd.input", at(pr$yi), attr(pr$yi, "measure"))
for (rp in c("ifna","all")) { x <- conv.delta(yi=yi, vi=vi, data=pr, transf=transf.logit, replace=rp); out(paste0("cd.replace.", rp), at(x$yi), attr(x$yi,"measure"), x$yi[1:3]) }
x <- conv.delta(yi=yi, vi=vi, data=pr, transf=transf.logit, replace=TRUE); out("cd.replace.TRUE", at(x$yi), x$yi[1:3])
cd2 <- conv.delta(yi=yi, vi=vi, data=pr, transf=transf.logit, var.names=c("yi.t","vi.t"))
s <- summary(cd2); out("cd2.sei", s$sei); out("cd2.zi", s$zi); out("cd2.names", names(s)); out("cd2.yinames", attr(cd2, "yi.names"))
out("cd2.attrs", at(cd2$yi.t), at(cd2$yi), attr(cd2$yi, "measure"))
r <- rma(yi.t, vi.t, data=cd2); out("cd2.slab", r$slab[1:2], r$measure)
r <- rma(yi, vi, data=cd2); out("cd2.old", r$slab[1:2], r$measure, r$ni[1:3])
eo <- escalc("OR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=d, slab=author)
eo$or <- exp(eo$yi)*1.1; eo$lb <- eo$or*.5; eo$ub <- eo$or*2; eo$yi[2:3] <- NA; eo$vi[2:3] <- NA
w <- conv.wald(out=or, ci.lb=lb, ci.ub=ub, data=eo, transf=log)
r <- rma(yi, vi, data=w); out("cwe.fit", r$measure, r$slab[1:3]); out("cwe.ni", r$ni); out("cwe.yi", w$yi); out("cwe.regtest", regtest(r, predictor="ni")$zval)
w <- conv.wald(out=or, ci.lb=lb, ci.ub=ub, data=eo, transf=log, var.names=c("lnor","vlnor")); out("cwe.sei", summary(w)$sei)
er <- es[c(5,2,9),]; out("cd.rownames", rownames(conv.delta(yi=yi, vi=vi, data=er, transf=exp)))

### contrmat of an escalc object, rma.mv with a yi vector
dat <- dat.senn2013[c("study","ni","treatment","mi","sdi")]
w <- to.wide(dat, study="study", grp="treatment", ref="placebo", grpvars=c("ni","mi","sdi"))
w <- escalc("MD", m1i=mi.1, sd1i=sdi.1, n1i=ni.1, m2i=mi.2, sd2i=sdi.2, n2i=ni.2, data=w)
cm <- contrmat(w, grp1="treatment.1", grp2="treatment.2"); out("cm.dim", dim(cm)); out("cm.names", names(cm)); out("cm.last", cm[[ncol(cm)]], cm$metformin)
V <- vcalc(vi, cluster=study, grp1=treatment.1, grp2=treatment.2, w1=ni.1, w2=ni.2, data=w)
r <- rma.mv(w$yi, V, random=~comp|study, rho=0.5, data=w); out("net.mv", r$measure, r$ni[1:4]); out("net.beta", r$beta)

L <- to.long("MD", m1i=m1i, sd1i=sd1i, n1i=n1i, m2i=m2i, sd2i=sd2i, n2i=n2i, data=dat.normand1999)
x <- escalc("MN", mi=mean, sdi=sd, ni=n, data=L); out("dup.names", names(x)); out("dup.study1", as.character(x$study.1)[1:4])
r <- rma.mv(yi, vi, mods=~I(year-1990), random=~1|district/school, data=dat.konstantopoulos2011)
out("addx.names", names(as.data.frame(predict(r, addx=TRUE)))); r <- rma(yi, vi, mods=~I(year-1990)+factor(district), data=dat.konstantopoulos2011)
out("addx.uni", names(as.data.frame(predict(r, addx=TRUE)))[7:9])

### emmeans weights
em <- function(key, x) { x <- as.data.frame(x); n <- names(x); f <- if ("response" %in% n) "response" else "emmean"; out(key, x[[f]], x$SE, x[[ncol(x)-1]], x[[ncol(x)]]) }
r1 <- rma(yi, vi, mods=~alloc, data=es); g1 <- emmprep(r1)
es$half <- ifelse(es$trial <= 5, "a", "b"); r2 <- rma(yi, vi, mods=~alloc+half, data=es); g2 <- emmprep(r2)
es$cc <- c("a","b","b","a","a","b","b","a","a","a","a","b","b"); r3 <- rma(yi, vi, mods=~alloc+half+cc, data=es); g3 <- emmprep(r3)
for (wt in c("equal","proportional","outer","cells","flat")) {
   em(paste0("emm.1.", wt), emmeans(g1, ~1, weights=wt)); em(paste0("emm.2.", wt), emmeans(g2, ~1, weights=wt))
   em(paste0("emm.2h.", wt), emmeans(g2, ~half, weights=wt)); em(paste0("emm.3h.", wt), emmeans(g3, ~half, weights=wt)); em(paste0("emm.3c.", wt), emmeans(g3, ~cc, weights=wt))
   em(paste0("emm.3hc.", wt), emmeans(g3, ~half*cc, weights=wt))
}
out("emm.print", capture.output(print(emmeans(g2, ~half, weights="proportional"))))
out("emm.vec", {x <- as.data.frame(emmeans(g1, ~1, weights=c(1,2,3))); c(x$emmean, x$SE)})
out("emm.bad", run(emmeans(g1, ~1, weights="foo")))
ra <- rma(yi, vi, mods=~alloc+ablat, data=es); em("emm.a", emmeans(emmprep(ra), ~1, weights="proportional"))
em("emm.resp", emmeans(emmprep(r1), ~1, weights="proportional", type="response"))

### trimfill
fsel <- rma(yi, vi, data=es, subset=-c(4,9)); tf <- trimfill(fsel); out("tf.k0", tf$k0)
f <- funnel(tf); out("tf.x", f$x); out("tf.y", f$y); out("tf.fslab", f$slab); out("tf.fill", f$fill)
b <- rma(yi, vi, data=dat.bcg <- transform(d, yi=es$yi, vi=es$vi), subset=-c(4,9))
d5 <- data.frame(yi=as.numeric(es$yi), vi=as.numeric(es$vi)); ts <- trimfill(rma(yi, vi, data=d5, subset=-c(4,9)))
f <- funnel(ts); out("ts.fslab", f$slab)
x <- run(cumul(ts)); out("ts.cumul", if (is.character(x)) x else "returns")
f <- run(leave1out(ts)); out("ts.l1o", if (is.character(f)) f else c(length(f$estimate), sum(is.na(f$estimate)), length(f$slab)))
out("ts.subset", is.null(ts$subset), length(ts$not.na), ts$k.all, ts$k.f)
out("ts.weights", weights(ts)); out("ts.rstud", rstudent(ts)$z); out("ts.qq", qqnorm(ts)$x)
d5n <- d5; d5n$yi[3] <- NA
options(na.action="na.exclude")
f <- funnel(trimfill(rma(yi, vi, data=d5n))); out("tn.fill", f$fill); out("tn.n", length(f$x)); out("tn.x", f$x); out("tn.slab", f$slab)
options(na.action="na.omit")
f <- funnel(trimfill(rma(yi, vi, data=d5n))); out("tn.omit.fill", f$fill)

tfa <- trimfill(rma(yi, vi, data=es)); u <- update(tfa, method="ML"); out("up.ml", u$k, u$tau2, u$beta, u$se); out("up.class", class(u)); out("up.slab", u$slab)
u <- update(tfa, test="knha"); out("up.knha", u$k, u$tau2, u$se)
u <- update(trimfill(rma(yi, vi, data=d5n)), method="DL"); out("up.k00", u$k, u$tau2)
u <- update(tfa); out("up.same", u$k, u$tau2)

### funnel
k24 <- dat.konstantopoulos2011[1:24,]; k24$yearNA <- replace(k24$year, 10, NA)
m <- rma.mv(yi, vi, mods=~yearNA, random=~1|district/school, data=k24)
for (na in c("na.omit","na.exclude")) { options(na.action=na); f <- funnel(m); out(paste0("fm.x.", na), f$x); out(paste0("fm.y.", na), f$y); out(paste0("fm.slab.", na), f$slab) }
options(na.action="na.omit")
f <- funnel(m, slab=paste0("L", 1:24)); out("fm.userslab", f$slab)
f <- funnel(rma.mv(yi, vi, mods=~yearNA, random=~1|district/school, data=k24, subset=-1)); out("fm.sub.x", f$x); out("fm.sub.slab", f$slab)
grp <- c(1,1,2,2,3,3,4,4,5,5,6,6,6)
f <- funnel(robust(rma(yi, vi, data=es), cluster=grp)); out("fr.x", f$x); out("fr.y", f$y); out("fr.slab", f$slab)
f <- funnel(robust(rma(yi, vi, data=es), cluster=grp, clubSandwich=TRUE)); out("frc.x", f$x)
ko <- dat.konstantopoulos2011; mk <- rma.mv(yi, vi, random=~1|district/school, data=ko); f <- funnel(robust(mk, cluster=district)); out("frm.x", f$x); out("frm.y", f$y)
out("fr.mods", run(funnel(robust(rma(yi, vi, mods=~ablat, data=es), cluster=grp))))
out("frm.mods", run(funnel(robust(rma.mv(yi, vi, mods=~year, random=~1|district/school, data=ko), cluster=district))))
f <- funnel(robust(rma(yi, vi, data=es), cluster=grp), addtau2=TRUE, yaxis="wi"); out("fr.wi", f$y)

### confint, rstandard
ci <- run(confint(rma.mv(yi, vi, mods=~year, random=~1|district/school, data=k24), sigma2=1)); out("ci.random", t(ci$random)); out("ci.warn", W)
x <- run(rstandard(rma(yi, vi, data=es, subset=6))); out("rs.k1", x$resid, x$se, x$z); out("rs.warn", length(W))
out("rt.k1", run(rstudent(rma(yi, vi, data=es, subset=6))))

### clubSandwich
fit <- function(key, r) { out(key, r$beta, r$se, r$ddf, r$QM, r$QMdf, r$QMp) }
r1 <- robust(mk, cluster=district); r2 <- robust(mk, cluster=district, clubSandwich=TRUE)
fit("cs.fresh", r2); fit("cs.after", robust(r1, cluster=district, clubSandwich=TRUE)); fit("cs.aftercs", robust(r2, cluster=district, clubSandwich=TRUE))
my <- rma.mv(yi, vi, mods=~year, random=~1|district/school, data=ko, test="t")
fit("cs.y", robust(robust(my, cluster=district), cluster=district, clubSandwich=TRUE)); fit("cs.ycs", robust(robust(my, cluster=district, clubSandwich=TRUE), cluster=district, clubSandwich=TRUE))
ml <- rma.mv(yi, vi, mods=~deltype+year, random=~1|study/esid, data=dat.assink2016, method="ML")
fit("cs.ml", robust(robust(ml, cluster=study), cluster=study, clubSandwich=TRUE))
bk <- dat.berkey1998; Vb <- vcalc(vi=1, cluster=author, rvars=c(v1i, v2i), data=bk)
mb <- rma.mv(yi, Vb, mods=~outcome-1, random=~outcome|trial, struct="UN", data=bk)
fit("cs.berkey", robust(robust(mb, cluster=trial), cluster=trial, clubSandwich=TRUE))
mw <- rma.mv(yi, vi, W=1/vi, random=~1|district/school, data=ko); fit("cs.W", robust(robust(mw, cluster=district), cluster=district, clubSandwich=TRUE))
u1 <- rma(yi, vi, data=es); g5 <- rep(1:5, length.out=13)
a <- robust(u1, cluster=grp); fit("cs.uni", robust(a, cluster=grp, clubSandwich=TRUE))
ra <- robust(my, cluster=district, clubSandwich=TRUE)
a <- anova(robust(robust(my, cluster=district), cluster=district, clubSandwich=TRUE), X=c(0,1)); out("cs.anova", a$Xb, a$se, a$zval, a$pval)
p <- predict(robust(robust(my, cluster=district), cluster=district, clubSandwich=TRUE), newmods=1990); out("cs.predict", p$pred, p$se, p$ci.lb, p$ci.ub)

rcs <- robust(u1, cluster=g5, clubSandwich=TRUE)
a <- run(anova(rcs, X=1, rhs=-0.5)); out("c02", a$Xb, a$zval, a$pval, a$QM); out("c02.warn", W)
out("c03", run(selmodel(robust(u1, cluster=g5), type="beta")))
out("c04", run(predict(robust(u1, cluster=g5, clubSandwich=TRUE, coef_test="saddlepoint"))))
rw <- rma(yi, vi, mods=~weeks, data=dat.raudenbush1985)
x <- run(robust(rw, cluster=tester, clubSandwich=TRUE, vcov="CR1p")); fit("c05", x); out("c05.warn", W)

z1 <- robust(u1, cluster=g5, clubSandwich=TRUE, coef_test="z", wald_test="chi-sq"); fit("z.fit", z1); out("z.print", capture.output(print(z1)))
out("z.summary", capture.output(print(summary(z1)))); out("z.anova.print", capture.output(print(anova(z1)))); a <- anova(z1); out("z.anova", a$QM, a$QMdf, a$QMp)
z2 <- robust(mk, cluster=district, clubSandwich=TRUE, coef_test="z", wald_test="chi-sq"); out("zm.print", capture.output(print(z2))); a <- anova(z2); out("zm.anova", a$QM, a$QMdf, a$QMp); out("zm.anova.print", capture.output(print(a)))
z3 <- robust(my, cluster=district, clubSandwich=TRUE, wald_test="EDT"); fit("edt.fit", z3); out("edt.print", capture.output(print(z3)))
z5 <- robust(mb, cluster=trial, clubSandwich=TRUE, coef_test="z", wald_test="chi-sq"); a <- anova(z5); out("zb.anova", a$QM, a$QMdf, a$QMp)
a <- anova(z5, X=c(1,-1)); out("zb.X", a$Xb, a$se, a$zval, a$pval, a$QM, a$QMdf, a$QMp); out("zb.X.print", capture.output(print(a)))
a <- anova(z1, X=1); out("z.X", a$Xb, a$se, a$zval, a$pval, a$QM, a$QMdf, a$QMp); out("z.X.print", capture.output(print(a)))
x <- run(robust(rw, cluster=tester, clubSandwich=TRUE, coef_test="naive-tp", wald_test="Naive-Fp")); fit("c20", x); out("c20.warn", W)
a <- run(anova(x)); out("c20.anova.warn", W); a <- run(predict(x)); out("c20.predict.warn", W)
x <- run(robust(my, cluster=district, clubSandwich=TRUE, wald_test="Naive-Fp", coef_test="naive-tp")); out("c20b.warn", length(W))

### selmodel labels, wording
b0 <- rma(yi, vi, mods=~feedback, data=dat.bangertdrowns2004); s <- selmodel(b0, type="beta")
out("sl.resid", names(residuals(s))); out("sl.fitted", names(fitted(s))); out("sl.k", s$k, s$k.f, s$k.all); out("sl.slab", s$slab)
s <- selmodel(update(b0, method="ML"), type="beta"); out("sl.ml", names(residuals(s))); out("sl.ml.k", s$k, s$k.f)
dl <- escalc("RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=d, slab=author); dl$abNA <- replace(dl$ablat, 3, NA)
s <- selmodel(rma(yi, vi, mods=~abNA, data=dl), type="halfnorm"); out("sl.named", names(residuals(s))); out("sl.named.k", s$k.f)
s <- selmodel(rma(yi, vi, data=es, subset=-c(4,9)), type="halfnorm"); out("sl.sub", names(residuals(s))); out("sl.sub.weights", is.null(s$subset))
options(na.action="na.exclude"); s <- selmodel(b0, type="beta"); out("sl.excl", names(fitted(s))); options(na.action="na.omit")
ls <- rma(yi, vi, scale=~ablat, data=es)
for (nm in c("rstudent","rstandard","hatvalues","cooks.distance","influence","dffits","dfbetas","leave1out","cumul","trimfill")) out(paste0("w.ls.", nm), run({ do.call(nm, list(ls)); "returns" }))
out("w.ls.resid", run({ residuals(ls, type="rstudent"); "returns" })); out("w.ls.resid2", run({ residuals(ls, type="rstandard"); "returns" }))
rr <- robust(u1, cluster=grp)
for (nm in c("rstudent","rstandard","trimfill","influence","leave1out","cumul","dfbetas")) out(paste0("w.rob.", nm), run({ do.call(nm, list(rr)); "returns" }))
for (ty in c("rstudent","rstandard")) { out(paste0("w.rob.resid.", ty), run({ residuals(rr, type=ty); "returns" })) }
sel <- selmodel(u1, type="beta")
for (nm in c("rstudent","rstandard","hatvalues","trimfill","influence","leave1out","cumul")) out(paste0("w.sel.", nm), run({ do.call(nm, list(sel)); "returns" }))
for (ty in c("rstudent","rstandard")) { out(paste0("w.sel.resid.", ty), run({ residuals(sel, type=ty); "returns" })) }
rmr <- robust(mk, cluster=district)
for (ty in c("rstudent","rstandard")) { out(paste0("w.robmv.resid.", ty), run({ residuals(rmr, type=ty); "returns" })) }

### vectors that carry the attributes of escalc
y <- es$yi; v <- es$vi
f <- funnel(y, v); out("va.funnel", f$slab); f <- funnel(y, v, yaxis="ni"); out("va.funnel.ni", f$y)
out("va.regtest", regtest(y, v, predictor="ni")$zval)
out("ts.funnel.slab", run(funnel(ts, slab=1:14))); out("ts.robust", run(robust(ts, cluster=1:14)))
tl <- run(leave1out(ts, cluster=rep(1:7, 2))); out("ts.l1o.cluster", if (is.character(tl)) tl else c(length(tl$estimate), sum(is.na(tl$estimate))))

### names of the columns of X with one term
nx <- function(r, ...) names(as.data.frame(predict(r, addx=TRUE, ...)))
out("addx.one", nx(rma(yi, vi, data=es))); out("addx.one.mv", nx(rma.mv(yi, vi, random=~1|trial, data=es)))
out("addx.year", nx(rma(yi, vi, mods=~0+year, data=es))); out("addx.ls", nx(rma(yi, vi, scale=~1, data=es), addz=TRUE))

### clubSandwich on robust.rma: W that is not block-diagonal in the cluster of the call
ko$big <- ifelse(ko$district < 100, 1, ko$district)
mg <- rma.mv(yi, vi, random=~1|district/school, data=ko)
fit("cs.big", robust(robust(mg, cluster=big), cluster=big, clubSandwich=TRUE))

### weights in pairs, test, contrast
ps <- function(key, x) { x <- as.data.frame(x); out(key, x$estimate, x$SE) }
ps("emm.pairs", pairs(emmeans(g2, ~half, weights="proportional"))); ps("emm.contrast", contrast(emmeans(g3, ~cc, weights="cells"), "eff"))
x <- test(emmeans(g2, ~half, weights="outer")); out("emm.test", x$emmean, x$SE)
ps("emm.regrid", pairs(regrid(emmeans(g2, ~half, weights="proportional"))))
