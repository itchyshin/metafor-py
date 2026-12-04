# Comparing the Mantel-Haenszel method across programs

## Description

The Mantel-Haenszel (MH) method pools 2 x 2 tables from several studies without estimating a between-study variance, and it keeps working
when some tables contain zero cells. Because the point estimate is a ratio of simple sums over studies, it is easy to reproduce in any
program. Differences between programs therefore usually come from three choices rather than from the method itself: which variance formula is used for the
standard error, whether and where a continuity correction (the "1/2") is added, and whether studies with no events in either arm are kept. This page
fits the MH model with `rma.mh` in R metafor 5.3-4 and with `rma_mh` in metafor for Python and for Julia, rebuilds the same estimates by hand
from the textbook sums, and shows how the settings change the result. If you compare output from another program (Stata, RevMan, an R package
that is not metafor) with these numbers, work down the same three choices first.

The data are the 18 trials of the data set `dat.nielweise2007` from the metadat companion packages (events `ai` and `ci`, group sizes `n1i` and `n2i`).
Six trials have a zero cell and one trial has no events in either arm, so the choices above matter here (the odds ratio moves from 0.299 to between 0.317 and 0.360 when 1/2 is added inside the sums). The data rows are not printed on this page.

Versions: R metafor 5.3-4, Python metafor, Julia Metafor.

## Steps

1. Load the data set and compute the non-event counts `bi` and `di`.
2. Fit the MH model for the odds ratio, the risk ratio and the risk difference.
3. Refit the odds ratio model with scalar settings (which move only Q) and with length-two settings that put the 1/2 inside the sums (which move the estimate).
4. Compute the same pooled estimates and standard errors by hand from the sums over studies.
5. Compare the three languages, and the hand calculation with `rma.mh`.

### R

