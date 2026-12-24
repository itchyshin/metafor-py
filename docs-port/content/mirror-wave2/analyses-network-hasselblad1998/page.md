# Network meta-analysis from arm-level counts: smoking cessation

## Description

Many networks of trials report counts: how many people in each arm had the event. This page starts from such arm-level data and shows two ways to fit the same network meta-analysis with `rma.mv`.
The *arm-based* route keeps one row per arm, models the log odds of each arm, and gives every trial its own fixed intercept, so that only differences within trials inform the treatment effects.
The *contrast-based* route first turns each trial into log odds ratios against a reference arm (the route of the page "Network meta-analysis from contrasts: glucose-lowering drugs", whose helper code is reused here).
With REML estimation the two routes are the same model, and the page checks that they give the same numbers.

The data are `dat.hasselblad1998` from the metadat companion packages: 24 trials (50 arms, two trials with three arms) of four smoking cessation strategies:
no contact, self-help, individual counselling and group counselling. The outcome is the number of participants who had stopped smoking at follow-up.
Everything is run in R metafor 5.3-4, metafor for Python and metafor for Julia.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Load the arm-level counts (columns `study`, `trt`, `xi`, `ni`) and compute the log odds of quitting and its sampling variance for every arm with `escalc` (measure `"PLO"`).
2. Arm-based model: `rma.mv` with a fixed intercept per trial, three treatment indicators (no contact is the reference) and a random effect for each arm within a trial with correlation 1/2.
3. Contrast-based model: reshape with `to.wide`, take differences of log odds, build `V` with `bldiag` (two contrasts of a three-arm trial share the reference arm and covary by its variance), add contrast columns with `contrmat`, fit with `rma.mv`.
4. Turn the three basic parameters into odds ratios for all six pairs with `predict` and `transf = exp`.
5. Check consistency with the design model, without and with heterogeneity.
6. Go back from the contrast table to group rows with `to.long`.
7. Draw the network.

### R

