# Evidence for matreg (13 December 2026)

One block per failing case of every covering record. Rules: R1 R unstable, R2 R fault not copied, R3 printed digit flip, R4 glmm optimiser end point; noise = agreed jitter protocol (relative 1e-12 U(-1,1) on every non-integer input, seeds 1 to 20, seed 0 reproduces the stored R result).

## profmat_matreg :: matreg/ok/R-V-ill-conditioned/print

- Type: print; kind A; value case matreg/ok/R-V-ill-conditioned (FAIL).
- Verdict: **set aside under R3**.
- Note: R prints -175788.5192 and the port prints -175788.5193 (one unit in the last printed digit) for tab[13] (ci.lb of x2): R -175788.51924972501, port -175788.51925170887, relative gap 1.1e-11, inside the record tolerance (A, 1e-10). The other numbers of the case: the 7 elements of the value case outside the tolerance (relative gaps 1.1e-10 to 3.1e-10) are shown as R noise (see the numeric case matreg/ok/R-V-ill-conditioned: under the agreed jitter R moves by at least the gap at every one, smallest ratio 1.0016, a thin margin).

R text and port text, lines that differ:

```
line 4
  R   |x2    0.2262  89689.7835  0.0000  1.0000  -175788.5192  175788.9716
  port|x2    0.2262  89689.7835  0.0000  1.0000  -175788.5193  175788.9716
```

Differing printed numbers and the quantity behind each (R re-run at 17 digits, port as stored):

- token 18: R -175788.5192, port -175788.5193 [one-unit]; .tab[13]: R -175788.51924972501, port -175788.51925170887; R's printed token per seed 1..20: -175788.4938,-175788.6318,-175788.3364,-175788.5031,-175788.4983,-175788.6072,-175788.6905,-175788.3736,-175788.3557,-175788.5140,-175788.5501,-175788.5439,-175788.6387,-175788.4848,-175788.4543,-175788.4114,-175788.5404,-175788.3712,-175788.6800,-175788.3612

## profmat_matreg :: matreg/ok/R-V-nearpd/print

- Type: print; kind B; value case matreg/ok/R-V-nearpd (PASS).
- Verdict: **not covered, stays failing**.
- Note: Not set aside: R wraps the table after pval (58 characters per line) while the port puts ci.lb on the first block (81 characters, over the 80 of the width setting), so the whole layout differs; the printed numbers of the first block also differ by more than one unit (x1: R 47206194.9433, port 47206195.1136). This is a layout difference, not a digit flip. R wraps a row that would be exactly 80 characters wide (checked: out/wrap-check.txt, scripts/wrap_check.R, 6 columns, 80 characters, R wraps after 5); the port keeps the first block at 80 characters (81 with its trailing blank), so this looks like an off-by-one in the port's wrap test, a port fix and not a set-aside.

R text and port text, lines that differ:

```
line 2
  R   |          estimate                    se     zval    pval
  port|          estimate                    se     zval    pval                  ci.lb
line 3
  R   |x1   47206194.9433  224271865591685.9062   0.0000  1.0000
  port|x1   47206195.1136  224271867209518.9688   0.0000  1.0000  -439564735270011.6875
line 4
  R   |x2  -49037348.9834  232971493434465.8125  -0.0000  1.0000
  port|x2  -49037349.1602  232971495115055.5938  -0.0000  1.0000  -456615788887307.3750
line 5
  R   |x3    9761949.8842   46378037732012.7266   0.0000  1.0000
  port|x3    9761949.9194   46378038066570.9609   0.0000  1.0000   -90899274522156.8281
line 6
  R   |                    ci.lb                 ci.ub
  port|                   ci.ub
line 7
  R   |x1  -439564732099117.1875  439564826511507.0625
  port|x1  439564829682401.9375
line 8
  R   |x2  -456615785593411.6250  456615687518713.6250
  port|x2  456615690812609.0000
line 9
  R   |x3   -90899273866434.7344   90899293390334.5156
  port|x3   90899294046056.6719
```

Differing printed numbers and the quantity behind each (R re-run at 17 digits, port as stored):

