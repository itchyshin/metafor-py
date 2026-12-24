# Evidence for render_hc (13 December 2026)

One block per failing case of every covering record. Rules: R1 R unstable, R2 R fault not copied, R3 printed digit flip, R4 glmm optimiser end point; noise = agreed jitter protocol (relative 1e-12 U(-1,1) on every non-integer input, seeds 1 to 20, seed 0 reproduces the stored R result).

## biasall_render_hc :: uk2_DL/hc/default/print

- Type: print; kind A; value case uk2_DL/hc/default (PASS).
- Verdict: **set aside under R3**.
- Note: R prints 0.0171 and the port prints 0.0170 (one unit in the last printed digit) for .tau2.rma[0]: R 0.017050000000000006, port 0.017049999999999999. The value sits on a decimal rounding tie. The 10 numbers of the same call match R within the record tolerance (kind A, 0 outside). Under the 1e-12 jitter R itself prints the port's token in 7 of 20 seeds.

R text and port text, lines that differ:

```
line 3
  R   |rma     DL 0.0171   0.2037 0.1424 -0.0753 0.4827
  port|rma     DL 0.0170   0.2037 0.1424 -0.0753 0.4827
```

Differing printed numbers and the quantity behind each (R re-run at 17 digits, port as stored):

- token 8: R 0.0171, port 0.0170 [one-unit]; .tau2.rma[0]: R 0.017050000000000006, port 0.017049999999999999; R's printed token per seed 1..20: 0.0171,0.0171,0.0171,0.0171,0.0171,0.0170,0.0170,0.0170,0.0170,0.0170,0.0171,0.0171,0.0171,0.0171,0.0170,0.0170,0.0171,0.0171,0.0171,0.0171

## biasall_render_hc :: uk2_DL/hc/transf=exp/print

- Type: print; kind A; value case uk2_DL/hc/transf=exp (PASS).
- Verdict: **set aside under R3**.
- Note: R prints 0.0171 and the port prints 0.0170 (one unit in the last printed digit) for .tau2.rma[0]: R 0.017050000000000006, port 0.017049999999999999. The value sits on a decimal rounding tie. The 10 numbers of the same call match R within the record tolerance (kind A, 0 outside). Under the 1e-12 jitter R itself prints the port's token in 7 of 20 seeds.

R text and port text, lines that differ:

```
line 3
  R   |rma     DL 0.0171   1.2259 0.9274 1.6205
  port|rma     DL 0.0170   1.2259 0.9274 1.6205
```

Differing printed numbers and the quantity behind each (R re-run at 17 digits, port as stored):

- token 7: R 0.0171, port 0.0170 [one-unit]; .tau2.rma[0]: R 0.017050000000000006, port 0.017049999999999999; R's printed token per seed 1..20: 0.0171,0.0171,0.0171,0.0171,0.0171,0.0170,0.0170,0.0170,0.0170,0.0170,0.0171,0.0171,0.0171,0.0171,0.0170,0.0170,0.0171,0.0171,0.0171,0.0171

