# analyses-vanhouwelingen1993

Our own version of the metafor project wiki page `analyses:vanhouwelingen1993`. All text, code and figures were written for this project.

Files: `show_vanhouwelingen1993.{R,py,jl}` (the snippets shown on the page), `vanhouwelingen1993.{R,py,jl}` (run the snippet and write `results_{R,Python,Julia}.json`),
`rec.{R,py,jl}` (the small recorder they use), `fig_*.{R,py,jl}` (figures), `page_src.md` (the page text with placeholders) and
`build_page.py` (fills the placeholders from the three results files and writes `page.md`).

Run from this folder, one process at a time (OPENBLAS_NUM_THREADS=1, JULIA_NUM_THREADS=2). R must be metafor 5.3-4; set
METAFOR_RLIB to its library folder if it is not the default one.

    Rscript vanhouwelingen1993.R
    PYTHONPATH=<metafor python src>:<metadat python src> python3 vanhouwelingen1993.py
    julia --project=<Metafor julia project, with Metadat on the load path> vanhouwelingen1993.jl
    python3 build_page.py

Figures (Julia needs CairoMakie on the load path): run `fig_*.R`, `fig_*.py` and `fig_*.jl` the same way.
