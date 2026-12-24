# How closely we match R

```{raw} html
<p>R <code>metafor</code> 5.3-4 is the reference for everything on this site. R exports 279 names (functions and methods); <code>metafor</code> for Python matches R on <strong>268</strong> of them; 10 are partly covered, 0 missing and 1 not applicable (specific to R itself). A name is Done only where an independent reviewer checked it against R 5.3-4 and it passed. <strong>We do not claim to be perfect</strong>: Done does not mean that every option was compared.</p><p>The <a href="verification.html">Verification</a> page counts exported names by recorded comparison reports (27 November, and the fresh comparisons with R of 3 December); this page counts R's names by independent review.</p><table class="ref"><thead><tr><th>Status</th><th>Python</th></tr></thead><tbody><tr><td>Done (matches R)</td><td>268</td></tr><tr><td>Partly</td><td>10</td></tr><tr><td>Missing</td><td>0</td></tr><tr><td>Not applicable</td><td>1</td></tr><tr><td>Total names</td><td>279</td></tr></tbody></table>
```

## By family of R functions

```{raw} html
<table class="ref"><thead><tr><th>Family of R functions</th><th>Names</th><th>Matches R (done)</th><th>Partly</th><th>Missing</th></tr></thead><tbody><tr><td>effect sizes: transf</td><td>58</td><td>58</td><td>0</td><td>0</td></tr><tr><td>plots</td><td>39</td><td>39</td><td>0</td><td>0</td></tr><tr><td>model methods</td><td>37</td><td>37</td><td>0</td><td>0</td></tr><tr><td>influence and outliers</td><td>24</td><td>24</td><td>0</td><td>0</td></tr><tr><td>matreg and delta method</td><td>19</td><td>19</td><td>0</td><td>0</td></tr><tr><td>bias and heterogeneity</td><td>18</td><td>18</td><td>0</td><td>0</td></tr><tr><td>containers and coercions</td><td>16</td><td>16</td><td>0</td><td>0</td></tr><tr><td>robust and permutation</td><td>12</td><td>10</td><td>2</td><td>0</td></tr><tr><td>utilities and options</td><td>10</td><td>9</td><td>0</td><td>0</td></tr><tr><td>printing and summaries</td><td>9</td><td>7</td><td>2</td><td>0</td></tr><tr><td>effect sizes: escalc</td><td>8</td><td>8</td><td>0</td><td>0</td></tr><tr><td>model fitting</td><td>8</td><td>4</td><td>4</td><td>0</td></tr><tr><td>helpers: formatting</td><td>6</td><td>6</td><td>0</td><td>0</td></tr><tr><td>reshaping</td><td>6</td><td>6</td><td>0</td><td>0</td></tr><tr><td>selection models</td><td>5</td><td>3</td><td>2</td><td>0</td></tr><tr><td>effect sizes: conversions</td><td>4</td><td>4</td><td>0</td><td>0</td></tr></tbody></table>
```

## Names that are partly covered

```{raw} html
<ul><li><code>rma</code></li><li><code>rma.glmm</code></li><li><code>rma.mv</code></li><li><code>rma.uni</code></li><li><code>print.anova.rma</code></li><li><code>print.rma.uni</code></li><li><code>permutest</code></li><li><code>permutest.rma.ls</code></li><li><code>selmodel</code></li><li><code>selmodel.rma.uni</code></li></ul>
```

## The worked pages

```{raw} html
<p>83 worked pages save their results in R and in Python. A difference is |a - b| / max(1, |a|); for each page the table counts the largest. The build of this site fails if a page drifts beyond its tolerance (1e-6 unless a wider one is recorded with its reason).</p><table class="ref"><thead><tr><th>Largest difference from R on a page</th><th>Pages</th></tr></thead><tbody><tr><td>below 1e-12</td><td>41</td></tr><tr><td>1e-12 to 1e-9</td><td>17</td></tr><tr><td>1e-9 to 1e-6</td><td>12</td></tr><tr><td>1e-6 to 1e-3</td><td>7</td></tr><tr><td>1e-3 or more</td><td>6</td></tr></tbody></table>
```

## The numbers behind each lesson

```{raw} html
<p>The lessons on this site show the Python results only. The page <a href="r-check/index.html">R checks</a> lists, for each lesson, the page that sets the Python value beside the R value.</p>
```

## More detail

```{raw} html
<p>The optimiser <code>nlminb</code> (bitwise equal to R on the recorded test problems), the deliberate differences from R, the known gaps, the agreement of every worked page and the status of every R function are on <a href="three-way.html">R, Python and Julia compared</a>, the one side-by-side page of this site. The per-function evidence is on the <a href="verification.html">Verification</a> and <a href="compared-with-r.html">Compared with R</a> pages.</p>
```


## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```


```{toctree}
:hidden:
:maxdepth: 1

r-check/index
```
