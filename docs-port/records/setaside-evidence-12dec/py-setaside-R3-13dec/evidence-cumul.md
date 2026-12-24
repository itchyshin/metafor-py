# Evidence for cumul (13 December 2026)

One block per failing case of every covering record. Rules: R1 R unstable, R2 R fault not copied, R3 printed digit flip, R4 glmm optimiser end point; noise = agreed jitter protocol (relative 1e-12 U(-1,1) on every non-integer input, seeds 1 to 20, seed 0 reproduces the stored R result).

## biasall_cumul :: u_DL/cumul/default/print

- Type: print; kind A; value case u_DL/cumul/default (PASS).
- Verdict: **set aside under R3**.
- Note: R prints 0.0171 and the port prints 0.0170 (one unit in the last printed digit) for .tau2[1]: R 0.017050000000000006, port 0.017049999999999999. The value sits on a decimal rounding tie. The 130 numbers of the same call match R within the record tolerance (kind A, 0 outside). Under the 1e-12 jitter R itself prints the port's token in 12 of 20 seeds.

R text and port text, lines that differ:

```
line 4
  R   |2   2   0.2037 0.1424 1.4309 0.1525 -0.0753 0.4827  1.5500 0.2131 0.0171
  port|2   2   0.2037 0.1424 1.4309 0.1525 -0.0753 0.4827  1.5500 0.2131 0.0170
```

Differing printed numbers and the quantity behind each (R re-run at 17 digits, port as stored):

- token 31: R 0.0171, port 0.0170 [one-unit]; .tau2[1]: R 0.017050000000000006, port 0.017049999999999999; R's printed token per seed 1..20: 0.0170,0.0171,0.0170,0.0171,0.0170,0.0171,0.0170,0.0170,0.0171,0.0170,0.0170,0.0170,0.0171,0.0171,0.0170,0.0171,0.0170,0.0170,0.0170,0.0171

## biasall_cumul :: u_DL/cumul/transf=exp/print

- Type: print; kind A; value case u_DL/cumul/transf=exp (PASS).
- Verdict: **set aside under R3**.
- Note: R prints 0.0171 and the port prints 0.0170 (one unit in the last printed digit) for .tau2[1]: R 0.017050000000000006, port 0.017049999999999999. The value sits on a decimal rounding tie. The 130 numbers of the same call match R within the record tolerance (kind A, 0 outside). Under the 1e-12 jitter R itself prints the port's token in 12 of 20 seeds.

R text and port text, lines that differ:

```
line 4
  R   |2   2   1.2259 1.4309 0.1525 0.9274 1.6205  1.5500 0.2131 0.0171 35.4839 1.5500
  port|2   2   1.2259 1.4309 0.1525 0.9274 1.6205  1.5500 0.2131 0.0170 35.4839 1.5500
```

Differing printed numbers and the quantity behind each (R re-run at 17 digits, port as stored):

- token 32: R 0.0171, port 0.0170 [one-unit]; .tau2[1]: R 0.017050000000000006, port 0.017049999999999999; R's printed token per seed 1..20: 0.0170,0.0171,0.0170,0.0171,0.0170,0.0171,0.0170,0.0170,0.0171,0.0170,0.0170,0.0170,0.0171,0.0171,0.0170,0.0171,0.0170,0.0170,0.0170,0.0171

## biasall_cumul :: u_DL/cumul/order=cl,collapse=True/print

- Type: print; kind A; value case u_DL/cumul/order=cl,collapse=True (PASS).
- Verdict: **set aside under R3**.
- Note: R prints 0.0171 and the port prints 0.0170 (one unit in the last printed digit) for .tau2[0]: R 0.017050000000000006, port 0.017049999999999999. The value sits on a decimal rounding tie. The 65 numbers of the same call match R within the record tolerance (kind A, 0 outside). Under the 1e-12 jitter R itself prints the port's token in 12 of 20 seeds.

R text and port text, lines that differ:

```
line 3
  R   |1  2   0.2037 0.1424 1.4309 0.1525 -0.0753 0.4827  1.5500 0.2131 0.0171 35.4839
  port|1  2   0.2037 0.1424 1.4309 0.1525 -0.0753 0.4827  1.5500 0.2131 0.0170 35.4839
```

Differing printed numbers and the quantity behind each (R re-run at 17 digits, port as stored):

- token 21: R 0.0171, port 0.0170 [one-unit]; .tau2[0]: R 0.017050000000000006, port 0.017049999999999999; R's printed token per seed 1..20: 0.0170,0.0171,0.0170,0.0171,0.0170,0.0171,0.0170,0.0170,0.0171,0.0170,0.0170,0.0170,0.0171,0.0171,0.0170,0.0171,0.0170,0.0170,0.0170,0.0171

## biasall_cumul :: u_DL_slab/cumul/default/print

- Type: print; kind A; value case u_DL_slab/cumul/default (PASS).
- Verdict: **set aside under R3**.
- Note: R prints 0.0171 and the port prints 0.0170 (one unit in the last printed digit) for .tau2[1]: R 0.017050000000000006, port 0.017049999999999999. The value sits on a decimal rounding tie. The 120 numbers of the same call match R within the record tolerance (kind A, 0 outside). Under the 1e-12 jitter R itself prints the port's token in 12 of 20 seeds.

R text and port text, lines that differ:

```
line 4
  R   |s2   2   0.2037 0.1424 1.4309 0.1525 -0.0753 0.4827  1.5500 0.2131 0.0171
  port|s2   2   0.2037 0.1424 1.4309 0.1525 -0.0753 0.4827  1.5500 0.2131 0.0170
```

Differing printed numbers and the quantity behind each (R re-run at 17 digits, port as stored):

- token 31: R 0.0171, port 0.0170 [one-unit]; .tau2[1]: R 0.017050000000000006, port 0.017049999999999999; R's printed token per seed 1..20: 0.0170,0.0171,0.0170,0.0171,0.0170,0.0171,0.0170,0.0170,0.0171,0.0170,0.0170,0.0170,0.0171,0.0171,0.0170,0.0171,0.0170,0.0170,0.0170,0.0171

## biasall_cumul :: u_DL_slab/cumul/transf=exp/print

- Type: print; kind A; value case u_DL_slab/cumul/transf=exp (PASS).
- Verdict: **set aside under R3**.
- Note: R prints 0.0171 and the port prints 0.0170 (one unit in the last printed digit) for .tau2[1]: R 0.017050000000000006, port 0.017049999999999999. The value sits on a decimal rounding tie. The 120 numbers of the same call match R within the record tolerance (kind A, 0 outside). Under the 1e-12 jitter R itself prints the port's token in 12 of 20 seeds.

R text and port text, lines that differ:

```
line 4
  R   |s2   2   1.2259 1.4309 0.1525 0.9274 1.6205  1.5500 0.2131 0.0171 35.4839
  port|s2   2   1.2259 1.4309 0.1525 0.9274 1.6205  1.5500 0.2131 0.0170 35.4839
```

Differing printed numbers and the quantity behind each (R re-run at 17 digits, port as stored):

- token 30: R 0.0171, port 0.0170 [one-unit]; .tau2[1]: R 0.017050000000000006, port 0.017049999999999999; R's printed token per seed 1..20: 0.0170,0.0171,0.0170,0.0171,0.0170,0.0171,0.0170,0.0170,0.0171,0.0170,0.0170,0.0170,0.0171,0.0171,0.0170,0.0171,0.0170,0.0170,0.0170,0.0171

## biasall_cumul :: u_DL_slab/cumul/order=cl,collapse=True/print

- Type: print; kind A; value case u_DL_slab/cumul/order=cl,collapse=True (PASS).
- Verdict: **set aside under R3**.
- Note: R prints 0.0171 and the port prints 0.0170 (one unit in the last printed digit) for .tau2[0]: R 0.017050000000000006, port 0.017049999999999999. The value sits on a decimal rounding tie. The 65 numbers of the same call match R within the record tolerance (kind A, 0 outside). Under the 1e-12 jitter R itself prints the port's token in 12 of 20 seeds.

