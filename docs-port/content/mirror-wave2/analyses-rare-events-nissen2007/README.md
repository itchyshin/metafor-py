# analyses-rare-events-nissen2007

Rare events (`dat.nissen2007`): inverse-variance pooling with continuity corrections, Mantel-Haenszel, Peto and exact likelihood models. All text, code and figures were written for this project.

Files: `show_rare-events-nissen2007.{R,py,jl}` (the snippets shown on the page), `rare-events-nissen2007.{R,py,jl}` (run the snippet and write
`results_{R,Python,Julia}.json`; the R script takes about two minutes because it also tries CM.EL with heterogeneity), `rec.{R,py,jl}` (the small
recorder they use), `fig_methods.{R,py,jl}` (figure), `check_cmel_se.py` (analytic estimate and standard error of the conditional exact model,
numpy and scipy only; reads the three results files and writes `check_cmel_se.json`), `check_cmel_re.{R,py,jl}` (CM.EL with heterogeneity under
four optimizers; write `check_cmel_re_{R,Python,Julia}.txt`; the R script takes about four minutes), `page_src.md` (the page text with
placeholders) and `build_page.py` (fills the placeholders and writes `page.md`).

Run from this folder, one process at a time (OPENBLAS_NUM_THREADS=1, JULIA_NUM_THREADS=2). R must be metafor 5.3-4; set METAFOR_RLIB to its
library folder if it is not the default one. BiasedUrn is not needed. The Julia figure needs CairoMakie.

Note for the agreement check: the CM.EL rows (standard error, CI limits, p value; both outcomes) differ from R by up to 1.7e-4 and the two rows
"stops with an error" differ by design; the page explains both. They need a page tolerance or a not-compared entry.
