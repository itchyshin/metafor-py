# <code>metafor</code>-py: <code>metafor</code> for Python

```{raw} html
<p class="lead">A native Python translation of Wolfgang Viechtbauer's R package <strong>metafor</strong> (version 5.3-4), checked against real R output wherever a comparison exists.</p>
<div class="status-nv"><p><strong>Early local preview.</strong> Nothing here has been published: you cannot install it from PyPI (<code>pip install</code> from the internet will not find it); to try it, clone the repository and run Python with <code>PYTHONPATH=src</code> (steps on <a href="getting-started.html">Getting started</a>). If you only use R, the original <code>metafor</code> remains the one to cite. Python: <code>import metafor</code>. Julia: <code>using Metafor</code>. Numbers on this site come from the project's recorded test reports; each page says who ran what.</p></div>
<div class="note"><p><strong>What NOT VERIFIED means.</strong> The label NOT VERIFIED against R means we have not yet compared that function's output with R's, so treat its results as unchecked. It does not mean the function is wrong.</p></div>
<div class="cards">
<a class="card" href="getting-started.html"><strong>Getting started</strong><span>Real calls, run when this site was built.</span></a>
<a class="card" href="examples/index.html"><strong>Examples</strong><span>6 worked examples with R, Python and Julia output.</span></a>
<a class="card" href="reference/index.html"><strong>Reference</strong><span>187 exported names, in 12 sections of R's help index plus two Python-only sections.</span></a>
<a class="card" href="verification.html"><strong>Verification</strong><span>R cases, matches and measured gaps per function group.</span></a>
<a class="card" href="limitations.html"><strong>Limitations</strong><span>What does not work yet, and what that means for you.</span></a>
<a class="card" href="plots.html"><strong>Plots</strong><span>Per-function plot status.</span></a>
<a class="card" href="news.html"><strong>News</strong><span>Changelog and R's NEWS.</span></a>
</div>
```

## What is in this build

```{raw} html
<ul>
<li>187 exported names: 163 functions, 2 constants and 22 types (classes); 122 have a docstring (built-in help text) of their own, 65 do not.</li>
<li>Against R: 143 of the 187 names have a recorded comparison with R (a group result: the comparison covers a whole group of related functions, not each function on its own), and 44 are <strong>NOT VERIFIED against R</strong> (not yet compared with R).</li>
<li>No dataset is bundled. Only <a href="getting-started.html">Getting started</a> uses numbers typed on the page. The Examples pages show recorded outputs; to regenerate them you need R with the metadat package installed.</li>
</ul>
```

## Licence and credit

```{raw} html
<p>metafor for Python is licensed under <strong>GPL-2.0-or-later</strong>. The R package <code>metafor</code> is by <strong>Wolfgang Viechtbauer</strong>, Copyright (C) Wolfgang Viechtbauer, also GPL (>= 2); <code>metafor</code> for Python is translated from it, follows its structure closely, and was modified (translated to Python) in 2026. The per-file provenance notes are in the repository. Please cite the original: Viechtbauer, W. (2010), Conducting meta-analyses in R with the <code>metafor</code> package, Journal of Statistical Software, 36(3), 1-48.</p>
```

```{toctree}
:hidden:
:maxdepth: 1

getting-started
examples/index
reference/index
verification
plots
limitations
news
```
