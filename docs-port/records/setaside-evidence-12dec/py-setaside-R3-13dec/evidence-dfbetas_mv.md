# Evidence for dfbetas_mv (13 December 2026)

One block per failing case of every covering record. Rules: R1 R unstable, R2 R fault not copied, R3 printed digit flip, R4 glmm optimiser end point; noise = agreed jitter protocol (relative 1e-12 U(-1,1) on every non-integer input, seeds 1 to 20, seed 0 reproduces the stored R result).

## ri_dfbetas_fresh :: uzy_FE/dfbetas/default/print

- Type: print; kind A; value case uzy_FE/dfbetas/default (PASS).
- Verdict: **set aside under R3**.
- Note: The port prints the sign of a rounding zero differently from R in 8 printed numbers (R 0.0000, port -0.0000; the values are R 1.8056103336373845e-15, port -9.0280516681869225e-16, both zero up to round-off, well inside the absolute floor 1e-12); the minus sign also shifts the column padding. The 25 numbers of the same call match R within the record tolerance (0 outside). Under the 1e-12 jitter R itself prints either sign: the port's sign in 7 to 15 of 20 seeds per number.

R text and port text, lines that differ:

```
line 3
  R   |1  0.0000
  port|1 -0.0000
line 4
  R   |2 -0.0000
  port|2  0.0000
line 5
  R   |3  0.0000
  port|3 -0.0000
line 6
  R   |4  0.0000
  port|4 -0.0000
line 7
  R   |5  0.0000
  port|5 -0.0000
line 8
  R   |6 -0.0000
  port|6  0.0000
line 9
  R   |7  0.0000
  port|7 -0.0000
line 10
  R   |8  0.0000
  port|8 -0.0000
```

Differing printed numbers and the quantity behind each (R re-run at 17 digits, port as stored):

- token 2: R 0.0000, port -0.0000 [sign-of-zero]; .result.intrcpt[0]: R 1.8056103336373845e-15, port -9.0280516681869225e-16; R's printed token per seed 1..20: -0.0000,0.0000,-0.0000,0.0000,-0.0000,0.0000,0.0000,-0.0000,0.0000,0.0000,0.0000,0.0000,-0.0000,-0.0000,0.0000,0.0000,0.0000,0.0000,-0.0000,0.0000
- token 4: R -0.0000, port 0.0000 [sign-of-zero]; .result.intrcpt[0]: R 1.8056103336373845e-15, port -9.0280516681869225e-16; R's printed token per seed 1..20: -0.0000,0.0000,0.0000,-0.0000,0.0000,0.0000,-0.0000,0.0000,0.0000,-0.0000,0.0000,-0.0000,-0.0000,-0.0000,0.0000,-0.0000,0.0000,-0.0000,-0.0000,-0.0000
- token 6: R 0.0000, port -0.0000 [sign-of-zero]; .result.intrcpt[0]: R 1.8056103336373845e-15, port -9.0280516681869225e-16; R's printed token per seed 1..20: 0.0000,-0.0000,-0.0000,0.0000,0.0000,-0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,-0.0000,0.0000,0.0000,0.0000,-0.0000,-0.0000,0.0000,0.0000,-0.0000
- token 8: R 0.0000, port -0.0000 [sign-of-zero]; .result.intrcpt[0]: R 1.8056103336373845e-15, port -9.0280516681869225e-16; R's printed token per seed 1..20: 0.0000,-0.0000,0.0000,0.0000,-0.0000,0.0000,-0.0000,0.0000,-0.0000,-0.0000,-0.0000,0.0000,0.0000,0.0000,-0.0000,0.0000,-0.0000,-0.0000,0.0000,0.0000
- token 10: R 0.0000, port -0.0000 [sign-of-zero]; .result.intrcpt[0]: R 1.8056103336373845e-15, port -9.0280516681869225e-16; R's printed token per seed 1..20: 0.0000,-0.0000,0.0000,-0.0000,-0.0000,0.0000,0.0000,0.0000,-0.0000,0.0000,0.0000,0.0000,-0.0000,0.0000,-0.0000,0.0000,0.0000,-0.0000,-0.0000,-0.0000
- token 12: R -0.0000, port 0.0000 [sign-of-zero]; .result.intrcpt[0]: R 1.8056103336373845e-15, port -9.0280516681869225e-16; R's printed token per seed 1..20: 0.0000,0.0000,-0.0000,-0.0000,0.0000,-0.0000,-0.0000,0.0000,-0.0000,0.0000,-0.0000,-0.0000,-0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,-0.0000,-0.0000
- token 14: R 0.0000, port -0.0000 [sign-of-zero]; .result.intrcpt[0]: R 1.8056103336373845e-15, port -9.0280516681869225e-16; R's printed token per seed 1..20: -0.0000,-0.0000,-0.0000,-0.0000,0.0000,-0.0000,-0.0000,-0.0000,0.0000,-0.0000,-0.0000,0.0000,-0.0000,-0.0000,-0.0000,0.0000,-0.0000,-0.0000,-0.0000,0.0000
- token 16: R 0.0000, port -0.0000 [sign-of-zero]; .result.intrcpt[0]: R 1.8056103336373845e-15, port -9.0280516681869225e-16; R's printed token per seed 1..20: -0.0000,0.0000,-0.0000,-0.0000,-0.0000,-0.0000,0.0000,-0.0000,0.0000,-0.0000,0.0000,-0.0000,0.0000,-0.0000,-0.0000,-0.0000,-0.0000,0.0000,0.0000,0.0000

