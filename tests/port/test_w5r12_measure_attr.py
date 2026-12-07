"""w5r12 py-A: fit.measure of rma()/rma_mv() when yi comes from a bundled escalc data set.

R 4.6.0 + metafor 5.3-4 (lane planning/w5/py-measure-attr-r2):
  rma(d$yi, d$vi)  -> measure = 'measure' attribute of the yi vector (dat.begg1989: PR, dat.berkey1998: MD)
  rma_mv(d$yi, d$vi) likewise
  rma(y2i, v2i, data = copy of dat.ishak2007) -> every yi column has its own attribute (MD)
"""
import metafor as mf


def test_rma_vec_measure():
    d = mf.load_dataset("dat.begg1989")
    assert mf.rma(d["yi"], d["vi"]).measure == "PR"


def test_rma_mv_vec_measure():
    d = mf.load_dataset("dat.berkey1998")
    assert mf.rma_mv(d["yi"], d["vi"]).measure == "MD"


def test_ishak_each_yi_column():
    d = mf.load_dataset("dat.ishak2007")
    for y, v in (("y1i", "v1i"), ("y2i", "v2i"), ("y3i", "v3i"), ("y4i", "v4i")):
        assert mf.rma(y, v, data=mf.copy_escalc(d)).measure == "MD"