```r
# Network meta-analysis from arm-level counts: 4 smoking cessation strategies, 24 trials, outcome = number who quit
library(metafor)

arms <- dat.hasselblad1998[c("study", "trt", "xi", "ni")]   # one row per trial arm: quitters xi out of ni
arms <- escalc(measure = "PLO", xi = xi, ni = ni, data = arms)   # log odds of quitting per arm (adds 1/2 to an arm with 0 events)

# Route 1, arm-based: a fixed intercept for every trial, treatment effects against no contact,
# and a random effect per arm with correlation 1/2 within a trial
arms$sid <- sprintf("s%02d", arms$study)
others <- c("self_help", "ind_counseling", "grp_counseling")
for (t in others) arms[[t]] <- as.numeric(arms$trt == t)
res_arm <- rma.mv(yi, vi, mods = ~ 0 + sid + self_help + ind_counseling + grp_counseling,
                  random = ~ trt | study, rho = 1/2, data = arms)
tail(coef(summary(res_arm)), 3)

# Route 2, contrast-based: one row per contrast against the reference arm of the trial (no contact when present)
dat <- to.wide(arms[c("study", "trt", "xi", "ni", "yi", "vi")], study = "study", grp = "trt", ref = "no_contact",
               grpvars = c("xi", "ni", "yi", "vi"))
dat$lor  <- dat$yi.1 - dat$yi.2      # log odds ratio
dat$vlor <- dat$vi.1 + dat$vi.2      # its sampling variance

# Sampling covariance matrix: contrasts of a multi-arm trial share the reference arm and covary by its variance
block <- function(s) {
  b <- matrix(s$vi.2[1], nrow(s), nrow(s))
  diag(b) <- s$vlor
  b
}
V <- bldiag(lapply(split(dat, factor(dat$study, levels = unique(dat$study))), block))   # one block per trial, in row order

# Contrast columns (+1 first treatment, -1 second), no contact last, then the consistency model
dat  <- contrmat(dat, grp1 = "trt.1", grp2 = "trt.2", last = "no_contact")
trts <- setdiff(colnames(dat)[(ncol(dat) - 3):ncol(dat)], "no_contact")
cons <- reformulate(c("0", trts))
res  <- rma.mv(lor, V, mods = cons, random = ~ comp | study, rho = 1/2, data = dat)
res

# League table as odds ratios: all 6 pairwise comparisons
all_trts <- c(trts, "no_contact")
pairs <- t(combn(all_trts, 2))
L <- t(apply(pairs, 1, function(p) (trts == p[1]) - (trts == p[2])))
league <- predict(res, newmods = L, transf = exp)
data.frame(first = pairs[, 1], second = pairs[, 2], OR = league$pred, ci.lb = league$ci.lb, ci.ub = league$ci.ub)

# Inconsistency: design model (one parameter per design and contrast) against the consistency model
dat$dpar <- paste(dat$design, dat$comp, sep = ":")
fe_cons <- rma.mv(lor, V, mods = cons, data = dat, method = "ML")
fe_des  <- rma.mv(lor, V, mods = ~ 0 + dpar, data = dat, method = "ML")
q_split <- anova(fe_des, fe_cons)                    # common-effect version: LRT equals Q(total) - Q(within designs)
re_cons <- rma.mv(lor, V, mods = cons, random = ~ comp | study, rho = 1/2, data = dat, method = "ML")
re_des  <- rma.mv(lor, V, mods = ~ 0 + dpar, random = ~ comp | study, rho = 1/2, data = dat, method = "ML")
lrt_inc <- anova(re_des, re_cons)                    # random-effects version
q_split
lrt_inc

# Back to one row per group: to.long() rebuilds group rows from the contrast table (useful when data arrive as 2x2 tables)
long <- to.long(measure = "OR", ai = xi.1, n1i = ni.1, ci = xi.2, n2i = ni.2, data = dat[c("study", "comp", "xi.1", "ni.1", "xi.2", "ni.2")])
head(long, 4)

# Figure: the network (line width = number of trials making that comparison, point size = number of arms)
edges <- as.data.frame(table(first = dat$trt.1, second = dat$trt.2), stringsAsFactors = FALSE)
edges <- edges[edges$Freq > 0, ]
ang <- 2 * pi * (seq_along(all_trts) - 1) / length(all_trts) + pi / 4
pos <- cbind(x = cos(ang), y = sin(ang)); rownames(pos) <- all_trts
png("network_R.png", width = 1200, height = 1100, res = 200)
par(mar = c(1, 1, 1, 1))
plot(pos, type = "n", xlim = c(-1.6, 1.6), ylim = c(-1.4, 1.4), axes = FALSE, xlab = "", ylab = "", asp = 1)
segments(pos[edges$first, "x"], pos[edges$first, "y"], pos[edges$second, "x"], pos[edges$second, "y"], lwd = edges$Freq, col = "grey50")
points(pos, pch = 21, bg = "steelblue", cex = sqrt(as.numeric(table(arms$trt)[all_trts])))
text(pos[, "x"] * 1.25, pos[, "y"] * 1.22, all_trts)
dev.off()
```

### Python