## ri_dfbetas_fresh :: uzy_DL/dfbetas/default/print

- Type: print; kind A; value case uzy_DL/dfbetas/default (PASS).
- Verdict: **set aside under R3**.
- Note: The port prints the sign of a rounding zero differently from R in 8 printed numbers (R 0.0000, port -0.0000; the values are R 1.8056103336373845e-15, port -9.0280516681869225e-16, both zero up to round-off, well inside the absolute floor 1e-12); the minus sign also shifts the column padding. The 25 numbers of the same call match R within the record tolerance (0 outside). Under the 1e-12 jitter R itself prints either sign: the port's sign in 7 to 15 of 20 seeds per number.

R text and port text, lines that differ:

```
line 3
  R   |1  0.0000
  port|1 -0.0000
line 4
  R   |2 -0.0000
  port|2  0.0000
line 5
  R   |3  0.0000
  port|3 -0.0000
line 6
  R   |4  0.0000
  port|4 -0.0000
line 7
  R   |5  0.0000
  port|5 -0.0000
line 8
  R   |6 -0.0000
  port|6  0.0000
line 9
  R   |7  0.0000
  port|7 -0.0000
line 10
  R   |8  0.0000
  port|8 -0.0000
```

Differing printed numbers and the quantity behind each (R re-run at 17 digits, port as stored):

