# Analysis examples

```{raw} html
<p>45 worked analyses. Each page gives a plain description, the code in Python, what it prints, the results and a note on how to read the numbers. The numbers were produced by running the code shown on the page. A page that sets the Python numbers beside R <code>metafor</code> 5.3-4 is linked from each lesson.</p><table class="ref aidx"><thead><tr><th>Analysis</th><th>What it shows</th></tr></thead><tbody>
<tr><td><a href="p1-bcg-metaregression.html">BCG vaccine trials: a random-effects model and meta-regression on latitude and year</a></td><td>BCG vaccine trials: a random-effects model, then meta-regression on latitude and year (dat.bcg).</td></tr>
<tr><td><a href="p2-ee-vs-re-smd.html">Equal-effects or random-effects? Standardised mean differences in nine trials</a></td><td>Equal-effects against random-effects models for standardised mean differences in nine trials (dat.normand1999).</td></tr>
<tr><td><a href="p3-tau2-estimators.html">Seven ways to estimate between-trial variance, with confidence intervals for tau^2</a></td><td>Seven estimators of the between-trial variance tau^2, each with a confidence interval.</td></tr>
<tr><td><a href="p4-knha-prediction.html">Knapp-Hartung adjustment and prediction intervals</a></td><td>The usual z test against the Knapp-Hartung test, with confidence and prediction intervals.</td></tr>
<tr><td><a href="binary.html">Binary data: Mantel-Haenszel and Peto against inverse variance</a></td><td>Odds ratios and risk ratios from 2 x 2 tables: inverse variance, Mantel-Haenszel and Peto (dat.bcg).</td></tr>
<tr><td><a href="multilevel.html">Multilevel model: schools nested in districts</a></td><td>A three-level model with schools nested in districts, using rma_mv (dat.konstantopoulos2011).</td></tr>
<tr><td><a href="multilevel-vcalc.html">Multilevel meta-analysis with a known sampling covariance matrix</a></td><td>A multilevel model with a known sampling covariance matrix built by vcalc (correlation 0.6), with simulated data and the glmmTMB quantities mapped to rma_mv.</td></tr>
<tr><td><a href="multivariate.html">Multivariate model with a given sampling covariance matrix</a></td><td>Two correlated outcomes with a given sampling covariance matrix, using rma_mv (dat.berkey1998).</td></tr>
<tr><td><a href="heterogeneity.html">Heterogeneity: Q, tau^2, I^2, H^2, confidence intervals and prediction intervals</a></td><td>Q, tau^2, I^2 and H^2 with their confidence intervals, the prediction interval, and the heterogeneity left after a moderator (dat.bcg).</td></tr>
<tr><td><a href="pubbias.html">Is the pooled effect inflated by publication bias?</a></td><td>Funnel plots, regression and rank tests, trim and fill, fail-safe N, excess significance and selection models (dat.hackshaw1998).</td></tr>
<tr><td><a href="influence.html">Outliers and influential studies: residuals, leave-one-out, Cook&#x27;s distance and DFBETAS</a></td><td>Residuals, leave-one-out fits, Cook&#x27;s distance, DFBETAS and the influence plot, then a refit without the flagged study (dat.normand1999).</td></tr>
</tbody></table><h2 id="more-analyses">Analyses of published data sets</h2><p>These pages reproduce the analyses of classic meta-analyses from the literature, each named after its source paper. The layout is the same: description, the code in Python, what it prints, the results and a note on how to read them.</p><table class="ref aidx"><thead><tr><th>Analysis</th><th>What it shows</th></tr></thead><tbody>
<tr><td><a href="yusuf1985.html">Yusuf et al. (1985)</a></td><td>Randomised trials of a treatment for a rare outcome often report small counts, and some arms have no events at all.</td></tr>
<tr><td><a href="raudenbush1985.html">Raudenbush &amp; Bryk (1985)</a></td><td>Do teachers&#x27; expectations about pupils change pupils&#x27; measured ability? A classic meta-analysis of 19 experiments (the data set dat.raudenbush1985, from the R package metadat; <code>metafor</code> for Python ships a copy) asks exactly that.</td></tr>
<tr><td><a href="raudenbush2009.html">Raudenbush (2009)</a></td><td>A random-effects meta-analysis needs an estimate of the between-study variance tau^2, and the choice of estimator changes the pooled effect and its standard error.</td></tr>
<tr><td><a href="miller1978.html">Miller (1978)</a></td><td>A single-group study reports a count: how many of n units showed some outcome.</td></tr>
<tr><td><a href="morris2008.html">Morris (2008)</a></td><td>In a pre-post design the same participants are measured before and after an intervention, and the effect size of interest is the change in the mean divided by a standard deviation.</td></tr>
<tr><td><a href="normand1999.html">Normand (1999)</a></td><td>A random-effects meta-analysis needs an estimate of the between-study variance tau^2, and the estimator you choose can change the answer.</td></tr>
<tr><td><a href="berkey1995.html">Berkey et al. (1995): random-effects meta-regression of the BCG trials (EB)</a></td><td>The BCG vaccine is used to prevent tuberculosis.</td></tr>
<tr><td><a href="dersimonian2007.html">Comparing estimators of the between-study variance</a></td><td>In a random-effects meta-analysis the pooled effect depends on the weights, and the weights depend on an estimate of the between-study variance tau2.</td></tr>
<tr><td><a href="gleser2009.html">Several treatments against one control: block-diagonal covariance matrix</a></td><td>Some trials compare more than one treatment with the same control group.</td></tr>
<tr><td><a href="rothman2008.html">Rothman et al. (2008)</a></td><td>A classic task in epidemiology is to pool the exposure-disease association across strata (age bands, centres, studies) without letting the strata confound the comparison.</td></tr>
<tr><td><a href="viechtbauer2005.html">Viechtbauer (2005)</a></td><td>In a random-effects meta-analysis each study estimates its own true effect, and the true effects vary around an overall mean with variance tau2 (the between-study variance).</td></tr>
<tr><td><a href="viechtbauer2007a.html">Viechtbauer (2007) CIs for tau2</a></td><td>The between-study variance tau2 is estimated with considerable uncertainty when a meta-analysis has only a handful of studies, yet most reports give a point estimate alone.</td></tr>
<tr><td><a href="viechtbauer2007b.html">Viechtbauer (2007) RE models and moderators</a></td><td>A random-effects model for a meta-analysis estimates an average effect and the variance of the true effects around it (tau2).</td></tr>
<tr><td><a href="stijnen2010.html">Stijnen et al. (2010)</a></td><td>The usual random-effects meta-analysis works in two steps.</td></tr>
<tr><td><a href="vanhouwelingen1993.html">van Houwelingen et al. (1993)</a></td><td>A 2x2 table from one trial does not have to be reduced to a log odds ratio and a standard error before it can be pooled.</td></tr>
<tr><td><a href="vanhouwelingen2002.html">van Houwelingen et al. (2002)</a></td><td>A meta-analysis of a treatment usually pools one number per trial, such as a log odds ratio.</td></tr>
<tr><td><a href="henmi2010.html">Henmi &amp; Copas (2010)</a></td><td>The usual confidence interval of a random-effects meta-analysis treats the weights as known.</td></tr>
<tr><td><a href="konstantopoulos2011.html">Konstantopoulos (2011)</a></td><td>Konstantopoulos (2011, Research Synthesis Methods) describes a multilevel model for meta-analyses in which several effect sizes come from the same higher-level unit, such as a paper, a lab or, here, a school district.</td></tr>
<tr><td><a href="lipsey2001.html">lipsey2001 (outdated redirect; current page on SMD workflow with moderators, invented data)</a></td><td>The wiki entry that carries this name is an old page that says it is outdated and points to a newer version.</td></tr>
<tr><td><a href="cumulative-lau1992.html">Cumulative meta-analysis over time</a></td><td>A cumulative meta-analysis asks how the pooled answer would have looked at each point in time.</td></tr>
<tr><td><a href="cluster-robust.html">Cluster-robust inference for dependent effect sizes</a></td><td>When a study contributes several effect sizes computed from the same people, their sampling errors are correlated, but the size of that correlation is almost never reported.</td></tr>
<tr><td><a href="funnel-asymmetry-magnesium.html">Funnel asymmetry tests and their options: the magnesium trials</a></td><td>A funnel plot sets each trial&#x27;s effect against its precision.</td></tr>
<tr><td><a href="network-senn2013.html">Network meta-analysis from contrasts: glucose-lowering drugs</a></td><td>A network meta-analysis compares more than two treatments at once.</td></tr>
<tr><td><a href="matreg-craft2003.html">Regression from pooled correlation matrices</a></td><td>Many primary studies report only a correlation matrix: how a handful of variables correlate with each other, not the raw data.</td></tr>
<tr><td><a href="proportions-glmm.html">Pooling single proportions: transformations against a binomial model</a></td><td>Many meta-analyses pool one proportion per study: a response rate, a prevalence, a complication rate.</td></tr>
<tr><td><a href="network-hasselblad1998.html">Network meta-analysis from arm-level counts: smoking cessation</a></td><td>Many networks of trials report counts: how many people in each arm had the event.</td></tr>
<tr><td><a href="kalaian1996.html">Two outcomes per study with missing outcomes: coaching for the SAT</a></td><td>Coaching programmes for the Scholastic Aptitude Test (SAT) have been evaluated in many studies.</td></tr>
<tr><td><a href="ishak2007.html">Repeated measurements over time: autoregressive structures</a></td><td>Studies that follow the same patients often report the outcome at several occasions.</td></tr>
<tr><td><a href="phylogenetic-lim2014.html">Phylogenetic meta-analysis: a known correlation matrix among species</a></td><td>Meta-analyses in ecology and evolution combine studies of many species, and species are not independent: close relatives share ancestry, so they tend to be alike.</td></tr>
<tr><td><a href="spatial-maire2019.html">Spatially correlated effects: distance-based structures</a></td><td>Sometimes the effects in a meta-analysis are not independent because they come from places that are close to each other: two sampling stations on the same river share their environment, so their true effects are alike, and the ...</td></tr>
<tr><td><a href="rare-events-nissen2007.html">Rare events: Mantel-Haenszel, Peto and exact models compared</a></td><td>When the outcome is rare, many trials in a meta-analysis have no event in one arm, and some have none in either arm.</td></tr>
<tr><td><a href="crede2010.html">Crede et al. (2010): class attendance and grades</a></td><td>Do students who attend class more often get better grades? Crede, Roch and Kieszczynka (2010) collected correlations between class attendance and two outcomes in college students: the grade in the class concerned, and the grade ...</td></tr>
<tr><td><a href="selection-models.html">Selection models: step functions and smooth weight functions</a></td><td>A meta-analysis can only use the studies that were written up and found.</td></tr>
<tr><td><a href="location-scale.html">Location-scale models: predictors of heterogeneity</a></td><td>A meta-regression asks whether a study characteristic predicts the size of the effect.</td></tr>
</tbody></table>
```

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```

```{toctree}
:hidden:
:maxdepth: 1

p1-bcg-metaregression
p2-ee-vs-re-smd
p3-tau2-estimators
p4-knha-prediction
binary
multilevel
multilevel-vcalc
multivariate
heterogeneity
pubbias
influence
yusuf1985
raudenbush1985
raudenbush2009
miller1978
morris2008
normand1999
berkey1995
dersimonian2007
gleser2009
rothman2008
viechtbauer2005
viechtbauer2007a
viechtbauer2007b
stijnen2010
vanhouwelingen1993
vanhouwelingen2002
henmi2010
konstantopoulos2011
lipsey2001
cumulative-lau1992
cluster-robust
funnel-asymmetry-magnesium
network-senn2013
matreg-craft2003
proportions-glmm
network-hasselblad1998
kalaian1996
ishak2007
phylogenetic-lim2014
spatial-maire2019
rare-events-nissen2007
crede2010
selection-models
location-scale
```
