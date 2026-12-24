# Evidence for blup (13 December 2026)

One block per failing case of every covering record. Rules: R1 R unstable, R2 R fault not copied, R3 printed digit flip, R4 glmm optimiser end point; noise = agreed jitter protocol (relative 1e-12 U(-1,1) on every non-integer input, seeds 1 to 20, seed 0 reproduces the stored R result).

## ri_blup_fresh :: ueqv_FE/blup/default/print

- Type: print; kind A; value case ueqv_FE/blup/default (PASS).
- Verdict: **set aside under R3**.
- Note: 8 printed numbers differ, each by one unit in the last printed digit (first: R 0.1712, port 0.1713, quantity .result.pred[0]: R 0.17124999999999996, port 0.17125000000000001). The value sits on a decimal rounding tie. The 50 numbers of the same call match R within the record tolerance (kind A, 0 outside). Under the 1e-12 jitter R itself prints the port's token in 9 of 20 seeds.

R text and port text, lines that differ:

```
line 3
  R   |1 0.1712 0.0707 0.0327 0.3098
  port|1 0.1713 0.0707 0.0327 0.3098
line 4
  R   |2 0.1712 0.0707 0.0327 0.3098
  port|2 0.1713 0.0707 0.0327 0.3098
line 5
  R   |3 0.1712 0.0707 0.0327 0.3098
  port|3 0.1713 0.0707 0.0327 0.3098
line 6
  R   |4 0.1712 0.0707 0.0327 0.3098
  port|4 0.1713 0.0707 0.0327 0.3098
line 7
  R   |5 0.1712 0.0707 0.0327 0.3098
  port|5 0.1713 0.0707 0.0327 0.3098
line 8
  R   |6 0.1712 0.0707 0.0327 0.3098
  port|6 0.1713 0.0707 0.0327 0.3098
line 9
  R   |7 0.1712 0.0707 0.0327 0.3098
  port|7 0.1713 0.0707 0.0327 0.3098
line 10
  R   |8 0.1712 0.0707 0.0327 0.3098
  port|8 0.1713 0.0707 0.0327 0.3098
```

Differing printed numbers and the quantity behind each (R re-run at 17 digits, port as stored):

- token 5: R 0.1712, port 0.1713 [one-unit]; .result.pred[0]: R 0.17124999999999996, port 0.17125000000000001; R's printed token per seed 1..20: 0.1712,0.1712,0.1712,0.1713,0.1712,0.1712,0.1713,0.1712,0.1712,0.1713,0.1713,0.1713,0.1713,0.1713,0.1713,0.1712,0.1713,0.1712,0.1712,0.1712
- token 10: R 0.1712, port 0.1713 [one-unit]; .result.pred[0]: R 0.17124999999999996, port 0.17125000000000001; R's printed token per seed 1..20: 0.1712,0.1712,0.1712,0.1713,0.1712,0.1712,0.1713,0.1712,0.1712,0.1713,0.1713,0.1713,0.1713,0.1713,0.1713,0.1712,0.1713,0.1712,0.1712,0.1712
- token 15: R 0.1712, port 0.1713 [one-unit]; .result.pred[0]: R 0.17124999999999996, port 0.17125000000000001; R's printed token per seed 1..20: 0.1712,0.1712,0.1712,0.1713,0.1712,0.1712,0.1713,0.1712,0.1712,0.1713,0.1713,0.1713,0.1713,0.1713,0.1713,0.1712,0.1713,0.1712,0.1712,0.1712
- token 20: R 0.1712, port 0.1713 [one-unit]; .result.pred[0]: R 0.17124999999999996, port 0.17125000000000001; R's printed token per seed 1..20: 0.1712,0.1712,0.1712,0.1713,0.1712,0.1712,0.1713,0.1712,0.1712,0.1713,0.1713,0.1713,0.1713,0.1713,0.1713,0.1712,0.1713,0.1712,0.1712,0.1712
- token 25: R 0.1712, port 0.1713 [one-unit]; .result.pred[0]: R 0.17124999999999996, port 0.17125000000000001; R's printed token per seed 1..20: 0.1712,0.1712,0.1712,0.1713,0.1712,0.1712,0.1713,0.1712,0.1712,0.1713,0.1713,0.1713,0.1713,0.1713,0.1713,0.1712,0.1713,0.1712,0.1712,0.1712
- token 30: R 0.1712, port 0.1713 [one-unit]; .result.pred[0]: R 0.17124999999999996, port 0.17125000000000001; R's printed token per seed 1..20: 0.1712,0.1712,0.1712,0.1713,0.1712,0.1712,0.1713,0.1712,0.1712,0.1713,0.1713,0.1713,0.1713,0.1713,0.1713,0.1712,0.1713,0.1712,0.1712,0.1712
- token 35: R 0.1712, port 0.1713 [one-unit]; .result.pred[0]: R 0.17124999999999996, port 0.17125000000000001; R's printed token per seed 1..20: 0.1712,0.1712,0.1712,0.1713,0.1712,0.1712,0.1713,0.1712,0.1712,0.1713,0.1713,0.1713,0.1713,0.1713,0.1713,0.1712,0.1713,0.1712,0.1712,0.1712
- token 40: R 0.1712, port 0.1713 [one-unit]; .result.pred[0]: R 0.17124999999999996, port 0.17125000000000001; R's printed token per seed 1..20: 0.1712,0.1712,0.1712,0.1713,0.1712,0.1712,0.1713,0.1712,0.1712,0.1713,0.1713,0.1713,0.1713,0.1713,0.1713,0.1712,0.1713,0.1712,0.1712,0.1712