- token 2: R 0.0000, port -0.0000 [sign-of-zero]; .result.intrcpt[0]: R 1.8056103336373845e-15, port -9.0280516681869225e-16; R's printed token per seed 1..20: -0.0000,0.0000,-0.0000,0.0000,-0.0000,0.0000,0.0000,-0.0000,0.0000,0.0000,0.0000,0.0000,-0.0000,-0.0000,0.0000,0.0000,0.0000,0.0000,-0.0000,0.0000
- token 4: R -0.0000, port 0.0000 [sign-of-zero]; .result.intrcpt[0]: R 1.8056103336373845e-15, port -9.0280516681869225e-16; R's printed token per seed 1..20: -0.0000,0.0000,0.0000,-0.0000,0.0000,0.0000,-0.0000,0.0000,0.0000,-0.0000,0.0000,-0.0000,-0.0000,-0.0000,0.0000,-0.0000,0.0000,-0.0000,-0.0000,-0.0000
- token 6: R 0.0000, port -0.0000 [sign-of-zero]; .result.intrcpt[0]: R 1.8056103336373845e-15, port -9.0280516681869225e-16; R's printed token per seed 1..20: 0.0000,-0.0000,-0.0000,0.0000,0.0000,-0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,-0.0000,0.0000,0.0000,0.0000,-0.0000,-0.0000,0.0000,0.0000,-0.0000
- token 8: R 0.0000, port -0.0000 [sign-of-zero]; .result.intrcpt[0]: R 1.8056103336373845e-15, port -9.0280516681869225e-16; R's printed token per seed 1..20: 0.0000,-0.0000,0.0000,0.0000,-0.0000,0.0000,-0.0000,0.0000,-0.0000,-0.0000,-0.0000,0.0000,0.0000,0.0000,-0.0000,0.0000,-0.0000,-0.0000,0.0000,0.0000
- token 10: R 0.0000, port -0.0000 [sign-of-zero]; .result.intrcpt[0]: R 1.8056103336373845e-15, port -9.0280516681869225e-16; R's printed token per seed 1..20: 0.0000,-0.0000,0.0000,-0.0000,-0.0000,0.0000,0.0000,0.0000,-0.0000,0.0000,0.0000,0.0000,-0.0000,0.0000,-0.0000,0.0000,0.0000,-0.0000,-0.0000,-0.0000
- token 12: R -0.0000, port 0.0000 [sign-of-zero]; .result.intrcpt[0]: R 1.8056103336373845e-15, port -9.0280516681869225e-16; R's printed token per seed 1..20: 0.0000,0.0000,-0.0000,-0.0000,0.0000,-0.0000,-0.0000,0.0000,-0.0000,0.0000,-0.0000,-0.0000,-0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,-0.0000,-0.0000
- token 14: R 0.0000, port -0.0000 [sign-of-zero]; .result.intrcpt[0]: R 1.8056103336373845e-15, port -9.0280516681869225e-16; R's printed token per seed 1..20: -0.0000,-0.0000,-0.0000,-0.0000,0.0000,-0.0000,-0.0000,-0.0000,0.0000,-0.0000,-0.0000,0.0000,-0.0000,-0.0000,-0.0000,0.0000,-0.0000,-0.0000,-0.0000,0.0000
- token 16: R 0.0000, port -0.0000 [sign-of-zero]; .result.intrcpt[0]: R 1.8056103336373845e-15, port -9.0280516681869225e-16; R's printed token per seed 1..20: -0.0000,0.0000,-0.0000,-0.0000,-0.0000,-0.0000,0.0000,-0.0000,0.0000,-0.0000,0.0000,-0.0000,0.0000,-0.0000,-0.0000,-0.0000,-0.0000,0.0000,0.0000,0.0000

## ri_dfbetas_fresh :: uzy_REML/dfbetas/default/print

- Type: print; kind B; value case uzy_REML/dfbetas/default (PASS).
- Verdict: **set aside under R3**.
- Note: The port prints the sign of a rounding zero differently from R in 8 printed numbers (R 0.0000, port -0.0000; the values are R 1.8056103336373845e-15, port -9.0280516681869225e-16, both zero up to round-off, well inside the absolute floor 1e-12); the minus sign also shifts the column padding. The 25 numbers of the same call match R within the record tolerance (0 outside). Under the 1e-12 jitter R itself prints either sign: the port's sign in 7 to 15 of 20 seeds per number.

R text and port text, lines that differ:

```
line 3
  R   |1  0.0000
  port|1 -0.0000
line 4
  R   |2 -0.0000
  port|2  0.0000
line 5
  R   |3  0.0000
  port|3 -0.0000
line 6
  R   |4  0.0000
  port|4 -0.0000
line 7
  R   |5  0.0000
  port|5 -0.0000
line 8
  R   |6 -0.0000
  port|6  0.0000
line 9
  R   |7  0.0000
  port|7 -0.0000
line 10
  R   |8  0.0000
  port|8 -0.0000
```

Differing printed numbers and the quantity behind each (R re-run at 17 digits, port as stored):

