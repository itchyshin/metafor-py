# Three-level model: schools nested in districts (56 studies, 11 districts)
using Metafor

dat = load_dataset("dat.konstantopoulos2011")
dat.yearc = dat.year .- 1976   # study year, centred at 1976
yi, vi = dat.yi, dat.vi

# Baseline: ordinary random-effects model that ignores the districts
uni_reml = rma_uni(yi, vi; data = dat)

# Three-level model: random intercepts for districts and for schools within districts
mv_reml = rma_mv(yi, vi; random = "~ 1 | district/school", data = dat)
mv_ml = rma_mv(yi, vi; random = "~ 1 | district/school", data = dat, method = "ML")

# Add the study year as a moderator
mv_reml_year = rma_mv(yi, vi; mods = "~ yearc", random = "~ 1 | district/school", data = dat)

println(mv_reml.beta, " ", mv_reml.se)
println(mv_reml.sigma2)   # variance between districts, then between schools within districts
