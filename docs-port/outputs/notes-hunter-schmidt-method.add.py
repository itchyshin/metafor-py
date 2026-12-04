for name, r in [("REML", res_reml), ("DL", res_dl), ("HS", res_hs), ("HS, weights = n", res_hsn), ("HS, vtype AV, weights = n", res_hsav)]:
    print(name, "tau2 =", r.tau2, "estimate =", float(r.beta[0]), "se =", float(r.se[0]))
print("weights (percent), first three studies:", w_iv, w_n)
print("bare-bones tau2:", tau2_bare, " HS by hand:", tau2_hand)
