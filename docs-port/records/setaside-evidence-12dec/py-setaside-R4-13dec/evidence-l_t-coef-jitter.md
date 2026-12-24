# Noise evidence, case l_t/coef (record pc_coef_fresh, lane py-predict-confint-allclasses-r14)

Fit: `rma(yi, vi, method='REML', scale=~x1m, mods=~x1m, test='t')` on data set A of the lane's spec.json (8 studies). The failing element is `coef$alpha[1]` (x1m of the scale model).

Protocol (the agreed one): relative 1e-12 * U(-1,1) on every non-integer input of the R call (yi, vi, x1m), seeds 1..20, seed 0 = no jitter and must reproduce the oracle; the lane's own `jit_all.R` is used (read only). R 4.6.0, metafor 5.3.4, live run 12 Dec 2026 (`jitter_l_t_coef.R`, `jitter_l_t_coef.json`, table `evidence-l_t-coef-jitter.tsv`).

- Seed 0 reproduces the stored oracle exactly (beta and alpha, all four values; checked after the run, alpha[1] = -0.199147559573505).
- Port alpha[1] = -0.199147306440006; gap to R seed 0 = 2.531e-07 (relative 1.27e-06, outside kind B).
- Under the jitter R's alpha[1] ranges over [-0.199148971043, -0.199146990681] in 20 of 20 usable seeds (0 NA, 0 errors): the largest move from seed 0 is 1.411e-06, which is 5.6 times the gap, and the port value lies inside R's jitter range.
- The beta coefficients of the same fit move by at most 1.1e-12 (they match the port to 3.3e-16); only the scale coefficient alpha is unstable (R reports the Hessian-inversion warning in 12 of the 21 runs).
- The lane's own earlier jitter table (`py-noise-names-12dec-c0/evidence-coef_permutest_rma_uni.csv`) gives the same verdict for this case: R's movement 1.51e-6 against a gap of 2.53e-7, 20 of 20 seeds.

Verdict: noise (R's own result moves by at least the gap under the agreed jitter). This case is not R4.