```r
# Mantel-Haenszel pooling: rma.mh against a hand calculation (18 trials, treatment versus control, binary outcome)
library(metafor)
library(metadat)

dat <- dat.nielweise2007
dat$bi <- dat$n1i - dat$ai          # events ai/ci, non-events bi/di in the two arms
dat$di <- dat$n2i - dat$ci

# Built-in Mantel-Haenszel fits for the three common measures
fit_or <- rma.mh(ai = ai, bi = bi, ci = ci, di = di, data = dat, measure = "OR")
fit_rr <- rma.mh(ai = ai, bi = bi, ci = ci, di = di, data = dat, measure = "RR")
fit_rd <- rma.mh(ai = ai, bi = bi, ci = ci, di = di, data = dat, measure = "RD")
fit_or

# Scalar settings change only the study-level effect sizes and sampling variances, so they move Q but not the pooled estimate
fit_or_all  <- rma.mh(ai = ai, bi = bi, ci = ci, di = di, data = dat, measure = "OR", to = "all")
fit_or_none <- rma.mh(ai = ai, bi = bi, ci = ci, di = di, data = dat, measure = "OR", add = 0)
fit_or_keep <- rma.mh(ai = ai, bi = bi, ci = ci, di = di, data = dat, measure = "OR", drop00 = FALSE)

# A vector of length two sends the second element to the Mantel-Haenszel sums themselves
# (first element: study-level effects and Q). Vary where the 1/2 goes in the sums and whether double-zero studies are kept there.
sums_grid <- expand.grid(to2 = c("none", "only0", "all"), keep2 = c(FALSE, TRUE), stringsAsFactors = FALSE)
sums_name <- paste0(sums_grid$to2, ifelse(sums_grid$keep2, "_keep", "_drop"))
fits_sums <- lapply(seq_len(nrow(sums_grid)), function(i)
  rma.mh(ai = ai, bi = bi, ci = ci, di = di, data = dat, measure = "OR",
         add = c(1/2, 1/2), to = c("only0", sums_grid$to2[i]), drop00 = c(TRUE, !sums_grid$keep2[i])))
names(fits_sums) <- sums_name
sapply(fits_sums, function(f) c(OR = exp(f$beta), se = f$se, Q = f$QE, k = f$k))

# The same estimates by hand from the sums over studies (Mantel-Haenszel point estimate; Robins-Breslow-Greenland variance for OR and RR, Sato's variance for RD)
mh_hand <- function(a, b, c, d, measure) {
  n1 <- a + b; n2 <- c + d; n <- n1 + n2
  if (measure == "OR") {
    Ri <- a * d / n; Si <- b * c / n; R <- sum(Ri); S <- sum(Si)
    P <- (a + d) / n; Q <- (b + c) / n
    v <- sum(P * Ri) / (2 * R^2) + sum(P * Si + Q * Ri) / (2 * R * S) + sum(Q * Si) / (2 * S^2)
    est <- log(R / S)
  } else if (measure == "RR") {
    R <- sum(a * n2 / n); S <- sum(c * n1 / n)
    v <- sum((n1 * n2 * (a + c) - a * c * n) / n^2) / (R * S)
    est <- log(R / S)
  } else {
    w <- sum(n1 * n2 / n)
    est <- sum((a * n2 - c * n1) / n) / w
    P <- (n1^2 * c - n2^2 * a + n1 * n2 * (n2 - n1) / 2) / n^2
    Q <- (a * (n2 - c) + c * (n1 - a)) / (2 * n)
    v <- (est * sum(P) + sum(Q)) / w^2
  }
  c(est = est, se = sqrt(v))
}
hand_or <- mh_hand(dat$ai, dat$bi, dat$ci, dat$di, "OR")
hand_rr <- mh_hand(dat$ai, dat$bi, dat$ci, dat$di, "RR")
hand_rd <- mh_hand(dat$ai, dat$bi, dat$ci, dat$di, "RD")
rbind(OR = hand_or, RR = hand_rr, RD = hand_rd)

# Cochran-Mantel-Haenszel test and Tarone's test (odds ratio fit)
fit_or$CO; fit_or$COp; fit_or$TA; fit_or$TAp

# The same sums by hand after adding 1/2 to the cells ourselves: to2 is "none", "only0" (any zero cell) or "all"
hand_sums <- function(to2, keep2) {
  a <- dat$ai; b <- dat$bi; c <- dat$ci; d <- dat$di
  dbl <- (a == 0 & c == 0) | (b == 0 & d == 0)
  keep <- if (keep2) rep(TRUE, length(a)) else !dbl     # the double-zero test uses the uncorrected counts
  zero <- a == 0 | b == 0 | c == 0 | d == 0
  inc <- 1/2 * switch(to2, none = 0 * zero, only0 = zero, all = 1 + 0 * zero)
  mh_hand((a + inc)[keep], (b + inc)[keep], (c + inc)[keep], (d + inc)[keep], "OR")
}
hand_grid <- lapply(seq_len(nrow(sums_grid)), function(i) hand_sums(sums_grid$to2[i], sums_grid$keep2[i]))
names(hand_grid) <- sums_name
t(sapply(hand_grid, identity))
```

### Python

