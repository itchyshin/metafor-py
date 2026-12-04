# Display snippets checked

Each display snippet (`pubbias.display-r.R`, `.display-py.py`, `.display-jl.jl`) was run on its own, with no helper files, and its printed numbers were compared with the same language's results JSON (relative difference, tolerance 1e-6). Run on 2026-11-30 by `check_display.py`.

| Page | Language | Numbers compared | Largest relative difference | Result |
|---|---|---:|---:|---|
| pubbias | r | 65 | 3.3e-10 | ok |
| pubbias | py | 65 | 4.5e-09 | ok |
| pubbias | jl | 65 | 0.0e+00 | ok |
