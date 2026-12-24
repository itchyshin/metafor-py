# Examples of R help page aggregate.escalc (metafor 5.3-4), translated to Python.
# rec("L<n>", obj) records the numbers of the R expression on line <n> of the Rd example (see _harness/rdrec.py).
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import escalc, vcalc, aggregate_escalc

### copy data into 'dat' and examine data  (the metadat data sets are escalc objects in R; wrap them here)
dk = load_dataset("dat.konstantopoulos2011")
dat = escalc(measure="GEN", yi="yi", vi="vi", data=dk)

### aggregate estimates to the district level, assuming independent sampling
### errors for multiples studies/schools within the same district
agg = aggregate_escalc(dat, cluster="district", struct="ID", addk=True)
rec("L15", agg)

### copy data into 'dat' and examine data
da = load_dataset("dat.assink2016")

### note: 'dat' is an 'escalc' object
# Python: class(dat) is not translated

### turn 'dat' into a regular data frame
# Python: as.data.frame() is not needed, da holds plain columns

### turn data frame into an 'escalc' object
dat = escalc(measure="SMD", yi="yi", vi="vi", data=da)

### aggregate the estimates to the study level, assuming a CS structure for
### the sampling errors within studies with a correlation of 0.6
agg = aggregate_escalc(dat, cluster="study", rho=0.6)
rec("L35", agg)

### use vcalc() and then the V argument
V = vcalc("vi", cluster="study", obs="esid", data=dat, rho=0.6)
agg = aggregate_escalc(dat, cluster="study", V=V)
rec("L40", agg)

### use a correlation of 0.7 for effect sizes corresponding to the same type of
### delinquent behavior and a correlation of 0.5 for effect sizes corresponding
### to different types of delinquent behavior
V = vcalc("vi", cluster="study", type="deltype", obs="esid", data=dat, rho=[0.7, 0.5])
agg = aggregate_escalc(dat, cluster="study", V=V)
rec("L47", agg)

### reshape 'dat.ishak2007' into long format (R: reshape(direction="long", ...), then order, drop NA yi)
di = load_dataset("dat.ishak2007")
rows = []
for t in range(1, 5):
    for i in range(len(di["study"])):
        rows.append((str(di["study"][i]), float(di["mdur"][i]), float(di["mbase"][i]), t,
                     float(di["y%di" % t][i]), float(di["v%di" % t][i])))
rows.sort(key=lambda r: (r[0], r[3]))
rows = [r for r in rows if not np.isnan(r[4])]
long = dict(study=np.array([r[0] for r in rows], dtype=object), mdur=np.array([r[1] for r in rows]),
            mbase=np.array([r[2] for r in rows]), time=np.array([r[3] for r in rows], dtype=float),
            yi=np.array([r[4] for r in rows]), vi=np.array([r[5] for r in rows]))
rec("L56", {k: v[:8] for k, v in long.items()})   # head(dat, 8)
# Python: wrap the long data in an escalc object, as reshape() keeps that class in R
dat = escalc(measure="GEN", yi="yi", vi="vi", data=long)

### aggregate the estimates to the study level, assuming a CAR structure for
### the sampling errors within studies with an autocorrelation of 0.9
agg = aggregate_escalc(dat, cluster="study", struct="CAR", time="time", phi=0.9)
rec("L61", {k: np.asarray(agg[k])[:5] for k in ("mdur", "mbase", "time", "yi", "vi")})   # head(agg, 5)
