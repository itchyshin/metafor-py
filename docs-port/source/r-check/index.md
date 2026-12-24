# R checks

```{raw} html
<p>Each lesson on this site shows the Python results only. For every lesson there is a page here that sets the Python value beside the R <code>metafor</code> 5.3-4 value, with the difference and whether it is within the tolerance of the check. These pages are for readers who want to see the match with R; the lessons do not need them. The summary across the whole package is on <a href="../match-r.html">How closely we match R</a>.</p>
```

## Analysis examples

```{raw} html
<table class="ref aidx"><thead><tr><th>Lesson</th><th>Values compared</th><th>Largest difference</th><th>Above tolerance</th></tr></thead><tbody><tr><td><a href="analyses/p1-bcg-metaregression.html">BCG vaccine trials: a random-effects model and meta-regression on latitude and year</a></td><td>57</td><td>8.3e-10</td><td>0</td></tr><tr><td><a href="analyses/binary.html">Binary data: Mantel-Haenszel and Peto against inverse variance</a></td><td>44</td><td>3.4e-13</td><td>0</td></tr><tr><td><a href="analyses/cluster-robust.html">Cluster-robust inference for dependent effect sizes</a></td><td>131</td><td>4.1e+00</td><td>9</td></tr><tr><td><a href="analyses/dersimonian2007.html">Comparing estimators of the between-study variance</a></td><td>90</td><td>7.1e-14</td><td>0</td></tr><tr><td><a href="analyses/viechtbauer2007a.html">Confidence intervals for the between-study variance</a></td><td>82</td><td>1.4e-11</td><td>0</td></tr><tr><td><a href="analyses/crede2010.html">Crede et al. (2010): class attendance and grades</a></td><td>71</td><td>1.6e-08</td><td>0</td></tr><tr><td><a href="analyses/cumulative-lau1992.html">Cumulative meta-analysis over time</a></td><td>18</td><td>5.7e-14</td><td>0</td></tr><tr><td><a href="analyses/viechtbauer2005.html">Eight estimators of the between-study variance in the random-effects model</a></td><td>47</td><td>1.8e-14</td><td>0</td></tr><tr><td><a href="analyses/p2-ee-vs-re-smd.html">Equal-effects or random-effects? Standardised mean differences in nine trials</a></td><td>28</td><td>3.1e-12</td><td>0</td></tr><tr><td><a href="analyses/normand1999.html">Equal-effects, DerSimonian-Laird and REML models compared on two small data sets</a></td><td>66</td><td>4.5e-13</td><td>0</td></tr><tr><td><a href="analyses/raudenbush2009.html">Estimators of between-study variance, Knapp-Hartung and robust inference</a></td><td>94</td><td>4.3e-14</td><td>0</td></tr><tr><td><a href="analyses/vanhouwelingen2002.html">From one effect size per trial to a bivariate model of the two arms</a></td><td>62</td><td>5.2e-07</td><td>0</td></tr><tr><td><a href="analyses/funnel-asymmetry-magnesium.html">Funnel asymmetry tests and their options: the magnesium trials</a></td><td>234</td><td>1.1e-12</td><td>0</td></tr><tr><td><a href="analyses/henmi2010.html">Henmi and Copas (2010): a confidence interval that allows for the estimated weights</a></td><td>33</td><td>2.8e-14</td><td>0</td></tr><tr><td><a href="analyses/heterogeneity.html">Heterogeneity: Q, tau^2, I^2, H^2, confidence intervals and prediction intervals</a></td><td>98</td><td>3.6e-13</td><td>0</td></tr><tr><td><a href="analyses/pubbias.html">Is the pooled effect inflated by publication bias?</a></td><td>71</td><td>1.3e-06</td><td>1</td></tr><tr><td><a href="analyses/p4-knha-prediction.html">Knapp-Hartung adjustment and prediction intervals</a></td><td>68</td><td>2.9e-12</td><td>0</td></tr><tr><td><a href="analyses/konstantopoulos2011.html">Konstantopoulos (2011): a three-level meta-analysis with effect sizes nested in districts</a></td><td>58</td><td>3.6e-09</td><td>0</td></tr><tr><td><a href="analyses/lipsey2001.html">Lipsey and Wilson (2001): meta-analysis of standardised mean differences with moderators</a></td><td>39</td><td>9.3e-13</td><td>0</td></tr><tr><td><a href="analyses/location-scale.html">Location-scale models: predictors of heterogeneity</a></td><td>104</td><td>1.0e-03</td><td>2</td></tr><tr><td><a href="analyses/multilevel-vcalc.html">Multilevel meta-analysis with a known sampling covariance matrix</a></td><td>25</td><td>1.3e-10</td><td>0</td></tr><tr><td><a href="analyses/multilevel.html">Multilevel model: schools nested in districts</a></td><td>41</td><td>2.0e-09</td><td>0</td></tr><tr><td><a href="analyses/multivariate.html">Multivariate model with a given sampling covariance matrix</a></td><td>62</td><td>8.0e-07</td><td>0</td></tr><tr><td><a href="analyses/network-hasselblad1998.html">Network meta-analysis from arm-level counts: smoking cessation</a></td><td>68</td><td>7.0e-10</td><td>0</td></tr><tr><td><a href="analyses/network-senn2013.html">Network meta-analysis from contrasts: glucose-lowering drugs</a></td><td>86</td><td>2.4e-09</td><td>0</td></tr><tr><td><a href="analyses/vanhouwelingen1993.html">Odds ratios from 2x2 tables: the exact conditional likelihood</a></td><td>61</td><td>3.7e-04</td><td>10</td></tr><tr><td><a href="analyses/influence.html">Outliers and influential studies: residuals, leave-one-out, Cook&#x27;s distance and DFBETAS</a></td><td>16</td><td>3.1e-12</td><td>0</td></tr><tr><td><a href="analyses/yusuf1985.html">Peto&#x27;s method for sparse trials: beta blockers after a heart attack</a></td><td>48</td><td>4.8e-14</td><td>0</td></tr><tr><td><a href="analyses/phylogenetic-lim2014.html">Phylogenetic meta-analysis: a known correlation matrix among species</a></td><td>69</td><td>1.6e-08</td><td>0</td></tr><tr><td><a href="analyses/miller1978.html">Pooling proportions with the Freeman-Tukey double arcsine transformation</a></td><td>16</td><td>4.3e-14</td><td>0</td></tr><tr><td><a href="analyses/proportions-glmm.html">Pooling single proportions: transformations against a binomial model</a></td><td>120</td><td>2.9e-02</td><td>4</td></tr><tr><td><a href="analyses/berkey1995.html">Random-effects meta-regression of the BCG vaccine trials</a></td><td>62</td><td>2.6e-13</td><td>0</td></tr><tr><td><a href="analyses/viechtbauer2007b.html">Random-effects models and moderators: St. John&#x27;s wort for depression</a></td><td>64</td><td>2.2e-13</td><td>0</td></tr><tr><td><a href="analyses/rare-events-nissen2007.html">Rare events: Mantel-Haenszel, Peto and exact models compared</a></td><td>153</td><td>1.0e+00</td><td>9</td></tr><tr><td><a href="analyses/matreg-craft2003.html">Regression from pooled correlation matrices</a></td><td>164</td><td>1.5e-06</td><td>1</td></tr><tr><td><a href="analyses/ishak2007.html">Repeated measurements over time: autoregressive structures</a></td><td>128</td><td>8.3e-05</td><td>16</td></tr><tr><td><a href="analyses/selection-models.html">Selection models: step functions and smooth weight functions</a></td><td>168</td><td>1.1e-09</td><td>0</td></tr><tr><td><a href="analyses/p3-tau2-estimators.html">Seven ways to estimate between-trial variance, with confidence intervals for tau^2</a></td><td>82</td><td>7.1e-14</td><td>0</td></tr><tr><td><a href="analyses/gleser2009.html">Several treatments against one control: correlated effects and a block-diagonal covariance matrix</a></td><td>76</td><td>3.7e-14</td><td>0</td></tr><tr><td><a href="analyses/stijnen2010.html">Sparse event data: exact likelihoods in place of the normal approximation</a></td><td>132</td><td>6.1e-04</td><td>15</td></tr><tr><td><a href="analyses/spatial-maire2019.html">Spatially correlated effects: distance-based structures</a></td><td>70</td><td>4.0e-09</td><td>0</td></tr><tr><td><a href="analyses/morris2008.html">Standardized mean change in pre-post studies</a></td><td>20</td><td>3.3e-13</td><td>0</td></tr><tr><td><a href="analyses/rothman2008.html">Stratified 2 x 2 tables: Mantel-Haenszel and logistic models</a></td><td>80</td><td>1.2e-06</td><td>1</td></tr><tr><td><a href="analyses/raudenbush1985.html">Teacher expectancy: random effects, a moderator, predictions and BLUPs</a></td><td>76</td><td>3.6e-14</td><td>0</td></tr><tr><td><a href="analyses/kalaian1996.html">Two outcomes per study with missing outcomes: coaching for the SAT</a></td><td>132</td><td>1.2e-08</td><td>0</td></tr></tbody></table>
```