```python
# Mantel-Haenszel pooling: rma_mh against a hand calculation (18 trials, treatment versus control, binary outcome)
import numpy as np
import metafor as mf
import metadat

dat = metadat.load("dat.nielweise2007")                  # dict of columns: ai, n1i, ci, n2i, ...
ai, n1i, ci, n2i = (np.asarray(dat[k], dtype=float) for k in ("ai", "n1i", "ci", "n2i"))
bi, di = n1i - ai, n2i - ci                              # non-events in the two arms

# Built-in Mantel-Haenszel fits for the three common measures
fit_or = mf.rma_mh(ai=ai, bi=bi, ci=ci, di=di, measure="OR")
fit_rr = mf.rma_mh(ai=ai, bi=bi, ci=ci, di=di, measure="RR")
fit_rd = mf.rma_mh(ai=ai, bi=bi, ci=ci, di=di, measure="RD")
print(fit_or.beta, fit_or.se, fit_or.QE)

# Scalar settings change only the study-level effect sizes and sampling variances, so they move Q but not the pooled estimate
fit_or_all = mf.rma_mh(ai=ai, bi=bi, ci=ci, di=di, measure="OR", to="all")
fit_or_none = mf.rma_mh(ai=ai, bi=bi, ci=ci, di=di, measure="OR", add=0)
fit_or_keep = mf.rma_mh(ai=ai, bi=bi, ci=ci, di=di, measure="OR", drop00=False)

# A list of length two sends the second element to the Mantel-Haenszel sums themselves
# (first element: study-level effects and Q). Vary where the 1/2 goes in the sums and whether double-zero studies are kept there.
sums_grid = [(to2, keep2) for keep2 in (False, True) for to2 in ("none", "only0", "all")]
sums_name = [to2 + ("_keep" if keep2 else "_drop") for to2, keep2 in sums_grid]
fits_sums = {nm: mf.rma_mh(ai=ai, bi=bi, ci=ci, di=di, measure="OR",
                           add=[0.5, 0.5], to=["only0", to2], drop00=[True, not keep2])
             for nm, (to2, keep2) in zip(sums_name, sums_grid)}
for nm, f in fits_sums.items():
    print(nm, np.exp(np.ravel(f.beta)[0]), np.ravel(f.se)[0], f.QE, f.k)

# The same estimates by hand from the sums over studies (Mantel-Haenszel point estimate;
# Robins-Breslow-Greenland variance for OR and RR, Sato's variance for RD)
def mh_hand(a, b, c, d, measure):
    n1, n2 = a + b, c + d
    n = n1 + n2
    if measure == "OR":
        Ri, Si = a * d / n, b * c / n
        R, S = Ri.sum(), Si.sum()
        P, Q = (a + d) / n, (b + c) / n
        v = (P * Ri).sum() / (2 * R**2) + (P * Si + Q * Ri).sum() / (2 * R * S) + (Q * Si).sum() / (2 * S**2)
        est = np.log(R / S)
    elif measure == "RR":
        R, S = (a * n2 / n).sum(), (c * n1 / n).sum()
        v = ((n1 * n2 * (a + c) - a * c * n) / n**2).sum() / (R * S)
        est = np.log(R / S)
    else:
        w = (n1 * n2 / n).sum()
        est = ((a * n2 - c * n1) / n).sum() / w
        P = (n1**2 * c - n2**2 * a + n1 * n2 * (n2 - n1) / 2) / n**2
        Q = (a * (n2 - c) + c * (n1 - a)) / (2 * n)
        v = (est * P.sum() + Q.sum()) / w**2
    return est, np.sqrt(v)

hand_or = mh_hand(ai, bi, ci, di, "OR")
hand_rr = mh_hand(ai, bi, ci, di, "RR")
hand_rd = mh_hand(ai, bi, ci, di, "RD")
print(hand_or, hand_rr, hand_rd)

# Cochran-Mantel-Haenszel test and Tarone's test (odds ratio fit)
print(fit_or.CO, fit_or.COp, fit_or.TA, fit_or.TAp)

# The same sums by hand after adding 1/2 to the cells ourselves: to2 is "none", "only0" (any zero cell) or "all"
def hand_sums(to2, keep2):
    a, b, c, d = ai, bi, ci, di
    dbl = ((a == 0) & (c == 0)) | ((b == 0) & (d == 0))
    keep = np.ones(len(a), dtype=bool) if keep2 else ~dbl     # the double-zero test uses the uncorrected counts
    zero = (a == 0) | (b == 0) | (c == 0) | (d == 0)
    inc = 0.5 * {"none": np.zeros(len(a)), "only0": zero.astype(float), "all": np.ones(len(a))}[to2]
    return mh_hand((a + inc)[keep], (b + inc)[keep], (c + inc)[keep], (d + inc)[keep], "OR")

hand_grid = {nm: hand_sums(to2, keep2) for nm, (to2, keep2) in zip(sums_name, sums_grid)}
print(hand_grid)
```

### Julia

