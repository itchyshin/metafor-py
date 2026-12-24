# R 5.3-4 oracle for vcalc(): retdat, rho forms (matrices with dimnames, lists), sparse, message texts.
# Simulated data only.  Run: Rscript make_vcalc_forms.R   (writes vcalc_forms.json next to this file)
.libPaths(c("~/metafor-work/Rlib-5.3-4", .libPaths()))
suppressMessages({library(metafor, lib.loc="~/metafor-work/Rlib-5.3-4"); library(jsonlite); library(Matrix)})
stopifnot(as.character(packageVersion("metafor")) == "5.3.4")
set.seed(42)
d <- data.frame(study = rep(1:3, c(4, 3, 4)),
                obs   = c(1,2,1,2, 1,2,3, 1,2,1,2),
                type  = c("a","a","b","b", "a","a","b", "a","a","b","b"),
                vi    = round(runif(11, 0.02, 0.1), 4),
                tm    = c(1,2,3,4, 1,2,3, 1,2,3,4),
                g1    = c(2,3,2,3, 2,3,2, 2,3,2,3),
                g2    = 1)
out <- list(data = as.list(d))
sv <- function(V) { V <- as.matrix(V); dimnames(V) <- NULL; unclass(V) }
cases <- list()
add <- function(id, expr, args) {
  r <- tryCatch({
    w <- NULL
    V <- withCallingHandlers(expr, warning = function(c) { w <<- c(w, conditionMessage(c)); invokeRestart("muffleWarning") })
    list(id = id, args = args, V = sv(V), warn = w)
  }, error = function(e) list(id = id, args = args, error = conditionMessage(e)))
  cases[[length(cases) + 1]] <<- r
}
Robs <- matrix(c(1,.5,.2, .5,1,.4, .2,.4,1), 3, 3, dimnames = list(c("1","2","3"), c("1","2","3")))
Rtyp <- matrix(c(1,.3,.3,1), 2, 2, dimnames = list(c("a","b"), c("a","b")))
Rtyp2 <- matrix(c(1,.3,.3,1), 2, 2, dimnames = list(c("b","a"), c("b","a")))
add("obs_matrix", vcalc(vi, study, obs=obs, rho=Robs, data=d), list(rho_obs = Robs))
add("type_matrix_perm", vcalc(vi, study, type=type, rho=Rtyp2, data=d), list(rho_type = Rtyp2))
add("obs_type_list_matrices", vcalc(vi, study, obs=obs, type=type, rho=list(Robs, Rtyp), data=d), list())
add("obs_type_list_mixed", vcalc(vi, study, obs=obs, type=type, rho=list(0.6, Rtyp), data=d), list())
add("obs_type_vec", vcalc(vi, study, obs=obs, type=type, rho=c(0.6, 0.2), data=d), list())
add("obs_list1", vcalc(vi, study, obs=obs, rho=list(Robs), data=d), list())
add("type_list1", vcalc(vi, study, type=type, rho=list(Rtyp), data=d), list())
add("time_phi", vcalc(vi, study, time1=tm, phi=0.7, data=d), list())
add("grp_time", vcalc(vi, study, grp1=g1, grp2=g2, time1=tm, time2=tm, phi=0.5, data=d), list())
add("subgroup", vcalc(vi, study, subgroup=type, obs=obs, rho=0.4, data=d), list())
add("nearpd", vcalc(vi, study, obs=obs, rho=matrix(c(1,.9,-.9,.9,1,.9,-.9,.9,1),3,3,dimnames=list(1:3,1:3)), nearpd=TRUE, data=d), list())
add("sparse_scalar", vcalc(vi, study, obs=obs, rho=0.5, sparse=TRUE, data=d), list())
add("sparse_class", { V <- vcalc(vi, study, obs=obs, rho=0.5, sparse=TRUE, data=d); stopifnot(inherits(V, "sparseMatrix")); V }, list())
# error messages
add("err_rho_nonsquare", vcalc(vi, study, obs=obs, rho=matrix(.5, 3, 2, dimnames=list(1:3, 1:2)), data=d), list())
add("err_rho_nodimnames", vcalc(vi, study, obs=obs, rho=matrix(.5, 3, 3), data=d), list())
add("err_rho_range", vcalc(vi, study, obs=obs, rho=matrix(1.5, 3, 3, dimnames=list(1:3, 1:3)), data=d), list())
add("err_rho_missing_obs", vcalc(vi, study, obs=obs, rho=matrix(.5, 2, 2, dimnames=list(1:2, 1:2)), data=d), list())
add("err_rho_missing_type", vcalc(vi, study, type=type, rho=matrix(.5, 1, 1, dimnames=list("a", "a")), data=d), list())
add("err_rho_both_matrix", vcalc(vi, study, obs=obs, type=type, rho=Robs, data=d), list())
add("err_rho_both_len3", vcalc(vi, study, obs=obs, type=type, rho=c(.1,.2,.3), data=d), list())
add("err_rho_both_list_len3", vcalc(vi, study, obs=obs, type=type, rho=list(.1,.2,.3), data=d), list())
add("err_rho_type_len2", vcalc(vi, study, type=type, rho=c(.1,.2), data=d), list())
add("err_rho_obs_len2", vcalc(vi, study, obs=obs, rho=c(.1,.2), data=d), list())
add("err_rho_type_list2", vcalc(vi, study, type=type, rho=list(.1,.2), data=d), list())
add("err_rho_obs_list2", vcalc(vi, study, obs=obs, rho=list(.1,.2), data=d), list())
add("err_type_norho", vcalc(vi, study, type=type, data=d), list())
add("err_obs_norho", vcalc(vi, study, obs=obs, data=d), list())
add("err_novi", vcalc(cluster=study, data=d), list())
add("err_nocluster", vcalc(vi, data=d), list())
add("err_k1", vcalc(0.1, 1), list())
add("err_phi_missing", vcalc(vi, study, time1=tm, data=d), list())
add("err_phi_range", vcalc(vi, study, time1=tm, phi=1.5, data=d), list())
add("err_time2_only", vcalc(vi, study, time2=tm, phi=.5, data=d), list())
add("err_time2_nogrp2", vcalc(vi, study, time1=tm, time2=tm, phi=.5, data=d), list())
add("err_grp2_only", vcalc(vi, study, grp2=g2, data=d), list())
add("err_w2_only", vcalc(vi, study, w2=g2, grp2=g2, grp1=g1, data=d), list())
add("err_w2_nogrp2", vcalc(vi, study, w1=g2, w2=g2, data=d), list())
add("err_rvars_nodata", vcalc(vi, study, rvars=c(a,b)), list())
add("err_cluster_len", vcalc(d$vi, d$study[1:5]), list())
add("err_obs_len", vcalc(d$vi, d$study, obs=1:3, rho=.5), list())
add("err_time1_nonnumeric", vcalc(vi, study, time1=type, phi=.5, data=d), list())
add("warn_extra_arg", vcalc(vi, study, data=d, foo=1), list())
add("warn_notpd", vcalc(vi, study, obs=obs, rho=matrix(c(1,.9,-.9,.9,1,.9,-.9,.9,1),3,3,dimnames=list(1:3,1:3)), data=d), list())
out$cases <- cases
# retdat
V <- vcalc(vi, study, obs=obs, type=type, rho=c(0.6, 0.2), data=d, retdat=TRUE)
out$retdat <- list(names = names(V), cols = lapply(as.list(V), function(z) if (is.character(z)) z else as.numeric(z)), classes = sapply(V, function(z) class(z)[1]))
V2 <- vcalc(vi, study, data=d, retdat=TRUE)
out$retdat_default <- list(names = names(V2), cols = lapply(as.list(V2), function(z) if (is.character(z)) z else as.numeric(z)), classes = sapply(V2, function(z) class(z)[1]))
V3 <- vcalc(vi, study, subgroup=type, obs=obs, rho=.4, data=d, retdat=TRUE)
out$retdat_subgroup <- list(names = names(V3), cluster = V3$cluster)
write(toJSON(out, auto_unbox = TRUE, digits = NA, na = "null", null = "null"), "vcalc_forms.json")
cat("ok", length(cases), "cases\n")