## Plots

```{raw} html
<table class="ref aidx"><thead><tr><th>Lesson</th><th>Basis of the check</th></tr></thead><tbody><tr><td><a href="plots/baujat.html">Baujat plot</a></td><td>figures compared by eye</td></tr><tr><td><a href="plots/regplot.html">Bubble plot of a meta-regression</a></td><td>figures compared by eye</td></tr><tr><td><a href="plots/caterpillar.html">Caterpillar plot of 100 effect sizes</a></td><td>figures compared by eye</td></tr><tr><td><a href="plots/contour-enhanced-funnel-plot-2.html">Contour-enhanced funnel plot with precision on the vertical axis</a></td><td>17 values</td></tr><tr><td><a href="plots/cumul.html">Cumulative meta-analysis plots</a></td><td>figures compared by eye</td></tr><tr><td><a href="plots/plotrma.html">Default four-panel plot</a></td><td>figures compared by eye</td></tr><tr><td><a href="plots/forest.html">Forest plot</a></td><td>figures compared by eye</td></tr><tr><td><a href="plots/forest-plot-revman.html">Forest plot in a RevMan-like layout</a></td><td>35 values</td></tr><tr><td><a href="plots/forest-plot-orchard-style.html">Forest plot in orchard style</a></td><td>52 values</td></tr><tr><td><a href="plots/forest-plot-bmj.html">Forest plot in the style of a journal figure</a></td><td>29 values</td></tr><tr><td><a href="plots/forest-grouped.html">Forest plot of many estimates per study</a></td><td>figures compared by eye</td></tr><tr><td><a href="plots/missing.html">Forest plot that keeps trials with missing data</a></td><td>figures compared by eye</td></tr><tr><td><a href="plots/forest-het.html">Forest plot with count columns and heterogeneity</a></td><td>figures compared by eye</td></tr><tr><td><a href="plots/aggregated.html">Forest plot with one aggregated estimate per study</a></td><td>figures compared by eye</td></tr><tr><td><a href="plots/forest-subgroups.html">Forest plot with subgroups</a></td><td>figures compared by eye</td></tr><tr><td><a href="plots/forest-superscript.html">Forest plot with superscript reference numbers</a></td><td>figures compared by eye</td></tr><tr><td><a href="plots/forest-textpos.html">Forest plot with the annotation column moved</a></td><td>figures compared by eye</td></tr><tr><td><a href="plots/forest-multici.html">Forest plot with two interval levels</a></td><td>figures compared by eye</td></tr><tr><td><a href="plots/funnel.html">Funnel plot</a></td><td>figures compared by eye</td></tr><tr><td><a href="plots/funnel-plot-with-limit-estimate.html">Funnel plot with a limit estimate</a></td><td>25 values</td></tr><tr><td><a href="plots/gosh.html">GOSH plot</a></td><td>figures compared by eye</td></tr><tr><td><a href="plots/gosh-plot.html">GOSH plot</a></td><td>50 values</td></tr><tr><td><a href="plots/influence.html">Influence diagnostics</a></td><td>figures compared by eye</td></tr><tr><td><a href="plots/labbe.html">L&#x27;Abbe plot</a></td><td>figures compared by eye</td></tr><tr><td><a href="plots/qqnorm.html">Normal quantile plot</a></td><td>figures compared by eye</td></tr><tr><td><a href="plots/orchard.html">Orchard-style forest plot of BCG trials by allocation method</a></td><td>figures compared by eye</td></tr><tr><td><a href="plots/permutation-distribution.html">Plot of a permutation distribution</a></td><td>58 values</td></tr><tr><td><a href="plots/profile.html">Profile likelihood plot</a></td><td>figures compared by eye</td></tr><tr><td><a href="plots/profile-likelihood-multilevel.html">Profile likelihood plots for multilevel models</a></td><td>99 values</td></tr><tr><td><a href="plots/radial.html">Radial (Galbraith) plot</a></td><td>figures compared by eye</td></tr><tr><td><a href="plots/labbe-plot.html">The L&#x27;Abbe plot for binary outcomes</a></td><td>54 values</td></tr><tr><td><a href="plots/exact-ci.html">Wald and exact confidence intervals for the BCG odds ratios</a></td><td>figures compared by eye</td></tr></tbody></table>
```

