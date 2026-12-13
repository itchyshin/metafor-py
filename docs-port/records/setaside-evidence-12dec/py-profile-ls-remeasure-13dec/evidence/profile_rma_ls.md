# profile_rma_ls: R1 re-measure against the post-fix record (13 December 2026)

Record: comparison folder py-profile-family-postfix-13dec/rp (record-r5-rp, this package at commit fc082a3a; R values unchanged from py-robust-profile-fix1 out-r.json, byte-identical spec, inputs and out-r.json). R 4.6.0, metafor 5.3.4, one job at a time, OPENBLAS_NUM_THREADS=1. Seed 0 (no jitter) reproduced the stored R result exactly (max relative difference 0.0). Seeds 1..20: relative 1e-12 U(-1,1) on every non-integer number of spec.json and inputs.json (scripts/jit.R). Tolerance kind B: |this package - R| <= 1e-8 + 1e-6 |R|.

| case | failing elements | smallest move/gap | R NA in any seed | R error in any seed | discrete or text failures | verdict |
|---|---|---|---|---|---|---|
| profile|ls/bcg-scale-ablat/alpha=2 | 30 | 2.418 | no | 0 | none | FOUND (all elements) |
| profile|ls/bcg-mods-scale/alpha=1 | 39 | 1.337 | no | 0 | none | FOUND (all elements) |
| profile|ls/bcg-mods-scale/alpha=2 | 46 | 1.345 | no | 0 | none | FOUND (all elements) |

Per-element gap, R max movement, ratio and FOUND flag: profile_rma_ls.tsv. R's value in every seed: profile_rma_ls-seeds.tsv. Raw R runs: ../out/rp-rel*-seed*.json.

## Separate reviewer check (13 December 2026)

- Failing elements recomputed from the record's out-r.json and out-py.json with the record's own kind B rule (every element, not the first 8 the comparison prints): 30, 39 and 46, the same sets as above; no string, count, NA-position, Inf or structural failure in any of the three cases.
- R seeds 0 to 20 re-run separately with the same scripts: results identical to ../out, seed 0 equal to the stored R values, no R error or warning in any seed, no R string output moves. Smallest move/gap 2.418 (ci.ub[5]), 1.337 (ci.ub[1]) and 1.345 (beta[2]); every element has move/gap at least 1.
- Interior fit: R's fits have finite alpha with finite standard errors and a positive definite alpha covariance (bcg-scale-ablat: alpha = -1.161, -0.0002, SE 0.536, 0.070; bcg-mods-scale: alpha = -2.567, -0.0007, SE 1.205, 0.080); tau2 per study 0.31 to 0.31 and 0.076 to 0.078; the alpha parameters have no bounds, and the profile maximum lies inside the grid. At the outer grid points the refitted other alpha gives small tau2 for some studies (down to 4e-5), which is where the profile is least well determined.
- The margin is thin for bcg-mods-scale (1.34 against the threshold 1). Within each case the ratios are almost constant (2.418 to 2.432; 1.337 to 1.338; 1.345 to 1.346), as expected when one quantity, the confidence bound of alpha from which the grid is built, drives all failing elements.
