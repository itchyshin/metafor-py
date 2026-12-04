# Funnel asymmetry tests and their options: the magnesium trials

## Description

A funnel plot sets each trial's effect against its precision. When small trials report larger benefits than large ones, the
plot is lopsided, and a family of methods tries to put a number on that: regression tests, a rank correlation test, trim and
fill, and fail-safe N. Each of them has options, and the options are not cosmetic. This page runs them side by side on one
data set, so that the spread of the answers can be seen.

The data are the 16 trials of intravenous magnesium after an acute myocardial infarction, `dat.egger2001` in the metadat
packages (the R package, `metadat` for Python and `Metadat.jl` for Julia). The outcome is death. Fifteen of the trials are
small or of moderate size and most of them favour magnesium. The sixteenth, ISIS-4, randomised about 58000 patients and
found no benefit. The set is a standard teaching example for small-study effects, because here the answer is known: the
largest trial disagrees with the pooled small ones.

The publication bias page among the analysis examples (analyses/pubbias) runs each of these tools once with its defaults on another
data set. This page asks a different question: how far do the results move when the model, the predictor, the estimator
or the side is changed?

Versions: R metafor 5.3-4, metafor for Python, Metafor for Julia.

## Steps

1. Load the data and pool the log odds ratios with an equal-effects and a random-effects (REML) model.
2. Run the regression test with both models (`"rma"`: a meta-regression with the same heterogeneity model as the fit; `"lm"`: the classical weighted regression) and all six predictors.
3. Run the rank correlation test.
4. Run trim and fill with two estimators of the number of missing trials (`"L0"`, `"R0"`), on both sides, for both models. Try the third estimator (`"Q0"`) as well.
5. Compute the fail-safe N in its four definitions.
6. Run a cumulative meta-analysis, adding the trials from the most precise to the least precise, and in order of publication.
7. Compare the numbers across the three languages.

### R

{{code:show_funnel-asymmetry-magnesium.R}}

### Python

{{code:show_funnel-asymmetry-magnesium.py}}

### Julia

{{code:show_funnel-asymmetry-magnesium.jl}}

These snippets run on their own once the packages are installed. The scripts that produced the saved results
(`funnel-asymmetry-magnesium.R`, `.py`, `.jl`) run these snippets and write the numbers to a results file.

The fits are the same in the three languages, but the code around them is written in the manner of each language. R builds
the grid of options with `expand.grid` and `sapply`. Python loops over `itertools.product` and collects the rows in a pandas
`DataFrame`. Julia pushes rows into a `DataFrame` inside a double `for` loop and uses keyword shorthand (`regtest(re; model, predictor, ni)`).

## Results

### The two pooled estimates already disagree

{{table:Pooled log odds ratio}}

The equal-effects odds ratio is {{r:Pooled log odds ratio|Equal-effects: odds ratio|.2f}} ({{r:Pooled log odds ratio|Equal-effects: odds ratio CI lower|.2f}} to {{r:Pooled log odds ratio|Equal-effects: odds ratio CI upper|.2f}}): no effect. The random-effects odds ratio is
{{r:Pooled log odds ratio|Random-effects: odds ratio|.2f}} ({{r:Pooled log odds ratio|Random-effects: odds ratio CI lower|.2f}} to {{r:Pooled log odds ratio|Random-effects: odds ratio CI upper|.2f}}): the odds of death roughly halved. The equal-effects model weights by precision alone, so ISIS-4
decides the result. The random-effects model adds the same between-trial variance to every trial, which evens out the weights and lets the
fifteen smaller trials speak. A gap of this size between the two models is itself a sign of small-study effects.

### Regression tests: twelve versions

The statistic is a z value for `model = "rma"` and a t value with 14 degrees of freedom for `model = "lm"`. The limit
estimate is the intercept of the regression: the log odds ratio predicted for a trial with a standard error (or sampling
variance, or inverse sample size) of zero.

{{table:Regression tests}}

Three things stand out.

- **All twelve tests reject symmetry at the 5% level, but the p values span five orders of magnitude**, from {{r:Regression tests|rma, sqrtninv: p value|.1e}} (`rma`, `sqrtninv`) to {{r:Regression tests|rma, ni: p value|.3f}} (`rma`, `ni`).
  With fewer trials or a weaker pattern, the choice of predictor would decide whether the test is "significant".
- **The sign of the statistic depends on the predictor.** It is negative for `sei`, `vi`, `ninv` and `sqrtninv`, which grow as trials get smaller, and positive for
  `ni` and `sqrtni`, which grow as trials get larger. Both signs say the same thing: smaller trials show lower odds ratios.
- **The limit estimate is not robust.** With `sei` or `sqrtninv` it is close to zero in both models (odds ratios near 1, in line with ISIS-4).
  With `vi` or `ninv` in the mixed-effects model it is {{r:Regression tests|rma, vi: limit estimate|.2f}} and {{r:Regression tests|rma, ninv: limit estimate|.2f}} (odds ratios near 0.7). The assumed shape of the
  relation between effect and precision drives the extrapolation. No limit estimate is given for `ni` and `sqrtni`, because the intercept would describe a trial of size zero.

