# Rare events: Mantel-Haenszel, Peto and exact models compared

## Description

When the outcome is rare, many trials in a meta-analysis have no event in one arm, and some have none in either arm. The
usual two-step analysis, which computes a log odds ratio and a variance per trial and then takes a weighted average, cannot
handle such trials as they are: the log odds ratio of a table with a zero cell is infinite. The standard repair is a
continuity correction, a small number added to the cells. The correction is arbitrary, and with sparse data the result depends on it.

Other methods avoid the per-trial log odds ratio altogether:

| Method | Function | Idea |
|---|---|---|
| Mantel-Haenszel | `rma.mh` | A ratio of sums over trials; a zero cell in one trial does no harm |
| Peto | `rma.peto` | Sum of observed minus expected events in the treated arm, divided by the sum of their variances |
| Unconditional logistic models | `rma.glmm`, `model = "UM.FS"` or `"UM.RS"` | Binomial likelihood for each arm; trial intercepts fixed (`FS`) or random (`RS`) |
| Conditional logistic models | `rma.glmm`, `model = "CM.EL"` or `"CM.AL"` | Likelihood of the treated-arm count given the trial total: exact (noncentral hypergeometric, `EL`) or a binomial approximation (`AL`) |

This page applies all of them to one well-known data set, `dat.nissen2007` in the metadat packages (the R package,
`metadat` for Python and `Metadat.jl` for Julia): the 42 trials of rosiglitazone analysed by Nissen and Wolski (2007, New
England Journal of Medicine, 356, 2457 to 2471). The outcomes are myocardial infarction and death from cardiovascular
causes. There are {{r:Data|Infarctions, rosiglitazone|.0f}} infarctions among {{r:Data|Patients, rosiglitazone|.0f}} patients on rosiglitazone and {{r:Data|Infarctions, comparator|.0f}} among {{r:Data|Patients, comparator|.0f}} patients in the comparator arms. Of the 42 trials, {{r:Data|Trials without an infarction in either arm|.0f}} have no
infarction at all and {{r:Data|Trials with a zero in one arm only|.0f}} have none in one arm, so only {{r:Data|Trials with a finite log odds ratio, no correction|.0f}} trials have a log odds ratio that exists without a correction.

Versions: R metafor 5.3-4, metafor for Python, Metafor for Julia. In R, `rma.glmm` uses the lme4 package for the
unconditional models; the Python and Julia packages have their own fitting engine.

## Steps

1. Load the data and build the 2x2 counts for myocardial infarction. Count the trials with zero cells.
2. Compute log odds ratios with `escalc` under four treatments of the zero cells (`add`, `to`, `drop00`) and pool each set with an inverse-variance model.
3. Fit the Mantel-Haenszel and Peto models from the counts. Fit the Mantel-Haenszel risk difference as well.
4. Fit four exact likelihood models with `rma.glmm`.
5. Repeat four of the methods for cardiovascular death.
6. Compare the numbers across the three languages.

### R

{{code:show_rare-events-nissen2007.R}}

### Python

{{code:show_rare-events-nissen2007.py}}

### Julia

{{code:show_rare-events-nissen2007.jl}}

These snippets run on their own once the packages are installed. The scripts that produced the saved results
(`rare-events-nissen2007.R`, `.py`, `.jl`) run these snippets and write the numbers to a results file.

Two remarks on the code.

- The data set has column names with a dot (`treat.infarction`). R reads them with `$`. Python renames them in one `rename` call and passes the four columns as keyword arguments. Julia uses `select` with `"old" => :new` pairs and splats a named tuple.
- In R, `CM.EL` for odds ratios takes the noncentral hypergeometric density from the BiasedUrn package by default. That package was not installed here, and without it the call stops with a request to install it. The R snippet therefore asks for the density that metafor computes itself (`control = list(dnchgcalc = "dnoncenhypergeom")`). This is the same model. Python and Julia need no such setting.

## Results

### The data

{{table:Data}}

### Inverse-variance pooling: four corrections, four answers

All fits are equal-effects models unless marked. "Trials used" shows what each choice does to the data.

{{table:Inverse-variance pooling}}

