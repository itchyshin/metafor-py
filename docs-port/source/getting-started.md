# Getting started

In R: [`rma.uni`](https://wviechtb.github.io/metafor/reference/rma.uni.html) is the model-fitting function used here, and the metafor project has [worked analyses](https://www.metafor-project.org/doku.php/analyses).

```{raw} html
<div class="status-ok"><p><strong>Under development, and the source code is not published yet.</strong> Publication is pending. <code>metafor</code> for Python is <strong>not</strong> on PyPI yet, so <code>pip install metafor</code> will not find it, and a clone or download of the public repository does not contain the code this site describes, so the steps below do not work there.</p><p>The steps below show what a reader who has a copy of the project folder (the folder that contains <code>src/</code> and <code>pyproject.toml</code>) would run. The outputs shown on this page were produced from the developers' working copy.</p></div><h2>Try it in four steps</h2><ol><li>Open a terminal and go into the project folder. Replace <code>path/to/metafor-py</code> with the place where your copy of the folder is:<pre class="code">cd path/to/metafor-py</pre>Every command on this page is run from inside that folder. Check that the terminal is in the right folder:<pre class="code">python -c "import os; print(os.path.isdir('src/metafor'))"</pre><p class="small">Expected output:</p><pre class="out">True</pre><p class="small">If this prints <code>False</code>, or if step 4 stops with <code>No module named 'metafor'</code> or <code>can't open file</code>, the terminal is in the wrong folder. Go into the project folder with <code>cd</code> and run the check again.</p></li><li>Use Python 3.10 or newer. The package itself needs <code>numpy</code> and <code>scipy</code> (the two packages the project declares as dependencies). The code on this page also imports <code>pandas</code> (the meta-regression block). The forest-plot block calls <code>forest(fit, draw=False)</code>, which returns the plot data without drawing and does not need <code>matplotlib</code>; <code>matplotlib</code> is needed only when you leave <code>draw=False</code> out to draw the figure, so to have all four available, for example:<pre class="code">python -m pip install numpy scipy pandas matplotlib</pre></li><li>Copy the Python code blocks of the sections below (from <strong>Load the module</strong> on), in order, into one file called <code>try_metafor.py</code>, saved in the project folder.</li><li>Run it:<pre class="code">PYTHONPATH=src python try_metafor.py</pre><code>PYTHONPATH=src</code> tells Python where to find the package, because it is not installed. On Windows PowerShell use <code>$env:PYTHONPATH = "src"; python try_metafor.py</code>.</li></ol><p class="small">The repository README also describes an editable install from a local checkout (<code>python -m pip install -e .</code>); this site was built with <code>PYTHONPATH=src</code> and was not tested with an install.</p>
```

```{raw} html
<p>Every block below was run by the generator when this page was built (2026-12-16, Python 3.14.8, NumPy 2.5.5, SciPy 1.18.1; the source code is not published yet, publication is pending, so there is no public package commit to cite, and this build was made from a local, unpublished working copy). The numbers are invented, only to show the syntax, and the output is the real output of that run. It was not compared with R here; the R comparisons are on the <a href="verification.html">Verification</a> page. Under each output, a <strong>Reading this</strong> line says in plain words what the printed numbers mean.</p>
```

## Load the module

```{raw} html
<p>The Python package is imported as <code>metafor</code> (import <code>metafor</code>). numpy is the standard Python array library; the examples below use it to type small tables of numbers.</p><pre class="code">import numpy as np
import metafor as mp</pre><p class="small">Output:</p><pre class="out">(no output)</pre>
```

## Effect sizes with escalc

```{raw} html
<p>Six invented two-by-two tables, typed here for the example (not a published dataset). ai and bi are the numbers of events and non-events in the first (for example treated) group; ci and di are the same for the second (for example control) group. measure=&quot;RR&quot; asks for the log risk ratio, returned as yi (the effect size of each study) together with vi (its sampling variance, the uncertainty of that one study).</p><pre class="code">ai = np.array([6, 18, 3, 14, 25, 9], float);  bi = np.array([94, 102, 87, 96, 175, 86], float)
ci = np.array([14, 15, 12, 10, 18, 20], float);  di = np.array([86, 105, 78, 100, 182, 75], float)
dat = mp.escalc(measure=&quot;RR&quot;, ai=ai, bi=bi, ci=ci, di=di)
print(dat)</pre><p class="small">Output:</p><pre class="out">
       yi     vi 
1 -0.8473 0.2181 
2  0.1823 0.1056 
3 -1.3863 0.3944 
4  0.3365 0.1532 
5  0.3285 0.0856 
6 -0.7985 0.1401</pre><p class="note"><strong>Reading this.</strong> Each row is one study. A negative yi means fewer events in the first group than in the second; study 1 has 6 of 100 against 14 of 100, so its log risk ratio is negative (-0.8473). Studies 2, 4 and 5 are positive (0.1823, 0.3365 and 0.3285).</p>
```

## Random-effects model

```{raw} html
<p>rma_uni with the REML estimator. REML (restricted maximum likelihood) is the default way of estimating tau^2, the between-study variance. The printed text follows R&#x27;s layout.</p><pre class="code">fit = mp.rma_uni(dat[&quot;yi&quot;], dat[&quot;vi&quot;], method=&quot;REML&quot;)
print(fit)</pre><p class="small">Output:</p><pre class="out">
Random-Effects Model (k = 6; tau^2 estimator: REML)

tau^2 (estimated amount of total heterogeneity): 0.2996 (SE = 0.2916)
tau (square root of estimated tau^2 value):      0.5473
I^2 (total heterogeneity / total variability):   66.85%
H^2 (total variability / sampling variability):  3.02

Test for Heterogeneity:
Q(df = 5) = 14.3521, p-val = 0.0135

Model Results:

estimate      se     zval    pval    ci.lb   ci.ub    
 -0.2635  0.2782  -0.9471  0.3436  -0.8087  0.2818    

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="note"><strong>Reading this.</strong> The pooled (average) effect is -0.26 on the log risk ratio scale, 95% confidence interval -0.81 to 0.28, p = 0.34. The interval includes 0, so these invented data show no clear overall effect. tau^2 (0.30) is the between-study variance: how much the true effects differ from study to study. I^2 = 66.85% means an estimated two thirds of the total variability is due to between-study heterogeneity rather than sampling error; H^2 = 3.02 says the total variability is about three times what sampling alone would give. Q tests whether the studies differ more than chance would allow: Q(df = 5) = 14.35, p = 0.0135, so they do. (df = degrees of freedom.)</p>
```

## Confidence intervals and predictions

```{raw} html
<p>confint gives 95% confidence intervals for tau^2, tau, I^2 and H^2. predict gives the pooled effect with a confidence interval (ci) and a prediction interval (pi); transf=np.exp converts the log risk ratio back to a risk ratio.</p><pre class="code">print(mp.confint(fit))
print(mp.predict(fit, transf=np.exp))</pre><p class="small">Output:</p><pre class="out">
       estimate   ci.lb   ci.ub 
tau^2    0.2996  0.0191  3.0619 
tau      0.5473  0.1383  1.7498 
I^2(%)  66.8547 11.4062 95.3739 
H^2      3.0170  1.1287 21.6166 


   pred  ci.lb  ci.ub  pi.lb  pi.ub 
 0.7684 0.4454 1.3255 0.2307 2.5596</pre><p class="note"><strong>Reading this.</strong> The interval for tau^2 runs from 0.0191 to 3.0619: with only six studies the between-study variance is estimated very imprecisely. predict returns the pooled risk ratio 0.77 (95% CI 0.45 to 1.33). The prediction interval 0.23 to 2.56 is where the true effect of a new study is expected to fall; it is much wider than the confidence interval because it also includes the differences between studies.</p>
```

## A meta-regression

```{raw} html
<p>One invented moderator (a study-level variable that might explain differences between studies), passed as a one-column table so that its coefficient is named X1 in the printout.</p><pre class="code">import pandas as pd
x = np.array([10.0, 20, 30, 40, 50, 60])
fm = mp.rma_uni(dat[&quot;yi&quot;], dat[&quot;vi&quot;], mods=pd.DataFrame({&quot;X1&quot;: x}))
print(fm)</pre><p class="small">Output:</p><pre class="out">
Mixed-Effects Model (k = 6; tau^2 estimator: REML)

tau^2 (estimated amount of residual heterogeneity):     0.4276 (SE = 0.4221)
tau (square root of estimated tau^2 value):             0.6539
I^2 (residual heterogeneity / unaccounted variability): 73.61%
H^2 (unaccounted variability / sampling variability):   3.79
R^2 (amount of heterogeneity accounted for):            0.00%

Test for Residual Heterogeneity:
QE(df = 4) = 14.2784, p-val = 0.0065

Test of Moderators (coefficient 2):
QM(df = 1) = 0.0851, p-val = 0.7705

Model Results:

         estimate      se     zval    pval    ci.lb   ci.ub    
intrcpt   -0.4736  0.7275  -0.6510  0.5150  -1.8995  0.9523    
X1         0.0053  0.0183   0.2917  0.7705  -0.0305  0.0411    

---
Signif. codes:  0 ‘***’ 0.001 ‘**’ 0.01 ‘*’ 0.05 ‘.’ 0.1 ‘ ’ 1</pre><p class="note"><strong>Reading this.</strong> QM tests whether the moderator explains any of the differences between studies: QM(df = 1) = 0.0851, p = 0.77, so the test finds no clear evidence that X1 is related to the effect. With only six studies this test has little power, so that is not proof of no effect. R^2 (the share of heterogeneity the moderator accounts for) is printed as 0.00% because the residual tau^2 after adding X1 (0.4276) is larger than the total tau^2 without it (0.2996): the estimate would be negative, and it is set to 0. &quot;Coefficient 2&quot; is the slope of X1; coefficient 1 is the intercept, the predicted effect when X1 = 0. QE tests whether variation is left over after the moderator is included: QE(df = 4) = 14.28, p = 0.0065, so some is.</p>
```

## Publication-bias and sensitivity helpers

```{raw} html
<p>regtest is an Egger-type regression test for funnel-plot asymmetry, a possible sign of publication bias. It returns an object indexed by R&#x27;s element names; here we print two of its entries.</p><pre class="code">rt = mp.regtest(fit)
print({&quot;zval&quot;: rt[&quot;zval&quot;], &quot;pval&quot;: rt[&quot;pval&quot;]})</pre><p class="small">Output:</p><pre class="out">{&#x27;zval&#x27;: -2.6253338304098444, &#x27;pval&#x27;: 0.008656405009877388}</pre><p class="note"><strong>Reading this.</strong> Funnel-plot asymmetry (small studies with weak results missing) can be a sign of publication bias. A small p-value suggests asymmetry; here p = 0.0087, so these invented data look asymmetric. A test like this can only point to a possible problem; it cannot prove bias, and with six studies it has little power.</p>
```

## A forest plot layout

```{raw} html
<p>With draw=False, forest() returns the plot data (the layout) without drawing, so no plotting backend is needed; leave draw=False out to draw the figure (this needs matplotlib, which this build did not have, so no figure is shown here; the Plots page has the figures).</p><pre class="code">layout = mp.forest(fit, draw=False)
print(list(layout)[:4])</pre><p class="small">Output:</p><pre class="out">[&#x27;xlim&#x27;, &#x27;alim&#x27;, &#x27;at&#x27;, &#x27;ylim&#x27;]</pre><p class="note"><strong>Reading this.</strong> The result is a dictionary that holds the layout (positions, labels, intervals) a plot would be drawn from; here are the names of its first four entries. Nothing was drawn here.</p>
```
