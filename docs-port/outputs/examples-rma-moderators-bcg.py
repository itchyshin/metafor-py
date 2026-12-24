from metafor import load_dataset, escalc, rma, anova, predict

bcg = load_dataset("dat.bcg")
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg)
res = rma(yi="yi", vi="vi", mods="~ ablat + year", data=dat, method="REML")
print(res)
print(anova(res, btt=2))
print(predict(res, newmods=[30, 1950]))