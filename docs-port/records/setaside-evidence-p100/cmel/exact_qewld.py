"""Independent exact QE.Wld of the CM.EL fits of P2 (20 Dec 2026).  Uses neither metafor nor this package: 40-digit mpmath arithmetic on the definition.
In the saturated model each study has its own log odds ratio t_i.  Its conditional likelihood is Fisher's noncentral hypergeometric distribution of the first cell a given the margins, so the estimate solves
E_t[a] = a_i and the information is Var_t(a).  The studies are independent, so the Wald statistic of "all t_i equal" is  sum I_i (t_i - tw)^2  with  tw = sum I_i t_i / sum I_i.
Usage: python exact_qewld.py   (writes exact-qewld.tsv next to this file)"""
import os
import mpmath as mp
mp.mp.dps = 40
BCG = dict(tpos=[4, 6, 3, 62, 33, 180, 8, 505, 29, 17, 186, 5, 27], tneg=[119, 300, 228, 13536, 5036, 1361, 2537, 87886, 7470, 1699, 50448, 2493, 16886],
           cpos=[11, 29, 11, 248, 47, 372, 10, 499, 45, 65, 141, 3, 29], cneg=[128, 274, 209, 12619, 5761, 1079, 619, 87892, 7232, 1600, 27197, 2338, 17825])
PCT = dict(tpos=[10, 8, 15, 3, 12, 7, 9, 20], tneg=[90, 92, 85, 97, 88, 93, 91, 80], cpos=[5, 9, 6, 7, 4, 10, 8, 12], cneg=[95, 91, 94, 93, 96, 90, 92, 88])


def one(a, b, c, d):
    n1, n2, m = a + b, c + d, a + c
    lo, hi = max(0, m - n2), min(n1, m)
    # terms relative to x = a, by the exact ratio recursion; terms below 1e-35 of the largest are cut
    def moments(t):
        psi = mp.exp(t)
        def ratio(x):  # f(x+1)/f(x)
            return psi * (n1 - x) * (m - x) / ((x + 1) * (n2 - m + x + 1))
        s0, s1, s2 = mp.mpf(1), mp.mpf(0), mp.mpf(0)
        for step, end in ((1, hi), (-1, lo)):
            x, w, big = a, mp.mpf(1), mp.mpf(1)
            while x != end:
                w = w * ratio(x) if step == 1 else w / ratio(x - 1)
                x += step
                s0 += w; s1 += w * (x - a); s2 += w * (x - a) ** 2
                big = max(big, w)
                if w < big * mp.mpf("1e-35"):
                    break
        e = s1 / s0
        return e, s2 / s0 - e * e          # E[x - a], Var[x]
    t = mp.log((mp.mpf(a) + 0.5) * (d + 0.5) / ((b + 0.5) * (c + 0.5)))
    for _ in range(100):
        e, v = moments(t)
        step = -e / v
        t += step
        if abs(step) < mp.mpf("1e-28"):
            break
    e, v = moments(t)
    assert abs(e) < mp.mpf("1e-20"), e
    return t, v


def wald(d):
    r = [one(*x) for x in zip(d["tpos"], d["tneg"], d["cpos"], d["cneg"])]
    tw = sum(v * t for t, v in r) / sum(v for _, v in r)
    return sum(v * (t - tw) ** 2 for t, v in r)


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "exact-qewld.tsv")
    with open(out, "w") as fh:
        fh.write("data\tQE.Wld\n")
        for name, d in (("bcg", BCG), ("pcT", PCT)):
            q = wald(d)
            fh.write(f"{name}\t{mp.nstr(q, 17)}\n")
            print(name, mp.nstr(q, 17))
