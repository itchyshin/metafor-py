# Log risk ratios from 2x2 counts (escalc, measure RR)

```{raw} html
<p class="crumb"><a href="index.html">Examples</a> / Log risk ratios from 2x2 counts (escalc, measure RR)</p>
```

Partly checked against R <code>metafor</code> 5.3-4: 26 quantities, largest difference 4.66e-15; the [details page](../r-check/examples/escalc-rr-bcg.md) says what was not compared.

## Description

Each trial reports vaccinated and control counts with and without tuberculosis. escalc turns the four counts into a log risk ratio (yi) and its sampling variance (vi). The example loads the data the way a user would and shows only the resulting yi and vi.

The data set `dat.bcg` ships with <code>metafor</code> for Python: `load_dataset("dat.bcg")` reads it by name. No data rows are printed here, only results.

## Code

```python
from metafor import load_dataset, escalc

bcg = load_dataset("dat.bcg")
dat = escalc(measure="RR", ai=bcg["tpos"], bi=bcg["tneg"], ci=bcg["cpos"], di=bcg["cneg"])

print("     yi      vi")
for i, (y, v) in enumerate(zip(dat["yi"], dat["vi"]), start=1):
    print(f"{i:>2} {y:8.4f} {v:7.4f}")
```

## Output

What the code prints:

```text
     yi      vi
 1  -0.8893  0.3256
 2  -1.5854  0.1946
 3  -1.3481  0.4154
 4  -1.4416  0.0200
 5  -0.2175  0.0512
 6  -0.7861  0.0069
 7  -1.6209  0.2230
 8   0.0120  0.0040
 9  -0.4694  0.0564
10  -1.3713  0.0730
11  -0.3394  0.0124
12   0.4459  0.5325
13  -0.0173  0.0714
```

## How to read this

yi is the log risk ratio of each trial and vi its sampling variance (the uncertainty of that one trial). The differences are computed from full-precision values, so they cannot be reproduced from the 15 digits printed in the table.

Wolfgang Viechtbauer's reference pages for the functions used here: [`escalc`](https://wviechtb.github.io/metafor/reference/escalc.html).

## Licence and credit

```{raw} html
<p class="note"><code>metafor</code> for Python is translated from R <code>metafor</code> by <strong>Wolfgang Viechtbauer</strong> (<code>metafor</code> 5.3-4, Copyright (C) Wolfgang Viechtbauer) and is licensed under <strong>GPL-2.0-only</strong>. R's results are the ground truth. The text, code and numbers on this page were written for this project; nothing is copied from the R project wiki. No dataset rows are shown, only results.</p>
```