- token 4: R x1, port ci.lb [not a one-unit flip]; R's printed token per seed 1..20: x1,x1,x1,x1,x1,x1,x1,x1,x1,x1,x1,x1,x1,x1,x1,x1,x1,x1,x1,x1
- token 5: R 47206194.9433, port x1 [not a one-unit flip]; R's printed token per seed 1..20: 47206195.3096,47206195.2479,47206195.0927,47206194.9484,47206194.8607,47206195.2167,47206195.0311,47206195.0207,47206195.4077,47206195.0776,47206195.4543,47206194.6802,47206195.2839,47206195.1651,47206195.2377,47206195.1289,47206195.1498,47206195.3407,47206194.9380,47206195.2837
- token 6: R 224271865591685.9062, port 47206195.1136 [not a one-unit flip]; R's printed token per seed 1..20: 224271869071916.9062,224271868486137.3438,224271867011539.8750,224271865640507.3438,224271864806276.2500,224271868189131.6875,224271866426072.0938,224271866326948.7188,224271870004425.7812,224271866867441.9062,224271870447311.7188,224271863091283.0312,224271868827826.1250,224271867699389.3125,224271868388905.5000,224271867355385.9062,224271867553602.2188,224271869367441.7188,224271865541434.6875,224271868826489.7500
- token 7: R 0.0000, port 224271867209518.9688 [not a one-unit flip]; R's printed token per seed 1..20: 0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,0.0000
- token 8: R 1.0000, port 0.0000 [not a one-unit flip]; R's printed token per seed 1..20: 1.0000,1.0000,1.0000,1.0000,1.0000,1.0000,1.0000,1.0000,1.0000,1.0000,1.0000,1.0000,1.0000,1.0000,1.0000,1.0000,1.0000,1.0000,1.0000,1.0000
- token 9: R x2, port 1.0000 [not a one-unit flip]; R's printed token per seed 1..20: x2,x2,x2,x2,x2,x2,x2,x2,x2,x2,x2,x2,x2,x2,x2,x2,x2,x2,x2,x2
- token 10: R -49037348.9834, port -439564735270011.6875 [not a one-unit flip]; R's printed token per seed 1..20: -49037349.3638,-49037349.2998,-49037349.1386,-49037348.9887,-49037348.8975,-49037349.2673,-49037349.0746,-49037349.0638,-49037349.4658,-49037349.1228,-49037349.5142,-49037348.7100,-49037349.3372,-49037349.2138,-49037349.2891,-49037349.1762,-49037349.1978,-49037349.3962,-49037348.9779,-49037349.3370
- token 11: R 232971493434465.8125, port x2 [not a one-unit flip]; R's printed token per seed 1..20: 232971497049708.8750,232971496441180.8125,232971494909423.2812,232971493485187.7812,232971492618604.5938,232971496132681.6875,232971494301204.0938,232971494198247.8125,232971498018380.5312,232971494759697.7812,232971498478439.1562,232971490837068.9375,232971496796140.1562,232971495623933.4375,232971496340167.4688,232971495266599.0312,232971495472484.7812,232971497356686.1562,232971493382280.5312,232971496794765.0312
- token 12: R -0.0000, port -49037349.1602 [not a one-unit flip]; R's printed token per seed 1..20: -0.0000,-0.0000,-0.0000,-0.0000,-0.0000,-0.0000,-0.0000,-0.0000,-0.0000,-0.0000,-0.0000,-0.0000,-0.0000,-0.0000,-0.0000,-0.0000,-0.0000,-0.0000,-0.0000,-0.0000
- token 13: R 1.0000, port 232971495115055.5938 [not a one-unit flip]; R's printed token per seed 1..20: 1.0000,1.0000,1.0000,1.0000,1.0000,1.0000,1.0000,1.0000,1.0000,1.0000,1.0000,1.0000,1.0000,1.0000,1.0000,1.0000,1.0000,1.0000,1.0000,1.0000
- token 14: R x3, port -0.0000 [not a one-unit flip]; R's printed token per seed 1..20: x3,x3,x3,x3,x3,x3,x3,x3,x3,x3,x3,x3,x3,x3,x3,x3,x3,x3,x3,x3
- token 15: R 9761949.8842, port 1.0000 [not a one-unit flip]; R's printed token per seed 1..20: 9761949.9599,9761949.9471,9761949.9151,9761949.8852,9761949.8671,9761949.9407,9761949.9023,9761949.9002,9761949.9802,9761949.9119,9761949.9898,9761949.8297,9761949.9546,9761949.9300,9761949.9450,9761949.9226,9761949.9269,9761949.9663,9761949.8831,9761949.9546
- ... 14 more

