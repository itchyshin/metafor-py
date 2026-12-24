# Cumulative meta-analysis over time

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Cumulative meta-analysis over time</p>
```

Related R write-up: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/plots:cumulative_forest_plot).

Checked against R <code>metafor</code> 5.3-4: 18 values, largest difference 5.7e-14. [Details](../r-check/analyses/cumulative-lau1992.md)

## Description

A cumulative meta-analysis asks how the pooled answer would have looked at each point in time. You line the studies up (usually by
publication year), pool the first one, then the first two, then the first three, and so on, and watch whether the estimate settles and when the
confidence interval first leaves the line of no effect. This page does that for 33 randomised trials of intravenous streptokinase given after a
myocardial infarction, and compares it with leave-one-out, which answers a different question (how much does any single trial matter?).
The trials were reported between 1959 and 1988; Lau and colleagues (1992) used them to argue that cumulating the evidence would have revealed the benefit
years before the large trials of the late 1980s.

The data are the `dat.lau1992` data set of the metadat package (<code>metafor</code> for Python ships the same data). Each row is one trial:
`ai` and `n1i` are the deaths and the number of patients given streptokinase, `ci` and `n2i` the deaths and patients in the control group, and
`year` the publication year. The first rows show the structure:

## Code

1. Turn each 2 x 2 table into a log risk ratio and its sampling variance with `escalc` (`measure = "RR"`). Trial names are kept as labels.
2. Fit a random-effects model (REML) to all 33 trials. `cumul` takes this fitted model and re-fits it on growing subsets.
3. Call `cumul` with `order` set to the publication year. Several trials share a year, so a second call adds them together (`collapse`) and
   back-transforms the result to a risk ratio (`transf = exp`).
4. Call `cumul` again with the trials ordered by sampling variance (the most precise trials first). This is not a time order, but it shows how much the
   answer depends on which trials come first.
5. Run `leave1out` for the contrast: 33 fits, each with one trial removed.

```python
# Cumulative meta-analysis of 33 trials of intravenous streptokinase after myocardial infarction
import numpy as np
import pandas as pd
import metafor as mf

d = pd.DataFrame(mf.load_dataset("dat.lau1992"))

# Log risk ratios of death (treatment versus control)
dat = mf.escalc("RR", ai=d["ai"], n1i=d["n1i"], ci=d["ci"], n2i=d["n2i"], data=d)

# Random-effects model (REML) on all 33 trials
res = mf.rma(dat["yi"], dat["vi"], slab=d["trial"])

# Add the trials one at a time in order of publication year
cu = mf.cumul(res, order=d["year"].to_numpy())

# Same, but trials from the same year enter together, and the answer shown as a risk ratio
cu_year = mf.cumul(res, order=d["year"].to_numpy(), collapse=True, transf=np.exp)

# Largest trials first (smallest sampling variance first)
cu_prec = mf.cumul(res, order=np.asarray(dat["vi"]))

