# Display snippets checked

Each display snippet (`<page>.display-r.R`, `.display-py.py`, `.display-jl.jl`) was run on its own, with no helper files, and its printed numbers were compared with the same language's results JSON (relative difference, tolerance 1e-6). Run on 2026-11-30 by `check_display.py`.

| Page | Language | Numbers compared | Largest relative difference | Result |
|---|---|---:|---:|---|
| influence | r | 105 | 4.7e-10 | ok |
| influence | py | 105 | 4.9e-11 | ok |
| influence | jl | 105 | 0.0e+00 | ok |