## profmat_matreg :: matreg/ok/R-n-nearpd/print

- Type: print; kind B; value case matreg/ok/R-n-nearpd (PASS).
- Verdict: **not covered, stays failing**.
- Note: Not set aside: 3 printed numbers differ by more than the last digit (x1: R 47206194.9433, port 47206195.1136, gap 0.1703). Under the 1e-12 jitter R's own printed number moves by up to 0.511 (3.00 times the gap), and R never prints the port's text, so this is a number that R itself does not fix to that many digits, not a last-digit flip. Rule 3 does not cover it; it would be covered only if the owner reads rule 1 as applying to printed numbers.

R text and port text, lines that differ:

```
line 3
  R   |x1   47206194.9433  NA    NA  97    NA     NA     NA
  port|x1   47206195.1136  NA    NA  97    NA     NA     NA
line 4
  R   |x2  -49037348.9834  NA    NA  97    NA     NA     NA
  port|x2  -49037349.1602  NA    NA  97    NA     NA     NA
line 5
  R   |x3    9761949.8842  NA    NA  97    NA     NA     NA
  port|x3    9761949.9194  NA    NA  97    NA     NA     NA
```

Differing printed numbers and the quantity behind each (R re-run at 17 digits, port as stored):

- token 8: R 47206194.9433, port 47206195.1136 [not a one-unit flip]; R's printed token per seed 1..20: 47206195.3096,47206195.2479,47206195.0927,47206194.9484,47206194.8607,47206195.2167,47206195.0311,47206195.0207,47206195.4077,47206195.0776,47206195.4543,47206194.6802,47206195.2839,47206195.1651,47206195.2377,47206195.1289,47206195.1498,47206195.3407,47206194.9380,47206195.2837
- token 16: R -49037348.9834, port -49037349.1602 [not a one-unit flip]; R's printed token per seed 1..20: -49037349.3638,-49037349.2998,-49037349.1386,-49037348.9887,-49037348.8975,-49037349.2673,-49037349.0746,-49037349.0638,-49037349.4658,-49037349.1228,-49037349.5142,-49037348.7100,-49037349.3372,-49037349.2138,-49037349.2891,-49037349.1762,-49037349.1978,-49037349.3962,-49037348.9779,-49037349.3370
- token 24: R 9761949.8842, port 9761949.9194 [not a one-unit flip]; R's printed token per seed 1..20: 9761949.9599,9761949.9471,9761949.9151,9761949.8852,9761949.8671,9761949.9407,9761949.9023,9761949.9002,9761949.9802,9761949.9119,9761949.9898,9761949.8297,9761949.9546,9761949.9300,9761949.9450,9761949.9226,9761949.9269,9761949.9663,9761949.8831,9761949.9546

## profmat_matreg :: matreg/ok/R-n-nearpd-level90/print

- Type: print; kind B; value case matreg/ok/R-n-nearpd-level90 (PASS).
- Verdict: **not covered, stays failing**.
- Note: Not set aside: 3 printed numbers differ by more than the last digit (x1: R 47206194.9433, port 47206195.1136, gap 0.1703). Under the 1e-12 jitter R's own printed number moves by up to 0.511 (3.00 times the gap), and R never prints the port's text, so this is a number that R itself does not fix to that many digits, not a last-digit flip. Rule 3 does not cover it; it would be covered only if the owner reads rule 1 as applying to printed numbers.

R text and port text, lines that differ:

```
line 3
  R   |x1   47206194.9433  NA    NA  97    NA     NA     NA
  port|x1   47206195.1136  NA    NA  97    NA     NA     NA
line 4
  R   |x2  -49037348.9834  NA    NA  97    NA     NA     NA
  port|x2  -49037349.1602  NA    NA  97    NA     NA     NA
line 5
  R   |x3    9761949.8842  NA    NA  97    NA     NA     NA
  port|x3    9761949.9194  NA    NA  97    NA     NA     NA
```