```julia
# Mantel-Haenszel pooling: rma_mh against a hand calculation (18 trials, treatment versus control, binary outcome)
using Metafor, Metadat

dat = Metadat.dat_nielweise2007()                        # named tuple of columns: ai, n1i, ci, n2i, ...
ai, n1i, ci, n2i = Float64.(dat.ai), Float64.(dat.n1i), Float64.(dat.ci), Float64.(dat.n2i)
bi, di = n1i .- ai, n2i .- ci                            # non-events in the two arms

# Built-in Mantel-Haenszel fits for the three common measures
fit_or = rma_mh(ai = ai, bi = bi, ci = ci, di = di, measure = "OR")
fit_rr = rma_mh(ai = ai, bi = bi, ci = ci, di = di, measure = "RR")
fit_rd = rma_mh(ai = ai, bi = bi, ci = ci, di = di, measure = "RD")
println(fit_or.beta, " ", fit_or.se, " ", fit_or.QE)

# Scalar settings change only the study-level effect sizes and sampling variances, so they move Q but not the pooled estimate
fit_or_all  = rma_mh(ai = ai, bi = bi, ci = ci, di = di, measure = "OR", to = "all")
fit_or_none = rma_mh(ai = ai, bi = bi, ci = ci, di = di, measure = "OR", add = 0)
fit_or_keep = rma_mh(ai = ai, bi = bi, ci = ci, di = di, measure = "OR", drop00 = false)

# A vector of length two sends the second element to the Mantel-Haenszel sums themselves
# (first element: study-level effects and Q). Vary where the 1/2 goes in the sums and whether double-zero studies are kept there.
sums_grid = [(to2, keep2) for keep2 in (false, true) for to2 in ("none", "only0", "all")]
sums_name = [to2 * (keep2 ? "_keep" : "_drop") for (to2, keep2) in sums_grid]
fits_sums = [rma_mh(ai = ai, bi = bi, ci = ci, di = di, measure = "OR",
                    add = [0.5, 0.5], to = ["only0", to2], drop00 = [true, !keep2]) for (to2, keep2) in sums_grid]
for (nm, f) in zip(sums_name, fits_sums)
    println(nm, " ", exp(first(f.beta)), " ", first(f.se), " ", f.QE, " ", f.k)
end

# The same estimates by hand from the sums over studies (Mantel-Haenszel point estimate;
# Robins-Breslow-Greenland variance for OR and RR, Sato's variance for RD)
function mh_hand(a, b, c, d, measure)
    n1 = a .+ b; n2 = c .+ d; n = n1 .+ n2
    if measure == "OR"
        Ri = a .* d ./ n; Si = b .* c ./ n; R = sum(Ri); S = sum(Si)
        P = (a .+ d) ./ n; Q = (b .+ c) ./ n
        v = sum(P .* Ri) / (2R^2) + sum(P .* Si .+ Q .* Ri) / (2R * S) + sum(Q .* Si) / (2S^2)
        est = log(R / S)
    elseif measure == "RR"
        R = sum(a .* n2 ./ n); S = sum(c .* n1 ./ n)
        v = sum((n1 .* n2 .* (a .+ c) .- a .* c .* n) ./ n .^ 2) / (R * S)
        est = log(R / S)
    else
        w = sum(n1 .* n2 ./ n)
        est = sum((a .* n2 .- c .* n1) ./ n) / w
        P = (n1 .^ 2 .* c .- n2 .^ 2 .* a .+ n1 .* n2 .* (n2 .- n1) ./ 2) ./ n .^ 2
        Q = (a .* (n2 .- c) .+ c .* (n1 .- a)) ./ (2 .* n)
        v = (est * sum(P) + sum(Q)) / w^2
    end
    return (est, sqrt(v))
end
hand_or = mh_hand(ai, bi, ci, di, "OR")
hand_rr = mh_hand(ai, bi, ci, di, "RR")
hand_rd = mh_hand(ai, bi, ci, di, "RD")
println(hand_or, " ", hand_rr, " ", hand_rd)

# Cochran-Mantel-Haenszel test and Tarone's test (odds ratio fit)
println(fit_or.CO, " ", fit_or.COp, " ", fit_or.TA, " ", fit_or.TAp)

# The same sums by hand after adding 1/2 to the cells ourselves: to2 is "none", "only0" (any zero cell) or "all"
function hand_sums(to2, keep2)
    a, b, c, d = ai, bi, ci, di
    dbl = ((a .== 0) .& (c .== 0)) .| ((b .== 0) .& (d .== 0))
    keep = keep2 ? trues(length(a)) : .!dbl                  # the double-zero test uses the uncorrected counts
    zero = (a .== 0) .| (b .== 0) .| (c .== 0) .| (d .== 0)
    inc = 0.5 .* (to2 == "none" ? zeros(length(a)) : to2 == "only0" ? Float64.(zero) : ones(length(a)))
    return mh_hand((a .+ inc)[keep], (b .+ inc)[keep], (c .+ inc)[keep], (d .+ inc)[keep], "OR")
end
hand_grid = [hand_sums(to2, keep2) for (to2, keep2) in sums_grid]
println(hand_grid)
```

