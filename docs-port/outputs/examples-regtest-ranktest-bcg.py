from metafor import load_dataset, escalc, rma_uni, regtest, ranktest

bcg = load_dataset("dat.bcg")
dat = escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg)
ctl = dict(threshold=1e-12, maxiter=1000)
res = rma_uni(dat["yi"], dat["vi"], method="REML", control=ctl)

rt = regtest(res)                      # model="rma", predictor="sei" (defaults)
rl = regtest(res, model="lm")          # classical Egger regression test
rk = ranktest(res)                     # Begg and Mazumdar rank correlation test
rn = ranktest(dat["yi"], dat["vi"], exact=False)

print("regtest, model = rma:", rt.zval, rt.pval, rt.est, rt.ci_lb, rt.ci_ub)
print("regtest, model = lm:", rl.zval, rl.pval, rl.dfs, rl.est, rl.ci_lb, rl.ci_ub)
print("ranktest:", rk.tau, rk.pval)
print("ranktest, exact = False:", rn.tau, rn.pval)