Differing printed numbers and the quantity behind each (R re-run at 17 digits, port as stored):

- token 8: R 47206194.9433, port 47206195.1136 [not a one-unit flip]; R's printed token per seed 1..20: 47206195.3096,47206195.2479,47206195.0927,47206194.9484,47206194.8607,47206195.2167,47206195.0311,47206195.0207,47206195.4077,47206195.0776,47206195.4543,47206194.6802,47206195.2839,47206195.1651,47206195.2377,47206195.1289,47206195.1498,47206195.3407,47206194.9380,47206195.2837
- token 16: R -49037348.9834, port -49037349.1602 [not a one-unit flip]; R's printed token per seed 1..20: -49037349.3638,-49037349.2998,-49037349.1386,-49037348.9887,-49037348.8975,-49037349.2673,-49037349.0746,-49037349.0638,-49037349.4658,-49037349.1228,-49037349.5142,-49037348.7100,-49037349.3372,-49037349.2138,-49037349.2891,-49037349.1762,-49037349.1978,-49037349.3962,-49037348.9779,-49037349.3370
- token 24: R 9761949.8842, port 9761949.9194 [not a one-unit flip]; R's printed token per seed 1..20: 9761949.9599,9761949.9471,9761949.9151,9761949.8852,9761949.8671,9761949.9407,9761949.9023,9761949.9002,9761949.9802,9761949.9119,9761949.9898,9761949.8297,9761949.9546,9761949.9300,9761949.9450,9761949.9226,9761949.9269,9761949.9663,9761949.8831,9761949.9546

## matreg :: matreg|ok/R-V-nearpd

- Type: numeric; kind A; value case matreg|ok/R-V-nearpd (FAIL).
- Verdict: **set aside under noise**.
- Note: nearpd on an indefinite correlation matrix (R^2 comes out at about 1e8, variances are negative): 22 elements are outside the tolerance; under the agreed jitter (relative 1e-12 on every non-integer input, seeds 1 to 20) R's own value moves by at least the gap at every one (smallest ratio movement/gap 1.983 at .tab[2]: gap 0.0533, R moves 0.106).  Symmetric variant of the jitter (upper triangle jittered and mirrored): all 22 elements move by at least the gap too (smallest ratio 2.003).

Elements outside the tolerance, with R under the jitter (values by seed in out/analysis files):

| element | R (seed 0) | port | gap | R movement | ratio | seeds numeric |
|---|---|---|---|---|---|---|
| .tab[0] | 47206194.9433 | 47206195.2009 | 0.258 | 0.511 | 1.984 | 20 |
| .tab[1] | -49037348.9834 | -49037349.251 | 0.268 | 0.531 | 1.984 | 20 |
| .tab[2] | 9761949.88416 | 9761949.93743 | 0.0533 | 0.106 | 1.983 | 20 |
| .tab[3] | 2.24271865592e+14 | 2.2427186804e+14 | 2.45e+06 | 4.86e+06 | 1.983 | 20 |
| .tab[4] | 2.32971493434e+14 | 2.32971495977e+14 | 2.54e+06 | 5.04e+06 | 1.983 | 20 |
| .tab[5] | 4.6378037732e+13 | 4.63780382383e+13 | 5.06e+05 | 1e+06 | 1.983 | 20 |
| .tab[12] | -4.39564732099e+14 | -4.39564736897e+14 | 4.8e+06 | 9.52e+06 | 1.983 | 20 |
| .tab[13] | -4.56615785593e+14 | -4.56615790578e+14 | 4.98e+06 | 9.89e+06 | 1.983 | 20 |
| .tab[14] | -9.08992738664e+13 | -9.08992748587e+13 | 9.92e+05 | 1.97e+06 | 1.983 | 20 |
| .tab[15] | 4.39564826512e+14 | 4.3956483131e+14 | 4.8e+06 | 9.52e+06 | 1.983 | 20 |
| .tab[16] | 4.56615687519e+14 | 4.56615692503e+14 | 4.98e+06 | 9.89e+06 | 1.983 | 20 |
| .tab[17] | 9.08992933903e+13 | 9.08992943826e+13 | 9.92e+05 | 1.97e+06 | 1.983 | 20 |
| .vb[0] | 5.0297869696e+28 | 5.0297870794e+28 | 1.1e+21 | 2.18e+21 | 1.983 | 20 |
| .vb[1] | -5.22489514622e+28 | -5.22489526029e+28 | 1.14e+21 | 2.26e+21 | 1.983 | 20 |
| .vb[2] | 1.04012890446e+28 | 1.04012892717e+28 | 2.27e+20 | 4.5e+20 | 1.983 | 20 |
| .vb[3] | -5.22489514622e+28 | -5.22489526029e+28 | 1.14e+21 | 2.26e+21 | 1.983 | 20 |
| .vb[4] | 5.42757167531e+28 | 5.4275717938e+28 | 1.18e+21 | 2.35e+21 | 1.983 | 20 |
| .vb[5] | -1.0804760713e+28 | -1.08047609489e+28 | 2.36e+20 | 4.68e+20 | 1.983 | 20 |
| .vb[6] | 1.04012890446e+28 | 1.04012892717e+28 | 2.27e+20 | 4.5e+20 | 1.983 | 20 |
| .vb[7] | -1.0804760713e+28 | -1.08047609489e+28 | 2.36e+20 | 4.68e+20 | 1.983 | 20 |
| .vb[8] | 2.15092238387e+27 | 2.15092243083e+27 | 4.7e+19 | 9.31e+19 | 1.983 | 20 |
| .R2[0] | 96773416.9801 | 96773417.5083 | 0.528 | 1.05 | 1.984 | 20 |

