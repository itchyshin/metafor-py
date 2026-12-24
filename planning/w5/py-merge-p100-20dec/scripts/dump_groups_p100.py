"""py-merge-p100-20dec (from py-e2-16dec/scripts/dump_groups.py, with the file id of each group): dump_groups_p100.py <out.json>, run from the repo root of a tree."""
import sys, os, json
sys.path.insert(0, os.path.join(os.getcwd(), "docs-port"))
if len(sys.argv) > 2 and sys.argv[2] == "--fr-only":
    import fresh_records as FR
    F = FR.build()
    out = {"groups": {k: {"failed": sorted(v.get("failed_ids") or []), "cases": v.get("cases"), "passes": v.get("passes"), "file_id": v.get("file_id")} for k, v in F.items()},
           "names": json.load(open(sys.argv[3]))["names"]}
    json.dump(out, open(sys.argv[1], "w"), indent=1)
    print(len(out["groups"]), "groups (fresh_records only)")
    sys.exit(0)
import gen
out = {"groups": {k: {"failed": sorted(v.get("failed_ids") or []), "cases": v.get("cases"), "passes": v.get("passes"), "file_id": v.get("file_id")} for k, v in gen.FRESH.items()},
       "names": {n: {"groups": list(gen.ASSIGN[n][1]), "label": gen.name_display(n)} for n in gen.ASSIGN}}
json.dump(out, open(sys.argv[1], "w"), indent=1)
print(len(out["groups"]), "groups,", len(out["names"]), "names")
# --fr-only <names from dump.json>: the groups from fresh_records.build() alone (the opt-out tree, where gen.py stops at the retire guards because retired cases fail again), the names copied from a dump of the
# default tree (same assignment of groups to names)
