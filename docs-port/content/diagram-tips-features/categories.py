# Category assignment for R metafor exported functions and generics (hand-made, own judgement).
CATS = [
 ("data", "Data and effect sizes"),
 ("models", "Models"),
 ("inference", "Inference and tests"),
 ("diagnostics", "Diagnostics"),
 ("bias", "Publication bias"),
 ("plots", "Plots"),
 ("utils", "Utilities"),
]
def _s(x): return x.split()
ASSIGN = {}
for c, names in {
 "data": "escalc conv.2x2 conv.delta conv.fivenum conv.wald replmiss to.long to.table to.wide vcalc rcalc blsplit bldiag vec2mat contrmat pairmat cmicalc aggregate",
 "models": "rma rma.uni rma.mh rma.peto rma.glmm rma.mv matreg deltamethod ranef blup coef vcov formula model.matrix update simulate fitted residuals weights sigma nobs df.residual",
 "inference": "permutest robust hc fitstats anova confint predict logLik AIC BIC deviance summary emmprep",
 "diagnostics": "leave1out cumul gosh hettest vif influence cooks.distance dfbetas hatvalues rstandard rstudent profile",
 "bias": "regtest ranktest trimfill fsn tes selmodel",
 "plots": "forest funnel labbe radial regplot baujat addpoly llplot plot qqnorm points",
 "utils": "fmtp fmtp2 fmtt fmtx dfround getmfopt setmfopt se reporter metafor.news print head tail as.data.frame as.matrix cbind rbind",
}.items():
    for n in names.split(): ASSIGN[n] = c
def category(name):
    if name.startswith("transf."): return "utils"
    return ASSIGN.get(name)
