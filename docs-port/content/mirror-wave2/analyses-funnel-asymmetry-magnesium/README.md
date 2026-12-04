# analyses-funnel-asymmetry-magnesium

Funnel asymmetry tests and their options, on the 16 magnesium trials (`dat.egger2001`). All text, code and figures were written for this project.

Files: `show_funnel-asymmetry-magnesium.{R,py,jl}` (the snippets shown on the page), `funnel-asymmetry-magnesium.{R,py,jl}` (run the snippet and write
`results_{R,Python,Julia}.json`), `rec.{R,py,jl}` (the small recorder they use), `fig_funnel.{R,py,jl}` and `fig_cumul.{R,py,jl}` (figures),
`page_src.md` (the page text with placeholders) and `build_page.py` (fills the placeholders from the three results files and writes `page.md`).

Run from this folder, one process at a time (OPENBLAS_NUM_THREADS=1, JULIA_NUM_THREADS=2). R must be metafor 5.3-4; set METAFOR_RLIB to its
library folder if it is not the default one. The Julia figures need CairoMakie.
