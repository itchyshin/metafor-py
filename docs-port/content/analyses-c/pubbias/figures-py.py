# Publication bias page: three funnel figures (Python). Canvas 6.5 x 5 in at 150 dpi.
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metafor as m
from metafor.plot_render import render

d = m.load_dataset("dat.hackshaw1998")
res = m.rma(np.asarray(d["yi"], float), np.asarray(d["vi"], float))
tf = m.trimfill(res)

def save(r, name):
    fig, ax = render(r["trace"], figsize=(6.5, 5)); fig.set_size_inches(6.5, 5)
    fig.savefig(f"img/{name}-py.png", dpi=150); plt.close(fig)

lab = "Log odds ratio"
save(m.funnel(res, level=[90, 95, 99], shade=["white", "gray55", "gray75"], refline=0, xlab=lab, draw=False), "funnel-contour")
save(m.funnel(tf, level=[90, 95, 99], shade=["white", "gray55", "gray75"], refline=0, xlab=lab, draw=False), "funnel-trimfill")
save(m.funnel(res, yaxis="seinv", level=[90, 95, 99], shade=["white", "gray55", "gray75"], refline=0, xlab=lab, draw=False), "funnel-precision")
# selection function of the negative exponential selection model
save(m.plot_selmodel(m.selmodel(res, type="negexp"), draw=False), "selmodel-negexp")
