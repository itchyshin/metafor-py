# Expected values of test_chained_calls_meth_review_23dec.py: R 4.6, metafor 5.3-4, clubSandwich 0.6.1
# Rscript tests/test_chained_calls_meth_review_23dec_make.R > tests/test_chained_calls_meth_review_23dec.txt
suppressPackageStartupMessages(library(metafor))
txt <- function(v) if (is.null(v)) "NULL" else if (is.numeric(v)) ifelse(is.na(v), "NA", sprintf("%.15g", v)) else ifelse(is.na(v), "NA", as.character(v))
out <- function(key, v) cat(paste(c(key, txt(v)), collapse="\t"), "\n", sep="")
W <- character(0)
run <- function(expr) { W <<- character(0)
   withCallingHandlers(tryCatch(expr, error=function(e) conditionMessage(e)), warning=function(w) { W <<- c(W, conditionMessage(w)); invokeRestart("muffleWarning") }) }

b <- escalc("RR", ai=tpos, bi=tneg, ci=cpos, di=cneg, data=dat.bcg, slab=author)

### conv.2x2(), conv.fivenum(): an escalc data set stays one
e <- b; e$phi <- 0.1; e$a1 <- 20; e$a2 <- 25; e$N <- 50; e$lo <- 1; e$me <- 3; e$up <- 6
c2 <- conv.2x2(ri=phi, n1i=a1, n2i=a2, ni=N, data=e)
out("c22.class", class(c2)); out("c22.yi.attrs", sort(names(attributes(c2$yi)))); out("c22.ni", attributes(c2$yi)$ni)
c5 <- conv.fivenum(min=lo, median=me, max=up, n=N, data=e)
out("c5.class", class(c5)); out("c5.yi.attrs", sort(names(attributes(c5$yi)))); out("c5.ni", attributes(c5$yi)$ni)
out("c5.class.df", class(conv.fivenum(min=lo, median=me, max=up, n=N, data=as.data.frame(unclass(e)))))

### conv.delta(): ni of a yi vector
out("cd.ni", attributes(conv.delta(yi=b$yi, vi=b$vi, transf=exp, var.names=c("y","v"))$y)$ni)

### a bundled escalc data set given to escalc() again
g <- escalc("GEN", yi=yi, vi=vi, data=dat.raudenbush1985)
out("gen.ni", attributes(g$yi)$ni)
out("gen.regtest", run(regtest(rma(yi, vi, data=g), predictor="ni")$zval))
g <- escalc("OR", ai=c(1,2,3), bi=3:5, ci=1:3, di=5:7, data=dat.raudenbush1985[1:3,], var.names=c("a","b"))
out("gen2.ni", attributes(g$yi)$ni); out("gen2.measure", attributes(g$yi)$measure)

### leave1out() of trimfill() of a fit with 'subset' under na.exclude
tf <- trimfill(rma(yi, vi, data=b, subset=-c(2,4)), side="right")
for (na in c("na.omit","na.exclude","na.pass")) {
   options(na.action=na)
   l <- run(leave1out(tf))
   out(paste0("l1o.", na), l$estimate); out(paste0("l1o.slab.", na), l$slab); out(paste0("l1o.warn.", na), c(length(W), unique(W)))
}
options(na.action="na.omit")

### funnel() of the deleted residuals of an rma.mv fit when all are missing
s <- data.frame(yi=c(.1,.5), vi=c(.1,.2), x=c(0,1), id=1:2)
out("funnel.rstudent", { pdf(NULL); run(suppressWarnings(funnel(rma.mv(yi, vi, mods=~x, data=s), type="rstudent"))) })

### CR1p with as many clusters as coefficients: the covariance matrix is NaN
m <- rma(yi, vi, mods=~weeks, data=dat.raudenbush1985)
for (wt in c("chi-sq","Naive-Fp","HTZ")) {
   r <- run(robust(m, cluster=dat.raudenbush1985$tester, clubSandwich=TRUE, vcov="CR1p", wald_test=wt))
   out(paste0("cr1p.QM.", wt), r$QM); out(paste0("cr1p.warn.", wt), W); out(paste0("cr1p.anova.", wt), run(anova(r)))
}
r <- run(robust(m, cluster=dat.raudenbush1985$tester, clubSandwich=TRUE, vcov="CR1p", coef_test="naive-tp"))
invisible(run(anova(r, X=c(1,0)))); out("cr1p.X.warn", W)
