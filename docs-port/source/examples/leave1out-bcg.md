# Leave-one-out sensitivity analysis of the random-effects estimate

```{raw} html
<p class="crumb"><a href="index.html">Examples</a> / Leave-one-out sensitivity analysis of the random-effects estimate</p>
```

Partly checked against R <code>metafor</code> 5.3-4: 32 quantities, largest difference 4.26e-13; the [details page](../r-check/examples/leave1out-bcg.md) says what was not compared.

## Description

Leave-one-out analysis refits the random-effects model 13 times, each time dropping one BCG vaccine trial, and reports the pooled log risk ratio, its confidence interval, Q, tau2, I2 and H2 for every refit. It shows whether any single trial drives the result; here dropping trial 4 gives the smallest tau2 (0.2628), dropping trial 8 gives the smallest I2 (87.03%), H2 (7.71) and Q (67.99), and the pooled estimate stays between -0.63 and -0.79. The same call can back-transform to risk ratios or drop whole groups (here the three allocation methods) at a time.

The data set `dat.bcg` ships with <code>metafor</code> for Python: `load_dataset("dat.bcg")` reads it by name. No data rows are printed here, only results.

## Code

```python
import numpy as np
from metafor import escalc, rma, leave1out, load_dataset

bcg = load_dataset("dat.bcg")
dat = escalc("RR", ai=bcg["tpos"], bi=bcg["tneg"], ci=bcg["cpos"], di=bcg["cneg"], data=bcg)
res = rma(dat["yi"], dat["vi"])                        # random-effects model, REML
l1o = leave1out(res)                                   # also res.leave1out()
print(l1o)
l1o_rr = leave1out(res, transf=np.exp)                 # back-transform to risk ratios
print(l1o_rr)
l1o_grp = leave1out(res, cluster=bcg["alloc"])         # leave out whole allocation groups
print(l1o_grp)
```

## Output

What the code prints:

```text
    estimate     se    zval   pval   ci.lb   ci.ub        Q     Qp   tau2 
-1   -0.7071 0.1900 -3.7223 0.0002 -1.0794 -0.3348 151.5826 0.0000 0.3362 
-2   -0.6540 0.1807 -3.6195 0.0003 -1.0082 -0.2999 145.3176 0.0000 0.2926 
-3   -0.6856 0.1857 -3.6916 0.0002 -1.0495 -0.3216 150.1970 0.0000 0.3207 
-4   -0.6284 0.1766 -3.5580 0.0004 -0.9746 -0.2822  96.5626 0.0000 0.2628 
-5   -0.7642 0.1918 -3.9845 0.0001 -1.1401 -0.3883 151.3200 0.0000 0.3278 
-6   -0.7109 0.2003 -3.5499 0.0004 -1.1034 -0.3184 128.1867 0.0000 0.3596 
-7   -0.6552 0.1805 -3.6307 0.0003 -1.0090 -0.3015 145.8296 0.0000 0.2930 
-8   -0.7948 0.1799 -4.4184 0.0000 -1.1473 -0.4422  67.9858 0.0000 0.2732 
-9   -0.7412 0.1967 -3.7686 0.0002 -1.1267 -0.3557 152.2051 0.0000 0.3495 
-10  -0.6530 0.1843 -3.5439 0.0004 -1.0142 -0.2919 139.8271 0.0000 0.2987 
-11  -0.7579 0.1958 -3.8708 0.0001 -1.1416 -0.3741 151.4655 0.0000 0.3405 
-12  -0.7598 0.1821 -4.1727 0.0000 -1.1167 -0.4029 150.7868 0.0000 0.3082 
-13  -0.7775 0.1855 -4.1908 0.0000 -1.1412 -0.4139 149.7884 0.0000 0.3037 
         I2      H2 
-1  93.2259 14.7622 
-2  92.2540 12.9098 
-3  92.9354 14.1551 
-4  90.4125 10.4302 
-5  92.7634 13.8187 
-6  90.9118 11.0033 
-7  92.2777 12.9495 
-8  87.0314  7.7109 
-9  93.2133 14.7346 
-10 92.2322 12.8737 
-11 91.8110 12.2114 
-12 92.6782 13.6579 
-13 92.3444 13.0623 


    estimate    zval   pval  ci.lb  ci.ub        Q     Qp   tau2      I2 
-1    0.4931 -3.7223 0.0002 0.3398 0.7155 151.5826 0.0000 0.3362 93.2259 
-2    0.5199 -3.6195 0.0003 0.3649 0.7409 145.3176 0.0000 0.2926 92.2540 
-3    0.5038 -3.6916 0.0002 0.3501 0.7250 150.1970 0.0000 0.3207 92.9354 
-4    0.5334 -3.5580 0.0004 0.3774 0.7541  96.5626 0.0000 0.2628 90.4125 
-5    0.4657 -3.9845 0.0001 0.3198 0.6782 151.3200 0.0000 0.3278 92.7634 
-6    0.4912 -3.5499 0.0004 0.3318 0.7273 128.1867 0.0000 0.3596 90.9118 
-7    0.5193 -3.6307 0.0003 0.3646 0.7397 145.8296 0.0000 0.2930 92.2777 
-8    0.4517 -4.4184 0.0000 0.3175 0.6426  67.9858 0.0000 0.2732 87.0314 
-9    0.4765 -3.7686 0.0002 0.3241 0.7007 152.2051 0.0000 0.3495 93.2133 
-10   0.5205 -3.5439 0.0004 0.3627 0.7469 139.8271 0.0000 0.2987 92.2322 
-11   0.4687 -3.8708 0.0001 0.3193 0.6879 151.4655 0.0000 0.3405 91.8110 
-12   0.4678 -4.1727 0.0000 0.3274 0.6684 150.7868 0.0000 0.3082 92.6782 
-13   0.4595 -4.1908 0.0000 0.3194 0.6611 149.7884 0.0000 0.3037 92.3444 
         H2 
-1  14.7622 
-2  12.9098 
-3  14.1551 
-4  10.4302 
-5  13.8187 
-6  11.0033 
-7  12.9495 
-8   7.7109 
-9  14.7346 
-10 12.8737 
-11 12.2114 
-12 13.6579 
-13 13.0623 


            estimate     se    zval   pval   ci.lb   ci.ub        Q     Qp 
-alternate   -0.7659 0.2159 -3.5482 0.0004 -1.1890 -0.3428 127.9750 0.0000 
-random      -0.4813 0.2170 -2.2180 0.0266 -0.9066 -0.0560  28.2980 0.0000 
-systematic  -0.8380 0.2169 -3.8635 0.0001 -1.2631 -0.4129 135.6025 0.0000 
              tau2      I2      H2 
-alternate  0.3817 91.4543 11.7018 
-random     0.2116 87.8973  8.2626 
-systematic 0.3177 92.7783 13.8471 
```

## How to read this

Each row refits the model without one trial: row -8 means trial 8 is left out. The pooled log risk ratio stays between -0.6284 and -0.7948, a range of about 0.17, which is roughly one standard error (about 0.18); every refit still has a confidence interval entirely below 0. So dropping any one trial does not reverse the conclusion that vaccination is protective on average, although it does move the estimate a little. Without trial 8, I2 falls only from 92.22% to 87.03% and Q remains highly significant, so the trials still differ a great deal. In the second table the estimates are back-transformed to risk ratios (for example 0.4931 when trial 1 is left out, about 51% fewer cases); no standard-error column is shown there, because the standard error is not meaningful after exp(). In the third table, `cluster=alloc` drops all trials with one allocation method at a time; alloc records how trials assigned people to vaccine or control (alternate, random, systematic). Leaving out the random-allocation trials moves the estimate most (to -0.4813, p = 0.0266), so the result is more sensitive to groups of trials than to any single one.

Wolfgang Viechtbauer's reference pages for the functions used here: [`leave1out`](https://wviechtb.github.io/metafor/reference/leave1out.html).

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```