These snippets run on their own once the packages (and the metadat companion for your language) are installed. The scripts that produced the saved results
(`comp-mh.R`, `comp-mh.py`, `comp-mh.jl`) run these snippets and additionally write the numbers to a results file.

## Results

For the odds ratio the pooled estimate is 0.299 (95% interval 0.193 to 0.462), so the odds of an event are roughly 70 percent lower in the treatment arm. Values shown are from R 5.3-4; the tables set R, Python and Julia side by side.

### Odds ratio, default settings (log scale)

| Odds ratio, default settings (log scale) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Estimate | -1.2087 | -1.2087 | -1.2087 | 2.9e-15 | ok |
| Standard error | 0.222445 | 0.222445 | 0.222445 | 1.4e-16 | ok |
| z value | -5.43371 | -5.43371 | -5.43371 | 4.4e-15 | ok |
| p value | 5.5193e-08 | 5.5193e-08 | 5.5193e-08 | 2.0e-22 | ok |
| CI lower | -1.64469 | -1.64469 | -1.64469 | 3.3e-15 | ok |
| CI upper | -0.77272 | -0.77272 | -0.77272 | 1.2e-15 | ok |
| Q statistic | 16.8637 | 16.8637 | 16.8637 | 3.9e-14 | ok |
| p value of Q | 0.394472 | 0.394472 | 0.394472 | 2.8e-16 | ok |
| Cochran-Mantel-Haenszel chi-square | 32.3545 | 32.3545 | 32.3545 | 1.4e-14 | ok |
| Tarone chi-square | 25.6795 | 25.6795 | 25.6795 | 5.0e-14 | ok |

### Risk ratio, default settings (log scale)

| Risk ratio, default settings (log scale) | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Estimate | -1.17777 | -1.17777 | -1.17777 | 1.6e-15 | ok |
| Standard error | 0.218168 | 0.218168 | 0.218168 | 8.3e-17 | ok |
| z value | -5.39846 | -5.39846 | -5.39846 | 8.9e-16 | ok |
| p value | 6.72136e-08 | 6.72136e-08 | 6.72136e-08 | 2.8e-22 | ok |
| CI lower | -1.60537 | -1.60537 | -1.60537 | 3.3e-15 | ok |
| CI upper | -0.750171 | -0.750171 | -0.750171 | 1.0e-15 | ok |
| Q statistic | 16.3881 | 16.3881 | 16.3881 | 3.6e-15 | ok |
| p value of Q | 0.426215 | 0.426215 | 0.426215 | 1.1e-16 | ok |

### Risk difference, default settings

| Risk difference, default settings | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Estimate | -0.0242622 | -0.0242622 | -0.0242622 | 3.5e-18 | ok |
| Standard error | 0.00422431 | 0.00422431 | 0.00422431 | 4.3e-18 | ok |
| z value | -5.74347 | -5.74347 | -5.74347 | 1.8e-15 | ok |
| p value | 9.27565e-09 | 9.27565e-09 | 9.27565e-09 | 8.4e-23 | ok |
| CI lower | -0.0325417 | -0.0325417 | -0.0325417 | 1.4e-17 | ok |
| CI upper | -0.0159827 | -0.0159827 | -0.0159827 | 2.1e-17 | ok |
| Q statistic | 56.2514 | 56.2514 | 56.2514 | 2.1e-14 | ok |
| p value of Q | 2.21151e-06 | 2.21151e-06 | 2.21151e-06 | 2.7e-20 | ok |

### What the continuity correction and the double-zero rule change