```python
# Network meta-analysis from arm-level counts: 4 smoking cessation strategies, 24 trials, outcome = number who quit
from itertools import combinations
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metafor as mf

arms = mf.load_dataset("dat.hasselblad1998")[["study", "trt", "xi", "ni"]]   # one row per trial arm: quitters xi out of ni
es = mf.escalc(measure="PLO", xi=arms["xi"], ni=arms["ni"])                  # log odds of quitting per arm (adds 1/2 to an arm with 0 events)
arms = arms.assign(yi=np.asarray(es["yi"]), vi=np.asarray(es["vi"]))

# Route 1, arm-based: a fixed intercept for every trial, treatment effects against no contact,
# and a random effect per arm with correlation 1/2 within a trial
others = ["self_help", "ind_counseling", "grp_counseling"]
arms = arms.assign(sid=arms["study"].map("s{:02d}".format), **{t: (arms["trt"] == t).astype(float) for t in others})
res_arm = mf.rma_mv(arms["yi"], arms["vi"], mods="~ 0 + sid + self_help + ind_counseling + grp_counseling",
                    random="~ trt | study", rho=0.5, data=arms)
print(pd.DataFrame({"estimate": np.ravel(res_arm.beta), "se": np.ravel(res_arm.se)}, index=res_arm.beta_names).tail(3))

# Route 2, contrast-based: one row per contrast against the reference arm of the trial (no contact when present)
wide = mf.to_wide(arms[["study", "trt", "xi", "ni", "yi", "vi"]], study="study", grp="trt", ref="no_contact",
                  grpvars=["xi", "ni", "yi", "vi"])
dat = pd.DataFrame(wide.to_dict())
dat = dat.assign(lor=dat["yi.1"] - dat["yi.2"],     # log odds ratio
                 vlor=dat["vi.1"] + dat["vi.2"])    # its sampling variance

# Sampling covariance matrix: contrasts of a multi-arm trial share the reference arm and covary by its variance
def block(s):
    b = np.full((len(s), len(s)), s["vi.2"].iloc[0])
    np.fill_diagonal(b, s["vlor"])
    return b

V = mf.bldiag(*[block(s) for _, s in dat.groupby("study", sort=False)])   # one block per trial, in row order

# Contrast columns (+1 first treatment, -1 second), no contact last, then the consistency model
X = mf.contrmat(dat, grp1="trt.1", grp2="trt.2", last="no_contact", append=False)
X = pd.DataFrame(np.asarray(X), columns=X.dimnames[1], index=dat.index)
dat = dat.join(X)
trts = [t for t in X.columns if t != "no_contact"]
cons = "~ 0 + " + " + ".join(trts)
res = mf.rma_mv(dat["lor"], V, mods=cons, random="~ comp | study", rho=0.5, data=dat)
print(res)

# League table as odds ratios: all 6 pairwise comparisons
all_trts = trts + ["no_contact"]
pairs = list(combinations(all_trts, 2))
L = np.array([[(t == a) - (t == b) for t in trts] for a, b in pairs], dtype=float)
league = mf.predict(res, newmods=L, transf=np.exp)
league_tab = pd.DataFrame(pairs, columns=["first", "second"]).assign(
    OR=np.ravel(league.pred), ci_lb=np.ravel(league.ci_lb), ci_ub=np.ravel(league.ci_ub))
print(league_tab.round(3))

# Inconsistency: design model (one parameter per design and contrast) against the consistency model
dat["dpar"] = dat["design"] + ":" + dat["comp"]
fe_cons = mf.rma_mv(dat["lor"], V, mods=cons, data=dat, method="ML")
fe_des = mf.rma_mv(dat["lor"], V, mods="~ 0 + dpar", data=dat, method="ML")
q_split = mf.anova(fe_des, fe_cons)                  # common-effect version: LRT equals Q(total) - Q(within designs)
re_cons = mf.rma_mv(dat["lor"], V, mods=cons, random="~ comp | study", rho=0.5, data=dat, method="ML")
re_des = mf.rma_mv(dat["lor"], V, mods="~ 0 + dpar", random="~ comp | study", rho=0.5, data=dat, method="ML")
lrt_inc = mf.anova(re_des, re_cons)                  # random-effects version
print(q_split)
print(lrt_inc)

# Back to one row per group: to_long() rebuilds group rows from the contrast table (useful when data arrive as 2x2 tables)
tables = dat[["study", "comp", "xi.1", "ni.1", "xi.2", "ni.2"]]
long = mf.to_long(measure="OR", ai=tables["xi.1"], n1i=tables["ni.1"], ci=tables["xi.2"], n2i=tables["ni.2"], data=tables)
long = pd.DataFrame({name: (col.as_character() if hasattr(col, "as_character") else col)   # factor columns become strings
                     for name, col in long.to_dict().items()})
print(long.head(4))

# Figure: the network (line width = number of contrasts making that comparison, point size = number of arms)
edges = dat.groupby(["trt.1", "trt.2"]).size().rename("n").reset_index()
ang = 2 * np.pi * np.arange(len(all_trts)) / len(all_trts) + np.pi / 4
pos = pd.DataFrame({"x": np.cos(ang), "y": np.sin(ang)}, index=all_trts)
fig, ax = plt.subplots(figsize=(6, 5.5))
for _, e in edges.iterrows():
    ax.plot(pos.loc[[e["trt.1"], e["trt.2"]], "x"], pos.loc[[e["trt.1"], e["trt.2"]], "y"], color="grey", lw=e["n"], zorder=1)
ax.scatter(pos["x"], pos["y"], s=25 * arms["trt"].value_counts()[all_trts], color="steelblue", edgecolor="black", zorder=2)
for t, p in pos.iterrows():
    ax.annotate(t, (1.3 * p["x"], 1.3 * p["y"]), ha="center", va="center")
ax.set(xlim=(-1.6, 1.6), ylim=(-1.4, 1.4), aspect="equal")
ax.axis("off")
fig.savefig("network_Python.png", dpi=200, bbox_inches="tight")
plt.close(fig)
```