R text and port text, lines that differ:

```
line 3
  R   |1  2   0.2037 0.1424 1.4309 0.1525 -0.0753 0.4827  1.5500 0.2131 0.0171 35.4839
  port|1  2   0.2037 0.1424 1.4309 0.1525 -0.0753 0.4827  1.5500 0.2131 0.0170 35.4839
```

Differing printed numbers and the quantity behind each (R re-run at 17 digits, port as stored):

- token 21: R 0.0171, port 0.0170 [one-unit]; .tau2[0]: R 0.017050000000000006, port 0.017049999999999999; R's printed token per seed 1..20: 0.0170,0.0171,0.0170,0.0171,0.0170,0.0171,0.0170,0.0170,0.0171,0.0170,0.0170,0.0170,0.0171,0.0171,0.0170,0.0171,0.0170,0.0170,0.0170,0.0171

## biasall_cumul :: u_DL_wts/cumul/default/print

- Type: print; kind A; value case u_DL_wts/cumul/default (PASS).
- Verdict: **set aside under R3**.
- Note: R prints 0.0171 and the port prints 0.0170 (one unit in the last printed digit) for .tau2[1]: R 0.017050000000000006, port 0.017049999999999999. The value sits on a decimal rounding tie. The 130 numbers of the same call match R within the record tolerance (kind A, 0 outside). Under the 1e-12 jitter R itself prints the port's token in 12 of 20 seeds.

R text and port text, lines that differ:

```
line 4
  R   |2   2   0.3167 0.1817 1.7425 0.0814 -0.0395 0.6729  1.5500 0.2131 0.0171
  port|2   2   0.3167 0.1817 1.7425 0.0814 -0.0395 0.6729  1.5500 0.2131 0.0170
```

Differing printed numbers and the quantity behind each (R re-run at 17 digits, port as stored):

- token 31: R 0.0171, port 0.0170 [one-unit]; .tau2[1]: R 0.017050000000000006, port 0.017049999999999999; R's printed token per seed 1..20: 0.0170,0.0171,0.0170,0.0171,0.0170,0.0171,0.0170,0.0170,0.0171,0.0170,0.0170,0.0170,0.0171,0.0171,0.0170,0.0171,0.0170,0.0170,0.0170,0.0171

## biasall_cumul :: u_DL_wts/cumul/transf=exp/print

- Type: print; kind A; value case u_DL_wts/cumul/transf=exp (PASS).
- Verdict: **set aside under R3**.
- Note: R prints 0.0171 and the port prints 0.0170 (one unit in the last printed digit) for .tau2[1]: R 0.017050000000000006, port 0.017049999999999999. The value sits on a decimal rounding tie. The 130 numbers of the same call match R within the record tolerance (kind A, 0 outside). Under the 1e-12 jitter R itself prints the port's token in 12 of 20 seeds.

R text and port text, lines that differ:

```
line 4
  R   |2   2   1.3725 1.7425 0.0814 0.9612 1.9598  1.5500 0.2131 0.0171 35.4839 1.5500
  port|2   2   1.3725 1.7425 0.0814 0.9612 1.9598  1.5500 0.2131 0.0170 35.4839 1.5500
```

Differing printed numbers and the quantity behind each (R re-run at 17 digits, port as stored):

- token 32: R 0.0171, port 0.0170 [one-unit]; .tau2[1]: R 0.017050000000000006, port 0.017049999999999999; R's printed token per seed 1..20: 0.0170,0.0171,0.0170,0.0171,0.0170,0.0171,0.0170,0.0170,0.0171,0.0170,0.0170,0.0170,0.0171,0.0171,0.0170,0.0171,0.0170,0.0170,0.0170,0.0171

## biasall_cumul :: u_DL_wts/cumul/order=cl,collapse=True/print