- With no correction (`add = 0`), only the {{r:Inverse-variance pooling|No correction: trials used|.0f}} trials with events in both arms can be used. The rest of the evidence is thrown away.
- The default adds 1/2 to all four cells of every trial with a zero cell. That includes the {{r:Data|Trials without an infarction in either arm|.0f}} trials with no infarction at all, which then enter with an "odds ratio" that reflects only the sizes of their arms. Setting them aside (`drop00 = TRUE`) moves the pooled odds ratio from {{r:Inverse-variance pooling|1/2 where a cell is zero: odds ratio|.3f}} to {{r:Inverse-variance pooling|1/2 where a cell is zero, no-event trials dropped: odds ratio|.3f}}.
- Adding 1/2 in every trial (`to = "all"`) gives {{r:Inverse-variance pooling|1/2 in every trial: odds ratio|.3f}}.
- The random-effects model estimates tau^2 as {{r:Inverse-variance pooling|Random-effects, no-event trials dropped: tau^2|.0f}} and so repeats the equal-effects result.

Across the corrections the odds ratio lies between {{r:Inverse-variance pooling|1/2 in every trial: odds ratio|.2f}} and {{r:Inverse-variance pooling|No correction: odds ratio|.2f}}, and no interval excludes 1 (p between {{r:Inverse-variance pooling|1/2 where a cell is zero, no-event trials dropped: p value|.2f}} and {{r:Inverse-variance pooling|1/2 in every trial: p value|.2f}}).

### Mantel-Haenszel and Peto

{{table:Mantel-Haenszel and Peto}}

The Mantel-Haenszel odds ratio is {{r:Mantel-Haenszel and Peto|Mantel-Haenszel: odds ratio|.2f}} ({{r:Mantel-Haenszel and Peto|Mantel-Haenszel: CI lower|.2f}} to {{r:Mantel-Haenszel and Peto|Mantel-Haenszel: CI upper|.2f}}) and the Peto odds ratio is {{r:Mantel-Haenszel and Peto|Peto: odds ratio|.2f}} ({{r:Mantel-Haenszel and Peto|Peto: CI lower|.2f}} to {{r:Mantel-Haenszel and Peto|Peto: CI upper|.2f}}, p = {{r:Mantel-Haenszel and Peto|Peto: p value|.2f}}). The Peto
result is the one reported in the original article. Both functions list 42 trials, but the trials without events add nothing to either sum: they are counted, not used.

For the risk difference this is different. A trial with no events in 500 patients per arm is good evidence that the difference in risk is small, and the
Mantel-Haenszel risk difference uses it. The pooled difference is {{r:Mantel-Haenszel and Peto|Risk difference (Mantel-Haenszel): estimate|.4f}} ({{r:Mantel-Haenszel and Peto|Risk difference (Mantel-Haenszel): CI lower|.4f}} to {{r:Mantel-Haenszel and Peto|Risk difference (Mantel-Haenszel): CI upper|.4f}}), about two additional infarctions per 1000 patients.

### Exact likelihood models

{{table:Exact likelihood models}}

`UM.FS`, `CM.AL` and `CM.EL` give odds ratios of {{r:Exact likelihood models|UM.FS: odds ratio|.2f}}, {{r:Exact likelihood models|CM.AL: odds ratio|.2f}} and {{r:Exact likelihood models|CM.EL, no heterogeneity: odds ratio|.2f}}, next to the Mantel-Haenszel and Peto values. All of them
estimate tau^2 as zero. `UM.RS` gives a lower value, {{r:Exact likelihood models|UM.RS: odds ratio|.2f}} ({{r:Exact likelihood models|UM.RS: CI lower|.2f}} to {{r:Exact likelihood models|UM.RS: CI upper|.2f}}). It is the only one of the four that does not remove the
baseline risk of each trial (by a separate intercept or by conditioning) but models the baseline risks as draws from a normal distribution, which lets comparisons between
trials enter the estimate. The log-likelihoods of different model types have different constants and cannot be compared with each other.

The `CM.EL` model is fitted here without heterogeneity (`method = "EE"`). The version with heterogeneity is discussed under "Compared with R", because the three
languages behave differently for it and because the estimate of tau^2 is zero in any case.

### All methods in one figure

Grey: inverse-variance pooling, which needs a continuity correction. Black: methods that work from the counts.

R:

{{code:fig_methods.R}}

![R: pooled odds ratio by method](fig_methods_r.png)

Python:

{{code:fig_methods.py}}