## ri_blup_fresh :: ls16_c/blup/default

- Type: numeric; kind B; value case ls16_c/blup/default (FAIL).
- Verdict: **set aside under noise**.
- Note: rma.ls fit with a scale model that R itself cannot hold steady: under the agreed jitter R's fit stops with 'Optimizer (nlminb) did not achieve convergence' in 3 of 20 seeds, and in the other 17 seeds R moves by at least 3.32 times the gap at all 10 elements outside the tolerance (for example pi_lb[11]: gap 8.8e-7, R moves 2.9e-6). The scale coefficient alpha[0] of the same fit is -25.8 in R and -24.0 in the port (exp(alpha) about 1e-11, the variance of that scale component is at its lower end). The rule used is the agreed jitter rule (movement at least the gap); rule 1 would cover it as well (R fails to converge in some seeds).

Elements outside the tolerance, with R under the jitter (values by seed in out/analysis files):

| element | R (seed 0) | port | gap | R movement | ratio | seeds numeric |
|---|---|---|---|---|---|---|
| .result.pred[11] | 0.314696120345 | 0.314696616493 | 4.96e-07 | 1.65e-06 | 3.332 | 17 |
| .result.se[0] | 0.117261647417 | 0.117261509307 | 1.38e-07 | 4.61e-07 | 3.335 | 17 |
| .result.se[1] | 0.142912155694 | 0.142911959125 | 1.97e-07 | 6.55e-07 | 3.332 | 17 |
| .result.se[2] | 0.130038316619 | 0.130038120059 | 1.97e-07 | 6.56e-07 | 3.336 | 17 |
| .result.se[5] | 0.124311630345 | 0.124311416483 | 2.14e-07 | 7.14e-07 | 3.338 | 17 |
| .result.se[11] | 0.138672021411 | 0.138671827632 | 1.94e-07 | 6.46e-07 | 3.333 | 17 |
| .result.pi_lb[0] | 0.186986354579 | 0.18698676573 | 4.11e-07 | 1.37e-06 | 3.334 | 17 |
| .result.pi_lb[2] | 0.171570091146 | 0.171570617019 | 5.26e-07 | 1.75e-06 | 3.335 | 17 |
| .result.pi_lb[8] | 0.083543746218 | 0.0835441117708 | 3.66e-07 | 1.21e-06 | 3.317 | 17 |
| .result.pi_lb[11] | 0.0429039527157 | 0.0429048286647 | 8.76e-07 | 2.92e-06 | 3.333 | 17 |