### Julia

```julia
# Network meta-analysis from arm-level counts: 4 smoking cessation strategies, 24 trials, outcome = number who quit
using Metafor, DataFrames, LinearAlgebra, CairoMakie

arms = load_dataset("dat.hasselblad1998")[:, [:study, :trt, :xi, :ni]]   # one row per trial arm: quitters xi out of ni
es = escalc("PLO"; xi = arms.xi, ni = arms.ni)                           # log odds of quitting per arm (adds 1/2 to an arm with 0 events)
arms.yi = es.yi
arms.vi = es.vi

# Route 1, arm-based: a fixed intercept for every trial, treatment effects against no contact,
# and a random effect per arm with correlation 1/2 within a trial
others = ["self_help", "ind_counseling", "grp_counseling"]
arms.sid = ["s" * lpad(Int(s), 2, '0') for s in arms.study]
for t in others
    arms[!, t] = Float64.(arms.trt .== t)
end
res_arm = rma_mv(arms.yi, arms.vi; mods = "~ 0 + sid + self_help + ind_counseling + grp_counseling",
                 random = "~ trt | study", rho = 0.5, data = arms)
last(DataFrame(term = res_arm.coefnames, estimate = vec(res_arm.beta), se = vec(res_arm.se)), 3)

# Route 2, contrast-based: one row per contrast against the reference arm of the trial (no contact when present)
wide = to_wide(arms[:, [:study, :trt, :xi, :ni, :yi, :vi]]; study = "study", grp = "trt", ref = "no_contact",
               grpvars = ["xi", "ni", "yi", "vi"])
dat = DataFrame(wide.columns, wide.names)
dat.lor = dat[!, "yi.1"] .- dat[!, "yi.2"]      # log odds ratio
dat.vlor = dat[!, "vi.1"] .+ dat[!, "vi.2"]     # its sampling variance

# Sampling covariance matrix: contrasts of a multi-arm trial share the reference arm and covary by its variance
function block(s)
    b = fill(s[1, "vi.2"], size(s, 1), size(s, 1))
    b[diagind(b)] .= s.vlor
    return b
end
V = bldiag([block(s) for s in groupby(dat, :study; sort = false)]...)   # one block per trial, in row order

# Contrast columns (+1 first treatment, -1 second), no contact last, then the consistency model
X = contrmat(dat; grp1 = "trt.1", grp2 = "trt.2", last = "no_contact", append = false)
dat = hcat(dat, DataFrame(Matrix(X), X.dimnames[2]))
trts = filter(!=("no_contact"), String.(X.dimnames[2]))
cons = "~ 0 + " * join(trts, " + ")
res = rma_mv(dat.lor, V; mods = cons, random = "~ comp | study", rho = 0.5, data = dat)
res

# League table as odds ratios: all 6 pairwise comparisons
all_trts = [trts; "no_contact"]
pairs = [(a, b) for (i, a) in enumerate(all_trts) for b in all_trts[i+1:end]]
L = [Float64((t == a) - (t == b)) for (a, b) in pairs, t in trts]
league = predict(res; newmods = L, transf = exp)
league_tab = DataFrame(first = first.(pairs), second = last.(pairs), OR = vec(league.pred),
                       ci_lb = vec(league.ci_lb), ci_ub = vec(league.ci_ub))

# Inconsistency: design model (one parameter per design and contrast) against the consistency model
dat.dpar = dat.design .* ":" .* dat.comp
fe_cons = rma_mv(dat.lor, V; mods = cons, data = dat, method = "ML")
fe_des = rma_mv(dat.lor, V; mods = "~ 0 + dpar", data = dat, method = "ML")
q_split = anova(fe_des, fe_cons)                     # common-effect version: LRT equals Q(total) - Q(within designs)
re_cons = rma_mv(dat.lor, V; mods = cons, random = "~ comp | study", rho = 0.5, data = dat, method = "ML")
re_des = rma_mv(dat.lor, V; mods = "~ 0 + dpar", random = "~ comp | study", rho = 0.5, data = dat, method = "ML")
lrt_inc = anova(re_des, re_cons)                     # random-effects version
q_split
lrt_inc

# Back to one row per group: to_long() rebuilds group rows from the contrast table (useful when data arrive as 2x2 tables)
tables = dat[:, ["study", "comp", "xi.1", "ni.1", "xi.2", "ni.2"]]
long_r = to_long("OR"; ai = tables[!, "xi.1"], n1i = tables[!, "ni.1"], ci = tables[!, "xi.2"], n2i = tables[!, "ni.2"], data = tables)
long = DataFrame(long_r.names .=> long_r.columns; makeunique = true)
first(long, 4)

# Figure: the network (line width = number of contrasts making that comparison, point size = number of arms)
edges = combine(groupby(dat, ["trt.1", "trt.2"]), DataFrames.nrow => :n)   # nrow is also a Metafor name, so say whose
ang = 2pi .* (0:length(all_trts)-1) ./ length(all_trts) .+ pi / 4
pos = Dict(t => Point2f(cos(a), sin(a)) for (t, a) in zip(all_trts, ang))
n_arms = [count(==(t), arms.trt) for t in all_trts]
fig = Figure(size = (600, 550))
ax = Axis(fig[1, 1]; aspect = DataAspect(), limits = (-1.6, 1.6, -1.4, 1.4))
hidedecorations!(ax); hidespines!(ax)
for e in eachrow(edges)
    lines!(ax, [pos[e["trt.1"]], pos[e["trt.2"]]]; color = :grey, linewidth = e.n)
end
scatter!(ax, [pos[t] for t in all_trts]; markersize = 8 .* sqrt.(n_arms), color = :steelblue, strokecolor = :black, strokewidth = 1)
text!(ax, [Point2f(1.25 * pos[t][1], 1.22 * pos[t][2]) for t in all_trts]; text = all_trts, align = (:center, :center))
save("network_Julia.png", fig; px_per_unit = 2)
```