## matreg :: matreg|ok/R-n-nearpd

- Type: numeric; kind A; value case matreg|ok/R-n-nearpd (FAIL).
- Verdict: **set aside under noise**.
- Note: nearpd on an indefinite correlation matrix (R^2 comes out at about 1e8, variances are negative): 17 elements are outside the tolerance; under the agreed jitter (relative 1e-12 on every non-integer input, seeds 1 to 20) R's own value moves by at least the gap at every one (smallest ratio movement/gap 1.983 at .vb[8]: gap 1.07e+04, R moves 2.13e+04).  Symmetric variant of the jitter (upper triangle jittered and mirrored): all 17 elements move by at least the gap too (smallest ratio 2.003).

Elements outside the tolerance, with R under the jitter (values by seed in out/analysis files):

| element | R (seed 0) | port | gap | R movement | ratio | seeds numeric |
|---|---|---|---|---|---|---|
| .tab[0] | 47206194.9433 | 47206195.2009 | 0.258 | 0.511 | 1.984 | 20 |
| .tab[1] | -49037348.9834 | -49037349.251 | 0.268 | 0.531 | 1.984 | 20 |
| .tab[2] | 9761949.88416 | 9761949.93743 | 0.0533 | 0.106 | 1.983 | 20 |
| .vb[0] | -2.29734520132e+13 | -2.29734522639e+13 | 2.51e+05 | 4.97e+05 | 1.984 | 20 |
| .vb[1] | 2.38646041957e+13 | 2.38646044562e+13 | 2.6e+05 | 5.17e+05 | 1.984 | 20 |
| .vb[2] | -4.75076791624e+12 | -4.7507679681e+12 | 5.19e+04 | 1.03e+05 | 1.983 | 20 |
| .vb[3] | 2.38646041957e+13 | 2.38646044562e+13 | 2.6e+05 | 5.17e+05 | 1.984 | 20 |
| .vb[4] | -2.47903257209e+13 | -2.47903259915e+13 | 2.71e+05 | 5.37e+05 | 1.984 | 20 |
| .vb[5] | 4.93505298858e+12 | 4.93505304245e+12 | 5.39e+04 | 1.07e+05 | 1.983 | 20 |
| .vb[6] | -4.75076791624e+12 | -4.7507679681e+12 | 5.19e+04 | 1.03e+05 | 1.983 | 20 |
| .vb[7] | 4.93505298858e+12 | 4.93505304245e+12 | 5.39e+04 | 1.07e+05 | 1.983 | 20 |
| .vb[8] | -982430533546 | -982430544270 | 1.07e+04 | 2.13e+04 | 1.983 | 20 |
| .R2[0] | 96773416.9801 | 96773417.5083 | 0.528 | 1.05 | 1.984 | 20 |
| .R2adj[0] | 99766409.2269 | 99766409.7714 | 0.545 | 1.08 | 1.984 | 20 |
| .sigma2.ml[0] | -95805681.8203 | -95805682.3432 | 0.523 | 1.04 | 1.984 | 20 |
| .sigma2.reml[0] | -98768744.1447 | -98768744.6837 | 0.539 | 1.07 | 1.984 | 20 |
| .deviance[0] | -9580568182.03 | -9580568234.32 | 52.3 | 104 | 1.984 | 20 |

