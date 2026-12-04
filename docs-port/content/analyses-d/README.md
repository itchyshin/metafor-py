# analyses-d: multilevel meta-analysis with a known sampling covariance matrix

One item, `multilevel-vcalc`, on simulated data (17 studies, 100 effect sizes, seed 20260101; `make_data.R` writes `sim-multilevel.csv`).
No real data set rows are stored. The idea and the quantity mapping follow Williams et al. (2026), "Meta-analysis with the glmmTMB R package",
Research Synthesis Methods, doi 10.1017/rsm.2026.10128.

Run from `analyses-d/multilevel-vcalc` (R metafor 5.3-4 is ground truth; one process at a time, OPENBLAS_NUM_THREADS=1, JULIA_NUM_THREADS=2):

    Rscript multilevel-vcalc.R
    PYTHONPATH=<python worktree>/src python3 multilevel-vcalc.py
    julia --project=<julia worktree> multilevel-vcalc.jl
    cd .. && python3 build_page.py     # rebuilds multilevel-vcalc/page.md from the results files