- token 2: R 0.0000, port -0.0000 [sign-of-zero]; .result.intrcpt[0]: R 1.8056103336373845e-15, port -9.0280516681869225e-16; R's printed token per seed 1..20: -0.0000,0.0000,-0.0000,0.0000,-0.0000,0.0000,0.0000,-0.0000,0.0000,0.0000,0.0000,0.0000,-0.0000,-0.0000,0.0000,0.0000,0.0000,0.0000,-0.0000,0.0000
- token 4: R -0.0000, port 0.0000 [sign-of-zero]; .result.intrcpt[0]: R 1.8056103336373845e-15, port -9.0280516681869225e-16; R's printed token per seed 1..20: -0.0000,0.0000,0.0000,-0.0000,0.0000,0.0000,-0.0000,0.0000,0.0000,-0.0000,0.0000,-0.0000,-0.0000,-0.0000,0.0000,-0.0000,0.0000,-0.0000,-0.0000,-0.0000
- token 6: R 0.0000, port -0.0000 [sign-of-zero]; .result.intrcpt[0]: R 1.8056103336373845e-15, port -9.0280516681869225e-16; R's printed token per seed 1..20: 0.0000,-0.0000,-0.0000,0.0000,0.0000,-0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,-0.0000,0.0000,0.0000,0.0000,-0.0000,-0.0000,0.0000,0.0000,-0.0000
- token 8: R 0.0000, port -0.0000 [sign-of-zero]; .result.intrcpt[0]: R 1.8056103336373845e-15, port -9.0280516681869225e-16; R's printed token per seed 1..20: 0.0000,-0.0000,0.0000,0.0000,-0.0000,0.0000,-0.0000,0.0000,-0.0000,-0.0000,-0.0000,0.0000,0.0000,0.0000,-0.0000,0.0000,-0.0000,-0.0000,0.0000,0.0000
- token 10: R 0.0000, port -0.0000 [sign-of-zero]; .result.intrcpt[0]: R 1.8056103336373845e-15, port -9.0280516681869225e-16; R's printed token per seed 1..20: 0.0000,-0.0000,0.0000,-0.0000,-0.0000,0.0000,0.0000,0.0000,-0.0000,0.0000,0.0000,0.0000,-0.0000,0.0000,-0.0000,0.0000,0.0000,-0.0000,-0.0000,-0.0000
- token 12: R -0.0000, port 0.0000 [sign-of-zero]; .result.intrcpt[0]: R 1.8056103336373845e-15, port -9.0280516681869225e-16; R's printed token per seed 1..20: 0.0000,0.0000,-0.0000,-0.0000,0.0000,-0.0000,-0.0000,0.0000,-0.0000,0.0000,-0.0000,-0.0000,-0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,-0.0000,-0.0000
- token 14: R 0.0000, port -0.0000 [sign-of-zero]; .result.intrcpt[0]: R 1.8056103336373845e-15, port -9.0280516681869225e-16; R's printed token per seed 1..20: -0.0000,-0.0000,-0.0000,-0.0000,0.0000,-0.0000,-0.0000,-0.0000,0.0000,-0.0000,-0.0000,0.0000,-0.0000,-0.0000,-0.0000,0.0000,-0.0000,-0.0000,-0.0000,0.0000
- token 16: R 0.0000, port -0.0000 [sign-of-zero]; .result.intrcpt[0]: R 1.8056103336373845e-15, port -9.0280516681869225e-16; R's printed token per seed 1..20: -0.0000,0.0000,-0.0000,-0.0000,-0.0000,-0.0000,0.0000,-0.0000,0.0000,-0.0000,0.0000,-0.0000,0.0000,-0.0000,-0.0000,-0.0000,-0.0000,0.0000,0.0000,0.0000

## ri_dfbetas_fresh :: mv_nest_REML/dfbetas/default/print

- Type: print; kind B; value case mv_nest_REML/dfbetas/default (PASS).
- Verdict: **set aside under R3**.
- Note: R prints 0.29504174 and the port prints 0.29504175 (one unit in the last printed digit) for .result.intrcpt[0]: R 0.29504174360498925, port 0.29504174774030695. The two values are 4.1e-09 apart, inside the record tolerance. The 12 numbers of the same call match R within the record tolerance (kind B, 0 outside). Under the 1e-12 jitter R itself prints the port's token in 12 of 20 seeds.

R text and port text, lines that differ:

```
line 2
  R   |1   0.29504174
  port|1   0.29504175
```

Differing printed numbers and the quantity behind each (R re-run at 17 digits, port as stored):

- token 2: R 0.29504174, port 0.29504175 [one-unit]; .result.intrcpt[0]: R 0.29504174360498925, port 0.29504174774030695; R's printed token per seed 1..20: 0.29504175,0.29504175,0.29504174,0.29504175,0.29504175,0.29504175,0.29504174,0.29504175,0.29504175,0.29504175,0.29504175,0.29504174,0.29504175,0.29504175,0.29504174,0.29504174,0.29504174,0.29504174,0.29504174,0.29504175

## ri_dfbetas_fresh :: mv_nest_m1_ML/dfbetas/default/print