There are two places where a program can add 1/2 to the cells, and they have different consequences. In `rma.mh`, a single value of `add`, `to` or `drop00`
(the scalar form) acts only on the study-level effect sizes and sampling variances, which feed the Q statistic. The pooled MH estimate is built from the raw counts, because a
study with a zero cell still adds a valid term to both sums and a study with no events in either arm adds zero to both. So under the scalar settings the pooled estimate cannot change
(first table below) and only Q moves (second table).

| Odds ratio, other settings: pooled log odds ratio | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Default | -1.2087 | -1.2087 | -1.2087 | 2.9e-15 | ok |
| to = all | -1.2087 | -1.2087 | -1.2087 | 2.9e-15 | ok |
| add = 0 | -1.2087 | -1.2087 | -1.2087 | 2.9e-15 | ok |
| drop00 = FALSE | -1.2087 | -1.2087 | -1.2087 | 2.9e-15 | ok |

| Odds ratio, other settings: Q statistic | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Default (1/2 added where a cell is zero, double-zero studies dropped) | 16.8637 | 16.8637 | 16.8637 | 3.9e-14 | ok |
| 1/2 added to every study (to = all) | 18.701 | 18.701 | 18.701 | 7.1e-15 | ok |
| No correction (add = 0) | 14.2992 | 14.2992 | 14.2992 | 3.6e-14 | ok |
| Double-zero studies kept (drop00 = FALSE) | 17.1607 | 17.1607 | 17.1607 | 2.5e-14 | ok |

The second place is inside the MH sums. Giving `add`, `to` and `drop00` as vectors of length two sends the second element to the sums themselves (the first stays with the study-level effects).
This is the version that matters when you compare with a program that corrects the cells before pooling, and it does change the pooled odds ratio. Here the odds ratio is
0.2986 with no correction in the sums, 0.3171 with 1/2 added to studies with a zero cell (double-zero studies dropped, k = 17),
and 0.3566 with 1/2 added to every study. The standard error falls from 0.2224 to 0.2144 and 0.1991 along the same sequence.
Keeping the double-zero study makes no difference without a correction (it adds 0 to both sums), but it does once 1/2 is added, as the rows with double-zero studies kept show.
Q and the Cochran-Mantel-Haenszel statistic move with the correction as well.

| Correction inside the MH sums: pooled log odds ratio | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| no 1/2 in the sums; double-zero studies dropped (k = 17) | -1.2087 | -1.2087 | -1.2087 | 2.9e-15 | ok |
| 1/2 in the sums for studies with a zero cell; double-zero studies dropped (k = 17) | -1.14858 | -1.14858 | -1.14858 | 2.2e-15 | ok |
| 1/2 in the sums for every study; double-zero studies dropped (k = 17) | -1.03126 | -1.03126 | -1.03126 | 3.1e-15 | ok |
| no 1/2 in the sums; double-zero studies kept (k = 18) | -1.2087 | -1.2087 | -1.2087 | 2.9e-15 | ok |
| 1/2 in the sums for studies with a zero cell; double-zero studies kept (k = 18) | -1.13792 | -1.13792 | -1.13792 | 2.4e-15 | ok |
| 1/2 in the sums for every study; double-zero studies kept (k = 18) | -1.02295 | -1.02295 | -1.02295 | 8.9e-16 | ok |

| Correction inside the MH sums: standard error | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| no 1/2 in the sums; double-zero studies dropped (k = 17) | 0.222445 | 0.222445 | 0.222445 | 1.4e-16 | ok |
| 1/2 in the sums for studies with a zero cell; double-zero studies dropped (k = 17) | 0.21443 | 0.21443 | 0.21443 | 2.2e-16 | ok |
| 1/2 in the sums for every study; double-zero studies dropped (k = 17) | 0.199135 | 0.199135 | 0.199135 | 0 | ok |
| no 1/2 in the sums; double-zero studies kept (k = 18) | 0.222445 | 0.222445 | 0.222445 | 1.4e-16 | ok |
| 1/2 in the sums for studies with a zero cell; double-zero studies kept (k = 18) | 0.212933 | 0.212933 | 0.212933 | 2.8e-17 | ok |
| 1/2 in the sums for every study; double-zero studies kept (k = 18) | 0.197976 | 0.197976 | 0.197976 | 8.3e-17 | ok |