The last two rows of the table repeat the default test on the equal-effects fit. The statistic is larger in size than for the random-effects fit, because without a
between-trial variance all scatter is read as a relation with precision.

### Rank correlation test: no signal at all

{{table:Rank correlation test}}

Kendall's tau is {{r:Rank correlation test|Kendall tau|.2f}} with p = {{r:Rank correlation test|p value|.2f}}. This is not a contradiction of the regression tests but a property of the test: it
standardises each trial around the equal-effects estimate, and that estimate is ISIS-4 in all but name. Seen from there, almost every
trial lies on the same side, and the ranks of the standardised deviations carry little information about precision. The test has
no options to change this. With one dominant trial, do not read a non-significant rank test as evidence of symmetry.

### Trim and fill: side, estimator and model all matter

The number of trials that the method adds (`k0`) and the pooled odds ratio after adding them:

{{table:Trim and fill}}

- **Side.** Left to itself, `trimfill` picks the side from the sign of the regression test and chooses the right-hand side here, where the missing trials would show harm.
  Forcing `side = "left"` adds no trial in any of the four combinations, so the result equals the original fit. A wrong side does not produce an error, only a
  reassuring and empty answer.
- **Estimator.** For the random-effects fit, `L0` adds {{r:Trim and fill|RE, L0, right: k0|.0f}} trials and `R0` adds {{r:Trim and fill|RE, R0, right: k0|.0f}}. The adjusted odds ratio is
  {{r:Trim and fill|RE, L0, right: odds ratio|.2f}} ({{r:Trim and fill|RE, L0, right: odds ratio CI lower|.2f}} to {{r:Trim and fill|RE, L0, right: odds ratio CI upper|.2f}}) with `L0`, whose interval includes 1, and
  {{r:Trim and fill|RE, R0, right: odds ratio|.2f}} ({{r:Trim and fill|RE, R0, right: odds ratio CI lower|.2f}} to {{r:Trim and fill|RE, R0, right: odds ratio CI upper|.2f}}) with `R0`, whose interval does not. `R0` also gives a test of
  "no missing trials" (p = {{r:Trim and fill|RE, R0, right: p value for k0|.4f}} for the random-effects fit).
- **Model.** For the equal-effects fit the method adds more trials ({{r:Trim and fill|EE, L0, right: k0|.0f}} with `L0`, {{r:Trim and fill|EE, R0, right: k0|.0f}} with `R0`) and the estimate hardly moves
  ({{r:Trim and fill|EE, L0, left: odds ratio|.3f}} before, {{r:Trim and fill|EE, L0, right: odds ratio|.3f}} and {{r:Trim and fill|EE, R0, right: odds ratio|.3f}} after), because the added trials are small and ISIS-4 keeps its weight.
- **The third estimator.** `estimator = "Q0"` with `side = "right"` stops with an error for these data in R (a square root of a negative number inside the
  estimator), and the Python and Julia packages stop in the same place. With `side = "left"` it runs and adds no trial. The rows marked "stops with an error" record this.

None of the adjusted random-effects estimates comes close to the result of ISIS-4. Trim and fill assumes that the asymmetry comes from suppressed
trials on one side of a symmetric funnel; it shrinks the estimate but does not replace a large, well-run trial.

The funnel plot of the default call (random-effects fit, `L0`, right-hand side), with the filled-in trials as open circles:

R:

{{code:fig_funnel.R}}

![R: funnel plot after trim and fill](fig_funnel_r.png)

Python:

{{code:fig_funnel.py}}

![Python: funnel plot after trim and fill](fig_funnel_py.png)

Julia:

{{code:fig_funnel.jl}}

![Julia: funnel plot after trim and fill](fig_funnel_jl.png)

The R and Python figures come from each package's `funnel` function, with a legend added by base graphics and by matplotlib. The Julia figure is drawn with CairoMakie from the
numbers of the trim-and-fill fit (`tf.yi`, `tf.vi`, `tf.fill`); the reason is given under "Not yet available".

### Fail-safe N: four numbers that answer four questions

{{table:Fail-safe N}}

| Type | Question it answers | N |
|---|---|---|
| Rosenthal | How many trials with a z value of zero until the combined (unweighted) test is no longer significant? | {{r:Fail-safe N|Rosenthal: N|.0f}} |
| Orwin, target odds ratio 0.9 | How many null trials until the plain average of the log odds ratios reaches the target? | {{r:Fail-safe N|Orwin (target OR 0.9): N|.0f}} |
| Rosenberg | How many null trials of average precision until the equal-effects estimate is no longer significant? | {{r:Fail-safe N|Rosenberg: N|.0f}} |
| General | The same for the random-effects estimate | {{r:Fail-safe N|General: N|.0f}} |
| General, target odds ratio 0.9 | How many until the random-effects estimate reaches the target? | {{r:Fail-safe N|General (target OR 0.9): N|.0f}} |