![Python: pooled odds ratio by method](fig_methods_py.png)

Julia:

{{code:fig_methods.jl}}

![Julia: pooled odds ratio by method](fig_methods_jl.png)

The three figures are drawn with the plotting tools of each language (base graphics, matplotlib, CairoMakie) from the fitted models.

### The second outcome: cardiovascular death

Deaths are rarer still: {{r:Data|Cardiovascular deaths, rosiglitazone|.0f}} against {{r:Data|Cardiovascular deaths, comparator|.0f}}, and {{r:Data|Trials without a cardiovascular death in either arm|.0f}} of the 42 trials have none in either arm.

{{table:Cardiovascular death}}

The gap between the approaches is wider here: {{r:Cardiovascular death|Inverse-variance, 1/2 where a cell is zero, no-event trials dropped: odds ratio|.2f}} for inverse-variance pooling with the default correction, against {{r:Cardiovascular death|Mantel-Haenszel: odds ratio|.2f}} (Mantel-Haenszel),
{{r:Cardiovascular death|Peto: odds ratio|.2f}} (Peto; {{r:Cardiovascular death|Peto: CI lower|.2f}} to {{r:Cardiovascular death|Peto: CI upper|.2f}}, as in the original article) and {{r:Cardiovascular death|CM.EL, no heterogeneity: odds ratio|.2f}} (`CM.EL`).

## Compared with R

{{agreement}}

What lies behind this:

- **Closed-form methods agree.** `escalc` with `add`, `to` and `drop00`, the inverse-variance fits, `rma.mh` (odds ratio and risk difference, with the Cochran-Mantel-Haenszel and Tarone statistics) and `rma.peto` agree with R to 1e-6 or better in Python and Julia.
- **`UM.FS`, `UM.RS` and `CM.AL` agree** with R to 1e-6 or better for these data, although Python and Julia do not use lme4.
- **`CM.EL` without heterogeneity: the estimate agrees to about 1e-6, the standard error does not agree as closely.** The standard error differs from R by {{dv:Python|Exact likelihood models|CM.EL, no heterogeneity: standard error}} (Python) and {{dv:Julia|Exact likelihood models|CM.EL, no heterogeneity: standard error}} (Julia) for infarction. For this model the answer can be worked out without numerical derivatives: the score is the sum of observed minus expected treated-arm counts under the noncentral hypergeometric distribution, and the information is the sum of its variances. `check_cmel_se.py` does this with numpy and scipy only:

{{exactcheck}}

  Python reproduces the analytic values. R and Julia find the estimate (R to about 7e-7, Julia to about 1e-13) and their standard errors differ from the analytic value by about 2e-5 (R) and 6e-5 (Julia). Both packages obtain the standard error from a numerically differentiated Hessian, which is a plausible source of such a difference, but I did not test that attribution. For R there is a second possible source: the fit here uses the non-default density setting described above, and the estimate itself is off by 7e-7, which could come from that density or from the optimizer tolerance. So the statement that R is slightly off is established only for R under this setting. The confidence limits and p values inherit these differences. None of them is visible at the precision at which results are reported.
- **`CM.EL` with heterogeneity behaves differently in each language.** The maximum likelihood estimate of tau^2 is zero, on the edge of the parameter space, and the optimizers react to that in different ways. `check_cmel_re.R`, `.py` and `.jl` try four optimizers each (`control = list(optimizer = "optim", optmethod = ...)`; in R always with the density setting described above):

{{optimizers}}

  The Julia error text names `nlminb` for the default optimizer; that is the message as the package produces it, shown unchanged. The rows "stops with an error" in the tables record the first two lines of this as 1 or 0, and they differ between languages for that reason. Where a fit is returned, the log odds ratio and its standard error equal those of the model without heterogeneity to about 4 decimals and tau^2 is zero for practical purposes. Two things do not line up, and I did not trace the cause of either: Python returns the same numbers whichever optimizer is requested, and the log-likelihood that Python reports for this fit ({{r:CM.EL with heterogeneity|First fit that runs: log-likelihood|.3f}} in R, see the table for Python) differs from R by about 13, while for the model without heterogeneity the three languages report the same log-likelihood. For these data, use `method = "EE"` with `CM.EL`, or `CM.AL`.

{{table:CM.EL with heterogeneity}}

## How to read it

