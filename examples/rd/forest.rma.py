# Examples of R help page forest.rma (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
import metafor as mf
from metafor import *

# matplotlib is not installed in the server environment, so every plot call uses draw=False (layout only, nothing drawn).
# par()/text()/abline() calls (L18-L20, L78, L106-L110, L135-L138) change R's graphics state only: nothing to translate.

### meta-analysis of the log risk ratios using a random-effects model
bcg = load_dataset("dat.bcg")
slab = ["%s, %d" % (a, int(y)) for a, y in zip(bcg["author"], bcg["year"])]
D = dict(draw=False)
res = rma(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg, slab=slab)
### default forest plot of the log risk ratios and pooled estimate
with step("L13"): forest(res, **D)

### pooled estimate in row -1; studies in rows k=13 through 1; horizontal
### lines in rows 0 and k+1; two extra lines of space at the top for headings,
### and other annotations; headings in line k+2
# Python: the par() and text() calls that show the row numbers are not translated

### can also inspect defaults chosen
with step("L23"):
    defaults = forest(res, **D)
    rec("L24", defaults)

### several forest plots illustrating the use of various arguments
with step("L27"): forest(res, **D)
with step("L28"): forest(res, alim=(-3, 3), **D)
with step("L29"): forest(res, alim=(-3, 3), order="rev", **D)
with step("L30"): forest(res, alim=(-3, 3), order="prec", **D)
with step("L31"): forest(res, alim=(-3, 3), order="est", **D)
with step("L32"): forest(res, alim=(-3, 3), order=bcg["ablat"], **D)

### various ways to show the prediction interval
with step("L35"): forest(res, addpred=True, **D)
with step("L36"): forest(res, predstyle="line", **D)  # same
with step("L37"): forest(res, predstyle="line2", **D)  # also show the prediction interval bounds
with step("L38"): forest(res, predstyle="polygon", **D)
with step("L39"): forest(res, predstyle="polygon", col=["black", "white"], **D)
with step("L40"): forest(res, predstyle="bar", **D)
with step("L41"): forest(res, predstyle="shade", **D)
with step("L42"): forest(res, predstyle="dist", **D)

### specify the predictive distribution via the 'preddist' argument
pred = predict(res)
xs = np.linspace(-3, 3, 10000)
mu = float(np.ravel(res.beta)[0]); sd = float(np.ravel(pred.pi_se)[0])
dens = {"x": xs, "y": np.exp(-0.5 * ((xs - mu) / sd) ** 2) / (sd * np.sqrt(2 * np.pi))}   # dnorm(x, mean, sd)
with step("L48"): forest(res, predstyle="dist", preddist=dens, **D)

### adjust xlim values to see how that changes the plot
with step("L51"):
    defaults = forest(res, **D)
    rec("L52", defaults["xlim"])  # this shows what xlim values were chosen by default
with step("L53"): rec("L53", defaults["usr"][:2])   # or use par("usr") to get the same values (Python: the returned list has no 'usr' in the package)
with step("L54"): forest(res, xlim=(-12, 16), **D)
with step("L55"): forest(res, xlim=(-18, 10), **D)
with step("L56"): forest(res, xlim=(-6, 4), **D)

### illustrate the transf argument (note the asymmetric CI bounds)
with step("L59"): forest(res, transf=np.exp, at=np.arange(0, 8), xlim=(-8, 12), refline=1, **D)

### illustrate the atransf argument (note that the CIs now look symmetric)
with step("L62"): forest(res, atransf=np.exp, at=np.log([0.05, 0.25, 1, 4, 20]), xlim=(-8, 7), **D)

### showweights argument
with step("L65"): forest(res, atransf=np.exp, at=np.log([0.05, 0.25, 1, 4, 20]), xlim=(-8, 8), order="prec", showweights=True, **D)

### illustrate the shade argument
with step("L69"): forest(res, shade="zebra", **D)  # string
with step("L70"): forest(res, shade=np.asarray(bcg["year"]) >= 1970, **D)  # logical vector
with step("L71"): forest(res, shade=[1, 5, 10], **D)  # numeric vector

