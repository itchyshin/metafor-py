# Evidence for leave1out (13 December 2026)

One block per failing case of every covering record. Rules: R1 R unstable, R2 R fault not copied, R3 printed digit flip, R4 glmm optimiser end point; noise = agreed jitter protocol (relative 1e-12 U(-1,1) on every non-integer input, seeds 1 to 20, seed 0 reproduces the stored R result).

## biasall_leave1out :: u_DL_wts/leave1out/default/print

- Type: print; kind A; value case u_DL_wts/leave1out/default (PASS).
- Verdict: **set aside under R3**.
- Note: R prints 0.4338 and the port prints 0.4337 (one unit in the last printed digit) for .estimate[5]: R 0.43375000000000002, port 0.43374999999999997. The value sits on a decimal rounding tie. The 110 numbers of the same call match R within the record tolerance (kind A, 0 outside). Under the 1e-12 jitter R itself prints the port's token in 10 of 20 seeds.

R text and port text, lines that differ:

```
line 8
  R   |-6    0.4338 0.1200 3.6152 0.0003 0.1986 0.6689 20.4236 0.0088 0.0368 60.8296
  port|-6    0.4337 0.1200 3.6152 0.0003 0.1986 0.6689 20.4236 0.0088 0.0368 60.8296
```

Differing printed numbers and the quantity behind each (R re-run at 17 digits, port as stored):

- token 66: R 0.4338, port 0.4337 [one-unit]; .estimate[5]: R 0.43375000000000002, port 0.43374999999999997; R's printed token per seed 1..20: 0.4338,0.4337,0.4337,0.4338,0.4338,0.4338,0.4337,0.4337,0.4337,0.4337,0.4337,0.4337,0.4338,0.4338,0.4338,0.4338,0.4337,0.4337,0.4338,0.4338

## biasall_leave1out :: uk3_REML/leave1out/default/print

- Type: print; kind B; value case uk3_REML/leave1out/default (PASS).
- Verdict: **set aside under R3**.
- Note: R prints 0.1114 and the port prints 0.1115 (one unit in the last printed digit) for .tau2[0]: R 0.11144999999999997, port 0.11145000000000004. The value sits on a decimal rounding tie. The 33 numbers of the same call match R within the record tolerance (kind B, 0 outside). Under the 1e-12 jitter R itself prints the port's token in 12 of 20 seeds.

R text and port text, lines that differ:

```
line 3
  R   |-1   0.3266 0.2767 1.1804 0.2378 -0.2157 0.8688 3.1853 0.0743 0.1114 68.6057
  port|-1   0.3266 0.2767 1.1804 0.2378 -0.2157 0.8688 3.1853 0.0743 0.1115 68.6057
```

Differing printed numbers and the quantity behind each (R re-run at 17 digits, port as stored):

- token 19: R 0.1114, port 0.1115 [one-unit]; .tau2[0]: R 0.11144999999999997, port 0.11145000000000004; R's printed token per seed 1..20: 0.1114,0.1115,0.1115,0.1115,0.1115,0.1114,0.1115,0.1114,0.1115,0.1115,0.1115,0.1114,0.1115,0.1114,0.1115,0.1114,0.1114,0.1115,0.1115,0.1114

## biasall_leave1out :: uk3_REML/leave1out/transf=exp/print

- Type: print; kind B; value case uk3_REML/leave1out/transf=exp (PASS).
- Verdict: **set aside under R3**.
- Note: R prints 0.1114 and the port prints 0.1115 (one unit in the last printed digit) for .tau2[0]: R 0.11144999999999997, port 0.11145000000000004. The value sits on a decimal rounding tie. The 33 numbers of the same call match R within the record tolerance (kind B, 0 outside). Under the 1e-12 jitter R itself prints the port's token in 12 of 20 seeds.

R text and port text, lines that differ:

```
line 3
  R   |-1   1.3862 1.1804 0.2378 0.8060 2.3841 3.1853 0.0743 0.1114 68.6057 3.1853
  port|-1   1.3862 1.1804 0.2378 0.8060 2.3841 3.1853 0.0743 0.1115 68.6057 3.1853
```

Differing printed numbers and the quantity behind each (R re-run at 17 digits, port as stored):

- token 18: R 0.1114, port 0.1115 [one-unit]; .tau2[0]: R 0.11144999999999997, port 0.11145000000000004; R's printed token per seed 1..20: 0.1114,0.1115,0.1115,0.1115,0.1115,0.1114,0.1115,0.1114,0.1115,0.1115,0.1115,0.1114,0.1115,0.1114,0.1115,0.1114,0.1114,0.1115,0.1115,0.1114

## biasall_leave1out :: ueqv_DL/leave1out/default/print

- Type: print; kind A; value case ueqv_DL/leave1out/default (PASS).
- Verdict: **set aside under R3**.
- Note: 4 printed numbers differ, each by one unit in the last printed digit (first: R 0.0978, port 0.0979, quantity .tau2[0]: R 0.097849999999999965, port 0.097850000000000006). The value sits on a decimal rounding tie. The 110 numbers of the same call match R within the record tolerance (kind A, 0 outside). Under the 1e-12 jitter R itself prints the port's token in 9 of 20 seeds.

R text and port text, lines that differ:

