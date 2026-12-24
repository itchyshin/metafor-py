# diagram-tips-features: page fragments and data

| File | What it is |
|---|---|
| diagram.md, function-diagram.svg | Function map and reading guide |
| parity-table.md, parity-table.json | Features and R parity table (counts at the top) |
| tips.md, tips-results.json | 15 tips with results from R, Python and Julia |
| cheatsheet.md, cheatsheet.json | R to Python and R to Julia argument cheat sheet |
| api-inventory.json | Raw export lists and per-name presence |
| build_inventory.py, build_outputs.py, run_tips.py, build_tips_md.py | Generators (run in this order) |
| tips.R, tips.py, tips.jl | Generated runners for the tips (from tips_spec.py) |
| sigs.R, sigs.py, sigs.jl | Signature dumps used by the cheat sheet |
| FINDINGS.md | Items for the package owners |

## Notes for the page generators

- Features table (parity-table.md): function names are written as inline code. Give them `white-space: nowrap` (the fragment carries the same hint as a comment) so names never break mid-word; let the table scroll inside its own frame.
- function-diagram.svg: every style rule is scoped to `svg.fmap`, so the SVG can be inlined in HTML without its rules leaking into the page. Keep the `fmap` class on the svg root. Never insert `<code>` (or any other HTML tag) inside the SVG: the browser's HTML parser then ends the SVG at that point and the picture comes out empty. Do not apply any code-styling step to text between `<svg` and `</svg>`. A useful check on the built page is that no `<code` appears between those two tags.
- Tips (tips.md): every snippet runs as it stands in a fresh session and prints the values shown in its table. The runners are generated from tips_spec.py by run_tips.py.
