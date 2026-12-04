# analyses-proportions-glmm

Pooling single proportions (`dat.pritz1997`): four transformations under a normal model against a binomial model. All text, code and figures were written for this project.

Files: `show_proportions-glmm.{R,py,jl}` (the snippets shown on the page), `proportions-glmm.{R,py,jl}` (run the snippet and write
`results_{R,Python,Julia}.json`), `rec.{R,py,jl}` (the small recorder they use), `fig_compare.{R,py,jl}` (figure), `check_onestep.py`
(shows that the Python one-step call for PAS and PFT applies a correction that R does not), `page_src.md` (the page text with placeholders)
and `build_page.py` (fills the placeholders from the three results files and writes `page.md`).

Run from this folder, one process at a time (OPENBLAS_NUM_THREADS=1, JULIA_NUM_THREADS=2). R must be metafor 5.3-4; set METAFOR_RLIB to its
library folder if it is not the default one. The Julia figure needs CairoMakie.

Note for the agreement check: the four rows "PAS/PFT: estimate/tau^2 from rma(measure = ...)" in the section "One call in place of two steps"
differ on purpose (Python against R up to 2.9e-2); they document a Python defect and should be listed as not compared, or the page given its own tolerance.