## Worked examples

```{raw} html
<table class="ref aidx"><thead><tr><th>Lesson</th><th>Values compared</th><th>Largest difference</th><th>Above tolerance</th></tr></thead><tbody><tr><td><a href="examples/index.html">All worked examples (summary table)</a></td><td>0</td><td>0</td><td>0</td></tr><tr><td><a href="examples/regtest-ranktest-bcg.html">Funnel-plot asymmetry tests without a plot: regression test and rank correlation test</a></td><td>13</td><td>5.2e-15</td><td>0</td></tr><tr><td><a href="examples/leave1out-bcg.html">Leave-one-out sensitivity analysis of the random-effects estimate</a></td><td>32</td><td>4.3e-13</td><td>0</td></tr><tr><td><a href="examples/escalc-rr-bcg.html">Log risk ratios from 2x2 counts (escalc, measure RR)</a></td><td>26</td><td>4.7e-15</td><td>0</td></tr><tr><td><a href="examples/rma-moderators-bcg.html">Mixed-effects meta-regression with moderators (ablat, year), Wald test and prediction at new moderator values</a></td><td>35</td><td>2.2e-03</td><td>30</td></tr><tr><td><a href="examples/rma-reml-confint-predict-bcg.html">Random-effects meta-analysis with REML, tau^2 confidence interval and back-transformed prediction</a></td><td>31</td><td>2.6e-13</td><td>0</td></tr><tr><td><a href="examples/escalc-smd-normand.html">Standardized mean differences from group means, SDs and sample sizes (escalc, measure SMD)</a></td><td>21</td><td>2.2e-05</td><td>2</td></tr></tbody></table>
```