```
line 3
  R   |-1    0.3700 0.1238 2.9896 0.0028 0.1274 0.6126 27.5700 0.0006 0.0978 70.9830
  port|-1    0.3700 0.1238 2.9896 0.0028 0.1274 0.6126 27.5700 0.0006 0.0979 70.9830
line 8
  R   |-6    0.3133 0.1029 3.0442 0.0023 0.1116 0.5151 19.0700 0.0145 0.0553 58.0493
  port|-6    0.3133 0.1029 3.0442 0.0023 0.1116 0.5151 19.0700 0.0145 0.0554 58.0493
line 9
  R   |-7    0.3967 0.1215 3.2649 0.0011 0.1585 0.6348 26.5700 0.0008 0.0928 69.8909
  port|-7    0.3967 0.1215 3.2649 0.0011 0.1585 0.6348 26.5700 0.0008 0.0929 69.8909
line 14
  R   |-1  3.4462
  port|-1  3.4463
```

Differing printed numbers and the quantity behind each (R re-run at 17 digits, port as stored):

- token 19: R 0.0978, port 0.0979 [one-unit]; .tau2[0]: R 0.097849999999999965, port 0.097850000000000006; R's printed token per seed 1..20: 0.0979,0.0979,0.0978,0.0978,0.0978,0.0978,0.0978,0.0979,0.0979,0.0979,0.0979,0.0978,0.0978,0.0978,0.0979,0.0979,0.0979,0.0978,0.0978,0.0978
- token 74: R 0.0553, port 0.0554 [one-unit]; .tau2[5]: R 0.055349999999999996, port 0.055350000000000003; R's printed token per seed 1..20: 0.0553,0.0553,0.0554,0.0553,0.0553,0.0553,0.0554,0.0553,0.0554,0.0554,0.0554,0.0553,0.0553,0.0554,0.0553,0.0554,0.0554,0.0553,0.0553,0.0553
- token 85: R 0.0928, port 0.0929 [one-unit]; .tau2[6]: R 0.092849999999999988, port 0.092850000000000016; R's printed token per seed 1..20: 0.0929,0.0929,0.0928,0.0928,0.0928,0.0928,0.0928,0.0929,0.0929,0.0929,0.0929,0.0928,0.0928,0.0928,0.0929,0.0929,0.0929,0.0928,0.0928,0.0928
- token 122: R 3.4462, port 3.4463 [one-unit]; .H2[0]: R 3.4462499999999996, port 3.44625; R's printed token per seed 1..20: 3.4463,3.4463,3.4462,3.4462,3.4462,3.4462,3.4462,3.4463,3.4463,3.4463,3.4463,3.4462,3.4462,3.4462,3.4462,3.4463,3.4462,3.4462,3.4462,3.4462

## biasall_leave1out :: ueqv_DL/leave1out/transf=exp/print

- Type: print; kind A; value case ueqv_DL/leave1out/transf=exp (PASS).
- Verdict: **set aside under R3**.
- Note: 4 printed numbers differ, each by one unit in the last printed digit (first: R 0.0978, port 0.0979, quantity .tau2[0]: R 0.097849999999999965, port 0.097850000000000006). The value sits on a decimal rounding tie. The 110 numbers of the same call match R within the record tolerance (kind A, 0 outside). Under the 1e-12 jitter R itself prints the port's token in 9 of 20 seeds.

R text and port text, lines that differ:

```
line 3
  R   |-1    1.4477 2.9896 0.0028 1.1359 1.8452 27.5700 0.0006 0.0978 70.9830 3.4462
  port|-1    1.4477 2.9896 0.0028 1.1359 1.8452 27.5700 0.0006 0.0979 70.9830 3.4463
line 8
  R   |-6    1.3680 3.0442 0.0023 1.1181 1.6738 19.0700 0.0145 0.0553 58.0493 2.3838
  port|-6    1.3680 3.0442 0.0023 1.1181 1.6738 19.0700 0.0145 0.0554 58.0493 2.3838
line 9
  R   |-7    1.4869 3.2649 0.0011 1.1718 1.8866 26.5700 0.0008 0.0928 69.8909 3.3213
  port|-7    1.4869 3.2649 0.0011 1.1718 1.8866 26.5700 0.0008 0.0929 69.8909 3.3213
```

Differing printed numbers and the quantity behind each (R re-run at 17 digits, port as stored):

- token 18: R 0.0978, port 0.0979 [one-unit]; .tau2[0]: R 0.097849999999999965, port 0.097850000000000006; R's printed token per seed 1..20: 0.0979,0.0979,0.0978,0.0978,0.0978,0.0978,0.0978,0.0979,0.0979,0.0979,0.0979,0.0978,0.0978,0.0978,0.0979,0.0979,0.0979,0.0978,0.0978,0.0978
- token 20: R 3.4462, port 3.4463 [one-unit]; .H2[0]: R 3.4462499999999996, port 3.44625; R's printed token per seed 1..20: 3.4463,3.4463,3.4462,3.4462,3.4462,3.4462,3.4462,3.4463,3.4463,3.4463,3.4463,3.4462,3.4462,3.4462,3.4462,3.4463,3.4462,3.4462,3.4462,3.4462
- token 73: R 0.0553, port 0.0554 [one-unit]; .tau2[5]: R 0.055349999999999996, port 0.055350000000000003; R's printed token per seed 1..20: 0.0553,0.0553,0.0554,0.0553,0.0553,0.0553,0.0554,0.0553,0.0554,0.0554,0.0554,0.0553,0.0553,0.0554,0.0553,0.0554,0.0554,0.0553,0.0553,0.0553
- token 84: R 0.0928, port 0.0929 [one-unit]; .tau2[6]: R 0.092849999999999988, port 0.092850000000000016; R's printed token per seed 1..20: 0.0929,0.0929,0.0928,0.0928,0.0928,0.0928,0.0928,0.0929,0.0929,0.0929,0.0929,0.0928,0.0928,0.0928,0.0929,0.0929,0.0929,0.0928,0.0928,0.0928

