# py-optports-16dec: plan and pre-run for porting ucminf, nlm and nloptr (Stage 0 only, 16 Dec 2026)

Base: local ref py-mvopt-16dec (563a4b55), scratch clone `scratchpad/py-optports-092912/repo`. No file under `src/` changed;
the worktree metafor-py-m2 was not touched. Nothing was downloaded (three `curl -I` header requests were made to read file sizes,
no content). Live R 4.6.0, metafor 5.3.4 from Rlib-5.3-4, ucminf 1.2.3 (user library), nloptr 2.2.1, BLAS = vecLib.
Python: `.venv` 3.14.8, numpy 2.5.5, scipy 1.18.1 (both built on Accelerate).

Rulings used: the user's "port ucminf; plan and pre-run only for nlm and nloptr", D-287 (over 3 h needs a plan, a pre-run and approval).
The full builds were not started.

## Headline

| port | pre-run result | old estimate | new estimate |
|---|---|---|---|
| ucminf | prototype reproduces **161 of 161** R calls on `mv/kon/optimizer=ucminf` bit for bit (x and f), with R's ending: convergence 4, neval 18, stepmax 0.042875, maxgradient 1.014242e-06. Also 709 of 709 calls on three test functions (with control args), including the returned inverse Hessian | 8 to 14 h | **5 to 6 h** |
| nlm | quick probe reproduces **58 of 58** R trace points of the kon case; on Rosenbrock / Wood only 24 of 93 and 6 of 196 (the probe lacks stepmax scaling, the cubic backtrack, the stop rule and the value cache) | 12 to 20 h | **10 to 14 h** |
| nloptr | quick probe reproduces **21 of 53** R trace points; call 22 differs by 3, 4 and 338 ulps (the floating-point detail of NLopt's C code, not the algorithm) | 8 to 14 h | **9 to 12 h** |

Total for the three: **24 to 32 h** (was 28 to 48 h). Estimates for ucminf went down because the pre-run did most of the hard part.

**No name flips from these three ports alone, under R1 to R5 as they stand** (section 5). rma_mv also needs hjk, nmk and mads closed.

## 0. Sources: what is on this machine

| needed | on this machine? | what was used instead | download if wanted (needs your yes) |
|---|---|---|---|
| ucminf 1.2.3 Fortran/C (UCMINF, SLINE, GR) | no source. The compiled `ucminf.so` with its `.dSYM` is in `~/Library/R/arm64/4.6/library/ucminf` (gfortran 14.2 -O2, arm64) | the disassembly (`otool -tV`): 1884 lines for the whole library. UCMINF, SLINE and GR read in full; constants from `__TEXT,__const` | `https://cran.r-project.org/src/contrib/ucminf_1.2.3.tar.gz`, 17,196 bytes. Not required any more; only to check the translation against the source text |
| R's `uncmin.c` (nlm) and nlm's C wrapper | no source. `libR.dylib` + `.dSYM` has `optif9`, `fstofd`, `optdrv_end`; `stats.so` has `nlm`, `fcn` | probe written from Dennis and Schnabel's algorithms as known | `https://svn.r-project.org/R/tags/R-4-6-0/src/appl/uncmin.c` (79,494 bytes) and `.../src/library/stats/src/optimize.c` (24,633 bytes). Whole R source: `https://cran.r-project.org/src/base/R-4/R-4.6.0.tar.gz` (40,916,004 bytes; not needed) |
| NLopt bobyqa and API | no source. `nloptr.so` (+ `.dSYM`) links a static NLopt built from **nlopt-2.10.1** (path string in the binary: `/Volumes/Builds/recipes/build/src/nlopt-2.10.1/`) | the port's Powell BOBYQA (`_bobyqa.py`, bit-equal to minqa) plus NLopt's rescaling read from the disassembly of `nlopt_compute_rescaling` | from `https://raw.githubusercontent.com/stevengj/nlopt/v2.10.1/`: `src/algs/bobyqa/bobyqa.c` 93,800 B, `src/api/optimize.c` 37,954 B, `src/api/options.c` 33,159 B, `src/util/rescale.c` 3,169 B, `src/util/stop.c` 7,961 B (176,043 B in all). The nloptr tarball (`https://cran.r-project.org/src/contrib/nloptr_2.2.1.tar.gz`, 2,253,853 B) is the R glue only on this build |

Without downloads the house method is the one used for minqa's BOBYQA (`_bobyqa.py` docstring): translate, then fix the fused
multiply-adds from the disassembly and the DWARF line table. That works for all three (each library has its `.dSYM`), but the
downloads would cut nlm and nloptr by about 2 to 3 h each (estimates below give both).

## 1. Algorithms and the exact R call paths

All three are reached from `rma.mv()` through `.chkopt()` and one `eval(str2lang(optcall))`, where the parameter vector is R's
`c(sigma2.init, tau2.init, rho.init, gamma2.init, phi.init)` (the kon case: 6 entries, 4 of them dummies that the objective
ignores; the optimiser still sees 6 dimensions). After the call `.chkconv()` maps the result. Read from metafor 5.3.4 with `deparse()`.

### ucminf
- Call: `ucminf::ucminf(par=<vector>, .ll.rma.mv, <ll args>, control=optcontrol)`; metafor sets no ucminf defaults. ucminf's
  defaults: `grtol=1e-6, xtol=1e-12, stepmax=1, maxeval=500, grad="forward", gradstep=c(1e-6,1e-8)`. `.chkconv`: convergence
  must be 1 or 2, else the error `Optimizer (ucminf::ucminf) did not achieve convergence (convergence = <code>).`
- Algorithm (UCMINF, H.B. Nielsen 2000), as read from the binary:
  quasi-Newton with the inverse Hessian D kept packed (lower), starting at I. Each iteration: h = -D g (DSPMV);
  if |h| <= xtol(xtol+|x|) stop 2; if |h| > Delta, or on the first iteration, h is scaled to length Delta (DSCAL);
  soft line search SLINE (at most 5 evaluations; beta1 = 0.05, beta2 = 0.995; trial 1, one expansion to 2;
  then interpolation by the parabola through phi(a), phi'(a), phi(b), kept in [a+0.1D, b-0.1D], or bisection when the
  curvature is below n*1e-15*b; alpha = 0 if no trial meets the sufficient-decrease test, which gives code 4);
  x = x + alpha h (DAXPY); Delta * 0.35 if alpha < 1, Delta * 3 if the step was scaled and phi'(alpha) < 0.7 phi'(0);
  BFGS update of D when y's > 1e-8 |s||y| (DSPMV, DDOT, DSCAL, DAXPY, DSPR2); Delta = max(Delta, xtol(xtol+|x|));
  stop 3 at maxeval, 2 on a small step, 1 when max|g| <= grtol.
  Gradient (C routine GR): forward difference with dx = fma(|x_i|, gradstep1, gradstep2), g = (f(x+dx e_i) - f)/dx; central
  difference (`grad="central"`) uses 2dx.
  Fused multiply-adds in the binary: 1 in GR, 6 in SLINE (lambda(b) = fma(beta1*phi'(0), b, f0), the interpolation bounds and
  the parabola step), 3 in CHKDFN. UCMINF itself does all vector work through BLAS.

### nlm
- Call: `nlm(p=<vector>, .ll.rma.mv, <ll args>, <name=value from optcontrol>)` (control entries are spliced in as named
  arguments). nlm defaults: `typsize=rep(1,n), fscale=1, print.level=0, ndigit=12, gradtol=1e-6,
  stepmax=max(1000*sqrt(sum((p/typsize)^2)), 1000), steptol=1e-6, iterlim=100, hessian=FALSE`. `.chkconv`: nlm has no
  convergence check there (any code passes); `par <- estimate`, `value <- minimum`.
- Algorithm: R's `optif9` (uncmin.c; Dennis and Schnabel 1983) with method 1 (line search), no analytic gradient or Hessian,
  so the Hessian is kept as a Cholesky factor L updated by the factored BFGS (secfac with QR update, qrupdt and Givens
  rotations qraux1/qraux2), starting at L = I. Step: solve L L' p = -g; line search lnsrch (scale p to stepmax, accept
  f <= f + 1e-4 lambda g'p, first backtrack quadratic, then cubic, lambda >= 0.1 of the last); forward-difference gradient
  fstofd with step sqrt(1e-12) * max(|x_i|, 1/typsize_i); stop rule optstp (relative gradient <= gradtol, relative step
  <= steptol, iterlim, 5 consecutive maximum steps). nlm's C wrapper keeps a small table of recent function values, so a
  repeated point is not passed to R (this decides how many calls R's trace shows).

### nloptr
- Call: `nloptr::nloptr(x0=<vector>, .ll.rma.mv, <ll args>, opts=optcontrol)`; `.chkopt` adds
  `algorithm="NLOPT_LN_BOBYQA"` and `ftol_rel=1e-8` when absent. `.chkconv`: status must be 1 to 4, else error
  `... (status = <s>)`; `par <- solution`, `value <- objective`. R's trace shows 2 evaluations at x0 by nloptr's R code
  before NLopt starts.
- Algorithm: NLopt 2.10.1's C version of Powell's BOBYQA (S.G. Johnson's translation; quadratic model with 2n+1 points,
  trust region with trsbox/altmov/update/rescue). NLopt specifics that matter here: the default initial step is
  **x_i itself (signed), or 1 when x_i = 0** (`nlopt_set_default_initial_step`); the problem is rescaled by
  s = dx/dx[0] (`nlopt_compute_rescaling`, read from the binary) and rhobeg = |dx[0]/s[0]|. With dx[0] < 0 this makes
  s negative for the zero coordinates, which explains both the -0 entries and the "-1 before +1" order in R's trace
  (the 15 Dec lane could not explain these). Stops are NLopt's (here ftol_rel = 1e-8; R stopped at 51 iterations,
  53 calls, before the optimum).

## 2. Stages, hours and the check for each

Validation ladder for every port: (a) the first N calls of R's trace bit for bit (fed by a trace look-up, so the optimiser is
tested alone); (b) the whole trace and R's returned fields; (c) new R traces on test functions and on control arguments; (d) the
port's own objective end to end (bit-equal at every R trace point already, 15 Dec lane); (e) the record case and its group,
then the unit tests. Tolerances are never loosened; new record copies only.

### ucminf (port approved in principle; asking approval for the 5 to 6 h build)
| stage | work | hours | check |
|---|---|---|---|
| U0 (done) | read UCMINF, SLINE, GR from the binary; prototype | 1.5 (spent) | (a) to (d) done: 161/161 kon, 709/709 on three functions, end to end with the port's objective 161/161 |
| U1 | `src/metafor/_ucminf.py`: clean translation with provenance; the paths not yet read: central differences, given `invhessian.lt` (SPCHOL, code -7), CHKDFN, input codes -2 to -8, `maxeval` stop | 2 | (c) new R traces: `grad="central"`, `invhessian.lt`, `maxeval=10`, `stepmax=0.1`, a function that stops with code 1, one with code 2; every call bit-equal |
| U2 | wire into `_mv_optim.optimise` (R's full vector as for nlminb, `.chkconv` codes, error text) and into any other `.chkopt` caller that has a ucminf stand-in (rma.uni location-scale, selmodel: to be listed) | 1 to 1.5 | (d) 161/161 through `rma_mv`; the error text equals R's |
| U3 | new copy of `records/fits-mv-optimizers` run; fits_mv group; unit tests | 1 to 1.5 | (e) `mv/kon/optimizer=ucminf` FAIL to PASS, no PASS to FAIL in fits_mv; test suite unchanged |
| total |  | **5 to 6** (4.5 to 5 left) | |

### nlm (plan only)
| stage | work | hours (no download / with uncmin.c + optimize.c) | check |
|---|---|---|---|
| N0 | source: either the two files above (104,127 bytes) or the disassembly of `optif9` and stats.so `nlm`/`fcn` | 2.5 / 0.5 | n/a |
| N1 | translate optif9 (method 1, iexp 1): optchk, hsnint, lltslv, lnsrch, fstofd, secfac, qrupdt, qraux1/2, optstp, result codes; nlm's wrapper (value cache, typsize, fscale, stepmax default, iterlim, `hessian=TRUE` path via fdhess) | 4 to 5 | (a) first N calls; already 58/58 on kon from the probe |
| N2 | fused multiply-adds of the clang build (read from the disassembly; uncmin.c is C, so contraction is per expression) | 2 / 1.5 | (c) Rosenbrock 93/93, Wood 196/196, plus a cubic-backtrack case and a value-cache case |
| N3 | wire into `_mv_optim` and the rma.ls optimiser (`ls/bcg/optimizer=nlm`); records | 1.5 | (e) `mv/kon/optimizer=nlm` FAIL to PASS; `ls/bcg/optimizer=nlm` to be measured (1 of 22 fits_ls failures) |
| total |  | **10 to 14** (about 8 to 11 with the download) | |

### nloptr (plan only)
| stage | work | hours (no download / with NLopt files) | check |
|---|---|---|---|
| L0 | source: NLopt 2.10.1 files above (176,043 bytes) or the disassembly of `_bobyqb_` (the whole of BOBYQB with PRELIM, TRSBOX, ALTMOV, UPDATE, RESCUE inlined; much longer than minqa's) | 3 / 0.5 | n/a |
| L1 | NLopt wrapper: nloptr's R checks (2 evaluations at x0), default initial step, rescaling, rhobeg, bounds as +-HUGE_VAL, ftol_rel / xtol / maxeval stops inside bobyqb, status codes | 2 | (a) first 21 calls (probe has these) |
| L2 | NLopt's differences from Powell's Fortran (already in `_bobyqa.py`) and the clang FMA map of `_bobyqb_` | 3 to 5 | (b) 53/53 and R's solution/objective/iterations 51 bit for bit; (c) minqa's own test functions through nloptr |
| L3 | wire into `_mv_optim`; records | 1 to 1.5 | (e) `mv/kon/optimizer=nloptr` FAIL to PASS |
| total |  | **9 to 12** (about 7 to 9 with the download) | |

## 3. Pre-run (numbers; scripts and outputs in `prototype/` and `evidence/prerun-output.txt`)

Run from `prototype/` with `OPENBLAS_NUM_THREADS=1 PYTHONHASHSEED=0 PYTHONPATH=../../../../src:.`.

**ucminf** (`ucminf_v2.py`; `run3.py`, `run4.py`, `e2e_ucminf.py`):
- kon case, trace look-up: 161 of 161 calls bit-equal; convergence 4, neval 18, value 7.9587240337241631,
  maxgradient 1.014242434795561e-06, laststep 0, stepmax 0.042875 = R's `info` (R: 1.014242e-06, 0, 4.2875e-02, 18).
- The same with the port's own objective (`rma_mv` internals, R's 6-vector): 161 of 161, same ending; metafor then raises R's error.
- Three more R traces recorded live (`r_ucm.R`): Rosenbrock 126/126, Wood (4-d) 445/445, Rosenbrock with
  `stepmax=0.5, grtol=1e-10, xtol=1e-14, maxeval=60` 138/138; value, maxgradient, stepmax, neval and every entry of
  `invhessian.lt` equal to R to 17 digits.
- BLAS matters: with plain Python loops for BLAS the kon case still matches (its 4 dummy coordinates are 0), but Rosenbrock,
  Wood and the control case break at calls 9, 10 and 12, and Wood even ends with code 1 instead of 4. vecLib's daxpy is a fused
  multiply-add and its ddot, dspmv and dspr2 sum in another order (`a7.py`). `scipy.linalg.blas` in this venv is built on
  Accelerate and equals R's libRblas on 3000 of 3000 random inputs for ddot, dnrm2, daxpy, dspmv, dspr2 (`a9.py`), so the port
  can call it. `rblas.py` (ctypes into R's libRblas) is for diagnosis only and must not go into the package.

**nlm** (`nlm_proto2.py`, `nlm_extra.py`, about 35 min): kon case 58 of 58 R trace points (initial point twice, forward
differences, full step, quadratic backtrack, factored BFGS update and the next steps; with or without FMA). Rosenbrock 24 of 93
(with FMA; 5 without), Wood 6 of 196: the probe does not scale the step to stepmax (Wood's first gradient is about 1e4), has no
cubic backtrack, no stop rule and no value cache. So the kon case is an easy path; the build must be checked on the test functions.

**nloptr** (`nloptr_probe.py`, about 30 min): 21 of 53 R trace points (the 2 calls of nloptr's R code, NLopt's first call,
the 2n = 12 initial points in R's order with the -0 entries, and 6 trust-region steps). Call 22 differs by 3, 4 and 338 ulps
in the 3 moving coordinates: the algorithm is right, the floating-point detail is not (clang's contraction pattern and SGJ's
C changes differ from minqa's gfortran build that `_bobyqa.py` copies). The first probe with a positive initial step gave 3 of 53;
reading `nlopt_compute_rescaling` from the binary found the sign.

## 4. Risk: is bit-equality needed?

- Kind B tolerance is 1e-8 + 1e-6|R|. For nlm and nloptr an end point within about 1e-10 relative of R's would pass, and such
  agreement normally follows from a faithful port even without bit-equality, because their stops (gradtol 1e-6 on the
  relative gradient; ftol_rel 1e-8) have margins well above rounding. But it is not guaranteed: if one late step is
  accepted in R and not in the port, the stop moves by one iteration and the gap returns to the present 1e-6 to 1e-3.
  Bit-equality along the trace removes that risk and is checkable, so it is the target; 1e-10 agreement is the fallback that
  would still pass the record, to be reported as such and not as a match.
- **ucminf needs bit-equality for this case.** R's result is an error (code 4) decided by a line search whose last five trials
  are above f(0) by 0 to 6e-12, the last one exactly equal (`trace-ucminf.tsv` rows 127 to 161). A port that agrees only to 1e-10 could accept one
  of them and return a fit, which fails the case. The pre-run shows bit-equality is reachable.
- Platform: bit-equality holds where scipy's BLAS is Accelerate (this Mac) and gfortran/clang contracted as on CRAN's arm64
  build. On Linux or x86-64 the R oracle itself computes different last bits (reference BLAS, different contraction), so the
  port should keep the arm64 FMA map as `_bobyqa.py` does and use scipy BLAS; records are made on this Mac.
- R2 ("R fault, not copied") for ucminf would still be possible, but with the port the case passes without a ruling.

## 5. Which names flip (TABLE.tsv; rules R1 to R5 not extended)

From the py-mvopt-16dec table: rma_mv has 6 failing cases in fits_mv (nlm, nloptr, ucminf, hjk, nmk, mads); rma and rma_uni
have 22 failing fits_ls cases, one of them `ls/bcg/optimizer=nlm`; RmaMv's 2 failures are the harness `dist` cases.

| port succeeds | cases closed | names that flip |
|---|---|---|
| ucminf | `mv/kon/optimizer=ucminf` | none (rma_mv keeps 5) |
| nlm | `mv/kon/optimizer=nlm`, likely `ls/bcg/optimizer=nlm` (not measured) | none (rma_mv keeps the rest; rma, rma_uni keep 21 fits_ls failures) |
| nloptr | `mv/kon/optimizer=nloptr` | none |
| all three | 3 of rma_mv's 6 | none: rma_mv still fails hjk, nmk, mads (dfoptim not installed in the oracle library; BLOCKED by the 13 Dec lane) |
| all three + dfoptim closed (install and port, 4 to 8 h, or a set-aside ruling) | 6 of 6 | rma_mv (Partly to Measured) |

RmaMv flips separately (the `dist` harness copy, 1 h, built on 15 Dec, needs your one-line confirmation).

## 6. What needs your decision

1. ucminf: approve the 4.5 to 5 h left (U1 to U3). Optional: the 17,196-byte CRAN tarball to check the translation against
   the source text (not needed for the work).
2. nlm: go or no-go on 10 to 14 h (8 to 11 h with uncmin.c and optimize.c, 104,127 bytes from svn.r-project.org, tag R-4-6-0).
3. nloptr: go or no-go on 9 to 12 h (7 to 9 h with NLopt 2.10.1's five files, 176,043 bytes, raw.githubusercontent.com).
4. Without a dfoptim decision none of this flips a name; the value is three correct optimisers and 3 of 6 rma_mv cases.
