## Function map

![Map of the metafor functions, grouped by task, coloured by presence in the Python version](function-diagram.svg)

### Description

The map shows every function that R metafor 5.3-4 exports, sorted into seven groups that follow the order of a typical analysis: prepare data and effect sizes, fit a model, test and summarise it, check it, look for publication bias, draw plots, and use the helper tools. The picture is drawn by a script from the real export lists of both packages (the NAMESPACE file of the R library and the `__all__` list of the Python package), so it changes when the packages change.

### How to read it

- Each box carries the R name of one function. Hover over a box (in a browser) to see the R and Python names.
- A box with square corners is an ordinary function; a box with rounded ends is a generic that works on fitted models and other objects, such as `predict`, `anova` or `plot`. The model-specific variants that R registers behind a generic (for example `print.rma.uni`) are not drawn one by one.
- Teal means the name is exported in R and Python. A yellow box with a dashed outline means the name exists in R only.
- The arrows along the top give the usual order of work. They are a reading aid, not a call graph: many functions can be used at several steps.
- The numbers on each panel count names, so a panel that says "in Python N | R only M" has N names present in Python and M names that exist in R only.

### Result

Of 157 names (functions and generics), 156 are present in Python and 1 is in R only. The one R function with no counterpart is `metafor.news`, which opens the news file of the R package. Presence of a name does not prove that every argument works as in R; see the cheat sheet and the comparison pages for that.
