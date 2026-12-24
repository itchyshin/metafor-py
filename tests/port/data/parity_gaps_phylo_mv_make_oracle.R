suppressMessages(library(metafor, lib.loc="~/metafor-work/Rlib-5.3-4")); library(jsonlite)
fx <- fromJSON("fixture.json", simplifyVector=TRUE)
P <- as.data.frame(fx$phylo[c("species","obs","vi","y0","y1")])
Rm <- as.matrix(fx$phylo$R); rownames(Rm) <- colnames(Rm) <- fx$phylo$Rnames
M <- as.data.frame(fx$mv); M$outcome <- factor(M$outcome)
ctl <- list(optimizer="nlminb", rel.tol=1e-10)
ex <- function(f, extra=list()) c(list(beta=as.vector(f$beta), se=f$se, sigma2=f$sigma2, tau2=f$tau2, rho=f$rho,
   ll=as.numeric(logLik(f)), QE=f$QE, k=f$k, s.nlevels=f$s.nlevels, conv=f$conv), extra)
out <- list()
for (nm in c("y0","y1")) {
  f <- rma.mv(P[[nm]], P$vi, random=list(~1|species, ~1|obs), R=list(species=Rm), data=P, control=ctl)
  out[[paste0("phylo-",nm)]] <- ex(f); print(nm); print(f$sigma2); print(f$se)
}
f <- rma.mv(P$y1, P$vi, random=list(~1|species, ~1|obs), R=list(species=Rm), data=P, method="ML", control=ctl)
out[["phylo-y1-ML"]] <- ex(f)
f <- rma.mv(yi, vi, mods=~outcome-1, random=~outcome|study, struct="UN", data=M, control=ctl)
out[["mv-UN"]] <- ex(f, list(G=f$G)); print(f$tau2); print(f$rho)
f <- rma.mv(yi, vi, mods=~outcome-1, random=~outcome|study, struct="HCS", data=M, control=ctl)
out[["mv-HCS"]] <- ex(f, list(G=f$G)); print(f$tau2); print(f$rho)
write(toJSON(out, digits=NA, auto_unbox=TRUE, pretty=TRUE, null="null"), "oracle.json")