## Documentation and help, data sets, tips, FAQ and recipes

```{raw} html
<table class="ref aidx"><thead><tr><th>Lesson</th><th>Values compared</th><th>Largest difference</th><th>Above tolerance</th></tr></thead><tbody><tr><td><a href="cheat-sheet.html">Cheat sheet</a></td><td>argument names compared</td><td>none</td><td>none</td></tr><tr><td><a href="datasets.html">Datasets: the metadat data in Python</a></td><td>27</td><td>2.9e-11</td><td>0</td></tr><tr><td><a href="help.html">Documentation and help</a></td><td>6</td><td>2.6e-13</td><td>0</td></tr><tr><td><a href="faq.html">Frequently asked questions</a></td><td>31</td><td>2.2e-12</td><td>0</td></tr><tr><td><a href="recipes.html">Frequently needed recipes</a></td><td>115</td><td>4.8e-11</td><td>0</td></tr><tr><td><a href="tips.html">Tips</a></td><td>44</td><td>0</td><td>0</td></tr></tbody></table>
```

## Tips and notes

```{raw} html
<table class="ref aidx"><thead><tr><th>Lesson</th><th>Values compared</th><th>Largest difference</th><th>Above tolerance</th></tr></thead><tbody><tr><td><a href="notes/rma-uni-vs-rma-mv.html">A comparison of rma() and rma.mv()</a></td><td>81</td><td>1.4e-09</td><td>0</td></tr><tr><td><a href="notes/assembling-data-or.html">Assembling data for a meta-analysis of odds ratios</a></td><td>21</td><td>2.0e-13</td><td>0</td></tr><tr><td><a href="notes/assembling-data-smd.html">Assembling data for a meta-analysis of standardized mean differences</a></td><td>17</td><td>3.9e-12</td><td>0</td></tr><tr><td><a href="notes/bootstrapping-with-ma.html">Bootstrapping with meta-analytic models</a></td><td>17</td><td>2.7e-15</td><td>0</td></tr><tr><td><a href="notes/comp-two-independent-estimates.html">Comparing estimates of independent meta-analyses</a></td><td>38</td><td>4.9e-11</td><td>0</td></tr><tr><td><a href="notes/comp-mh-different-software.html">Comparing the Mantel-Haenszel method across programs</a></td><td>75</td><td>5.0e-14</td><td>0</td></tr><tr><td><a href="notes/computing-adjusted-effects.html">Computing adjusted effects from a meta-regression</a></td><td>46</td><td>1.4e-13</td><td>0</td></tr><tr><td><a href="notes/ci-for-r2.html">Confidence intervals for R2 in a meta-regression</a></td><td>23</td><td>4.8e-13</td><td>0</td></tr><tr><td><a href="notes/convergence-problems-rma-mv.html">Convergence problems with rma.mv()</a></td><td>43</td><td>4.3e-03</td><td>11</td></tr><tr><td><a href="notes/convergence-problems-rma.html">Convergence problems with the rma() function</a></td><td>25</td><td>6.4e-06</td><td>1</td></tr><tr><td><a href="notes/non-linear-meta-regression.html">Curved relationships in meta-regression</a></td><td>26</td><td>8.6e-11</td><td>0</td></tr><tr><td><a href="notes/input-to-rma-function.html">Giving effect sizes to rma(): variances or standard errors</a></td><td>36</td><td>2.3e-14</td><td>0</td></tr><tr><td><a href="notes/hunter-schmidt-method.html">Hunter and Schmidt estimator for correlations</a></td><td>35</td><td>1.8e-12</td><td>0</td></tr><tr><td><a href="notes/i2-multilevel-multivariate.html">I^2 for multilevel and multivariate models</a></td><td>35</td><td>1.5e-05</td><td>1</td></tr><tr><td><a href="notes/different-tau2-across-subgroups.html">Letting tau^2 differ across subgroups</a></td><td>70</td><td>5.0e-03</td><td>4</td></tr><tr><td><a href="notes/regression-with-rma.html">Linear regression and the mixed-effects meta-regression model</a></td><td>37</td><td>4.6e-14</td><td>0</td></tr><tr><td><a href="notes/clogit-paired-binary-data.html">Matched-pair binary data: conditional logistic regression in a meta-analysis</a></td><td>24</td><td>6.9e-08</td><td>0</td></tr><tr><td><a href="notes/models-with-or-without-intercept.html">Meta-regression models with or without an intercept</a></td><td>59</td><td>4.0e-13</td><td>0</td></tr><tr><td><a href="notes/model-selection-with-glmulti-and-mumin.html">Model selection and multimodel inference for a meta-regression</a></td><td>63</td><td>7.8e-14</td><td>0</td></tr><tr><td><a href="notes/model-selection-with-glmulti.html">Model selection with an all-subsets search (replaces the glmulti page)</a></td><td>43</td><td>6.4e-14</td><td>0</td></tr><tr><td><a href="notes/multiple-factors-interactions.html">Models with multiple factors and their interactions</a></td><td>80</td><td>8.5e-14</td><td>0</td></tr><tr><td><a href="notes/multiple-imputation-with-mice-and-metafor.html">Multiple imputation for missing moderators</a></td><td>41</td><td>3.2e-15</td><td>0</td></tr><tr><td><a href="notes/meta-regression-with-log-rr.html">Reading meta-regression coefficients when the outcome is a log risk ratio</a></td><td>95</td><td>4.0e-13</td><td>0</td></tr><tr><td><a href="notes/effect-size-conversion.html">Recovering effect sizes from incomplete reports</a></td><td>10</td><td>3.3e-15</td><td>0</td></tr><tr><td><a href="notes/speeding-up-model-fitting.html">Speeding up model fitting</a></td><td>25</td><td>1.6e-07</td><td>0</td></tr><tr><td><a href="notes/deltamethod.html">Standard errors of transformed estimates: the delta method</a></td><td>59</td><td>5.2e-05</td><td>4</td></tr><tr><td><a href="notes/blup-ranef-multilevel.html">Study-level predictions from multilevel models: ranef(), blup() and predict()</a></td><td>46</td><td>2.8e-10</td><td>0</td></tr><tr><td><a href="notes/testing-factors-lincoms.html">Testing factors and linear combinations of coefficients</a></td><td>71</td><td>6.8e-05</td><td>4</td></tr><tr><td><a href="notes/random-effects-mh-method.html">The random-effects Mantel-Haenszel method</a></td><td>27</td><td>5.7e-14</td><td>0</td></tr><tr><td><a href="notes/two-stage-analysis.html">Two-stage analysis versus linear mixed-effects models</a></td><td>25</td><td>2.0e-05</td><td>5</td></tr><tr><td><a href="notes/weights-in-rma-mv-models.html">Weights in models fitted with rma.mv()</a></td><td>19</td><td>5.2e-08</td><td>0</td></tr><tr><td><a href="notes/increasing-tau2-when-adding-moderators.html">When tau^2 goes up after adding a moderator</a></td><td>29</td><td>1.7e-13</td><td>0</td></tr><tr><td><a href="notes/diff-omnibus-vs-individual-tests.html">Why the omnibus test and the tests of single coefficients can disagree</a></td><td>41</td><td>1.1e-11</td><td>0</td></tr></tbody></table>
```

