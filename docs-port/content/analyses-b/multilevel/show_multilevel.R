# Three-level model: schools nested in districts (56 studies, 11 districts)
library(metafor)

dat <- dat.konstantopoulos2011
dat$yearc <- dat$year - 1976   # study year, centred at 1976

# Baseline: ordinary random-effects model that ignores the districts
uni_reml <- rma(yi, vi, data = dat)

# Three-level model: random intercepts for districts and for schools within districts
mv_reml <- rma.mv(yi, vi, random = ~ 1 | district/school, data = dat)
mv_ml   <- rma.mv(yi, vi, random = ~ 1 | district/school, data = dat, method = "ML")

# Add the study year as a moderator
mv_reml_year <- rma.mv(yi, vi, mods = ~ yearc, random = ~ 1 | district/school, data = dat)

mv_reml
mv_reml$sigma2   # variance between districts, then between schools within districts
