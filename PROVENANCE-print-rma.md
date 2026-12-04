# PROVENANCE-print-rma (printed output), R metafor 5.3-4 (pinned 0031b3ea)

`print_rma.py` ports print.rma.uni, print.rma.mh, print.rma.peto, print.summary.rma, print.list.rma, print.confint.rma,
print.list.confint.rma, print.anova.rma (Wald.btt, att, Xb, Za, LRT) and print.vcovmat. Text is compared line by line
after right-trimming. Rules reproduced: wrapping of data frames only while the line stays below 80 characters,
right-justified signif-star column with empty header, `fmtp(add0=TRUE)` giving "< 0.0001", `.get.digits` pmatch semantics,
slab names on printed vcov matrices, X./Z. column names for predict addx/addz, "Test of Location Coefficients" for ls.

## Not matched (38 failures; none can be loosened because text is compared)
- 34 ls print/summary cases (print, summary, d6, showfit, nostars, nolegend, digits-named, num, ls_REML, ls_ML, ls_knha,
  ls_scale_only): the scale-coefficient se or CI differs from R in the 4th to 6th printed digit, e.g. se 3.4199 (R) vs
  3.4200, ci.lb -9.2454 vs -9.2457 (ls_REML). Cause: R's nlminb answer and Hessian. Not reproducible without PORT.
- 3 ls confint prints (confint-ls_REML, -lv90-, -d2- for ls_REML): the same alpha.1 upper-bound
  difference described in PROVENANCE-uni-methods.md.
- anova-Za-Z: the same optimizer gap (se 3.4199 vs 3.4200).

## Harness changes (representation only)
- `summary-vec-d`: the oracle JSON lost the names of `c(est=1, se=2, test=3, pval=4, ci=2, var=3, ll=2, I2=1, tau=2, ci=3)`.
  The test rebuilds the named vector. R's pmatch keeps the first `ci`; `ll`, `I2`, `tau` and the second `ci` match
  nothing, so the effective digits are est 1, se 2, test 3, pval 4, ci 2, var 3.
- For predict/leave1out, a string `transf` stays a string (R was given the string, not the function).
