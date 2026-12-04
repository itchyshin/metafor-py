## Function map

![Map of the metafor functions, grouped by task, coloured by presence in the Python and Julia versions](function-diagram.svg)

### Description

The map shows every function that R metafor 5.3-4 exports, sorted into seven groups that follow the order of a typical analysis: prepare data and effect sizes, fit a model, test and summarise it, check it, look for publication bias, draw plots, and use the helper tools. The picture is drawn by a script from the real export lists of the three packages (the NAMESPACE file of the R library, the `__all__` list of the Python package and the exported names of the Julia module), so it changes when the packages change.

### How to read it

- Each box carries the R name of one function. Hover over a box (in a browser) to see the Python and Julia names.
- A box with square corners is an ordinary function; a box with rounded ends is a generic that works on fitted models and other objects, such as `predict`, `anova` or `plot`. The model-specific variants that R registers behind a generic (for example `print.rma.uni`) are not drawn one by one.
- Teal means the name is exported in R, Python and Julia. Blue means R and Python only, purple means R and Julia only. A yellow box with a dashed outline means the name exists in R only and was not found in either of the other two.
- The arrows along the top give the usual order of work. They are a reading aid, not a call graph: many functions can be used at several steps.
- The numbers on each panel count names, so a panel that says "all three 18" has 18 names, all present in the three packages.

### Result

Of 157 names (functions and generics), 155 are present in all three, 1 only in Python and 1 in neither; 156 are present in Python and 155 in Julia. The one R function with no counterpart is `metafor.news`, which opens the news file of the R package. Presence of a name does not prove that every argument works as in R; see the cheat sheet and the comparison pages for that.