- Type: print; kind A; value case u_DL_wts/cumul/order=cl,collapse=True (PASS).
- Verdict: **set aside under R3**.
- Note: R prints 0.0171 and the port prints 0.0170 (one unit in the last printed digit) for .tau2[0]: R 0.017050000000000006, port 0.017049999999999999. The value sits on a decimal rounding tie. The 65 numbers of the same call match R within the record tolerance (kind A, 0 outside). Under the 1e-12 jitter R itself prints the port's token in 12 of 20 seeds.

R text and port text, lines that differ:

```
line 3
  R   |1  2   0.3167 0.1817 1.7425 0.0814 -0.0395 0.6729  1.5500 0.2131 0.0171 35.4839
  port|1  2   0.3167 0.1817 1.7425 0.0814 -0.0395 0.6729  1.5500 0.2131 0.0170 35.4839
```

Differing printed numbers and the quantity behind each (R re-run at 17 digits, port as stored):

- token 21: R 0.0171, port 0.0170 [one-unit]; .tau2[0]: R 0.017050000000000006, port 0.017049999999999999; R's printed token per seed 1..20: 0.0170,0.0171,0.0170,0.0171,0.0170,0.0171,0.0170,0.0170,0.0171,0.0170,0.0170,0.0170,0.0171,0.0171,0.0170,0.0171,0.0170,0.0170,0.0170,0.0171

## biasall_cumul :: uNA_DL/cumul/default/print

- Type: print; kind A; value case uNA_DL/cumul/default (PASS).
- Verdict: **set aside under R3**.
- Note: R prints 0.0171 and the port prints 0.0170 (one unit in the last printed digit) for .tau2[1]: R 0.017050000000000006, port 0.017049999999999999. The value sits on a decimal rounding tie. The 104 numbers of the same call match R within the record tolerance (kind A, 0 outside). Under the 1e-12 jitter R itself prints the port's token in 8 of 20 seeds.

R text and port text, lines that differ:

```
line 4
  R   |2  2   0.2037 0.1424 1.4309 0.1525 -0.0753 0.4827  1.5500 0.2131 0.0171 35.4839
  port|2  2   0.2037 0.1424 1.4309 0.1525 -0.0753 0.4827  1.5500 0.2131 0.0170 35.4839
```

Differing printed numbers and the quantity behind each (R re-run at 17 digits, port as stored):

- token 33: R 0.0171, port 0.0170 [one-unit]; .tau2[1]: R 0.017050000000000006, port 0.017049999999999999; R's printed token per seed 1..20: 0.0170,0.0171,0.0171,0.0171,0.0171,0.0171,0.0171,0.0170,0.0171,0.0171,0.0170,0.0170,0.0171,0.0170,0.0171,0.0170,0.0170,0.0171,0.0170,0.0171

## biasall_cumul :: uNA_DL_excl/cumul/default/print

- Type: print; kind A; value case uNA_DL_excl/cumul/default (PASS).
- Verdict: **set aside under R3**.
- Note: R prints 0.0171 and the port prints 0.0170 (one unit in the last printed digit) for .tau2[1]: R 0.017050000000000006, port 0.017049999999999999. The value sits on a decimal rounding tie. The 104 numbers of the same call match R within the record tolerance (kind A, 0 outside). Under the 1e-12 jitter R itself prints the port's token in 8 of 20 seeds.

R text and port text, lines that differ:

```
line 4
  R   |2  2   0.2037 0.1424 1.4309 0.1525 -0.0753 0.4827  1.5500 0.2131 0.0171 35.4839
  port|2  2   0.2037 0.1424 1.4309 0.1525 -0.0753 0.4827  1.5500 0.2131 0.0170 35.4839
```

Differing printed numbers and the quantity behind each (R re-run at 17 digits, port as stored):

- token 33: R 0.0171, port 0.0170 [one-unit]; .tau2[1]: R 0.017050000000000006, port 0.017049999999999999; R's printed token per seed 1..20: 0.0170,0.0171,0.0171,0.0171,0.0171,0.0171,0.0171,0.0170,0.0171,0.0171,0.0170,0.0170,0.0171,0.0170,0.0171,0.0170,0.0170,0.0171,0.0170,0.0171

## biasall_cumul :: uk2_DL/cumul/default/print

