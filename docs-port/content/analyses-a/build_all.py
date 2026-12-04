# Rebuild the four page fragments from the results files.
import build_p1, build_p2, build_p3, build_p4
for b in (build_p1, build_p2, build_p3, build_p4):
    print(b.__name__, b.build())