ilab = np.column_stack([bcg["tpos"], bcg["tneg"], bcg["cpos"], bcg["cneg"]])
### forest plot with extra annotations
### note: may need to widen the plotting device to avoid overlapping text
with step("L75"): forest(res, atransf=np.exp, at=np.log([0.05, 0.25, 1, 4]), xlim=(-16, 6), ilab=ilab, ilab_lab=["TB+", "TB-", "TB+", "TB-"],
                          ilab_xpos=[-9.5, -8, -6, -4.5], cex=0.85, header="Author(s) and Year", **D)
# Python: the text() call that adds the "Vaccinated" and "Control" headings is not translated

### mixed-effects model with absolute latitude as moderator
res = rma(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", mods="~ ablat", data=bcg, slab=slab)

### forest plot with observed and fitted values
with step("L85"): forest(res, xlim=(-9, 5), at=np.log([0.05, 0.25, 1, 4]), order="fit", ilab=np.asarray(bcg["ablat"], dtype=float)[:, None], ilab_xpos=[-4.5],
                          ilab_lab=["Latitude"], atransf=np.exp, header="Author(s) and Year", **D)

### meta-analysis of the log risk ratios using a random-effects model
res = rma(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=bcg, slab=slab)
### for more complicated plots, the ylim and rows arguments may be useful
with step("L94"): forest(res, **D)
with step("L95"): forest(res, ylim=(-2, 16), **D)  # the default
with step("L96"): forest(res, ylim=(-2, 20), **D)  # extra space in plot
with step("L97"): forest(res, ylim=(-2, 20), rows=[17, 16, 15, 12, 11, 10, 9, 8, 7, 6, 3, 2, 1], **D)  # set positions

### forest plot with subgrouping of studies
### note: may need to widen plotting device to avoid overlapping text
with step("L101"): tmp = forest(res, xlim=(-16, 6), at=np.log([0.05, 0.25, 1, 4]), atransf=np.exp, ilab=ilab, ilab_lab=["TB+", "TB-", "TB+", "TB-"],
                                 ilab_xpos=[-9.5, -8, -6, -4.5], cex=0.85, ylim=(-2, 21), order=np.unique(np.asarray(bcg["alloc"]), return_inverse=True)[1] + 1,   # R: order=alloc (character); the package needs numeric sort keys
                                 rows=[1, 2, 5, 6, 7, 8, 9, 10, 11, 14, 15, 16, 17], header="Author(s) and Year", shade=[3, 12, 18], **D)
# Python: the par() and text() calls that add the headings and subgroup labels are not translated

### see also the addpoly.rma function for an example where summaries
### for the three subgroups are added to such a forest plot

### illustrate the efac argument
with step("L116"): forest(res, **D)
with step("L117"): forest(res, efac=[0, 1, 1], **D)  # no vertical lines at the end of the CIs
with step("L118"): forest(res, alim=(-3, 1), efac=[0, 1, 1], **D)  # still shows arrows when CIs extend beyond 'alim'

### illustrate use of the olim argument with a meta-analysis of raw proportions
### (data from Pritz, 1997); without olim=c(0,1), some of the CIs would have upper
### bounds larger than 1
dat = escalc(measure="PR", xi="xi", ni="ni", data=load_dataset("dat.pritz1997"))
pz = load_dataset("dat.pritz1997")
res = rma("yi", "vi", data=dat, slab=["%s) %s" % (a, b) for a, b in zip(pz["study"], pz["authors"])])
with step("L125"): forest(res, xlim=(-0.8, 1.6), alim=(0, 1), psize=1, refline=float(np.ravel(res.beta)[0]), olim=(0, 1), **D)

### an example of a forest plot where the data have a multilevel structure and
### we want to reflect this by grouping together estimates from the same cluster
dat = load_dataset("dat.konstantopoulos2011")
res = rma_mv("yi", "vi", random="~ 1 | district/school", data=dat,
             slab=["District %s, School: %s" % (a, b) for a, b in zip(dat["district"], dat["school"])])
dd = np.concatenate([[0], np.diff(np.asarray(dat["district"], dtype=float))]); dd[dd > 0] = 1
rows = np.arange(1, int(res.k) + 1) + np.cumsum(dd)
# Python: the par() and abline() calls are not translated
with step("L136"): forest(res, cex=0.5, rows=rows, ylim=(-2, rows.max() + 3), **D)

### another approach where clusters are shaded in a zebra style
with step("L141"): forest(res, cex=0.6, shade=(np.unique(np.asarray(dat["district"]), return_inverse=True)[1] + 1) % 2 != 0, **D)
