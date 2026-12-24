print(res0)
print(res_exp)
print(res_gau)
for name, fit in (("exponential", res_exp), ("Gaussian", res_gau), ("rational quadratic", res_rat), ("spherical", res_sph)):
    print(name, "logLik", round(float(mf.logLik(fit)), 4), "AIC", round(float(mf.AIC(fit)), 4))
print(pr)
