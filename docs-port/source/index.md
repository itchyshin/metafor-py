# <code>metafor</code>-py: <code>metafor</code> for Python

```{raw} html
<p class="lead"><strong><code>metafor</code> for Python</strong> brings the R package <strong><code>metafor</code></strong> (version 5.3-4), developed by Wolfgang Viechtbauer, to Python users. It follows R's functions, arguments and results closely, and is checked against real R output wherever a comparison exists.</p>
<div class="note"><p><strong>Before you start.</strong> This is a preview: it is not on PyPI yet, and the source code is not published yet (publication is pending), so a clone of the public repository does not contain it. <a href="getting-started.html">Getting started</a> shows what a reader with a copy of the project folder would run (Python with <code>PYTHONPATH=src</code>). Each function page says whether it has been compared with R; <strong>NOT VERIFIED</strong> means no comparison is on record yet, not that the function is wrong. If you only use R, cite the original <code>metafor</code>.</p></div>
<div class="cards">
<a class="card" href="getting-started.html"><strong>Getting started</strong><span>Real calls, run when this site was built.</span></a>
<a class="card" href="examples/index.html"><strong>Examples</strong><span>6 worked examples: the Python code, what it prints, and a note on how to read it.</span></a>
<a class="card" href="analyses/index.html"><strong>Analysis examples</strong><span>45 worked analyses, each with the Python code, its output and a note on how to read it.</span></a>
<a class="card" href="reference/index.html"><strong>Reference</strong><span>297 exported names, in 12 sections of R's help index plus two Python-only sections.</span></a>
<a class="card" href="verification.html"><strong>Verification</strong><span>R cases, matches and measured gaps per function group.</span></a>
<a class="card" href="limitations.html"><strong>Limitations</strong><span>What does not work yet, and what that means for you.</span></a>
<a class="card" href="plots.html"><strong>Plots</strong><span>23 plot pages with the figure and the code that draws it, and per-function plot status.</span></a>
<a class="card" href="function-map.html"><strong>Function map</strong><span>Every <code>metafor</code> function, grouped by task, with its presence in Python.</span></a>
<a class="card" href="features.html"><strong>Features and R parity</strong><span>Which R functions exist in Python.</span></a>
<a class="card" href="tips.html"><strong>Tips</strong><span>15 tips, with a cheat sheet of renamed arguments.</span></a>
<a class="card" href="notes/index.html"><strong>Tips and notes</strong><span>Longer notes on single questions, each worked in Python.</span></a>
<a class="card" href="faq.html"><strong>FAQ and help</strong><span>Short answers to common questions, and where to find documentation and ask for help.</span></a>
<a class="card" href="datasets.html"><strong>Datasets</strong><span>The 110 metadat datasets that ship with <code>metafor</code> for Python, how to load them, and the 4 that do not.</span></a>
<a class="card" href="recipes.html"><strong>Recipes</strong><span>Frequently needed tasks, each with Python code and its results.</span></a>
<a class="card" href="match-r.html"><strong>How closely we match R</strong><span>The scoreboard for Python: names done and partly done, and the worked pages.</span></a>
<a class="card" href="three-way.html"><strong>R, Python and Julia compared</strong><span>The one side-by-side page: scoreboard, nlminb, every worked page and every function.</span></a>
<a class="card" href="updates.html"><strong>Updates</strong><span>What changed in the Python version, by date. R's own news is linked there.</span></a>
<a class="card" href="credits-and-links.html"><strong>Credits and links</strong><span>Credits, licences and further reading.</span></a>
</div>
<div class="also-available"><p><strong>Also available.</strong></p><ul>
<li>R <code>metafor</code>, the original, by Wolfgang Viechtbauer: <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>, with his function pages at <a href="https://wviechtb.github.io/metafor/reference/index.html">wviechtb.github.io/metafor</a>. Every function page of this site links its R page.</li>
<li>The Julia version of <code>metafor</code> has <a href="http://127.0.0.1:8766/">its own site</a>.</li>
<li>All three side by side: <a href="three-way.html">R, Python and Julia compared</a>.</li></ul></div>
```

## What is in this build

```{raw} html
<ul>
<li>297 exported names: 265 functions, 2 constants and 30 types (classes); 280 have a docstring (built-in help text) of their own, 17 do not.</li>
<li>Against R: 297 of the 297 names have a recorded comparison with R (a group result: the comparison covers a whole group of related functions, not each function on its own); 0 more are labelled <strong>Checked against R (translation test, N of M)</strong>: their group passed a translation test against stored R <code>metafor</code> 5.3-4 output on simulated data, which is weaker than a recorded comparison; 0 have <strong>No R counterpart</strong> (a type, constant, loader or helper of the Python package that R has nothing to compare it with); and 0 are <strong>NOT VERIFIED against R</strong> (not yet compared with R).</li>
<li>These counts differ from <a href="match-r.html">How closely we match R</a> because they count different things; see the first paragraph of <a href="verification.html">Verification</a>.</li>
<li>Function pages: 244 exported functions show the full R help page that documents them (114 help pages in all, translated for Python), with the R examples translated to Python where that translation exists.</li>
<li>This build of the package contains dataset files (metafor/data, from the metadat package); their licence status is described under Limitations. Only <a href="getting-started.html">Getting started</a> uses numbers typed on the page. The Examples pages show recorded outputs; to regenerate them you need R with the metadat package installed.</li>
</ul>
```

## Licence and credit

```{raw} html
<p><code>metafor</code> for Python is licensed under <strong>GPL-2.0-only</strong>. The R package <code>metafor</code> is by <strong>Wolfgang Viechtbauer</strong>, Copyright (C) Wolfgang Viechtbauer, also GPL (>= 2); <code>metafor</code> for Python is translated from it, follows its structure closely, and was modified (translated to Python) in 2026. The per-file provenance notes are in the repository. Please cite the original: Viechtbauer, W. (2010), Conducting meta-analyses in R with the <code>metafor</code> package, Journal of Statistical Software, 36(3), 1-48.</p>
```

```{toctree}
:hidden:
:maxdepth: 1

getting-started
examples/index
analyses/index
reference/index
verification
plots
function-map
features
tips
notes/index
recipes
datasets
help
faq
cheat-sheet
match-r
three-way
limitations
updates
credits-and-links
```