The scripts that produced the saved results (`network-hasselblad1998.R`, `network-hasselblad1998.py`, `network-hasselblad1998.jl`) run these snippets and write the numbers to `results_R.json`, `results_Python.json` and `results_Julia.json`.
The functions `block`, the pairs matrix `L` and the design-model comparison are the same as on the glucose-lowering page; only the effect size changes.

## Results

Compared with no contact, the odds of quitting are higher by a factor of 2.03 (95% interval 1.38 to 2.98) with individual counselling, 2.38 (95% interval 1.15 to 4.93) with group counselling and 1.49 (95% interval 0.78 to 2.83) with self-help.
The heterogeneity variance is large (tau^2 = 0.449 on the log odds ratio scale).

### Data preparation

| Data preparation | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Number of arms | 50 | 50 | 50 | 0 | ok |
| Number of trials | 24 | 24 | 24 | 0 | ok |
| Number of contrasts | 26 | 26 | 26 | 0 | ok |
| Log odds and sampling variances of all arms | 100 values | 100 values | 100 values | 4.7e-15 | ok |
| Log odds ratios and sampling variances of all contrasts | 52 values | 52 values | 52 values | 4.0e-15 | ok |
| Covariance of the two contrasts of trial 2 (three arms) | 0.118745 | 0.118745 | 0.118745 | 3.6e-16 | ok |
| Sum of all elements of V | 10.0864 | 10.0864 | 10.0864 | 3.7e-14 | ok |
| Column sums of the contrast matrix (4 treatments) | 4 values | 4 values | 4 values | 0 | ok |
| Number of contrast rows for each of the 6 pairs of treatments | 6 values | 6 values | 6 values | 0 | ok |

