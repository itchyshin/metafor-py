# Multivariate model with a given sampling covariance matrix (5 trials, 2 outcomes each)
using Metafor

dat = load_dataset("dat.berkey1998")
yi = dat.yi

# V: one 2 x 2 block per trial (variances and covariance of AL and PD), zeros between trials
blocks = [Matrix{Float64}(hcat(dat.v1i[dat.trial .== t], dat.v2i[dat.trial .== t])) for t in unique(dat.trial)]
V = bldiag(blocks...)

fit(mods, st, method; V = V) =
    rma_mv(yi, V; mods = mods, random = "~ outcome | trial", struct_ = st, data = dat, method = method)

# One coefficient per outcome; each outcome gets its own random effect, and the two may correlate
un_ml = fit("~ 0 + outcome", "UN", "ML")
un_reml = fit("~ 0 + outcome", "UN", "REML")

# Compound symmetry: the two between-trial variances are forced to be equal
cs_ml = fit("~ 0 + outcome", "CS", "ML")
lrt = anova(un_ml, cs_ml)   # likelihood-ratio test of equal variances

# A separate year slope for each outcome (year centred at 1983)
dat.yearc_AL = (dat.year .- 1983) .* (dat.outcome .== "AL")
dat.yearc_PD = (dat.year .- 1983) .* (dat.outcome .== "PD")
un_ml_year = fit("~ 0 + outcome + yearc_AL + yearc_PD", "UN", "ML")

# V built from the variances alone, assuming a within-trial correlation of 0.5
V2 = vcalc(dat.vi; cluster = dat.trial, obs = dat.outcome, rho = 0.5)
un_ml_vcalc = fit("~ 0 + outcome", "UN", "ML"; V = V2)

println(un_ml.beta, " ", lrt.LRT, " ", lrt.pval)
