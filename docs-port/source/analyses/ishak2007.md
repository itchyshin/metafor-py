# Repeated measurements over time: autoregressive structures

```{raw} html
<p class="crumb"><a href="index.html">Analysis examples</a> / Repeated measurements over time: autoregressive structures</p>
```

R functions used here: [`rma.mv`](https://wviechtb.github.io/metafor/reference/rma.mv.html) (R has no separate write-up of this analysis).

Checked against R <code>metafor</code> 5.3-4: 128 values, 16 of them above the tolerance of the check (largest difference 8.3e-05). The recorded reason is on the [details page](../r-check/analyses/ishak2007.md).

## Description

Studies that follow the same patients often report the outcome at several occasions. The estimates of one study are then dependent in two ways.
Their sampling errors are correlated, because the same patients are measured each time, and their true effects are correlated, because a study with a
large effect at one occasion tends to have a large effect at the next. A natural model for both is autoregressive: the correlation is strongest
between neighbouring occasions and fades as the occasions lie further apart.

The example is deep-brain stimulation for Parkinson's disease. Ishak, Platt, Joseph, Hanley and Caro (2007) collected 46 studies that measured motor
function with the UPDRS scale before implantation of the stimulator and at up to four occasions afterwards (3 months, 6 months, 12 months and a
long-term follow-up). The effect size is the mean difference from baseline, so negative values mean better motor function. This page is an independent worked example written for this project.

## Code

1. Reshape the data to long format, one row per study and occasion, and drop the occasions that were not measured (82 rows remain).
2. Build the sampling covariance matrix with `vcalc`: `time1` gives the occasion and `phi = 0.97` the autocorrelation of the sampling errors between neighbouring occasions, so two occasions that are d steps apart correlate 0.97 to the power d.
3. Fit three models with `rma.mv`, each with one mean per occasion and random effects `~ time | study`:
   `HAR` (autoregressive with a separate between-study variance per occasion), `AR` (one common variance) and `CAR` (continuous-time autoregressive, where the correlation depends on the months between occasions).
4. Compare HAR with AR by a likelihood ratio test (`anova` with two models).
5. Test contrasts of the occasion means with `anova` and a contrast matrix.
6. Get the mean per occasion with confidence and prediction intervals from `predict`.

```python
# Repeated measurements over time: deep-brain stimulation and motor scores in Parkinson's disease
import numpy as np
import pandas as pd
import metafor as mf

wide = mf.load_dataset("dat.ishak2007")   # one row per study; y1i..y4i and v1i..v4i are the four occasions
wide["id"] = np.arange(1, len(wide) + 1)

# Long format: one row per study and occasion, occasions that were not measured are dropped
long = (pd.concat([wide[["id", "study"]].assign(time=t, yi=wide[f"y{t}i"], vi=wide[f"v{t}i"]) for t in range(1, 5)])
          .dropna(subset=["yi"])
          .sort_values(["id", "time"])
          .reset_index(drop=True))
long["occasion"] = "t" + long["time"].astype(str)      # t1 = 3 months, t2 = 6 months, t3 = 12 months, t4 = long term
long["months"] = long["time"].map({1: 3, 2: 6, 3: 12, 4: 24})   # 24 is a stand-in: the data only say "long term"

# Sampling covariance matrix: same patients at every occasion, autocorrelation 0.97 between neighbouring occasions
V = mf.vcalc(long["vi"], long["study"], time1=long["time"], phi=0.97)

# One mean per occasion; true effects follow a first-order autoregressive structure within a study
fit = dict(mods="~ 0 + occasion", data=long)
res_har = mf.rma_mv(long["yi"], V, random="~ time | study", struct="HAR", **fit)     # one variance per occasion
res_ar = mf.rma_mv(long["yi"], V, random="~ time | study", struct="AR", **fit)       # one common variance
res_car = mf.rma_mv(long["yi"], V, random="~ months | study", struct="CAR", **fit)   # correlation decays with the months apart

# Does the model need a separate variance per occasion?
lrt = mf.anova(res_har, res_ar)

# Do the four occasion means differ, and is the long-term effect different from the effect at 3 months?
omni = mf.anova(res_ar, X=np.array([[-1, 1, 0, 0], [0, -1, 1, 0], [0, 0, -1, 1]]))
late = mf.anova(res_ar, X=[-1, 0, 0, 1])

# Mean at each occasion with confidence and prediction intervals
pr = mf.predict(res_ar, newmods=np.eye(4), tau2_levels=[1, 2, 3, 4])
```

Common keyword arguments are kept in a dict in Python (`**fit`). For the CAR structure the long-term follow-up was placed at 24 months. That number is a stand-in chosen for this page, because the data set only says "long term"; the AR and HAR models do not use it.

## Output

The code above fits the models and prints nothing. Add these lines at the end to print the results:

```python
print(res_har)
print(res_ar)
print(res_car)
print(lrt)
print(omni)
print(late)
print(pr)
```

What the code prints with those lines added:

```text
Multivariate Meta-Analysis Model (k = 82; method: REML)

Variance Components:

outer factor: study (nlvls = 46)
inner factor: time  (nlvls = 4)

             estim    sqrt  k.lvl  fixed  level 
tau^2.1    22.7258  4.7672     24     no      1 
tau^2.2    33.7295  5.8077     22     no      2 
tau^2.3    26.1426  5.1130     25     no      3 
tau^2.4    31.1803  5.5839     11     no      4 
rho         0.8832                    no        

Test for Residual Heterogeneity:
QE(df = 78) = 856.1635, p-val < .0001

Test of Moderators (coefficients 1:4):
QM(df = 4) = 873.1568, p-val < .0001

Model Results:

            estimate      se      zval    pval     ci.lb     ci.ub      
occasiont1  -25.9047  1.0118  -25.6022  <.0001  -27.8879  -23.9216  *** 
occasiont2  -27.4608  1.1406  -24.0768  <.0001  -29.6963  -25.2254  *** 
occasiont3  -28.6559  1.0321  -27.7634  <.0001  -30.6789  -26.6330  *** 
occasiont4  -26.4934  1.3817  -19.1743  <.0001  -29.2015  -23.7853  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Multivariate Meta-Analysis Model (k = 82; method: REML)

Variance Components:

outer factor: study (nlvls = 46)
inner factor: time  (nlvls = 4)

             estim    sqrt  fixed 
tau^2      26.6874  5.1660     no 
rho         0.8656             no 

Test for Residual Heterogeneity:
QE(df = 78) = 856.1635, p-val < .0001

Test of Moderators (coefficients 1:4):
QM(df = 4) = 848.0628, p-val < .0001

Model Results:

            estimate      se      zval    pval     ci.lb     ci.ub      
occasiont1  -25.9418  1.0836  -23.9404  <.0001  -28.0656  -23.8180  *** 
occasiont2  -27.3937  1.0519  -26.0414  <.0001  -29.4554  -25.3319  *** 
occasiont3  -28.7054  1.0498  -27.3438  <.0001  -30.7629  -26.6478  *** 
occasiont4  -26.3970  1.3421  -19.6687  <.0001  -29.0274  -23.7666  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


Multivariate Meta-Analysis Model (k = 82; method: REML)

Variance Components:

outer factor: study  (nlvls = 46)
inner factor: months (nlvls = 4)

             estim    sqrt  fixed 
tau^2      26.9825  5.1945     no 
rho         0.9716             no 

Test for Residual Heterogeneity:
QE(df = 78) = 856.1635, p-val < .0001

Test of Moderators (coefficients 1:4):
QM(df = 4) = 844.8672, p-val < .0001

Model Results:

            estimate      se      zval    pval     ci.lb     ci.ub      
occasiont1  -26.0293  1.0696  -24.3361  <.0001  -28.1256  -23.9329  *** 
occasiont2  -27.3838  1.0504  -26.0686  <.0001  -29.4426  -25.3249  *** 
occasiont3  -28.7339  1.0637  -27.0143  <.0001  -30.8186  -26.6491  *** 
occasiont4  -26.0515  1.5372  -16.9472  <.0001  -29.0644  -23.0387  *** 

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1


        df      AIC      BIC     AICc    logLik    LRT   pval       QE 
Full     9 480.7247 501.9351 483.3718 -231.3624               856.1635 
Reduced  6 476.5404 490.6806 477.7235 -232.2702 1.8156 0.6115 856.1635 


Hypotheses:                                
1: -occasiont1 + occasiont2 = 0 
2: -occasiont2 + occasiont3 = 0 
3: -occasiont3 + occasiont4 = 0 

Results:
   estimate     se    zval   pval   
1:  -1.4519 0.7594 -1.9120 0.0559 . 
2:  -1.3117 0.7540 -1.7396 0.0819 . 
3:   2.3084 0.9771  2.3624 0.0182 * 

Omnibus Test of Hypotheses:
QM(df = 3) = 13.4842, p-val = 0.0037


Hypothesis:                                
1: -occasiont1 + occasiont4 = 0 

Results:
   estimate     se    zval   pval   
1:  -0.4552 1.3063 -0.3485 0.7275   

Test of Hypothesis:
QM(df = 1) = 0.1214, p-val = 0.7275


      pred     se    ci.lb    ci.ub    pi.lb    pi.ub 
1 -25.9418 1.0836 -28.0656 -23.8180 -36.2873 -15.5963 
2 -27.3937 1.0519 -29.4554 -25.3319 -37.7266 -17.0608 
3 -28.7054 1.0498 -30.7629 -26.6478 -39.0375 -18.3733 
4 -26.3970 1.3421 -29.0274 -23.7666 -36.8582 -15.9357 
```

## Results

### Figure

The figure is drawn with matplotlib. Grey lines join the estimates of one study,
larger points are more precise estimates, the red diamonds and bars are the pooled means of the AR model with their 95% confidence intervals, and the shaded band is the 95% prediction interval.

![Study trajectories over the four occasions with the pooled means, Python](ishak2007_files/fig_ishak2007_Python.png)

## How to read this

The motor score is about 26 points lower than at baseline three months after implantation, and 29 points lower after a year. The long-term mean (-26.4) is close to the 3-month mean (difference -0.46, p = 0.73), so there is no sign that the benefit is lost. The omnibus test of the three successive differences gives p = 0.0037. The pattern is a small further improvement up to 12 months and a partial return afterwards (long term minus 12 months: 2.31, p = 0.018). Only 11 studies have a long-term value, and these are before and after comparisons without a control group, so read the time course with care. The estimated rho of 0.87 says that a study with a larger than average effect at one occasion keeps it at the next.

Wolfgang Viechtbauer's reference pages for the functions used here: [`rma.mv`](https://wviechtb.github.io/metafor/reference/rma.mv.html).

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