- Type: print; kind B; value case mv_nest_m1_ML/dfbetas/default (PASS).
- Verdict: **not covered, stays failing**.
- Note: Not set aside under rule 3: 4 of the 6 differing printed numbers are one-unit flips of the last printed digit, but 2 differ by more than one unit (-0.48353626 vs -0.48353620, 6 units; 0.31944883 vs 0.31944875, 8 units). The 24 numbers of the same call match R within the record tolerance (kind B, 0 outside). Under the 1e-12 jitter R itself prints the port's token for every one of the 6 differing numbers (in 1 to 8 of 20 seeds), and R's own printed value moves by up to 3.1e-07 (largest port-R gap 8e-08); reaching the port token means R moves at least the gap at every differing number, so rule 1 applied to printed numbers would cover it; rule 3 as written (last-digit flips) does not.

R text and port text, lines that differ:

```
line 7
  R   |6   0.15828064 -0.26622573
  port|6   0.15828065 -0.26622573
line 11
  R   |10 -0.48353626  0.31944883
  port|10 -0.48353620  0.31944875
line 12
  R   |11 -0.03342750 -0.13010656
  port|11 -0.03342749 -0.13010657
line 13
  R   |12  0.45320162 -0.67483506
  port|12  0.45320162 -0.67483507
```

Differing printed numbers and the quantity behind each (R re-run at 17 digits, port as stored):

- token 18: R 0.15828064, port 0.15828065 [one-unit]; .result.intrcpt[5]: R 0.15828064484150131, port 0.15828064505593045; R's printed token per seed 1..20: 0.15828064,0.15828064,0.15828064,0.15828064,0.15828065,0.15828064,0.15828064,0.15828064,0.15828064,0.15828064,0.15828064,0.15828064,0.15828064,0.15828064,0.15828064,0.15828065,0.15828064,0.15828064,0.15828065,0.15828064
- token 30: R -0.48353626, port -0.48353620 [not a one-unit flip]; R's printed token per seed 1..20: -0.48353626,-0.48353626,-0.48353620,-0.48353626,-0.48353626,-0.48353626,-0.48353623,-0.48353621,-0.48353649,-0.48353620,-0.48353632,-0.48353626,-0.48353626,-0.48353626,-0.48353626,-0.48353626,-0.48353619,-0.48353626,-0.48353626,-0.48353621
- token 31: R 0.31944883, port 0.31944875 [not a one-unit flip]; R's printed token per seed 1..20: 0.31944883,0.31944883,0.31944875,0.31944883,0.31944883,0.31944882,0.31944879,0.31944876,0.31944914,0.31944875,0.31944891,0.31944883,0.31944883,0.31944883,0.31944883,0.31944883,0.31944873,0.31944883,0.31944883,0.31944876
- token 33: R -0.03342750, port -0.03342749 [one-unit]; .result.intrcpt[10]: R -0.033427501219575467, port -0.033427490838709217; R's printed token per seed 1..20: -0.03342750,-0.03342750,-0.03342752,-0.03342749,-0.03342751,-0.03342750,-0.03342750,-0.03342750,-0.03342750,-0.03342750,-0.03342751,-0.03342751,-0.03342750,-0.03342751,-0.03342751,-0.03342750,-0.03342750,-0.03342750,-0.03342750,-0.03342750
- token 34: R -0.13010656, port -0.13010657 [one-unit]; .result.x1[10]: R -0.13010656315722932, port -0.13010657495075864; R's printed token per seed 1..20: -0.13010657,-0.13010656,-0.13010654,-0.13010657,-0.13010656,-0.13010656,-0.13010656,-0.13010656,-0.13010656,-0.13010656,-0.13010655,-0.13010656,-0.13010656,-0.13010656,-0.13010655,-0.13010656,-0.13010656,-0.13010656,-0.13010656,-0.13010656
- token 37: R -0.67483506, port -0.67483507 [one-unit]; .result.x1[11]: R -0.67483506494563272, port -0.67483506524134251; R's printed token per seed 1..20: -0.67483506,-0.67483507,-0.67483507,-0.67483506,-0.67483507,-0.67483506,-0.67483507,-0.67483506,-0.67483506,-0.67483506,-0.67483507,-0.67483506,-0.67483506,-0.67483506,-0.67483506,-0.67483507,-0.67483506,-0.67483507,-0.67483507,-0.67483506

