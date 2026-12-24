"""E2b (19 December 2026): rows of the opt-out table for the names that become Measured in E2b (profile, plot_profile, llplot, plot_selmodel), from the same two dumps as the E2 table
(labels/dump-default2.json = the E2 records, labels/dump-optout.json = the same lanes run on 17 December 2026 with METAFOR_MV_RLINALG=0, METAFOR_GLM_VECLIB=0 and METAFOR_GLMM_EXACT=0 set together).
A row is written for every group of such a name that had an opt-out run; a group without one is listed with opt-out 'not run'.  Usage: optout_flips_e2b.py <labels dir> <out.tsv>"""
import json, sys, os
lab, out = sys.argv[1:3]
a = json.load(open(os.path.join(lab, "dump-default2.json"))); b = json.load(open(os.path.join(lab, "dump-optout.json")))
no = set(json.load(open(os.path.join(lab, "no-optout-coverage.json")))["groups_without_optout_run"])
RETIRED = {"p_profile", "p_llplot"}
with open(out, "w") as fh:
    fh.write("name\tgroup\toptout_run\tpassed_default\tpassed_optout\tfailed_optout_only\tfailed_default_only\tids_optout_only\tids_default_only\n")
    for n in ("profile", "plot_profile", "llplot", "plot_selmodel"):
        for g in a["names"][n]["groups"]:
            if g in RETIRED:
                continue
            ga = a["groups"][g]
            if g in no or g not in b["groups"]:
                fh.write("\t".join([n, g, "not run", str(ga["passes"]), "", "", "", "", ""]) + "\n")
                continue
            gb = b["groups"][g]; fa, fb = set(ga["failed"]), set(gb["failed"])
            fh.write("\t".join([n, g, "run", str(ga["passes"]), str(gb["passes"]), str(len(fb - fa)), str(len(fa - fb)), ";".join(sorted(fb - fa)), ";".join(sorted(fa - fb))]) + "\n")
