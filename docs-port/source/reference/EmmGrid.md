```{raw} html
<p class="crumb"><a href="index.html">Reference</a> / Type</p>
```

# `EmmGrid`

```{raw} html
<p class="rd-title sig-summary">Reference grid for estimated marginal means, as returned by :func:`emmprep`.</p><div class="sig-block"><pre class="py-sig"><span class="sig-l">class metafor.EmmGrid(bhat, V, df, sigma, tran, formula, data, names)</span></pre><p class="src-link"><a href="https://github.com/itchyshin/metafor-py/blob/main/src/metafor/mf_options.py#L316-L435">Source on GitHub</a></p></div>
```

```{raw} html
<p class="small no-rd">No R help page: this is a Python-only type: R <code>metafor</code> has no help page for this name, so this page shows the Python signature and docstring only.</p>
```

## Documentation

```{raw} html
<pre class="docstring">Reference grid for estimated marginal means, as returned by :func:`emmprep`.

It holds the model coefficients, their variance-covariance matrix, the degrees of freedom, the residual
standard deviation ``sigma``, the link transformation, the model formula and the data. The method
:meth:`emmeans` computes estimated marginal means: equal weights over the levels of the other factors and
covariates at their means. The types &quot;link&quot; and &quot;response&quot; (for log and logit transformations) are
available. Pairwise contrasts, joint tests, regridding, trend estimation and bias adjustment are not.

Attributes
----------
bhat : dict
    Coefficient estimates by name.
V : numpy.ndarray
    Variance-covariance matrix of the coefficients.
df : float
    Degrees of freedom (``inf`` if the model used z-tests).
sigma : float
    Residual standard deviation (square root of tau^2).
tran : str or None
    Link transformation (&quot;log&quot;, &quot;logit&quot;, &quot;probit&quot;, &quot;sqrt&quot;) or None.
formula : str
    Right-hand-side model formula.
data : dict
    Data used for the reference grid.
names : list of str
    Coefficient names.

See Also
--------
emmprep</pre>
```


## R <code>metafor</code>

```{raw} html
<p>No R <code>metafor</code> function of this name. This is a Python-side name (container type, constant or helper).</p>
```

## Compared with R

```{raw} html
<div class="status-py"><p><strong>NOT VERIFIED against R.</strong> A Python-only type or constant: R <code>metafor</code> has no function of this name, so there is nothing to compare with R.</p></div>
```

## Same function elsewhere

```{raw} html
<p class="small">On this site: <code>import metafor</code>, then call <code>metafor.EmmGrid(...)</code>.</p><div class="same-elsewhere"><ul><li>R <code>metafor</code> has no function of this name: it is a Python-side type. R <code>metafor</code>: <a href="https://www.metafor-project.org/doku.php/metafor">metafor-project.org</a>.</li><li>Julia: <a href="http://127.0.0.1:8766/reference/index.html">the reference index of the Julia version</a></li></ul></div>
```