![The network of comparisons, R](network_R.png)

![The network of comparisons, Python](network_Python.png)

![The network of comparisons, Julia](network_Julia.png)

Each figure is drawn with the plotting tools of that language (base graphics, matplotlib, Makie). Line width shows the number of contrast rows for a pair of treatments (individual counselling against no contact: 15; every other pair: 2 or 3), point size the number of arms.

### Two routes to the same model (REML): log odds ratios against no contact

| Two routes to the same model (REML): log odds ratios against no contact | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| group counselling, arm-based: estimate | 0.867078 | 0.867078 | 0.867078 | 5.5e-11 | ok |
| group counselling, contrast-based: estimate | 0.867078 | 0.867078 | 0.867078 | 9.9e-12 | ok |
| group counselling, arm-based: standard error | 0.371867 | 0.371867 | 0.371867 | 6.4e-11 | ok |
| group counselling, contrast-based: standard error | 0.371867 | 0.371867 | 0.371867 | 1.1e-11 | ok |
| group counselling, arm-based: CI lower | 0.138233 | 0.138233 | 0.138233 | 7.0e-11 | ok |
| group counselling, contrast-based: CI lower | 0.138233 | 0.138233 | 0.138233 | 1.2e-11 | ok |
| group counselling, arm-based: CI upper | 1.59592 | 1.59592 | 1.59592 | 1.8e-10 | ok |
| group counselling, contrast-based: CI upper | 1.59592 | 1.59592 | 1.59592 | 3.2e-11 | ok |
| individual counselling, arm-based: estimate | 0.707996 | 0.707996 | 0.707996 | 4.1e-11 | ok |
| individual counselling, contrast-based: estimate | 0.707995 | 0.707995 | 0.707995 | 7.3e-12 | ok |
| individual counselling, arm-based: standard error | 0.19511 | 0.19511 | 0.19511 | 3.9e-11 | ok |
| individual counselling, contrast-based: standard error | 0.19511 | 0.19511 | 0.19511 | 6.9e-12 | ok |
| individual counselling, arm-based: CI lower | 0.325587 | 0.325587 | 0.325587 | 3.5e-11 | ok |
| individual counselling, contrast-based: CI lower | 0.325587 | 0.325587 | 0.325587 | 6.2e-12 | ok |
| individual counselling, arm-based: CI upper | 1.0904 | 1.0904 | 1.0904 | 1.2e-10 | ok |
| individual counselling, contrast-based: CI upper | 1.0904 | 1.0904 | 1.0904 | 2.1e-11 | ok |
| self-help, arm-based: estimate | 0.396477 | 0.396477 | 0.396477 | 3.3e-11 | ok |
| self-help, contrast-based: estimate | 0.396476 | 0.396476 | 0.396476 | 5.8e-12 | ok |
| self-help, arm-based: standard error | 0.328402 | 0.328402 | 0.328402 | 6.4e-11 | ok |
| self-help, contrast-based: standard error | 0.328401 | 0.328401 | 0.328401 | 1.1e-11 | ok |
| self-help, arm-based: CI lower | -0.247179 | -0.247179 | -0.247179 | 9.2e-11 | ok |
| self-help, contrast-based: CI lower | -0.247178 | -0.247178 | -0.247178 | 1.6e-11 | ok |
| self-help, arm-based: CI upper | 1.04013 | 1.04013 | 1.04013 | 1.6e-10 | ok |
| self-help, contrast-based: CI upper | 1.04013 | 1.04013 | 1.04013 | 2.8e-11 | ok |
| tau^2, arm-based | 0.449376 | 0.449376 | 0.449376 | 2.2e-10 | ok |
| tau^2, contrast-based | 0.449375 | 0.449375 | 0.449375 | 4.0e-11 | ok |
| Number of fixed effects, arm-based (24 trial intercepts + 3) | 27 | 27 | 27 | 0 | ok |
| Number of fixed effects, contrast-based | 3 | 3 | 3 | 0 | ok |
| Arm-based: the 24 trial intercepts | 24 values | 24 values | 24 values | 1.2e-10 | ok |
| Contrast-based: residual heterogeneity QE (23 df) | 202.493 | 202.493 | 202.493 | 4.8e-13 | ok |
| Contrast-based: omnibus test QM (3 df) | 14.4057 | 14.4057 | 14.4057 | 7.0e-10 | ok |
| Contrast-based: p value of QM | 0.00240187 | 0.00240187 | 0.00240187 | 7.8e-13 | ok |
| Contrast-based: REML log-likelihood | -29.4405 | -29.4405 | -29.4405 | 3.9e-14 | ok |