- Type: print; kind A; value case uk2_DL/cumul/default (PASS).
- Verdict: **set aside under R3**.
- Note: R prints 0.0171 and the port prints 0.0170 (one unit in the last printed digit) for .tau2[1]: R 0.017050000000000006, port 0.017049999999999999. The value sits on a decimal rounding tie. The 26 numbers of the same call match R within the record tolerance (kind A, 0 outside). Under the 1e-12 jitter R itself prints the port's token in 7 of 20 seeds.

R text and port text, lines that differ:

```
line 4
  R   |2 2   0.2037 0.1424 1.4309 0.1525 -0.0753 0.4827 1.5500 0.2131 0.0171 35.4839
  port|2 2   0.2037 0.1424 1.4309 0.1525 -0.0753 0.4827 1.5500 0.2131 0.0170 35.4839
```

Differing printed numbers and the quantity behind each (R re-run at 17 digits, port as stored):

- token 33: R 0.0171, port 0.0170 [one-unit]; .tau2[1]: R 0.017050000000000006, port 0.017049999999999999; R's printed token per seed 1..20: 0.0171,0.0171,0.0171,0.0171,0.0171,0.0170,0.0170,0.0170,0.0170,0.0170,0.0171,0.0171,0.0171,0.0171,0.0170,0.0170,0.0171,0.0171,0.0171,0.0171

## biasall_cumul :: uk2_DL/cumul/order=year/print

- Type: print; kind A; value case uk2_DL/cumul/order=year (PASS).
- Verdict: **set aside under R3**.
- Note: R prints 0.0171 and the port prints 0.0170 (one unit in the last printed digit) for .tau2[1]: R 0.017050000000000006, port 0.017049999999999999. The value sits on a decimal rounding tie. The 26 numbers of the same call match R within the record tolerance (kind A, 0 outside). Under the 1e-12 jitter R itself prints the port's token in 7 of 20 seeds.

R text and port text, lines that differ:

```
line 4
  R   |2 2   0.2037 0.1424 1.4309 0.1525 -0.0753 0.4827 1.5500 0.2131 0.0171 35.4839
  port|2 2   0.2037 0.1424 1.4309 0.1525 -0.0753 0.4827 1.5500 0.2131 0.0170 35.4839
```

Differing printed numbers and the quantity behind each (R re-run at 17 digits, port as stored):

- token 33: R 0.0171, port 0.0170 [one-unit]; .tau2[1]: R 0.017050000000000006, port 0.017049999999999999; R's printed token per seed 1..20: 0.0171,0.0171,0.0171,0.0171,0.0171,0.0170,0.0170,0.0170,0.0170,0.0170,0.0171,0.0171,0.0171,0.0171,0.0170,0.0170,0.0171,0.0171,0.0171,0.0171

## biasall_cumul :: uzh_DL/cumul/order=year/print

- Type: print; kind A; value case uzh_DL/cumul/order=year (PASS).
- Verdict: **set aside under R3**.
- Note: R prints 0.2862 and the port prints 0.2863 (one unit in the last printed digit) for .estimate[1]: R 0.28624999999999995, port 0.28625. The value sits on a decimal rounding tie. The 130 numbers of the same call match R within the record tolerance (kind A, 0 outside). Under the 1e-12 jitter R itself prints the port's token in 7 of 20 seeds.

R text and port text, lines that differ:

```
line 4
  R   |3   2   0.2862 0.2372 1.2069 0.2275 -0.1786 0.7511 0.0004 0.9837 0.0000 0.0000
  port|3   2   0.2863 0.2372 1.2069 0.2275 -0.1786 0.7511 0.0004 0.9837 0.0000 0.0000
```

Differing printed numbers and the quantity behind each (R re-run at 17 digits, port as stored):

- token 25: R 0.2862, port 0.2863 [one-unit]; .estimate[1]: R 0.28624999999999995, port 0.28625; R's printed token per seed 1..20: 0.2862,0.2862,0.2863,0.2863,0.2863,0.2862,0.2862,0.2863,0.2862,0.2862,0.2862,0.2863,0.2862,0.2862,0.2862,0.2862,0.2862,0.2862,0.2863,0.2863