## profmat_matreg :: matreg/ok/R-n-ill-conditioned

- Type: numeric; kind A; value case matreg/ok/R-n-ill-conditioned (FAIL).
- Verdict: **set aside under noise**.
- Note: ill-conditioned correlation matrix (R[x1,x2] = 0.999999): 5 elements are outside the tolerance; under the agreed jitter (relative 1e-12 on every non-integer input, seeds 1 to 20) R's own value moves by at least the gap at every one (smallest ratio movement/gap 1.002 at .F#1[0]: gap 1.73e-09, R moves 1.73e-09).  Symmetric variant of the jitter (upper triangle jittered and mirrored): all 5 elements move by at least the gap too (smallest ratio 1.494). THIN MARGIN: the smallest ratio is only a little above 1, so the port gap is about the size of R's own movement under 1e-12 input noise.

Elements outside the tolerance, with R under the jitter (values by seed in out/analysis files):

| element | R (seed 0) | port | gap | R movement | ratio | seeds numeric |
|---|---|---|---|---|---|---|
| .tab[0] | 0.226190610812 | 0.226190610842 | 2.99e-11 | 4.01e-07 | 1.341e+04 | 20 |
| .tab[1] | 0.226190610814 | 0.226190610842 | 2.83e-11 | 4.01e-07 | 1.416e+04 | 20 |
| .R2[0] | 0.261904864215 | 0.261904864244 | 2.91e-11 | 2.92e-11 | 1.002 | 20 |
| .R2adj[0] | 0.239077179603 | 0.239077179633 | 3e-11 | 3.01e-11 | 1.002 | 20 |
| .F#1[0] | 11.4731243517 | 11.4731243535 | 1.73e-09 | 1.73e-09 | 1.002 | 20 |

## profmat_matreg :: matreg/ok/R-V-ill-conditioned

- Type: numeric; kind A; value case matreg/ok/R-V-ill-conditioned (FAIL).
- Verdict: **set aside under noise**.
- Note: ill-conditioned correlation matrix (R[x1,x2] = 0.999999): 7 elements are outside the tolerance; under the agreed jitter (relative 1e-12 on every non-integer input, seeds 1 to 20) R's own value moves by at least the gap at every one (smallest ratio movement/gap 1.002 at .R2[0]: gap 2.91e-11, R moves 2.92e-11).  Symmetric variant of the jitter (upper triangle jittered and mirrored): all 7 elements move by at least the gap too (smallest ratio 1.494). THIN MARGIN: the smallest ratio is only a little above 1, so the port gap is about the size of R's own movement under 1e-12 input noise.

Elements outside the tolerance, with R under the jitter (values by seed in out/analysis files):

| element | R (seed 0) | port | gap | R movement | ratio | seeds numeric |
|---|---|---|---|---|---|---|
| .tab[0] | 0.226190610812 | 0.226190610842 | 2.99e-11 | 4.01e-07 | 1.341e+04 | 20 |
| .tab[1] | 0.226190610814 | 0.226190610842 | 2.83e-11 | 4.01e-07 | 1.416e+04 | 20 |
| .vb[2] | 268.260735987 | 268.260736071 | 8.41e-08 | 0.00722 | 8.578e+04 | 20 |
| .vb[5] | -268.277336926 | -268.27733701 | 8.41e-08 | 0.00722 | 8.578e+04 | 20 |
| .vb[6] | 268.260735987 | 268.260736071 | 8.41e-08 | 0.00722 | 8.578e+04 | 20 |
| .vb[7] | -268.277336926 | -268.27733701 | 8.41e-08 | 0.00722 | 8.578e+04 | 20 |
| .R2[0] | 0.261904864215 | 0.261904864244 | 2.91e-11 | 2.92e-11 | 1.002 | 20 |

