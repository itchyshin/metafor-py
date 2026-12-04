print("rma():", uni.I2, " rma_mv + i2_mv:", i2_a["I2"], i2_a["H2"])
print("with year: rma():", uni_m.I2, " rma_mv + i2_mv:", i2_b["I2"])
print("three levels: total I2 =", i2_c["I2"], " district =", I2_district, " school =", I2_school)
print("two outcomes: overall", i2_d["I2"], " by outcome:", {k: v["I2"] for k, v in i2_d["by"].items()}, " covariances dropped:", i2_d0["I2"])