| Correction inside the MH sums: Q statistic | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| no 1/2 in the sums; double-zero studies dropped (k = 17) | 16.8637 | 16.8637 | 16.8637 | 3.9e-14 | ok |
| 1/2 in the sums for studies with a zero cell; double-zero studies dropped (k = 17) | 16.4064 | 16.4064 | 16.4064 | 2.5e-14 | ok |
| 1/2 in the sums for every study; double-zero studies dropped (k = 17) | 15.8872 | 15.8872 | 15.8872 | 3.6e-14 | ok |
| no 1/2 in the sums; double-zero studies kept (k = 18) | 16.8637 | 16.8637 | 16.8637 | 3.9e-14 | ok |
| 1/2 in the sums for studies with a zero cell; double-zero studies kept (k = 18) | 16.3389 | 16.3389 | 16.3389 | 3.2e-14 | ok |
| 1/2 in the sums for every study; double-zero studies kept (k = 18) | 15.8691 | 15.8691 | 15.8691 | 2.3e-14 | ok |

| Correction inside the MH sums: Cochran-Mantel-Haenszel chi-square | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| no 1/2 in the sums; double-zero studies dropped (k = 17) | 32.3545 | 32.3545 | 32.3545 | 1.4e-14 | ok |
| 1/2 in the sums for studies with a zero cell; double-zero studies dropped (k = 17) | 31.0544 | 31.0544 | 31.0544 | 2.8e-14 | ok |
| 1/2 in the sums for every study; double-zero studies dropped (k = 17) | 28.4406 | 28.4406 | 28.4406 | 1.8e-14 | ok |
| no 1/2 in the sums; double-zero studies kept (k = 18) | 32.3545 | 32.3545 | 32.3545 | 1.4e-14 | ok |
| 1/2 in the sums for studies with a zero cell; double-zero studies kept (k = 18) | 30.8447 | 30.8447 | 30.8447 | 3.9e-14 | ok |
| 1/2 in the sums for every study; double-zero studies kept (k = 18) | 28.2704 | 28.2704 | 28.2704 | 1.8e-14 | ok |

### The same numbers by hand

The point estimates are ratios of sums over studies. With cell counts a, b (treated events, non-events) and c, d (control), group sizes n1 = a + b and n2 = c + d, and
n = n1 + n2, the odds ratio is the sum of a d / n divided by the sum of b c / n; the risk ratio is the sum of a n2 / n divided by the sum of c n1 / n; the risk difference is the sum of (a n2 - c n1) / n divided by the sum of n1 n2 / n.
The standard errors use the Robins-Breslow-Greenland variance for the two log ratios and the Sato variance for the risk difference. The code above implements all three in a few lines per measure.

| By hand against rma.mh | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| Odds ratio (log): estimate by hand | -1.2087 | -1.2087 | -1.2087 | 3.3e-15 | ok |
| Odds ratio (log): standard error by hand | 0.222445 | 0.222445 | 0.222445 | 1.9e-16 | ok |
| Risk ratio (log): estimate by hand | -1.17777 | -1.17777 | -1.17777 | 1.6e-15 | ok |
| Risk ratio (log): standard error by hand | 0.218168 | 0.218168 | 0.218168 | 5.6e-17 | ok |
| Risk difference: estimate by hand | -0.0242622 | -0.0242622 | -0.0242622 | 3.5e-18 | ok |
| Risk difference: standard error by hand | 0.00422431 | 0.00422431 | 0.00422431 | 4.3e-18 | ok |

The same function also reproduces every correction-inside-the-sums fit: add 1/2 to the chosen cells yourself, drop the double-zero studies if wanted, and apply the sums to the corrected counts.