# Leave-one-out for comparison
l1 = mf.leave1out(res)
```

Idioms differ a little. In Python the data stay a pandas data frame and the ordering variable is passed as a NumPy array (`d["year"].to_numpy()`). In R `order = year` is looked up
in the model data by name.

## Output

The code above fits the models and prints nothing. Add these lines at the end to print the results:

```python
print(res)
print(cu)
print(cu_year)
print(cu_prec)
print(l1)
```

What the code prints with those lines added:

```text
Random-Effects Model (k = 33; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.0008 (SE = 0.0040)
tau (square root of estimated tau^2 value):      0.0281
I^2 (total heterogeneity / total variability):   2.05%
H^2 (total variability / sampling variability):  1.02

Test for Heterogeneity:
Q(df = 32) = 38.4942, p-val = 0.1991

Model Results:

estimate      se     zval    pval    ci.lb    ci.ub      
 -0.2299  0.0324  -7.0885  <.0001  -0.2935  -0.1663  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


              k estimate     se    zval   pval   ci.lb   ci.ub       Q     Qp 
Fletcher      1  -1.4733 1.0372 -1.4205 0.1555 -3.5062  0.5595  0.0000 1.0000 
Dewar         2  -0.7576 0.4828 -1.5691 0.1166 -1.7039  0.1887  0.6079 0.4356 
European 1    3  -0.2565 0.4550 -0.5638 0.5729 -1.1482  0.6352  4.0385 0.1328 
European 2    4  -0.2386 0.2386 -0.9997 0.3174 -0.7063  0.2291  5.4784 0.1399 
Heikinheimo   5  -0.1363 0.1959 -0.6959 0.4865 -0.5202  0.2476  7.5210 0.1108 
Italian       6  -0.1148 0.1582 -0.7257 0.4680 -0.4248  0.1952  7.9569 0.1586 
Australian 1  7  -0.1510 0.1265 -1.1940 0.2325 -0.3988  0.0969  8.0218 0.2365 
Frankfurt 2   8  -0.2219 0.1347 -1.6470 0.0996 -0.4860  0.0422 11.4563 0.1199 
NHLBI SMIT    9  -0.1795 0.1389 -1.2925 0.1962 -0.4516  0.0927 14.2306 0.0760 
Frank        10  -0.1752 0.1302 -1.3452 0.1786 -0.4304  0.0800 14.3483 0.1105 
Valere       11  -0.1621 0.1208 -1.3420 0.1796 -0.3988  0.0746 14.7794 0.1403 
Klein        12  -0.1465 0.1211 -1.2096 0.2264 -0.3840  0.0909 16.0138 0.1406 
UK Collab    13  -0.1473 0.1026 -1.4352 0.1512 -0.3484  0.0539 16.2775 0.1789 
Austrian     14  -0.1940 0.0971 -1.9972 0.0458 -0.3844 -0.0036 18.5674 0.1371 
Australian 2 15  -0.2192 0.0851 -2.5756 0.0100 -0.3860 -0.0524 18.8235 0.1718 
Lasierra     16  -0.2267 0.0840 -2.6983 0.0070 -0.3913 -0.0620 19.7192 0.1830 
N Ger Collab 17  -0.1692 0.0895 -1.8910 0.0586 -0.3446  0.0062 24.5580 0.0780 
Witchitz     18  -0.1705 0.0875 -1.9495 0.0512 -0.3419  0.0009 24.5597 0.1050 
European 3   19  -0.1913 0.0839 -2.2811 0.0225 -0.3556 -0.0269 25.7380 0.1059 
ISAM         20  -0.1862 0.0759 -2.4545 0.0141 -0.3350 -0.0375 25.8833 0.1335 
GISSI-1      21  -0.1892 0.0574 -3.2941 0.0010 -0.3018 -0.0766 25.8844 0.1697 
Olson        22  -0.1907 0.0571 -3.3391 0.0008 -0.3027 -0.0788 26.1872 0.1994 
Baroffio     23  -0.1944 0.0573 -3.3931 0.0007 -0.3067 -0.0821 28.8094 0.1504 
Schreiber    24  -0.1968 0.0571 -3.4456 0.0006 -0.3087 -0.0848 29.4765 0.1650 
Cribier      25  -0.1963 0.0569 -3.4522 0.0006 -0.3077 -0.0848 29.5190 0.2012 
Sainsous     26  -0.1996 0.0563 -3.5445 0.0004 -0.3100 -0.0892 30.0602 0.2220 
Durand       27  -0.2011 0.0556 -3.6188 0.0003 -0.3100 -0.0922 30.2108 0.2590 
White        28  -0.2107 0.0578 -3.6420 0.0003 -0.3240 -0.0973 34.4506 0.1533 
Bassand      29  -0.2130 0.0571 -3.7304 0.0002 -0.3249 -0.1011 34.7082 0.1785 
Vlay         30  -0.2143 0.0570 -3.7625 0.0002 -0.3259 -0.1027 34.9518 0.2061 
Kennedy      31  -0.2182 0.0553 -3.9466 0.0001 -0.3265 -0.1098 35.3240 0.2310 
ISIS-2       32  -0.2280 0.0325 -7.0162 0.0000 -0.2916 -0.1643 36.2992 0.2352 
Wisenberg    33  -0.2299 0.0324 -7.0885 0.0000 -0.2935 -0.1663 38.4942 0.1991 
               tau2      I2     H2 
Fletcher     0.0000  0.0000 1.0000 
Dewar        0.0000  0.0000 1.0000 
European 1   0.3121 50.5548 2.0224 
European 2   0.0940 43.6922 1.7760 
Heikinheimo  0.0745 42.4014 1.7362 
Italian      0.0471 33.3774 1.5010 
Australian 1 0.0256 23.4956 1.3071 
Frankfurt 2  0.0496 37.5283 1.6007 
NHLBI SMIT   0.0614 40.2337 1.6732 
Frank        0.0517 34.4960 1.5266 
Valere       0.0430 29.9083 1.4267 
Klein        0.0452 29.1982 1.4124 
UK Collab    0.0273 21.9260 1.2808 
Austrian     0.0309 26.3052 1.3569 
Australian 2 0.0184 18.1913 1.2224 
Lasierra     0.0170 16.1836 1.1931 
N Ger Collab 0.0381 32.8446 1.4891 
Witchitz     0.0359 30.5643 1.4402 
European 3   0.0342 29.7307 1.4231 
ISAM         0.0262 25.8664 1.3489 
GISSI-1      0.0100 17.7682 1.2161 
Olson        0.0098 16.7485 1.2012 
Baroffio     0.0100 16.4161 1.1964 
Schreiber    0.0099 15.7076 1.1863 
Cribier      0.0097 14.9032 1.1751 
Sainsous     0.0093 14.0371 1.1633 
Durand       0.0088 12.9323 1.1485 
White        0.0113 15.6132 1.1850 
Bassand      0.0108 14.6332 1.1714 
Vlay         0.0107 14.1366 1.1646 
Kennedy      0.0095 12.6959 1.1454 
ISIS-2       0.0008  2.1242 1.0217 
Wisenberg    0.0008  2.0457 1.0209 


      k estimate    zval   pval  ci.lb  ci.ub       Q     Qp   tau2      I2 
1959  1   0.2292 -1.4205 0.1555 0.0300 1.7499  0.0000 1.0000 0.0000  0.0000 
1963  2   0.4688 -1.5691 0.1166 0.1820 1.2077  0.6079 0.4356 0.0000  0.0000 
1969  3   0.7738 -0.5638 0.5729 0.3172 1.8874  4.0385 0.1328 0.3121 50.5548 
1971  6   0.8915 -0.7257 0.4680 0.6539 1.2156  7.9569 0.1586 0.0471 33.3774 
1973  8   0.8010 -1.6470 0.0996 0.6151 1.0431 11.4563 0.1199 0.0496 37.5283 
1974  9   0.8357 -1.2925 0.1962 0.6366 1.0971 14.2306 0.0760 0.0614 40.2337 
1975 11   0.8504 -1.3420 0.1796 0.6711 1.0775 14.7794 0.1403 0.0430 29.9083 
1976 13   0.8631 -1.4352 0.1512 0.7058 1.0553 16.2775 0.1789 0.0273 21.9260 
1977 18   0.8433 -1.9495 0.0512 0.7104 1.0009 24.5597 0.1050 0.0359 30.5643 
1979 19   0.8259 -2.2811 0.0225 0.7007 0.9734 25.7380 0.1059 0.0342 29.7307 
1986 26   0.8191 -3.5445 0.0004 0.7335 0.9146 30.0602 0.2220 0.0093 14.0371 
1987 29   0.8082 -3.7304 0.0002 0.7226 0.9039 34.7082 0.1785 0.0108 14.6332 
1988 33   0.7946 -7.0885 0.0000 0.7457 0.8468 38.4942 0.1991 0.0008  2.0457 
         H2 
1959 1.0000 
1963 1.0000 
1969 2.0224 
1971 1.5010 
1973 1.6007 
1974 1.6732 
1975 1.4267 
1976 1.2808 
1977 1.4402 
1979 1.4231 
1986 1.1633 
1987 1.1714 
1988 1.0209 


              k estimate     se    zval   pval   ci.lb   ci.ub       Q     Qp 
ISIS-2        1  -0.2627 0.0448 -5.8692 0.0000 -0.3504 -0.1750  0.0000 1.0000 
GISSI-1       2  -0.2300 0.0364 -6.3201 0.0000 -0.3013 -0.1587  1.1712 0.2792 
European 2    3  -0.2374 0.0337 -7.0534 0.0000 -0.3033 -0.1714  1.8922 0.3882 
N Ger Collab  4  -0.2109 0.0498 -4.2325 0.0000 -0.3085 -0.1132  7.1775 0.0664 
ISAM          5  -0.2097 0.0431 -4.8690 0.0000 -0.2942 -0.1253  7.4499 0.1139 
Austrian      6  -0.2235 0.0399 -5.6032 0.0000 -0.3016 -0.1453  9.4851 0.0912 
UK Collab     7  -0.2192 0.0384 -5.7156 0.0000 -0.2944 -0.1441  9.9498 0.1268 
Australian 2  8  -0.2236 0.0357 -6.2622 0.0000 -0.2936 -0.1536 10.2554 0.1746 
Australian 1  9  -0.2246 0.0341 -6.5804 0.0000 -0.2916 -0.1577 10.2646 0.2469 
European 3   10  -0.2288 0.0332 -6.8950 0.0000 -0.2938 -0.1638 11.1770 0.2638 
Frankfurt 2  11  -0.2355 0.0340 -6.9334 0.0000 -0.3020 -0.1689 14.4721 0.1525 
European 1   12  -0.2287 0.0349 -6.5480 0.0000 -0.2972 -0.1603 17.5266 0.0932 
Heikinheimo  13  -0.2227 0.0360 -6.1819 0.0000 -0.2933 -0.1521 19.4702 0.0778 
Italian      14  -0.2196 0.0359 -6.1132 0.0000 -0.2900 -0.1492 20.0487 0.0940 
Kennedy      15  -0.2221 0.0348 -6.3866 0.0000 -0.2902 -0.1539 20.3533 0.1194 
Valere       16  -0.2199 0.0348 -6.3261 0.0000 -0.2881 -0.1518 20.8184 0.1427 
Frank        17  -0.2193 0.0346 -6.3327 0.0000 -0.2871 -0.1514 20.9355 0.1810 
Dewar        18  -0.2209 0.0340 -6.4905 0.0000 -0.2876 -0.1542 21.3149 0.2125 
Witchitz     19  -0.2210 0.0338 -6.5416 0.0000 -0.2872 -0.1548 21.3158 0.2638 
Bassand      20  -0.2221 0.0334 -6.6511 0.0000 -0.2875 -0.1566 21.5350 0.3080 
NHLBI SMIT   21  -0.2187 0.0342 -6.3998 0.0000 -0.2857 -0.1517 24.2407 0.2320 
Sainsous     22  -0.2202 0.0337 -6.5263 0.0000 -0.2863 -0.1541 24.7221 0.2594 
Durand       23  -0.2209 0.0335 -6.6020 0.0000 -0.2865 -0.1553 24.8442 0.3046 
White        24  -0.2240 0.0332 -6.7530 0.0000 -0.2891 -0.1590 28.9389 0.1823 
Wisenberg    25  -0.2262 0.0329 -6.8671 0.0000 -0.2907 -0.1616 31.1446 0.1497 
Klein        26  -0.2249 0.0331 -6.7998 0.0000 -0.2897 -0.1601 32.4307 0.1459 
Fletcher     27  -0.2262 0.0329 -6.8748 0.0000 -0.2907 -0.1617 33.8740 0.1382 
Lasierra     28  -0.2272 0.0328 -6.9332 0.0000 -0.2914 -0.1630 34.7976 0.1441 
Schreiber    29  -0.2280 0.0327 -6.9806 0.0000 -0.2920 -0.1640 35.4136 0.1581 
Vlay         30  -0.2284 0.0326 -7.0119 0.0000 -0.2923 -0.1646 35.6345 0.1845 
Olson        31  -0.2289 0.0325 -7.0494 0.0000 -0.2926 -0.1653 35.9026 0.2113 
Cribier      32  -0.2288 0.0324 -7.0497 0.0000 -0.2924 -0.1652 35.9565 0.2475 
Baroffio     33  -0.2299 0.0324 -7.0885 0.0000 -0.2935 -0.1663 38.4942 0.1991 
               tau2      I2     H2 
ISIS-2       0.0000  0.0000 1.0000 
GISSI-1      0.0004 14.6156 1.1712 
European 2   0.0001  3.6596 1.0380 
N Ger Collab 0.0038 41.7109 1.7156 
ISAM         0.0024 26.4023 1.3587 
Austrian     0.0018 18.7196 1.2303 
UK Collab    0.0016 15.0027 1.1765 
Australian 2 0.0010  9.4318 1.1041 
Australian 1 0.0008  6.4491 1.0689 
European 3   0.0006  4.7655 1.0500 
Frankfurt 2  0.0008  5.8874 1.0626 
European 1   0.0011  7.2611 1.0783 
Heikinheimo  0.0015  8.8034 1.0965 
Italian      0.0015  8.5045 1.0930 
Kennedy      0.0012  6.6493 1.0712 
Valere       0.0013  6.4685 1.0692 
Frank        0.0013  6.0238 1.0641 
Dewar        0.0011  5.0937 1.0537 
Witchitz     0.0011  4.6231 1.0485 
Bassand      0.0010  4.0429 1.0421 
NHLBI SMIT   0.0012  4.7360 1.0497 
Sainsous     0.0011  4.1295 1.0431 
Durand       0.0010  3.7241 1.0387 
White        0.0010  3.3438 1.0346 
Wisenberg    0.0009  3.0278 1.0312 
Klein        0.0009  3.0492 1.0315 
Fletcher     0.0009  2.8141 1.0290 
Lasierra     0.0009  2.6232 1.0269 
Schreiber    0.0008  2.4620 1.0252 
Vlay         0.0008  2.3312 1.0239 
Olson        0.0008  2.1917 1.0224 
Cribier      0.0008  2.1127 1.0216 
Baroffio     0.0008  2.0457 1.0209 


              estimate     se    zval   pval   ci.lb   ci.ub       Q     Qp 
-Fletcher      -0.2287 0.0325 -7.0347 0.0000 -0.2924 -0.1650 37.0575 0.2096 
-Dewar         -0.2287 0.0327 -6.9943 0.0000 -0.2928 -0.1646 38.1294 0.1769 
-European 1    -0.2358 0.0318 -7.4196 0.0000 -0.2981 -0.1735 35.4336 0.2669 
-European 2    -0.2224 0.0352 -6.3176 0.0000 -0.2914 -0.1534 37.6973 0.1896 
-Heikinheimo   -0.2347 0.0322 -7.2820 0.0000 -0.2978 -0.1715 36.5089 0.2279 
-Italian       -0.2326 0.0329 -7.0713 0.0000 -0.2970 -0.1681 37.8817 0.1841 
-Australian 1  -0.2294 0.0338 -6.7858 0.0000 -0.2957 -0.1632 38.4879 0.1668 
-Frankfurt 2   -0.2237 0.0323 -6.9285 0.0000 -0.2870 -0.1604 35.1472 0.2780 
-NHLBI SMIT    -0.2325 0.0322 -7.2151 0.0000 -0.2957 -0.1694 35.7484 0.2551 
-Frank         -0.2306 0.0326 -7.0639 0.0000 -0.2946 -0.1666 38.3673 0.1701 
-Valere        -0.2318 0.0327 -7.0819 0.0000 -0.2959 -0.1676 38.0049 0.1805 
-Klein         -0.2311 0.0324 -7.1377 0.0000 -0.2945 -0.1676 37.1996 0.2050 
-UK Collab     -0.2335 0.0337 -6.9309 0.0000 -0.2995 -0.1675 37.9863 0.1810 
-Austrian      -0.2222 0.0329 -6.7591 0.0000 -0.2867 -0.1578 36.5192 0.2276 
-Australian 2  -0.2272 0.0338 -6.7158 0.0000 -0.2936 -0.1609 38.2098 0.1746 
-Lasierra      -0.2290 0.0325 -7.0428 0.0000 -0.2927 -0.1652 37.5743 0.1933 
-N Ger Collab  -0.2427 0.0295 -8.2394 0.0000 -0.3005 -0.1850 33.0203 0.3686 
-Witchitz      -0.2300 0.0327 -7.0396 0.0000 -0.2940 -0.1659 38.4926 0.1667 
-European 3    -0.2261 0.0332 -6.8169 0.0000 -0.2911 -0.1611 37.5889 0.1929 
-ISAM          -0.2334 0.0346 -6.7445 0.0000 -0.3012 -0.1656 38.1555 0.1761 
-GISSI-1       -0.2424 0.0554 -4.3794 0.0000 -0.3510 -0.1339 37.5173 0.1951 
-Olson         -0.2295 0.0325 -7.0611 0.0000 -0.2931 -0.1658 38.2267 0.1741 
-Baroffio      -0.2288 0.0324 -7.0497 0.0000 -0.2924 -0.1652 35.9565 0.2475 
-Schreiber     -0.2292 0.0325 -7.0475 0.0000 -0.2929 -0.1654 37.8802 0.1841 
-Cribier       -0.2301 0.0325 -7.0884 0.0000 -0.2937 -0.1665 38.4400 0.1681 
-Sainsous      -0.2288 0.0326 -7.0168 0.0000 -0.2927 -0.1649 38.0274 0.1798 
-Durand        -0.2294 0.0326 -7.0395 0.0000 -0.2933 -0.1655 38.3785 0.1698 
-White         -0.2271 0.0324 -7.0058 0.0000 -0.2906 -0.1636 34.4236 0.3072 
-Bassand       -0.2291 0.0327 -7.0122 0.0000 -0.2931 -0.1650 38.2841 0.1725 
-Vlay          -0.2295 0.0325 -7.0614 0.0000 -0.2932 -0.1658 38.2743 0.1728 
-Kennedy       -0.2283 0.0330 -6.9126 0.0000 -0.2930 -0.1635 38.2061 0.1747 
-ISIS-2        -0.2251 0.0565 -3.9867 0.0001 -0.3358 -0.1144 37.6083 0.1923 
-Wisenberg     -0.2280 0.0325 -7.0162 0.0000 -0.2916 -0.1643 36.2992 0.2352 
                tau2      I2     H2 
-Fletcher     0.0008  2.1468 1.0219 
-Dewar        0.0008  2.2408 1.0229 
-European 1   0.0006  1.5326 1.0156 
-European 2   0.0013  3.1468 1.0325 
-Heikinheimo  0.0007  1.8213 1.0186 
-Italian      0.0009  2.2625 1.0231 
-Australian 1 0.0011  2.8013 1.0288 
-Frankfurt 2  0.0007  1.8612 1.0190 
-NHLBI SMIT   0.0007  1.9381 1.0198 
-Frank        0.0008  2.2021 1.0225 
-Valere       0.0008  2.2135 1.0226 
-Klein        0.0008  2.0551 1.0210 
-UK Collab    0.0010  2.6145 1.0268 
-Austrian     0.0008  2.0154 1.0206 
-Australian 2 0.0011  2.7836 1.0286 
-Lasierra     0.0008  2.1495 1.0220 
-N Ger Collab 0.0000  0.0000 1.0000 
-Witchitz     0.0008  2.2239 1.0227 
-European 3   0.0009  2.4110 1.0247 
-ISAM         0.0012  3.0910 1.0319 
-GISSI-1      0.0101 13.5091 1.1562 
-Olson        0.0008  2.1410 1.0219 
-Baroffio     0.0008  2.1127 1.0216 
-Schreiber    0.0008  2.1539 1.0220 
-Cribier      0.0008  2.1198 1.0217 
-Sainsous     0.0008  2.1985 1.0225 
-Durand       0.0008  2.1860 1.0223 
-White        0.0008  2.0720 1.0212 
-Bassand      0.0008  2.2274 1.0228 
-Vlay         0.0008  2.1423 1.0219 
-Kennedy      0.0009  2.3950 1.0245 
-ISIS-2       0.0110 14.0205 1.1631 
-Wisenberg    0.0008  2.1242 1.0217 
```

## Results

For the four multi-step tables each row is one reported column; the value printed is the one at the last step, and the difference column is the largest over every step.

### Figures

The first figure is the cumulative forest plot drawn by `forest` for a `cumul` result: the first row is the first trial alone,
and every later row is the pooled estimate after adding that trial. The second is a plain line plot of the estimate after each publication year
with its 95% band, written for this page with matplotlib.

![Cumulative forest plot of the streptokinase trials, Python](cumulative-lau1992_files/fig1_cumulative-lau1992_Python.png)

![Cumulative risk ratio by publication year, Python](cumulative-lau1992_files/fig2_cumulative-lau1992_Python.png)

## How to read this

All 33 trials together give a pooled risk ratio of 0.79 with I2 of only 2 percent, so the trials agree closely. Adding the trials in year order, the upper limit of the cumulative interval first falls below 0 on the log scale (a risk ratio below 1) after trial 14 (Austrian) and stays below it from trial 19 (European 3) on; from 1971 on the point estimate stays between 0.79 and 0.89 while the interval keeps narrowing. The first year whose interval lies wholly below 1 and stays there is 1979 (19 trials), seven years before the 1986 to 1988 trials. A cumulative analysis describes the past; it is not a stopping rule, because each step re-tests the same accumulating data and no multiplicity correction is made here.

A related write-up by Wolfgang Viechtbauer: [the <code>metafor</code> project page](https://www.metafor-project.org/doku.php/plots:cumulative_forest_plot).

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
