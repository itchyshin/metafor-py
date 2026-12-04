# Python signatures of public metafor functions: JSON {name: [params]}
import inspect, json, os, sys
WORK = os.path.expanduser(os.environ.get("METAFOR_WORK", "~/metafor-work"))   # folder that holds content-shared
import metafor
out = {}
for n in open(WORK + "/content-shared/diagram-tips-features/_funcs.txt").read().split():
    k = n.replace(".", "_")
    f = getattr(metafor, k, None)
    if callable(f):
        try: out[n] = [(p.name, "**" if p.kind == p.VAR_KEYWORD else "*" if p.kind == p.VAR_POSITIONAL else "") for p in inspect.signature(f).parameters.values()]
        except (ValueError, TypeError): out[n] = None
json.dump(out, open(WORK + "/content-shared/diagram-tips-features/sigs-python.json", "w"))
