# Examples of R help page vcalc (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step
from metafor.datasets import load_dataset  # Python: bundled metadat data (not exported at top level yet)
import numpy as np
from metafor import vcalc, blsplit


def cov2cor(x):
    x = np.asarray(x, dtype=float)
    d = np.sqrt(np.diag(x))
    r = x / np.outer(d, d)
    np.fill_diagonal(r, 1.0)
    return r


def head(d, n):
    return {k: np.asarray(v)[:n] for k, v in d.items()}


def asint(d, k):
    try:
        d[k] = np.asarray(d[k], dtype=float).astype(int)    # numeric ids -> int, so that blsplit() labels are "1", "2", ...
    except (ValueError, TypeError):
        pass


############################################################################
### see help(dat.assink2016) for further details on this dataset
dat = load_dataset("dat.assink2016")
asint(dat, "study")
rec("L14", head(dat, 9))

### assume that the effect size estimates within studies are correlated with rho=0.6
V = vcalc("vi", cluster="study", obs="esid", data=dat, rho=0.6)

m = np.isin(dat["study"], [1, 2])
### show part of V matrix for studies 1 and 2
rec("L20", np.round(V[np.ix_(m, m)], 4))

### or show as list of matrices
rec("L23", blsplit(V, dat["study"], np.round, [4]))   # Python: extra arguments of fun go in a list

### use a correlation of 0.7 for estimates corresponding to the same type of
### delinquent behavior and a correlation of 0.5 for estimates corresponding
### to different types of delinquent behavior
V = vcalc("vi", cluster="study", type="deltype", obs="esid", data=dat, rho=[0.7, 0.5])
rec("L29", {"16": np.round(blsplit(V, dat["study"], np.round, [3])["16"], 3)})

### examine the correlation matrix for study 16
rec("L32", blsplit(V, dat["study"], cov2cor))

############################################################################
### see help(dat.ishak2007) for further details on this dataset
w = load_dataset("dat.ishak2007")
rec("L39", head(w, 5))

### create long format dataset (R: reshape(direction="long") then order by study, time)
rows = []
for i in range(len(w["study"])):
    for t in (1, 2, 3, 4):
        rows.append((w["study"][i], t, float(w["y%di" % t][i]), float(w["v%di" % t][i]), w["mdur"][i], w["mbase"][i]))
rows.sort(key=lambda r: (str(r[0]).lower(), str(r[0]), r[1]))
### remove missing measurement occasions from dat
rows = [r for r in rows if not np.isnan(r[2])]
dat = {"study": np.array([r[0] for r in rows], dtype=object), "time": np.array([r[1] for r in rows], dtype=float),
       "yi": np.array([r[2] for r in rows]), "vi": np.array([r[3] for r in rows]),
       "mdur": np.array([r[4] for r in rows]), "mbase": np.array([r[5] for r in rows])}
### show the data for the first 5 studies
rec("L51", head(dat, 8))

### construct the full (block diagonal) V matrix with an AR(1) structure
### assuming an autocorrelation of 0.97 as estimated by Ishak et al. (2007)
V = vcalc("vi", cluster="study", time1="time", phi=0.97, data=dat)
rec("L56", V[:8, :8])
rec("L57", cov2cor(V[:8, :8]))

### or show as a list of matrices
rec("L60", blsplit(V, dat["study"]))
rec("L61", blsplit(V, dat["study"], cov2cor))

############################################################################
### see help(dat.kalaian1996) for further details on this dataset
dat = load_dataset("dat.kalaian1996")
asint(dat, "study")
rec("L68", head(dat, 12))

### construct the variance-covariance matrix assuming rho = 0.66 for effect size
### estimates corresponding to the 'verbal' and 'math' outcome types
V = vcalc("vi", cluster="study", type="outcome", data=dat, rho=0.66)
rec("L73", np.round(V[:12, :12], 4))

############################################################################
### see help(dat.berkey1998) for further details on this dataset
dat = load_dataset("dat.berkey1998")

### variables v1i and v2i correspond to the 2x2 var-cov matrices of the studies;
### so use these variables to construct the V matrix (note: since v1i and v2i are
### var-cov matrices and not correlation matrices, set vi=1 for all rows)
V = vcalc(1, cluster="author", rvars=["v1i", "v2i"], data=dat)
rec("L85", V)
rec("L86", np.round(cov2cor(V), 2))

### or show as a list of matrices
rec("L89", blsplit(V, dat["author"], lambda x: np.round(cov2cor(x), 2)))

asint(dat, "trial")
### construct the variance-covariance matrix assuming rho = 0.4 for effect size
### estimates corresponding to the 'PD' and 'AL' outcome types
V = vcalc("vi", cluster="trial", type="outcome", data=dat, rho=0.4)
rec("L94", np.round(V, 4))
rec("L95", cov2cor(V))

############################################################################
### see help(dat.knapp2017) for further details on this dataset
dat = load_dataset("dat.knapp2017")
asint(dat, "study")
rec("L102", dat)

def isna(v):
    return v is None or (isinstance(v, float) and np.isnan(v))

def codes(vals):   # Python: mimics as.integer(factor(x)), NA stays NA
    lv = sorted({v for v in vals if not isna(v)}, key=lambda v: v.lower() if isinstance(v, str) else v)
    return [np.nan if isna(v) else lv.index(v) + 1 for v in vals]

### create variable that indicates the task and difficulty combination as increasing integers
td = np.empty(len(dat["study"]), dtype=object)
for s in np.unique(dat["study"]):
    idx = np.where(dat["study"] == s)[0]
    tk = codes([dat["task"][i] for i in idx])
    df = codes([dat["difficulty"][i] for i in idx])
    for j, i in enumerate(idx):
        d = 1 if np.isnan(df[j]) else int(df[j])
        td[i] = "%d.%d" % (int(tk[j]), d)
dat["task.diff"] = td

### construct correlation matrix for two tasks with four different difficulties where the
### correlation is 0.4 for different difficulties of the same task, 0.7 for the same
### difficulty of different tasks, and 0.28 for different difficulties of different tasks
R = np.full((8, 8), 0.4)
R[4:8, 0:4] = 0.28; R[0:4, 4:8] = 0.28
for i in range(4):
    R[i, 4 + i] = 0.7; R[4 + i, i] = 0.7
np.fill_diagonal(R, 1.0)
labs = ["%d.%d" % (a, b) for a in (1, 2) for b in (1, 2, 3, 4)]   # Python: stands in for rownames(R) <- colnames(R) <- ...
rec("L120", R)

### construct an approximate V matrix accounting for the use of shared groups and
### for correlations among tasks/difficulties as specified in the R matrix above
V = vcalc("vi", cluster="study", grp1="group1", grp2="group2", w1="n_sz", w2="n_hc",
          obs="task.diff", rho=(R, labs), data=dat)
Vs = list(blsplit(V, dat["study"]).values())
rec("L127", cov2cor(Vs[2]))   # study with multiple SZ groups and a single HC group
rec("L128", cov2cor(Vs[5]))   # study with two task types and multiple difficulties
rec("L129", cov2cor(Vs[11]))  # study with multiple difficulties for the same task
rec("L130", cov2cor(Vs[23]))  # study with separate rows for males and females
rec("L131", cov2cor(Vs[28]))  # study with separate rows for three genotypes
