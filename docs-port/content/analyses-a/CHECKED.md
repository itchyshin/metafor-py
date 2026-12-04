# Display snippets checked

Each display snippet (`<page>.display-r.R`, `.display-py.py`, `.display-jl.jl`) was run on its own, with no helper files, and its printed numbers were compared with the same language's results JSON (relative difference, tolerance 1e-6). Run on 2026-11-29 by `check_display.py`.

| Page | Language | Numbers compared | Largest relative difference | Result |
|---|---|---:|---:|---|
| p1-bcg-metaregression | r | 20 | 3.7e-10 | ok |
| p1-bcg-metaregression | py | 20 | 4.8e-09 | ok |
| p1-bcg-metaregression | jl | 20 | 0.0e+00 | ok |
| p2-ee-vs-re-smd | r | 13 | 3.3e-10 | ok |
| p2-ee-vs-re-smd | py | 13 | 2.0e-09 | ok |
| p2-ee-vs-re-smd | jl | 13 | 0.0e+00 | ok |
| p3-tau2-estimators | r | 42 | 1.9e-10 | ok |
| p3-tau2-estimators | py | 42 | 4.4e-09 | ok |
| p3-tau2-estimators | jl | 42 | 0.0e+00 | ok |
| p4-knha-prediction | r | 42 | 3.7e-10 | ok |
| p4-knha-prediction | py | 42 | 4.7e-09 | ok |
| p4-knha-prediction | jl | 42 | 0.0e+00 | ok |
