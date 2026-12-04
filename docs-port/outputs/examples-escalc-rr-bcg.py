from metafor import load_dataset, escalc

bcg = load_dataset("dat.bcg")
dat = escalc(measure="RR", ai=bcg["tpos"], bi=bcg["tneg"], ci=bcg["cpos"], di=bcg["cneg"])

print("     yi      vi")
for i, (y, v) in enumerate(zip(dat["yi"], dat["vi"]), start=1):
    print(f"{i:>2} {y:8.4f} {v:7.4f}")
