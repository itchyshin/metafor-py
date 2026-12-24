# Datasets: the metadat data in Python

The data sets come from the R package [metadat](https://wviechtb.github.io/metadat/); each one has a page there (linked in the table below).

Checked against R <code>metafor</code> 5.3-4: 27 values, largest difference 2.9e-11. [Details](r-check/datasets.md)

## Description

The Python package ships 110 of the 114 datasets of the metadat collection and reads them with `load_dataset`, under the names that collection uses. The four that are not shipped are `dat.crede2010`, `dat.hannum2020`, `dat.landenberger2005` and `dat.lopez2019` (their source rights are doubtful). The counts, tables and figures further down describe all 114 datasets of the R collection; they were made with a separate Python data package named metadat, which is not part of <code>metafor</code> for Python and is not described on this site.

## Loading a dataset

|  | Python |
|---|---|
| One dataset | `mf.load_dataset("dat.bcg")` |
| What you get | a pandas DataFrame (a dict for the datasets that hold several objects) |
| All names | `mf.list_datasets()` (a list of the 110 shipped names) |
| Help text | `mf.dataset_info("dat.bcg")` |
| Missing value | `NaN` in numeric columns, `None` in text columns |
| Categorical column (R factor) | pandas `Categorical`, with the levels in R's order |

These rows were checked by running the calls. Python accepts `"dat.bcg"`, `"dat_bcg"` and the short name `"bcg"`.

## Code

1. List the dataset names and count them.
2. Describe every dataset with one small function: number of objects, rows, columns, missing values, and the sum of all numbers in it. The sum is a simple fingerprint: if a single value differed between languages, the sums would differ.
3. Draw a forest plot for `dat.bcg` after computing log risk ratios.
4. Draw a funnel plot for `dat.konstantopoulos2011`, which already holds effect sizes and variances.
5. For `dat.senn2013`, pair each active treatment arm with the placebo arm of the same trial, compute mean differences, and draw them without a pooled estimate.

```python
# The metadat datasets: count them, describe each one, and draw three summary figures
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import metadat
import metafor as mf
from metafor.plot_render import render

# 1. Names of all datasets in the metadat package
nms = list(metadat.datasets())        # a dict {name: title}
print(len(nms))

# 2. One line per dataset: kind of object, rows, columns, missing values, and the sum of all numbers (a simple fingerprint)
def describe_part(x):
    if isinstance(x, pd.DataFrame):
        num = x.select_dtypes("number")
        return dict(rows=x.shape[0], cols=x.shape[1], missing=int(x.isna().sum().sum()), total=float(np.nansum(num.to_numpy(float))), trees=0)
    if isinstance(x, np.ndarray):     # a plain numeric vector
        return dict(rows=x.size, cols=1, missing=int(np.isnan(x).sum()), total=float(np.nansum(x)), trees=0)
    return dict(rows=0, cols=0, missing=0, total=0.0, trees=1)   # a phylogenetic tree (Newick text)

def describe_dataset(name):
    x = metadat.load(name, as_frame=True)
    parts = [x] if isinstance(x, pd.DataFrame) else list(x.values())
    out = pd.DataFrame([describe_part(p) for p in parts]).sum()
    return {"name": name, "parts": len(parts), **out}

overview = pd.DataFrame([describe_dataset(n) for n in nms]).astype({c: int for c in ["rows", "cols", "missing", "trees"]})
print(overview.head(6))
print(overview[overview["parts"] > 1])   # the four datasets that are dicts of several objects
print(overview[["parts", "rows", "cols", "missing", "trees"]].sum())

# 3. Figure 1, dat.bcg: 2x2 counts to log risk ratios, random-effects model, forest plot
bcg = mf.escalc(measure="RR", ai="tpos", bi="tneg", ci="cpos", di="cneg", data=metadat.load("dat.bcg", as_frame=True)).to_pandas()
res_bcg = mf.rma(bcg["yi"], bcg["vi"], slab=(bcg["author"] + " " + bcg["year"].astype(str)).tolist())
r = mf.forest(res_bcg, atransf=np.exp, at=np.log([0.05, 0.25, 1, 4]), header=["Trial", "Risk ratio [95% CI]"],
              xlab="Risk ratio (log scale)", cex=0.85, draw=False)
fig, ax = render(r["trace"], figsize=(8, 5.5))
fig.savefig("bcg_forest_Python.png", dpi=150)
plt.close(fig)

# 4. Figure 2, dat.konstantopoulos2011: 56 ready-made effect sizes (standardized mean differences), funnel plot
kon = metadat.load("dat.konstantopoulos2011", as_frame=True)
res_kon = mf.rma(kon["yi"], kon["vi"])
f = mf.funnel(res_kon, xlab="Standardized mean difference", draw=False)
fig, ax = render(f["trace"], figsize=(7, 6))
fig.savefig("konstantopoulos_funnel_Python.png", dpi=150)
plt.close(fig)

# 5. Figure 3, dat.senn2013: one row per treatment arm; pair every active arm with the placebo arm of its trial
senn = metadat.load("dat.senn2013", as_frame=True)
pairs = (senn.query("treatment != 'placebo'")
             .merge(senn.query("treatment == 'placebo'"), on="study", suffixes=("_t", "_p"))
             .sort_values(["treatment_t", "study"], ignore_index=True))
es = mf.escalc(measure="MD", m1i="mi_t", sd1i="sdi_t", n1i="ni_t", m2i="mi_p", sd2i="sdi_p", n2i="ni_p", data=pairs)
pairs = pairs.assign(yi=np.asarray(es["yi"]), vi=np.asarray(es["vi"]))
print(len(pairs))
r = mf.forest(pairs["yi"].to_numpy(), pairs["vi"].to_numpy(), slab=pairs["study"].tolist(), ilab=pairs["treatment_t"].tolist(),
              ilab_xpos=-3.6, ilab_pos=4, xlim=(-6.5, 3), header=["Trial", "Mean difference [95% CI]"],
              xlab="Difference in HbA1c from placebo (percentage points)", cex=0.8, draw=False)
fig, ax = render(r["trace"], figsize=(8, 6))
fig.savefig("senn_forest_Python.png", dpi=150)
plt.close(fig)
```

## Results

### How many datasets, and do the collections differ?

| Totals over all datasets | Python |
|---|---|
| Number of datasets in the metadat collection (110 of them ship with <code>metafor</code> for Python) | 114 |
| Number of objects (a list counts once per component) | 131 |
| Rows, all tables added up | 10941 |
| Columns, all tables added up | 1337 |
| Missing values | 8778 |
| Phylogenetic trees | 5 |

What does differ is how the data are stored and offered:

|  | Python |
|---|---|
| Dataset names in the metadat collection | 114 |
| Storage | 126 CSV files and 5 tree files, plus 1 description file |
| Datasets offered by the loader inside <code>metafor</code> (`load_dataset`) | 110 |

| Dataset | Objects | of which trees | Rows | Columns |
|---|---|---|---|---|
| `dat.lim2014` | 8 | 4 | 1229 | 34 |
| `dat.maire2019` | 2 | 0 | 70 | 45 |
| `dat.metap` | 9 | 0 | 155 | 30 |
| `dat.moura2021` | 2 | 1 | 1828 | 15 |

- The loader inside the Python <code>metafor</code> package (`load_dataset`) lists 110 datasets, four fewer than the separate data package mentioned at the top of this page. It refuses `dat.crede2010`, `dat.hannum2020`, `dat.landenberger2005`, `dat.lopez2019` with an error message that says the dataset is not bundled. We ran the call for each of the four to confirm this. The same four datasets load from that separate data package, and they are included in every count on this page.

### All datasets

For the four list datasets, rows and columns are added over their objects. Titles and topic keywords are quoted from the help pages of the metadat package (GPL, version 2 or later).

| Dataset | Title (from the metadat help page) | Topics | Objects | Rows | Columns | Missing values |
|---|---|---|---|---|---|---|
| [`dat.aloe2013`](https://wviechtb.github.io/metadat/reference/dat.aloe2013.html) | Studies on the Association Between Supervision Quality and Various Outcomes in Social, Mental Health, and Child Welfare Workers | social work, (semi-)partial correlations, meta-regression | 1 | 5 | 5 | 0 |
| [`dat.anand1999`](https://wviechtb.github.io/metadat/reference/dat.anand1999.html) | Studies on the Effectiveness of Oral Anticoagulants in Patients with Coronary Artery Disease | medicine, cardiology, odds ratios, Mantel-Haenszel method | 1 | 34 | 9 | 0 |
| [`dat.anker2025`](https://wviechtb.github.io/metadat/reference/dat.anker2025.html) | Cardiology Example Data with Subgroup and Interaction Effects | medicine, cardiology, incidence rates | 1 | 6 | 23 | 0 |
| [`dat.assink2016`](https://wviechtb.github.io/metadat/reference/dat.assink2016.html) | Studies on the Association between Recidivism and Mental Health | psychology, criminology, standardized mean differences, multilevel models, cluster-robust inference | 1 | 100 | 8 | 0 |
| [`dat.axfors2021`](https://wviechtb.github.io/metadat/reference/dat.axfors2021.html) | Mortality Outcomes with Hydroxychloroquine and Chloroquine in COVID-19 from an International Collaborative Meta-Analysis of Randomized Trials | medicine, covid-19, odds ratios | 1 | 33 | 13 | 0 |
| [`dat.bakdash2021`](https://wviechtb.github.io/metadat/reference/dat.bakdash2021.html) | Dataset on Situation Awareness and Task Performance Associations | psychology, human factors, engineering, correlation coefficients, multilevel models, multivariate models, cluster-robust inference | 1 | 678 | 12 | 660 |
| [`dat.baker2009`](https://wviechtb.github.io/metadat/reference/dat.baker2009.html) | Studies on Pharmacologic Treatments for Chronic Obstructive Pulmonary Disease | medicine, pulmonology, odds ratios, network meta-analysis, component network meta-analysis | 1 | 94 | 6 | 0 |
| [`dat.bangertdrowns2004`](https://wviechtb.github.io/metadat/reference/dat.bangertdrowns2004.html) | Studies on the Effectiveness of Writing-to-Learn Interventions | education, standardized mean differences, meta-regression | 1 | 48 | 16 | 35 |
| [`dat.bartos2023`](https://wviechtb.github.io/metadat/reference/dat.bartos2023.html) | Results of 350,757 Coin Flips to Examine Same-Side Bias | physics, human factors, proportions, multivariate models | 1 | 48 | 7 | 0 |
| [`dat.baskerville2012`](https://wviechtb.github.io/metadat/reference/dat.baskerville2012.html) | Studies on the Effectiveness of Practice Facilitation Interventions | medicine, primary care, standardized mean differences, publication bias, meta-regression | 1 | 23 | 18 | 3 |
| [`dat.bassler2004`](https://wviechtb.github.io/metadat/reference/dat.bassler2004.html) | Studies on Ketotifen Alone or as Additional Medication for Long-Term Control of Asthma and Wheeze in Children | risk ratios, medicine, subgroup analysis | 1 | 10 | 6 | 0 |
| [`dat.bauer2002`](https://wviechtb.github.io/metadat/reference/dat.bauer2002.html) | Studies on OM-89 (Uro-Vaxom) in Urinary Tract Infections | medicine, common-language effect sizes, proportions | 1 | 5 | 10 | 1 |
| [`dat.bcg`](https://wviechtb.github.io/metadat/reference/dat.bcg.html) | Studies on the Effectiveness of the BCG Vaccine Against Tuberculosis | medicine, risk ratios, meta-regression | 1 | 13 | 9 | 0 |
| [`dat.begg1989`](https://wviechtb.github.io/metadat/reference/dat.begg1989.html) | Studies on Bone-Marrow Transplantation versus Chemotherapy for the Treatment of Leukemia | medicine, oncology, single-arm studies, multilevel models | 1 | 20 | 6 | 0 |
| [`dat.berkey1998`](https://wviechtb.github.io/metadat/reference/dat.berkey1998.html) | Studies on Treatments for Periodontal Disease | medicine, dentistry, raw mean differences, multivariate models | 1 | 10 | 9 | 0 |
| [`dat.berkey1998r`](https://wviechtb.github.io/metadat/reference/dat.berkey1998r.html) | Studies on Treatments for Periodontal Disease | medicine, dentistry, raw mean differences, multivariate models | 1 | 10 | 9 | 0 |
| [`dat.besson2016`](https://wviechtb.github.io/metadat/reference/dat.besson2016.html) | Dataset on How Maternal Diet Impacts Copying Styles in Rodents | ecology, evolution, standardized mean differences | 1 | 473 | 67 | 2984 |
| [`dat.bonett2010`](https://wviechtb.github.io/metadat/reference/dat.bonett2010.html) | Studies on the Reliability of the CES-D Scale | psychology, Cronbach's alpha, reliability generalization, meta-regression | 1 | 9 | 6 | 0 |
| [`dat.bornmann2007`](https://wviechtb.github.io/metadat/reference/dat.bornmann2007.html) | Studies on Gender Differences in Grant and Fellowship Awards | sociology, odds ratios, multilevel models | 1 | 66 | 13 | 8 |
| [`dat.bourassa1996`](https://wviechtb.github.io/metadat/reference/dat.bourassa1996.html) | Studies on the Association between Handedness and Eye-Dominance | psychology, odds ratios, multilevel models | 1 | 96 | 14 | 3 |
| [`dat.cannon2006`](https://wviechtb.github.io/metadat/reference/dat.cannon2006.html) | Studies on the Effectiveness of Intensive Versus Moderate Statin Therapy for Preventing Coronary Death or Myocardial Infarction | medicine, cardiology, odds ratios, Mantel-Haenszel method | 1 | 4 | 16 | 0 |
| [`dat.chiarito2020`](https://wviechtb.github.io/metadat/reference/dat.chiarito2020.html) | Studies Investigating the Efficacy of P2Y12-Inhibitors in Atherosclerosis | medicine, cardiology, odds ratios, risk-of-bias | 1 | 9 | 29 | 12 |
| [`dat.cohen1981`](https://wviechtb.github.io/metadat/reference/dat.cohen1981.html) | Studies on the Relationship between Course Instructor Ratings and Student Achievement | education, correlation coefficients | 1 | 20 | 5 | 0 |
| [`dat.colditz1994`](https://wviechtb.github.io/metadat/reference/dat.colditz1994.html) | Studies on the Effectiveness of the BCG Vaccine Against Tuberculosis | medicine, risk ratios, meta-regression | 1 | 13 | 9 | 0 |
| [`dat.collins1985a`](https://wviechtb.github.io/metadat/reference/dat.collins1985a.html) | Studies on the Treatment of Upper Gastrointestinal Bleeding by a Histamine H2 Antagonist | medicine, odds ratios, Peto's method, generalized linear models | 1 | 27 | 14 | 21 |
| [`dat.collins1985b`](https://wviechtb.github.io/metadat/reference/dat.collins1985b.html) | Studies on the Effects of Diuretics in Pregnancy | medicine, obstetrics, odds ratios, Peto's method | 1 | 9 | 16 | 4 |
| [`dat.craft2003`](https://wviechtb.github.io/metadat/reference/dat.craft2003.html) | Studies on the Relationship between the Competitive State Anxiety Inventory-2 and Sport Performance | psychology, correlation coefficients, multivariate models | 1 | 60 | 6 | 6 |
| [`dat.crede2010`](https://wviechtb.github.io/metadat/reference/dat.crede2010.html) | Studies on the Relationship between Class Attendance and Grades in College Students | education, correlation coefficients, multilevel models | 1 | 97 | 8 | 30 |
| [`dat.crisafulli2020`](https://wviechtb.github.io/metadat/reference/dat.crisafulli2020.html) | Duchenne Muscular Dystrophy (DMD) Prevalence Data | medicine, epidemiology, proportions | 1 | 26 | 7 | 2 |
| [`dat.curtin2002`](https://wviechtb.github.io/metadat/reference/dat.curtin2002.html) | Studies on Potassium Supplementation to Reduce Diastolic Blood Pressure | raw mean differences | 1 | 21 | 6 | 0 |
| [`dat.curtis1998`](https://wviechtb.github.io/metadat/reference/dat.curtis1998.html) | Studies on the Effects of Elevated CO2 Levels on Woody Plant Mass | ecology, ratios of means | 1 | 102 | 20 | 0 |
| [`dat.dagostino1998`](https://wviechtb.github.io/metadat/reference/dat.dagostino1998.html) | Studies on the Effectiveness of Antihistamines in Reducing Symptoms of the Common Cold | medicine, standardized mean differences, odds ratios, multivariate models | 1 | 72 | 16 | 236 |
| [`dat.damico2009`](https://wviechtb.github.io/metadat/reference/dat.damico2009.html) | Studies on Topical plus Systemic Antibiotics to Prevent Respiratory Tract Infections | medicine, pulmonology, odds ratios | 1 | 16 | 8 | 0 |
| [`dat.debruin2009`](https://wviechtb.github.io/metadat/reference/dat.debruin2009.html) | Studies on Standard Care Quality and HAART-Adherence | psychology, medicine, proportions, single-arm studies, meta-regression | 1 | 13 | 10 | 0 |
| [`dat.demir2022`](https://wviechtb.github.io/metadat/reference/dat.demir2022.html) | Studies on the Reliability of the MIBS Scale | psychology, Cronbach's alpha, reliability generalization | 1 | 33 | 10 | 0 |
| [`dat.dogliotti2014`](https://wviechtb.github.io/metadat/reference/dat.dogliotti2014.html) | Studies on Antithrombotic Treatments to Prevent Strokes | medicine, odds ratios, network meta-analysis, Mantel-Haenszel method | 1 | 44 | 5 | 0 |
| [`dat.dong2013`](https://wviechtb.github.io/metadat/reference/dat.dong2013.html) | Studies on Safety of Inhaled Medications for Chronic Obstructive Pulmonary Disease | medicine, odds ratios, network meta-analysis, Mantel-Haenszel method | 1 | 99 | 4 | 0 |
| [`dat.dorn2007`](https://wviechtb.github.io/metadat/reference/dat.dorn2007.html) | Studies on Complementary and Alternative Medicine for Irritable Bowel Syndrome | medicine, alternative medicine, risk ratios | 1 | 19 | 12 | 7 |
| [`dat.dumouchel1994`](https://wviechtb.github.io/metadat/reference/dat.dumouchel1994.html) | Nitrogen dioxide data set | medicine, pulmonology, odds ratios, meta-regression | 1 | 9 | 7 | 0 |
| [`dat.egger2001`](https://wviechtb.github.io/metadat/reference/dat.egger2001.html) | Studies on the Effectiveness of Intravenous Magnesium in Acute Myocardial Infarction | medicine, cardiology, Peto's method, publication bias | 1 | 16 | 7 | 0 |
| [`dat.feng2019`](https://wviechtb.github.io/metadat/reference/dat.feng2019.html) | Studies on the Prevalence of Depression After Myocardial Infarction | psychology, cardiology, prevalence | 1 | 19 | 13 | 21 |
| [`dat.fine1993`](https://wviechtb.github.io/metadat/reference/dat.fine1993.html) | Studies on Radiation Therapy with or without Adjuvant Chemotherapy in Patients with Malignant Gliomas | medicine, oncology, odds ratios, longitudinal models | 1 | 17 | 11 | 4 |
| [`dat.franchini2012`](https://wviechtb.github.io/metadat/reference/dat.franchini2012.html) | Studies on Dopamine Agonists to Reduce Off-Time in Patients with Advanced Parkinson Disease | medicine, raw mean differences, network meta-analysis | 1 | 7 | 13 | 24 |
| [`dat.frank2008`](https://wviechtb.github.io/metadat/reference/dat.frank2008.html) | Studies on the Association Between the CASP8 -652 6N del Promoter Polymorphism and Breast Cancer Risk | medicine, oncology, genetics, odds ratios | 1 | 4 | 7 | 0 |
| [`dat.furukawa2003`](https://wviechtb.github.io/metadat/reference/dat.furukawa2003.html) | Studies on Low Dosage Tricyclic Antidepressants for the Treatment of Depression | psychology, psychiatry, standardized mean differences | 1 | 17 | 8 | 0 |
| [`dat.gibson2002`](https://wviechtb.github.io/metadat/reference/dat.gibson2002.html) | Studies on the Effectiveness of Self-Management Education and Regular Medical Review for Adults with Asthma | medicine, primary care, risk ratios, standardized mean differences | 1 | 15 | 13 | 40 |
| [`dat.graves2010`](https://wviechtb.github.io/metadat/reference/dat.graves2010.html) | Studies on the Effectiveness of Injected Cholera Vaccines | medicine, risk ratios, Mantel-Haenszel method | 1 | 17 | 5 | 0 |
| [`dat.greb2008`](https://wviechtb.github.io/metadat/reference/dat.greb2008.html) | Trials on High-Dose Chemotherapy with Autologous Stem Cell Transplantation in Aggressive Non-Hodgkin Lymphoma | medicine, oncology, risk ratios | 1 | 14 | 5 | 0 |
| [`dat.greenland1992`](https://wviechtb.github.io/metadat/reference/dat.greenland1992.html) | Case-Control Studies on the Impact of Alcohol Consumption on Breast Cancer Risk | epidemiology, risk ratios | 1 | 16 | 4 | 0 |
| [`dat.gurusamy2011`](https://wviechtb.github.io/metadat/reference/dat.gurusamy2011.html) | Studies on Interventions to Reduce Mortality after Liver Transplantation | medicine, odds ratios, network meta-analysis, Mantel-Haenszel method | 1 | 29 | 4 | 0 |
| [`dat.hackshaw1998`](https://wviechtb.github.io/metadat/reference/dat.hackshaw1998.html) | Studies on the Risk of Lung Cancer in Women Exposed to Environmental Tobacco Smoke | medicine, oncology, epidemiology, smoking, odds ratios | 1 | 37 | 11 | 0 |
| [`dat.hahn2001`](https://wviechtb.github.io/metadat/reference/dat.hahn2001.html) | Studies on the Effectiveness of Different Rehydration Solutions for the Prevention of Unscheduled Intravenous Infusion in Children with Diarrhoea | medicine, odds ratios, Mantel-Haenszel method | 1 | 12 | 5 | 0 |
| [`dat.hannum2020`](https://wviechtb.github.io/metadat/reference/dat.hannum2020.html) | Studies Comparing Objective and Subjective Olfactory Loss in COVID-19 Patients | medicine, covid-19, proportions | 1 | 35 | 11 | 3 |
| [`dat.hart1999`](https://wviechtb.github.io/metadat/reference/dat.hart1999.html) | Studies on the Effectiveness of Warfarin for Preventing Strokes | medicine, cardiology, incidence rates | 1 | 6 | 12 | 0 |
| [`dat.hartmannboyce2018`](https://wviechtb.github.io/metadat/reference/dat.hartmannboyce2018.html) | Studies on the Effectiveness of Nicotine Replacement Therapy for Smoking Cessation | medicine, smoking, risk ratios, Mantel-Haenszel method | 1 | 136 | 6 | 0 |
| [`dat.hasselblad1998`](https://wviechtb.github.io/metadat/reference/dat.hasselblad1998.html) | Studies on the Effectiveness of Counseling for Smoking Cessation | medicine, psychology, smoking, odds ratios, network meta-analysis | 1 | 50 | 7 | 0 |
| [`dat.higgins2008`](https://wviechtb.github.io/metadat/reference/dat.higgins2008.html) | Trials on Haloperidol in Schizophrenia | psychiatry, odds ratios, missing data | 1 | 17 | 7 | 0 |
| [`dat.hine1989`](https://wviechtb.github.io/metadat/reference/dat.hine1989.html) | Studies on Prophylactic Use of Lidocaine After a Heart Attack | medicine, cardiology, risk differences | 1 | 6 | 6 | 0 |
| [`dat.huber2000`](https://wviechtb.github.io/metadat/reference/dat.huber2000.html) | Individual Participant Data (IPD) from Five Studies on Uro-Vaxom in Urinary Tract Infections | medicine, proportions, individual participant data) | 1 | 601 | 3 | 0 |
| [`dat.ishak2007`](https://wviechtb.github.io/metadat/reference/dat.ishak2007.html) | Studies on Deep-Brain Stimulation in Patients with Parkinson's disease | medicine, raw mean differences, longitudinal models | 1 | 46 | 11 | 204 |
| [`dat.kalaian1996`](https://wviechtb.github.io/metadat/reference/dat.kalaian1996.html) | Studies on the Effectiveness of Coaching for the SAT | education, standardized mean differences, multivariate models, meta-regression | 1 | 67 | 12 | 2 |
| [`dat.karner2014`](https://wviechtb.github.io/metadat/reference/dat.karner2014.html) | Studies on Tiotropium in Patients with COPD | medicine, pulmonology, odds ratios, raw mean differences, meta-regression, risk-of-bias | 1 | 22 | 33 | 45 |
| [`dat.kearon1998`](https://wviechtb.github.io/metadat/reference/dat.kearon1998.html) | Studies on the Accuracy of Venous Ultrasonography for the Diagnosis of Deep Venous Thrombosis | medicine, odds ratios, diagnostic accuracy studies, multivariate models, publication bias | 1 | 34 | 8 | 12 |
| [`dat.knapp2017`](https://wviechtb.github.io/metadat/reference/dat.knapp2017.html) | Studies on Differences in Planning Performance in Schizophrenia Patients versus Healthy Controls | psychology, standardized mean differences, multilevel models, multivariate models, cluster-robust inference, meta-regression | 1 | 66 | 14 | 77 |
| [`dat.konstantopoulos2011`](https://wviechtb.github.io/metadat/reference/dat.konstantopoulos2011.html) | Studies on the Effects of Modified School Calendars on Student Achievement | education, standardized mean differences, multilevel models | 1 | 56 | 6 | 0 |
| [`dat.landenberger2005`](https://wviechtb.github.io/metadat/reference/dat.landenberger2005.html) | Studies on the Effectiveness of CBT for Reducing Recidivism | psychology, criminology, odds ratios, meta-regression | 1 | 58 | 32 | 41 |
| [`dat.laopaiboon2015`](https://wviechtb.github.io/metadat/reference/dat.laopaiboon2015.html) | Studies on the Effectiveness of Azithromycin for Treating Lower Respiratory Tract Infections | medicine, pulmonology, risk ratios | 1 | 15 | 11 | 0 |
| [`dat.lau1992`](https://wviechtb.github.io/metadat/reference/dat.lau1992.html) | Studies on Intravenous Streptokinase for Acute Myocardial Infarction | medicine, cardiology, odds ratios, cumulative meta-analysis | 1 | 33 | 6 | 0 |
| [`dat.lee2004`](https://wviechtb.github.io/metadat/reference/dat.lee2004.html) | Studies on Acupoint P6 Stimulation for Preventing Nausea | medicine, alternative medicine, risk ratios | 1 | 16 | 7 | 0 |
| [`dat.lehmann2018`](https://wviechtb.github.io/metadat/reference/dat.lehmann2018.html) | The Effect of Red on Perceived Attractiveness | psychology, attraction, standardized mean differences | 1 | 81 | 49 | 389 |
| [`dat.li2007`](https://wviechtb.github.io/metadat/reference/dat.li2007.html) | Studies on the Effectiveness of Intravenous Magnesium in Acute Myocardial Infarction | medicine, cardiology, odds ratios, publication bias | 1 | 22 | 7 | 0 |
| [`dat.lim2014`](https://wviechtb.github.io/metadat/reference/dat.lim2014.html) | Studies on the Association Between Maternal Size, Offspring Size, and Number of Offsprings | ecology, evolution, correlation coefficients, multilevel models, phylogeny | 8 | 1229 | 34 | 6 |
| [`dat.linde2005`](https://wviechtb.github.io/metadat/reference/dat.linde2005.html) | Studies on the Effectiveness of St. John's Wort for Treating Depression | medicine, psychiatry, risk ratios | 1 | 26 | 17 | 22 |
| [`dat.linde2015`](https://wviechtb.github.io/metadat/reference/dat.linde2015.html) | Studies on Classes of Antidepressants for the Primary Care Setting | medicine, psychiatry, odds ratios, network meta-analysis | 1 | 66 | 24 | 478 |
| [`dat.linde2016`](https://wviechtb.github.io/metadat/reference/dat.linde2016.html) | Studies on Antidepressants for the Primary Care Setting | medicine, psychology, psychiatry, odds ratios, network meta-analysis, component network meta-analysis | 1 | 201 | 7 | 0 |
| [`dat.lloyd2010`](https://wviechtb.github.io/metadat/reference/dat.lloyd2010.html) | Studies on Anti-TNF-alpha Inhibitors in Rheumatoid Arthritis | medicine, rheumatology, raw mean differences | 1 | 16 | 9 | 33 |
| [`dat.lopez2019`](https://wviechtb.github.io/metadat/reference/dat.lopez2019.html) | Studies on the Effectiveness of CBT for Depression | psychiatry, standardized mean changes, network meta-analysis | 1 | 172 | 23 | 255 |
| [`dat.maire2019`](https://wviechtb.github.io/metadat/reference/dat.maire2019.html) | Studies on Temporal Trends in Fish Community Structures in French Rivers | ecology, climate change, spatial correlation | 2 | 70 | 45 | 0 |
| [`dat.mccurdy2020`](https://wviechtb.github.io/metadat/reference/dat.mccurdy2020.html) | Studies on the Generation Effect | psychology, memory, proportions, raw means, multilevel models, cluster-robust inference | 1 | 1653 | 26 | 2869 |
| [`dat.mcdaniel1994`](https://wviechtb.github.io/metadat/reference/dat.mcdaniel1994.html) | Studies on the Validity of Employment Interviews | psychology, correlation coefficients, meta-regression | 1 | 160 | 5 | 18 |
| [`dat.meeker2017`](https://wviechtb.github.io/metadat/reference/dat.meeker2017.html) | Baseball Batting Averages | sports, raw means | 1 | 10 | 5 | 0 |
| [`dat.metap`](https://wviechtb.github.io/metadat/reference/dat.metap.html) | Example Data for the Meta-Analysis of Significance Values | combining p-values | 9 | 155 | 30 | 0 |
| [`dat.michael2013`](https://wviechtb.github.io/metadat/reference/dat.michael2013.html) | The Non-Persuasive Power of a Brain Image | psychology, persuasion, raw mean differences | 1 | 12 | 13 | 0 |
| [`dat.molloy2014`](https://wviechtb.github.io/metadat/reference/dat.molloy2014.html) | Studies on the Relationship between Conscientiousness and Medication Adherence | psychology, medicine, correlation coefficients | 1 | 16 | 10 | 0 |
| [`dat.moore1998`](https://wviechtb.github.io/metadat/reference/dat.moore1998.html) | Trials on Non-Steroidal Anti-Inflammatory Drugs in Acute Pain | medicine, odds ratios, publication bias | 1 | 37 | 12 | 2 |
| [`dat.moura2021`](https://wviechtb.github.io/metadat/reference/dat.moura2021.html) | Studies on Assortative Mating | ecology, evolution, correlation coefficients, multivariate models, phylogeny, meta-regression | 2 | 1828 | 15 | 0 |
| [`dat.nakagawa2007`](https://wviechtb.github.io/metadat/reference/dat.nakagawa2007.html) | Assessing the Function of House Sparrows' Bib Size Using a Flexible Meta-Analysis Method | ecology, correlation coefficients | 1 | 15 | 4 | 0 |
| [`dat.nielweise2007`](https://wviechtb.github.io/metadat/reference/dat.nielweise2007.html) | Studies on Anti-Infective-Treated Central Venous Catheters for Prevention of Catheter-Related Bloodstream Infections | medicine, odds ratios, generalized linear models | 1 | 18 | 7 | 0 |
| [`dat.nielweise2008`](https://wviechtb.github.io/metadat/reference/dat.nielweise2008.html) | Studies on Anti-Infective-Treated Central Venous Catheters for Prevention of Catheter-Related Bloodstream Infections | medicine, incidence rates, generalized linear models | 1 | 9 | 7 | 0 |
| [`dat.nissen2007`](https://wviechtb.github.io/metadat/reference/dat.nissen2007.html) | Studies on the Effect of Rosiglitazone on the Risk of Myocardial Infarction and Death from Cardiovascular Causes | medicine, cardiology, odds ratios, Peto's method, generalized linear models | 1 | 42 | 15 | 0 |
| [`dat.normand1999`](https://wviechtb.github.io/metadat/reference/dat.normand1999.html) | Studies on the Length of Hospital Stay of Stroke Patients | medicine, raw mean differences, standardized mean differences | 1 | 9 | 8 | 0 |
| [`dat.obrien2003`](https://wviechtb.github.io/metadat/reference/dat.obrien2003.html) | Studies on the Relationship Between BMI and Risk of Preeclampsia | medicine, obstetrics, risk ratios, proportions, multilevel models, dose-response models | 1 | 43 | 13 | 23 |
| [`dat.pagliaro1992`](https://wviechtb.github.io/metadat/reference/dat.pagliaro1992.html) | Studies on the Effectiveness of Nonsurgical Treatments in Cirrhosis | medicine, odds ratios, Mantel-Haenszel method, network meta-analysis | 1 | 54 | 4 | 0 |
| [`dat.pignon2000`](https://wviechtb.github.io/metadat/reference/dat.pignon2000.html) | Studies on the Effectiveness of Locoregional Treatment plus Chemotherapy for Head and Neck Squamous-Cell Carcinoma | medicine, oncology, hazard ratios | 1 | 65 | 5 | 0 |
| [`dat.poole2003`](https://wviechtb.github.io/metadat/reference/dat.poole2003.html) | Trials on Mucolytic Agents in Chronic Bronchitis or Chronic Obstructive Pulmonary Disease | medicine, pulmonology, raw mean differences, subgroup analysis | 1 | 19 | 9 | 0 |
| [`dat.pritz1997`](https://wviechtb.github.io/metadat/reference/dat.pritz1997.html) | Studies on the Effectiveness of Hyperdynamic Therapy for Treating Cerebral Vasospasm | medicine, cardiology, single-arm studies, proportions | 1 | 14 | 4 | 0 |
| [`dat.quan2000`](https://wviechtb.github.io/metadat/reference/dat.quan2000.html) | Studies on Pharmacotherapy for Hypertension | medicine, cardiology, Peto's method | 1 | 11 | 5 | 0 |
| [`dat.raudenbush1985`](https://wviechtb.github.io/metadat/reference/dat.raudenbush1985.html) | Studies on Assessing the Effects of Teacher Expectations on Pupil IQ | education, standardized mean differences, meta-regression | 1 | 19 | 10 | 0 |
| [`dat.riley2003`](https://wviechtb.github.io/metadat/reference/dat.riley2003.html) | Studies on MYC-N as a Prognostic Marker for Neuroblastoma | medicine, oncology, hazard ratios | 1 | 98 | 5 | 0 |
| [`dat.rivera2025`](https://wviechtb.github.io/metadat/reference/dat.rivera2025.html) | Comparison of Two Diagnostic Tests for the Detection of Temporomandibular Disorders | medicine, dentistry, diagnostic accuracy studies | 1 | 10 | 18 | 4 |
| [`dat.roever2022`](https://wviechtb.github.io/metadat/reference/dat.roever2022.html) | Irinotecan / S-1 Toxicity Dataset | medicine, oncology, dose-response models | 1 | 37 | 5 | 0 |
| [`dat.senn2013`](https://wviechtb.github.io/metadat/reference/dat.senn2013.html) | Studies on the Effectiveness of Glucose-Lowering Agents | medicine, raw mean differences, network meta-analysis | 1 | 53 | 6 | 0 |
| [`dat.spooner2002`](https://wviechtb.github.io/metadat/reference/dat.spooner2002.html) | Studies on Nedocromil Sodium for Preventing Exercise-Induced Bronchoconstriction | medicine, pulmonology, raw mean differences, subgroup analysis | 1 | 17 | 10 | 0 |
| [`dat.steurer2006`](https://wviechtb.github.io/metadat/reference/dat.steurer2006.html) | Trials on Single-Agent Purine Analogues for the Treatment of Chronic Lymphocytic Leukaemia | medicine, oncology, hazard ratios | 1 | 4 | 9 | 0 |
| [`dat.stowe2010`](https://wviechtb.github.io/metadat/reference/dat.stowe2010.html) | Studies on Adjuvant Treatments to Levodopa Therapy for Parkinson disease | medicine, raw mean differences, network meta-analysis | 1 | 29 | 14 | 84 |
| [`dat.tannersmith2016`](https://wviechtb.github.io/metadat/reference/dat.tannersmith2016.html) | Studies on the Relationship between School Motivation and Criminal Behavior | psychology, criminology, correlation coefficients, multilevel models, cluster-robust inference, meta-regression | 1 | 113 | 8 | 0 |
| [`dat.thompson1999`](https://wviechtb.github.io/metadat/reference/dat.thompson1999.html) | Trials on Serum Cholesterin Concentration Lowering and Risk of Ischaemic Heart Disease | medicine, cardiology, odds ratios, meta-regression | 1 | 28 | 9 | 0 |
| [`dat.tian2009`](https://wviechtb.github.io/metadat/reference/dat.tian2009.html) | Studies on the Effect of Rosiglitazone on the Risk of Myocardial Infarction and Death from Cardiovascular Causes | medicine, cardiology, odds ratios, Peto's method, generalized linear models | 1 | 96 | 16 | 62 |
| [`dat.ursino2021`](https://wviechtb.github.io/metadat/reference/dat.ursino2021.html) | Sorafenib Toxicity Dataset | medicine, oncology, dose-response models | 1 | 49 | 5 | 0 |
| [`dat.vanhowe1999`](https://wviechtb.github.io/metadat/reference/dat.vanhowe1999.html) | Studies on the Association between Circumcision and HIV Infection | medicine, epidemiology, odds ratios | 1 | 33 | 6 | 0 |
| [`dat.viechtbauer2021`](https://wviechtb.github.io/metadat/reference/dat.viechtbauer2021.html) | Studies to Illustrate Model Checking Methods | medicine, odds ratios, outliers, model checks | 1 | 20 | 6 | 0 |
| [`dat.white2020`](https://wviechtb.github.io/metadat/reference/dat.white2020.html) | Studies on the Relationship between Sexual Signal Expression and Individual Quality | ecology, evolution, correlation coefficients | 1 | 186 | 15 | 0 |
| [`dat.woods2010`](https://wviechtb.github.io/metadat/reference/dat.woods2010.html) | Studies on Treatments for Chronic Obstructive Pulmonary Disease | medicine, odds ratios, network meta-analysis | 1 | 8 | 4 | 0 |
| [`dat.yusuf1985`](https://wviechtb.github.io/metadat/reference/dat.yusuf1985.html) | Studies of Beta Blockers During and After Myocardial Infarction | medicine, cardiology, odds ratios, Peto's method | 1 | 130 | 7 | 48 |

### Sum of all numbers in a dataset

A few of the per-dataset fingerprints, as examples of what the last column of the table above compares:

| Sum of all numbers in a dataset | Python |
|---|---|
| `dat.bcg` | 383434 |
| `dat.konstantopoulos2011` | 118898 |
| `dat.senn2013` | 6727.06 |
| `dat.metap` | 65082.3 |
| `dat.assink2016` | 6715.3 |
| `dat.normand1999` | 2477 |

### Three summary figures

`dat.bcg`: 13 trials of the BCG vaccine against tuberculosis. Each row has the four counts of a 2x2 table, so the effect size has to be computed first. The pooled risk ratio is 0.49, with large heterogeneity (I^2 = 92%).

![Forest plot for dat.bcg, drawn in Python](datasets_files/bcg_forest_Python.png)

`dat.konstantopoulos2011`: 56 standardized mean differences from 11 school districts, already computed. The funnel plot shows many points outside the pseudo confidence region, which reflects heterogeneity (Q = 579 on 55 degrees of freedom) and the clustering of schools within districts. A simple model that ignores the districts is used here only to draw the figure; the multilevel analysis of these data is on its own page.

![Funnel plot for dat.konstantopoulos2011, drawn in Python](datasets_files/konstantopoulos_funnel_Python.png)

`dat.senn2013`: 53 treatment arms from 26 trials of glucose-lowering drugs, one row per arm. Pairing each active arm with the placebo arm of its trial gives 20 mean differences in HbA1c. No pooled estimate is drawn, because the rows belong to different drugs, and one trial (Willms 1999) appears twice with the same placebo arm. A proper analysis of these data is a network meta-analysis.

![Forest plot of comparisons with placebo in dat.senn2013, drawn in Python](datasets_files/senn_forest_Python.png)

| Models behind the three figures | Python |
|---|---|
| `dat.bcg`: pooled log risk ratio | -0.714532 |
| `dat.bcg`: standard error | 0.179782 |
| `dat.bcg`: tau^2 (REML) | 0.313243 |
| `dat.bcg`: I^2 (%) | 92.2214 |
| `dat.konstantopoulos2011`: pooled standardized mean difference | 0.127932 |
| `dat.konstantopoulos2011`: standard error | 0.0438703 |
| `dat.konstantopoulos2011`: tau^2 (REML) | 0.0884385 |
| `dat.konstantopoulos2011`: Q statistic | 578.864 |
| `dat.senn2013`: number of comparisons with placebo | 20 |
| `dat.senn2013`: mean difference, Costa (1997), acarbose | -0.8 |
| `dat.senn2013`: sampling variance, Costa (1997), acarbose | 0.0204966 |
| `dat.senn2013`: mean difference, De Fronzo (1995), metformin | -1.9 |
| `dat.senn2013`: sampling variance, De Fronzo (1995), metformin | 0.0199982 |
| `dat.senn2013`: mean difference, Garber (2008), vildagliptin | -0.7 |
| `dat.senn2013`: sampling variance, Garber (2008), vildagliptin | 0.0161997 |

### Agreement across languages

Sums of whole datasets can be large (up to about 8 million), so for the 114 per-dataset fingerprints the comparison is relative: the largest relative difference from R is 3.5e-15.

## How to read this

The first table counts the data sets of the metadat collection (114, of which <code>metafor</code> for Python ships 110) and adds up their rows, columns and missing values. A shipped data set is loaded by its name with `load_dataset`. Four data sets (dat.lim2014, dat.maire2019, dat.metap and dat.moura2021) hold several objects and load as a dict. The loader inside <code>metafor</code> offers 110 of the 114 names; dat.crede2010, dat.hannum2020, dat.landenberger2005 and dat.lopez2019 are not shipped. The table at the end lists every data set of the collection with its title, size and topics.


## Notes

- Not yet available in the `load_dataset` function of the Python <code>metafor</code> package: `dat.crede2010`, `dat.hannum2020`, `dat.landenberger2005`, `dat.lopez2019` (tested; each call raises an error). To use one of them, export it once from the R package metadat (`write.csv(metadat::dat.crede2010, "export/dat.crede2010.csv", row.names = FALSE)`) and read it with `mf.load_metadat("dat.crede2010", dir="export")`.
- The datasets keep the licence of the R package metadat (GPL, version 2 or later). When you use one in your own work, cite the original source given in its help text (`mf.dataset_info(name)`).

## Source of the idea

Inspired by the way the <code>metafor</code> project website builds its worked analyses on the metadat datasets (https://www.metafor-project.org/doku.php/analyses), and by the metadat package itself (https://wviechtb.github.io/metadat/); see the original for the R version. The text, code and figures here are our own.

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```
