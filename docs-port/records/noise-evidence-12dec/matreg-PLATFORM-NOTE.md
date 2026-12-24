# Platform note for the Python matreg fixes (13 December 2026)

The matreg nearPD fixes (commit fc082a3a: LAPACK dsyevr eigen decomposition, upper triangle copied down as R's dpoMatrix does, dpotrf/dpotri inverse) make this package's nearPD output
bit-equal to R's on macOS arm64 only. The stored R results were made on this Mac, and so was this post-fix rerun (Python side only, committed source, not blind).

On the Totoro box (x86, OpenBLAS, glibc libm) the batch review found the last bits differ: np.array_equal on the nearPD matrix fails, and the ill-conditioned fits
(matreg with R, n and nearpd = TRUE, condition number about 1e8 after nearPD) differ from R by about 9.4e-9 relative. The tests in the commit (tests/test_r21_matreg_deep.py) compare with a stated tolerance (_close_B), not bit equality,
and the commit message records that Totoro's suite run out31 had no new failure.

So: any "matches R" count for matreg quoted from the stored R results holds on macOS arm64. On another platform, the one printed case (matreg/ok/R-V-nearpd/print, set aside by the
jitter evidence) is not the only place a last-bit difference can show; the value cases of the ill-conditioned fits would sit at about 1e-8 relative.

The comparison records were not rerun on Totoro for that reason (the R oracle is Mac-made; a Totoro rerun would measure the platform, not the commit).