## biasall_cumul :: uzh_REML/cumul/order=year/print

- Type: print; kind B; value case uzh_REML/cumul/order=year (PASS).
- Verdict: **set aside under R3**.
- Note: R prints 0.2862 and the port prints 0.2863 (one unit in the last printed digit) for .estimate[1]: R 0.28624999999999995, port 0.28625. The value sits on a decimal rounding tie. The 130 numbers of the same call match R within the record tolerance (kind B, 0 outside). Under the 1e-12 jitter R itself prints the port's token in 7 of 20 seeds.

R text and port text, lines that differ:

```
line 4
  R   |3   2   0.2862 0.2372 1.2069 0.2275 -0.1786 0.7511 0.0004 0.9837 0.0000 0.0000
  port|3   2   0.2863 0.2372 1.2069 0.2275 -0.1786 0.7511 0.0004 0.9837 0.0000 0.0000
```

Differing printed numbers and the quantity behind each (R re-run at 17 digits, port as stored):

- token 25: R 0.2862, port 0.2863 [one-unit]; .estimate[1]: R 0.28624999999999995, port 0.28625; R's printed token per seed 1..20: 0.2862,0.2862,0.2863,0.2863,0.2863,0.2862,0.2862,0.2863,0.2862,0.2862,0.2862,0.2863,0.2862,0.2862,0.2862,0.2862,0.2862,0.2862,0.2863,0.2863

## biasall_cumul :: ueqv_DL/cumul/default/print

- Type: print; kind A; value case ueqv_DL/cumul/default (PASS).
- Verdict: **set aside under R3**.
- Note: R prints 1.9832 and the port prints 1.9833 (one unit in the last printed digit) for .H2[4]: R 1.98325, port 1.9832500000000004. The value sits on a decimal rounding tie. The 130 numbers of the same call match R within the record tolerance (kind A, 0 outside). Under the 1e-12 jitter R itself prints the port's token in 8 of 20 seeds.

R text and port text, lines that differ:

```
line 18
  R   |5  49.5777 1.9832
  port|5  49.5777 1.9833
```

Differing printed numbers and the quantity behind each (R re-run at 17 digits, port as stored):

- token 136: R 1.9832, port 1.9833 [one-unit]; .H2[4]: R 1.98325, port 1.9832500000000004; R's printed token per seed 1..20: 1.9832,1.9832,1.9833,1.9832,1.9833,1.9832,1.9832,1.9832,1.9833,1.9833,1.9833,1.9833,1.9832,1.9832,1.9832,1.9833,1.9832,1.9832,1.9833,1.9832

## biasall_cumul :: ueqv_DL/cumul/order=year/print

- Type: print; kind A; value case ueqv_DL/cumul/order=year (PASS).
- Verdict: **set aside under R3**.
- Note: R prints 27.6262 and the port prints 27.6263 (one unit in the last printed digit) for .Q[9]: R 27.626249999999999, port 27.626250000000002. The value sits on a decimal rounding tie. The 130 numbers of the same call match R within the record tolerance (kind A, 0 outside). Under the 1e-12 jitter R itself prints the port's token in 7 of 20 seeds.

R text and port text, lines that differ:

```
line 12
  R   |9  10   0.3750 0.1108 3.3842 0.0007 0.1578 0.5922 27.6262 0.0011 0.0828 67.4223
  port|9  10   0.3750 0.1108 3.3842 0.0007 0.1578 0.5922 27.6263 0.0011 0.0828 67.4223
```

Differing printed numbers and the quantity behind each (R re-run at 17 digits, port as stored):

- token 127: R 27.6262, port 27.6263 [one-unit]; .Q[9]: R 27.626249999999999, port 27.626250000000002; R's printed token per seed 1..20: 27.6263,27.6263,27.6262,27.6262,27.6262,27.6262,27.6262,27.6263,27.6263,27.6263,27.6263,27.6262,27.6262,27.6262,27.6262,27.6263,27.6262,27.6262,27.6262,27.6262

