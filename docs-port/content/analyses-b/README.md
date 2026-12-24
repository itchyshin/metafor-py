# analyses-b: worked examples beyond plain rma.uni

Three items, each in its own folder with a page fragment (`page.md`, built from the results files), three clean display snippets
(`show_<item>.R`, `.py`, `.jl`, the code shown on the page, which run on their own), three scripts
(`<item>.R`, `<item>.py`, `<item>.jl`) and three results files (`results_R.json`, `results_Python.json`, `results_Julia.json`).

| Folder | Data set | Methods |
|---|---|---|
| binary | dat.bcg | inverse variance, Mantel-Haenszel and Peto on 2 x 2 tables (OR and RR) |
| multilevel | dat.konstantopoulos2011 | rma_mv with `~ 1 \| district/school`, REML and ML, with and without a moderator |
| multivariate | dat.berkey1998 | rma_mv with given V (`bldiag`) and V from `vcalc`, struct UN and CS, LRT |

Run everything from this folder (the scripts use relative output paths):

    Rscript <item>/<item>.R
    PYTHONPATH=<python worktree>/src python3 <item>/<item>.py
    julia --project=<julia worktree> <item>/<item>.jl     # JULIA_NUM_THREADS=2
    python3 compare.py      # largest absolute difference per quantity, flags anything over 1e-6
    python3 check_display.py <python src> <julia project> <R library>  # runs the show_ snippets, checks them against the results files
    python3 build_pages.py  # rebuilds the three page.md files from the results files

Results JSON shape: `{item, language, models: {name: {beta[], se[], ci_lb[], ci_ub[], QE, k, ll, AIC, BIC, ...}}}`;
variance components are `sigma2[]` (rma_mv nested), `tau2` and `rho` (struct models), matrices `G` and `vcov_beta` as nested arrays.
Missing values are null. See FINDINGS.md for open issues.