Within each language the two routes agree to about seven digits (largest difference between routes in R: 2.5e-07), which is the accuracy of the numerical optimiser for tau^2; they are the same model written in two ways.

### League table: odds ratios for all pairs

| League table: odds ratios for all pairs | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| group counselling against individual counselling: odds ratio | 1.17243 | 1.17243 | 1.17243 | 3.0e-12 | ok |
| group counselling against individual counselling: CI lower | 0.586865 | 0.586865 | 0.586865 | 1.1e-11 | ok |
| group counselling against individual counselling: CI upper | 2.34228 | 2.34228 | 2.34228 | 5.5e-11 | ok |
| group counselling against self-help: odds ratio | 1.60096 | 1.60096 | 1.60096 | 6.5e-12 | ok |
| group counselling against self-help: CI lower | 0.723568 | 0.723568 | 0.723568 | 1.5e-11 | ok |
| group counselling against self-help: CI upper | 3.54225 | 3.54225 | 3.54225 | 1.0e-10 | ok |
| group counselling against no contact: odds ratio | 2.37995 | 2.37995 | 2.37995 | 2.4e-11 | ok |
| group counselling against no contact: CI lower | 1.14824 | 1.14824 | 1.14824 | 1.4e-11 | ok |
| group counselling against no contact: CI upper | 4.93288 | 4.93288 | 4.93288 | 1.6e-10 | ok |
| individual counselling against self-help: odds ratio | 1.3655 | 1.3655 | 1.3655 | 2.0e-12 | ok |
| individual counselling against self-help: CI lower | 0.702843 | 0.702843 | 0.702843 | 1.5e-11 | ok |
| individual counselling against self-help: CI upper | 2.65291 | 2.65291 | 2.65291 | 6.4e-11 | ok |
| individual counselling against no contact: odds ratio | 2.02992 | 2.02992 | 2.02992 | 1.5e-11 | ok |
| individual counselling against no contact: CI lower | 1.38484 | 1.38484 | 1.38484 | 8.5e-12 | ok |
| individual counselling against no contact: CI upper | 2.97547 | 2.97547 | 2.97547 | 6.2e-11 | ok |
| self-help against no contact: odds ratio | 1.48658 | 1.48658 | 1.48658 | 8.7e-12 | ok |
| self-help against no contact: CI lower | 0.781002 | 0.781002 | 0.781002 | 1.3e-11 | ok |
| self-help against no contact: CI upper | 2.82959 | 2.82959 | 2.82959 | 8.0e-11 | ok |
| Prediction limits of the 6 odds ratios | 12 values | 12 values | 12 values | 7.7e-10 | ok |

### Inconsistency: design model against consistency model

| Inconsistency: design model against consistency model | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Common effect: Q total (23 df) | 202.493 | 202.493 | 202.493 | 4.8e-13 | ok |
| Common effect: Q within designs (16 df) | 187.312 | 187.312 | 187.312 | 1.7e-13 | ok |
| Common effect: Q between designs = inconsistency (7 df) | 15.1809 | 15.1809 | 15.1809 | 1.4e-13 | ok |
| Common effect: p value | 0.0337495 | 0.0337495 | 0.0337495 | 1.4e-15 | ok |
| Random effects (ML): tau^2, consistency model | 0.375797 | 0.375797 | 0.375797 | 1.3e-11 | ok |
| Random effects (ML): tau^2, design model | 0.30105 | 0.30105 | 0.30105 | 5.1e-11 | ok |
| Random effects (ML): log-likelihood, consistency model | -31.4638 | -31.4638 | -31.4638 | 2.5e-14 | ok |
| Random effects (ML): log-likelihood, design model | -28.2435 | -28.2435 | -28.2435 | 3.6e-14 | ok |
| Random effects (ML): likelihood-ratio statistic (7 df) | 6.44054 | 6.44054 | 6.44054 | 4.4e-15 | ok |
| Random effects (ML): p value | 0.489351 | 0.489351 | 0.489351 | 3.3e-16 | ok |
| Design model (ML): its 10 coefficients and standard errors | 20 values | 20 values | 20 values | 3.8e-11 | ok |