| Correction inside the MH sums: by hand | R | Python | Julia | Largest difference | Check |
|---|---|---|---|---|---|
| no 1/2 in the sums; double-zero studies dropped (k = 17): estimate by hand | -1.2087 | -1.2087 | -1.2087 | 3.3e-15 | ok |
| no 1/2 in the sums; double-zero studies dropped (k = 17): standard error by hand | 0.222445 | 0.222445 | 0.222445 | 1.9e-16 | ok |
| 1/2 in the sums for studies with a zero cell; double-zero studies dropped (k = 17): estimate by hand | -1.14858 | -1.14858 | -1.14858 | 2.7e-15 | ok |
| 1/2 in the sums for studies with a zero cell; double-zero studies dropped (k = 17): standard error by hand | 0.21443 | 0.21443 | 0.21443 | 2.8e-16 | ok |
| 1/2 in the sums for every study; double-zero studies dropped (k = 17): estimate by hand | -1.03126 | -1.03126 | -1.03126 | 3.1e-15 | ok |
| 1/2 in the sums for every study; double-zero studies dropped (k = 17): standard error by hand | 0.199135 | 0.199135 | 0.199135 | 2.8e-17 | ok |
| no 1/2 in the sums; double-zero studies kept (k = 18): estimate by hand | -1.2087 | -1.2087 | -1.2087 | 3.3e-15 | ok |
| no 1/2 in the sums; double-zero studies kept (k = 18): standard error by hand | 0.222445 | 0.222445 | 0.222445 | 1.9e-16 | ok |
| 1/2 in the sums for studies with a zero cell; double-zero studies kept (k = 18): estimate by hand | -1.13792 | -1.13792 | -1.13792 | 2.9e-15 | ok |
| 1/2 in the sums for studies with a zero cell; double-zero studies kept (k = 18): standard error by hand | 0.212933 | 0.212933 | 0.212933 | 5.6e-17 | ok |
| 1/2 in the sums for every study; double-zero studies kept (k = 18): estimate by hand | -1.02295 | -1.02295 | -1.02295 | 4.4e-16 | ok |
| 1/2 in the sums for every study; double-zero studies kept (k = 18): standard error by hand | 0.197976 | 0.197976 | 0.197976 | 5.6e-17 | ok |

Within each language the hand calculation reproduces `rma.mh` (largest absolute gap in any estimate or standard error, over all three languages: 6.7e-16), so a mismatch with
another program is not a sign that either side computes the MH sums wrongly.

## Compared with R

The tables above set the R 5.3-4 value beside the Python and Julia value for 76 quantities. The largest absolute difference from R in any of them is 5.0e-14; no quantity differs by more than 1e-6.
The tolerance used for the check column is 1e-6. Every value was produced by the scripts in this folder and written to `results_R.json`, `results_Python.json` and `results_Julia.json`.
The Cochran-Mantel-Haenszel and Tarone statistics are reported by `rma.mh` only for the odds ratio, so they appear only in the odds ratio tables.

## How to read it

- **Check the sums first.** If a program reports the same pooled odds ratio to several decimals but a different standard error, it is almost certainly using another variance formula; if the standard error also matches, look at the heterogeneity statistics.
- **Find out where the 1/2 goes.** If the program adds it to the study-level effect sizes only, the pooled MH estimate stays at the raw-count value and only Q and the study-level display change. If it adds it to the cells before the sums are formed, the pooled estimate itself moves (here from 0.2986 to 0.3171 for studies with a zero cell with double-zero studies dropped, and to 0.3566 for every study). Match the setting before comparing numbers; `rma.mh` can reproduce either with length-two `add`, `to` and `drop00`. Whether a particular external program does one or the other was not checked here.
- **Double-zero studies.** A study with no events in either arm carries no information about the odds ratio or the risk ratio in the MH sums, but it does carry weight in the risk difference. Whether it is displayed, counted in k, or dropped depends on the program.
- **Heterogeneity.** MH assumes one common effect. The Q test for the odds ratio here is not significant, but Tarone's test is borderline, and for the risk difference Q is clearly large: the common-effect assumption is scale dependent.

## Not yet available

Nothing needed for this page is missing in Python or Julia: `rma_mh` supports the three measures and the options used above. Output from Stata, RevMan or other R packages is not reproduced here, because those programs were not run.

## Source

Inspired by the page "Comparison of the Mantel-Haenszel method in different software" on the metafor project website (https://www.metafor-project.org/doku.php/tips:comp_mh_different_software); see the original for the R version. This page is written independently, with its own text, code and analysis.
