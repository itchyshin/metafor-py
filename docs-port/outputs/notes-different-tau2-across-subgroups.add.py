print(fit_common)
for g, f in zip((1, 2, 3, 4), fit_sub):
    print("grade", g, "k =", f.k, "tau2 =", f.tau2)
print(fit_diag)
print(pred)
print(lrt)
print("tau2 by grade (location-scale model):", tau2_by_grade)
print(fit_perm)