The design model has 10 parameters (one for each of the six two-arm designs and two for each of the two three-arm designs) against 3 in the consistency model, hence 7 degrees of freedom.

### Back to group rows with to.long

| Back to group rows with to.long | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Number of rows (2 per contrast) | 52 | 52 | 52 | 0 | ok |
| Sum of events (out1) | 2102 | 2102 | 2102 | 0 | ok |
| Sum of non-events (out2) | 14856 | 14856 | 14856 | 0 | ok |
| First 6 rows: events and non-events | 12 values | 12 values | 12 values | 0 | ok |

`to.long` with measure `"OR"` takes the four counts of each 2x2 table and returns two rows per table, one per group, with events (`out1`) and non-events (`out2`). The reference arm of a three-arm trial therefore appears twice.
R and Julia add a table number in a second column called `study` (Julia's DataFrame conversion renames it `study_1`); the pandas conversion in the Python snippet keeps one `study` column.

## Compared with R

The tables set the R 5.3-4 value beside the Python and Julia value for 298 quantities (rows marked "values" stand for many numbers at once). The largest absolute difference from R in any of them is 7.7e-10;
no quantity differs by more than 1e-6, the tolerance of the check column.

## How to read it

- **Individual counselling has the firmest evidence.** It is compared with no contact in 15 contrasts, and its interval excludes an odds ratio of 1. Group counselling has a larger point estimate but rests on few trials, so its interval is about twice as wide on the log scale. The interval for self-help includes 1.
- **Comparisons between active strategies are uncertain.** Group against individual counselling: odds ratio 1.17 (95% interval 0.59 to 2.34). The network cannot say which form of counselling is better.
- **Prediction intervals are sobering.** With tau^2 = 0.45, the 95% prediction interval for individual counselling against no contact in a new trial runs from 0.52 to 7.98.
- **Arm-based with trial intercepts equals contrast-based.** The trial intercepts absorb the differences in baseline quit rates, which range widely. Leaving them out, or making them random, would let differences between trials leak into the treatment comparison and gives a different model.
- **Zero cells.** Two arms have no quitters. `escalc` adds 1/2 to the counts of those arms only (the default `to = "only0"`). Because the contrasts here are built from the arm-level log odds, both routes use the same correction.
- **Inconsistency.** Without heterogeneity the designs disagree (Q between designs 15.18 on 7 df, p = 0.034); with heterogeneity in the model the design model is no better than the consistency model (likelihood-ratio statistic 6.44, p = 0.49). As on the glucose-lowering page, the excess variation looks like heterogeneity between trials more than a conflict between direct and indirect evidence.
- **A binomial model is an alternative.** The log odds with a normal approximation are rough for small arms. A logistic mixed model on the counts avoids the approximation and the zero-cell correction; it is outside what `rma.mv` does.

## Not yet available

Nothing needed for this page is missing in either package: `escalc` with `"PLO"`, `rma_mv` with 27 fixed effects and `random = "~ trt | study"` with `rho` fixed, `to_wide`, `bldiag`, `contrmat`, `predict` with `newmods` and `transf`, `anova` for two models and `to_long` were all tested in R, Python and Julia.
Things to know: in Python, `to_long` returns the package's own table type whose factor columns need `as_character()` before they go into a pandas DataFrame (shown in the snippet); in Julia, `nrow` is exported by both Metafor and DataFrames, so the snippet writes `DataFrames.nrow`.

## Credit

Inspired by the worked analyses of the metafor project (https://www.metafor-project.org/doku.php/analyses) and the documentation of this data set (https://wviechtb.github.io/metadat/reference/dat.hasselblad1998.html); see the original for the R version.
Reference: Hasselblad, V. (1998). Meta-analysis of multitreatment studies. Medical Decision Making, 18, 37-43.