The answers run from {{r:Fail-safe N|Rosenberg: N|.0f}} to {{r:Fail-safe N|Orwin (target OR 0.9): N|.0f}}. Rosenthal and Orwin ignore the size of the trials, so the fifteen small trials outvote ISIS-4 and the result
looks safe. Rosenberg weights by precision, the equal-effects estimate is not significant to begin with (p = {{r:Fail-safe N|Rosenberg: observed p value|.2f}}), and so
the number is zero. The general version sits in between. A fail-safe N without its type says very little.

### Cumulative meta-analysis: the order tells the story

Random-effects odds ratio after each added trial, most precise trial first:

{{table:Cumulative meta-analysis by precision}}

And in order of publication (year; trials of the same year in the order of the data set):

{{table:Cumulative meta-analysis by year}}

Sorted by precision, the pooled odds ratio starts at {{r:Cumulative meta-analysis by precision|after 1 trial: odds ratio|.2f}} with ISIS-4 alone and drifts down as the smaller trials are added, to
{{r:Cumulative meta-analysis by precision|after 16 trials: odds ratio|.2f}} with all sixteen. A drift in one direction as precision falls is the cumulative picture of a small-study effect.
Sorted by year, the estimate was {{r:Cumulative meta-analysis by year|after 13 trials: odds ratio|.2f}} after the thirteen trials up to 1991 and still {{r:Cumulative meta-analysis by year|after 15 trials: odds ratio|.2f}} just before ISIS-4;
adding ISIS-4 under a random-effects model moves it only to {{r:Cumulative meta-analysis by year|after 16 trials: odds ratio|.2f}}.

R:

{{code:fig_cumul.R}}

![R: cumulative forest plot by precision](fig_cumul_r.png)

Python:

{{code:fig_cumul.py}}

![Python: cumulative forest plot by precision](fig_cumul_py.png)

Julia:

{{code:fig_cumul.jl}}

![Julia: cumulative forest plot by precision](fig_cumul_jl.png)

## Compared with R

{{agreement}}

All of these methods are closed-form or use the same one-dimensional REML fit, so agreement to many digits is expected. The three rows "stops with an error" and the row
"side is right" are yes or no checks coded as 1 or 0; they agree because Python and Julia stop where R stops and pick the side that R picks.

## How to read it

- **Report the option with the result.** "Egger's test was significant" is incomplete: say which model and which predictor. The same holds for the trim-and-fill estimator and side and for the type of fail-safe N.
- **Pick the predictor for a reason.** For log odds ratios the standard error is tied to the effect size by construction, which can produce asymmetry on its own; predictors based on the sample size (`ninv`, `sqrtninv`) avoid that. The test of Peters and colleagues follows this idea; `model = "lm"` with `predictor = "ninv"` is the closest version here.
- **Do not trust the limit estimate as an adjusted effect** unless the conclusions are the same across predictors. Here they are not.
- **Check the side of trim and fill.** If `k0` is zero, look at the funnel plot before concluding that nothing is missing.
- **A dominant trial changes how every tool behaves.** The rank test loses its power, the equal-effects versions of trim and fill and fail-safe N barely react, and the random-effects versions react strongly. Fit both models and look at the gap.
- **Asymmetry is not proof of suppressed trials.** Small trials can differ from large ones in patients, dose, timing or quality. For magnesium, the usual reading is that the small trials overstated the benefit, and the tools on this page flag the pattern without explaining it.

## Not yet available

Each point below was tried in the three languages for this page.

- **Julia, `regtest` with sample-size predictors.** In R and Python, a fit made from the 2x2 counts keeps the trial sizes, and `regtest(re, predictor = "ni")` works as it is. In Julia the same call stops with "No sample size information available to use this predictor"; the sizes have to be passed with `ni = dat.n1i .+ dat.n2i`, as in the snippet. With `ni` passed, the Julia results equal those of R.
- **Julia, funnel plot of a trim-and-fill fit.** `funnel_trace(tf)` draws the plot, but the filled-in trials get the same solid symbol as the observed ones, so the two cannot be told apart. R and Python draw them as open circles. The Julia figure above is therefore drawn with CairoMakie.
- **Julia, cumulative forest plot.** `forest_cumul_trace(cum)` draws the plot with the right numbers, but labels the rows "Study 16", "+ Study 14" and so on in place of the labels given with `slab`. The Julia figure above is therefore drawn with CairoMakie. R and Python show the labels.
- **Python, `funnel(..., legend=True)`.** The plot is drawn, but the legend shows unformatted expression text. The Python figure above adds its legend with matplotlib. In R and Julia `legend = TRUE` gives a readable legend (in Julia without a separate entry for filled-in trials, see above).
- **`trimfill(estimator = "Q0", side = "right")`** fails for these data in all three languages, R included. This is a property of the estimator and the data, not a missing feature.

Everything else on this page (twelve regression tests, rank test, `L0` and `R0` on both sides, four types of fail-safe N, cumulative analysis in either order) runs in all three languages.

## Credit

Inspired by the worked analyses and plot pages of the metafor project wiki (https://www.metafor-project.org/doku.php/metafor); see the wiki for the R originals. This page has no single counterpart there. The code, the figures and the text were written for this project. The data are those in `dat.egger2001` of the metadat package.
