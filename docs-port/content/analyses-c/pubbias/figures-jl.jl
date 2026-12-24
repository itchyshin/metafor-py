# Publication bias page: three funnel figures (Julia). Canvas 6.5 x 5 in at 150 dpi (Makie writes 2 px per unit).
# Needs CairoMakie on JULIA_LOAD_PATH (render_trace writes nothing without it), e.g.
#   JULIA_LOAD_PATH="@:@stdlib:$FIGENV" julia --project=<Metafor.jl> figures-jl.jl
using Metafor, CairoMakie
using Metafor: render_trace, funnel_trace

d = load_dataset("dat.hackshaw1998")
res = rma(d.yi, d.vi)
tf = trimfill(res)
tr(r) = hasproperty(r, :trace) ? r.trace : r.calls
save(r, name) = render_trace(tr(r); file = "img/$name-jl.png", size = (487.5, 375))
lab = "Log odds ratio"
shade = ["white", "gray55", "gray75"]
save(funnel_trace(res; level = [90, 95, 99], shade = shade, refline = 0, xlab = lab), "funnel-contour")
save(funnel_trace(tf; level = [90, 95, 99], shade = shade, refline = 0, xlab = lab), "funnel-trimfill")
save(funnel_trace(res; yaxis = "seinv", level = [90, 95, 99], shade = shade, refline = 0, xlab = lab), "funnel-precision")
# selection function of the negative exponential selection model
save(plot_selmodel(selmodel(res; type = "negexp"); draw = false), "selmodel-negexp")