- **The conclusion turns on the method.** Every method that works from the counts except `UM.RS` puts the odds ratio for infarction near 1.4 with an interval that just excludes 1; `UM.RS` gives 1.34 with an interval that includes 1 (see the exact likelihood section). Every inverse-variance analysis with a continuity correction puts it near 1.25 with an interval that includes 1. The data are the same.
- **Why the correction pulls toward 1.** Adding 1/2 to a trial with 0 against 2 events turns an unbounded odds ratio into a moderate one, and the many trials with a zero cell are exactly the ones that get changed. Many of these trials also have arms of unequal size, in which case a fixed correction is known to distort the per-trial odds ratio further.
- **Trials without events.** They carry no information about an odds ratio and are ignored by the Mantel-Haenszel, Peto and likelihood methods. Inverse-variance pooling with the default settings includes them, with made-up values; use `drop00 = TRUE` if you pool this way at all. They do carry information about a risk difference.
- **Peto's method** is accurate when effects are small, events are rare and the arms are of similar size. For infarction it agrees with the exact conditional model to the second decimal ({{r:Mantel-Haenszel and Peto|Peto: odds ratio|.3f}} against {{r:Exact likelihood models|CM.EL, no heterogeneity: odds ratio|.3f}}); for cardiovascular death the two differ a little more ({{r:Cardiovascular death|Peto: odds ratio|.3f}} against {{r:Cardiovascular death|CM.EL, no heterogeneity: odds ratio|.3f}}).
- **`CM.AL` is a cheap stand-in for `CM.EL`** when events are rare: {{r:Exact likelihood models|CM.AL: odds ratio|.3f}} against {{r:Exact likelihood models|CM.EL, no heterogeneity: odds ratio|.3f}} here, and it runs without numerical integration.
- **Zero heterogeneity is an estimate, not a finding.** With counts this small there is little information about tau^2; an estimate of zero does not show that the trials are alike.
- **Borderline results stay borderline.** The p values of the count-based methods other than `UM.RS` (p = {{r:Exact likelihood models|UM.RS: p value|.3f}}) sit near 0.03 for infarction and near 0.06 for cardiovascular death. The choice among them does not change that picture; the choice between them and a corrected inverse-variance analysis does.

## Not yet available

Each point below was tried in the three languages for this page.

- **Julia, `CM.EL` with heterogeneity for these data.** The fit stops with a convergence error under all four optimizers tried, where R succeeds with Nelder-Mead and BFGS (table above). `CM.EL` with `method = "EE"` works in Julia, as do `UM.FS`, `UM.RS` and `CM.AL`.
- **Python, `CM.EL` with heterogeneity for these data.** The fit runs, but the `optimizer` and `optmethod` settings have no visible effect and the reported log-likelihood does not match R (see above). The estimate and its standard error are sound (they equal the analytic values of the model without heterogeneity).
- **Julia and R, standard error of `CM.EL`.** Differs from the analytic value by 2e-5 (R, with the non-default density setting) and 6e-5 (Julia); the cause was not tested, and a numerical Hessian is one candidate. Python is accurate to machine precision for the model without heterogeneity.
- **R, `CM.EL` for odds ratios without BiasedUrn.** Needs `control = list(dnchgcalc = "dnoncenhypergeom")`; the default call stops and asks for the package. Not an issue in Python or Julia.
- **Python and Julia, the engine behind `rma.glmm`.** lme4 is not used. For these data this made no difference to `UM.FS` and `UM.RS` at the 1e-6 level; for other data it can (see the page on Stijnen et al., 2010).

Everything else on this page (`escalc` with `add`, `to`, `drop00`; `rma`; `rma.mh` for odds ratios and risk differences; `rma.peto`; `rma.glmm` with `UM.FS`, `UM.RS`, `CM.AL` and `CM.EL` without heterogeneity; `predict` with a back-transformation) runs in all three languages.

## Credit

Inspired by the Stijnen et al. (2010) page (https://www.metafor-project.org/doku.php/analyses:stijnen2010) and the Yusuf et al. (1985) page (https://www.metafor-project.org/doku.php/analyses:yusuf1985) of the metafor project wiki; see the originals for the R version. This page has no direct counterpart there. The code, the figures and the text were written for this project. The data are those of Nissen and Wolski (2007), as provided in `dat.nissen2007` of the metadat package.
