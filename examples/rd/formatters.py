# Examples of R help page formatters (metafor 5.3-4), translated to Python.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "_harness"))
from rdrec import rec, step, data
import numpy as np
import metafor as mf
from metafor import *

# no numbers recorded by R (character output); the calls are executed to check that they run
with step("fmtp1"): fmtp([0.0002, 0.00008], quote=True, digits=4)
with step("fmtp2"): fmtp([0.0002, 0.00008], quote=True, digits=4, equal=True)
with step("fmtp3"): fmtp([0.0002, 0.00008], quote=True, digits=4, equal=True, sep=True)
with step("fmtp4"): fmtp([0.0002, 0.00008], quote=True, digits=4, equal=True, sep=True, add0=True)
with step("fmtp2a"): fmtp2([0.0005, 0.001, 0.002, 0.0423, 0.0543, 0.0578, 0.0623, 0.5329], quote=True)
with step("fmtx1"): fmtx([1.0002, 2.00008, 3.00004], digits=4)
with step("fmtx2"): fmtx([-1, 1], digits=4)
with step("fmtx3"): fmtx([-1, 1], digits=4, flag=" ")
with step("fmtt1"): fmtt(2.45, "z", pval=0.01429, digits=2)
with step("fmtt2"): fmtt(3.45, "z", pval=0.00056, digits=2)
with step("fmtt3"): fmtt(2.45, "t", df=23, pval=0.02232, digits=2)
with step("fmtt4"): fmtt(3.45, "t", df=23, pval=0.00218, digits=2)
with step("fmtt5"): fmtt(3.45, "t", df=23, pval=0.00218, digits=2, format=2)
with step("fmtt6"): fmtt(46.23, "Q", df=29, pval=0.0226, digits=2)
with step("fmtt7"): fmtt(46.23, "Q", df=29, pval=0.0226, digits=2, format=2)
with step("fmtt8"): fmtt(8.75, "F", df1=2, df2=35, pval=0.00083, digits=[2, 3])
with step("fmtt9"): fmtt(8.75, "F", df1=2, df2=35, pval=0.00083, digits=[2, 3], format=2, pname="p")
with step("fmtt10"): fmtt(8.75, "F", df1=2, df2=35, pval=0.00083, digits=[2, 3], format=2, pname="p", sep=False)

# examples for fmtp()
# example for fmtp2()
# examples for fmtx()
# examples for fmtt()