## Pages about the differences from R

```{raw} html
<p>These pages are about R and the differences from it. They are kept as they are and are not lessons. Each is a page where R is the subject.</p><table class="ref aidx"><thead><tr><th>Page</th><th>What it is about</th></tr></thead><tbody><tr><td><a href="../base-functions.html">Base functions</a></td><td>R base functions and what the Python code calls instead</td></tr><tr><td><a href="../notes/rma-vs-lm-lme-lmer.html">rma() next to lm(), lme() and lmer()</a></td><td>How rma() compares with R tools that Python does not have</td></tr></tbody></table>
```

```{toctree}
:hidden:
:maxdepth: 1

cheat-sheet
datasets
faq
help
recipes
tips
analyses/berkey1995
analyses/binary
analyses/cluster-robust
analyses/crede2010
analyses/cumulative-lau1992
analyses/dersimonian2007
analyses/funnel-asymmetry-magnesium
analyses/gleser2009
analyses/henmi2010
analyses/heterogeneity
analyses/influence
analyses/ishak2007
analyses/kalaian1996
analyses/konstantopoulos2011
analyses/lipsey2001
analyses/location-scale
analyses/matreg-craft2003
analyses/miller1978
analyses/morris2008
analyses/multilevel
analyses/multilevel-vcalc
analyses/multivariate
analyses/network-hasselblad1998
analyses/network-senn2013
analyses/normand1999
analyses/p1-bcg-metaregression
analyses/p2-ee-vs-re-smd
analyses/p3-tau2-estimators
analyses/p4-knha-prediction
analyses/phylogenetic-lim2014
analyses/proportions-glmm
analyses/pubbias
analyses/rare-events-nissen2007
analyses/raudenbush1985
analyses/raudenbush2009
analyses/rothman2008
analyses/selection-models
analyses/spatial-maire2019
analyses/stijnen2010
analyses/vanhouwelingen1993
analyses/vanhouwelingen2002
analyses/viechtbauer2005
analyses/viechtbauer2007a
analyses/viechtbauer2007b
analyses/yusuf1985
examples/escalc-rr-bcg
examples/escalc-smd-normand
examples/index
examples/leave1out-bcg
examples/regtest-ranktest-bcg
examples/rma-moderators-bcg
examples/rma-reml-confint-predict-bcg
notes/assembling-data-or
notes/assembling-data-smd
notes/blup-ranef-multilevel
notes/bootstrapping-with-ma
notes/ci-for-r2
notes/clogit-paired-binary-data
notes/comp-mh-different-software
notes/comp-two-independent-estimates
notes/computing-adjusted-effects
notes/convergence-problems-rma
notes/convergence-problems-rma-mv
notes/deltamethod
notes/diff-omnibus-vs-individual-tests
notes/different-tau2-across-subgroups
notes/effect-size-conversion
notes/hunter-schmidt-method
notes/i2-multilevel-multivariate
notes/increasing-tau2-when-adding-moderators
notes/input-to-rma-function
notes/meta-regression-with-log-rr
notes/model-selection-with-glmulti
notes/model-selection-with-glmulti-and-mumin
notes/models-with-or-without-intercept
notes/multiple-factors-interactions
notes/multiple-imputation-with-mice-and-metafor
notes/non-linear-meta-regression
notes/random-effects-mh-method
notes/regression-with-rma
notes/rma-uni-vs-rma-mv
notes/speeding-up-model-fitting
notes/testing-factors-lincoms
notes/two-stage-analysis
notes/weights-in-rma-mv-models
plots/contour-enhanced-funnel-plot-2
plots/forest-plot-bmj
plots/forest-plot-orchard-style
plots/forest-plot-revman
plots/funnel-plot-with-limit-estimate
plots/gosh-plot
plots/labbe-plot
plots/permutation-distribution
plots/profile-likelihood-multilevel
plots/forest
plots/funnel
plots/radial
plots/labbe
plots/baujat
plots/qqnorm
plots/regplot
plots/cumul
plots/influence
plots/profile
plots/gosh
plots/plotrma
plots/forest-het
plots/forest-subgroups
plots/forest-multici
plots/forest-textpos
plots/forest-superscript
plots/forest-grouped
plots/orchard
plots/caterpillar
plots/exact-ci
plots/aggregated
plots/missing
```

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```

