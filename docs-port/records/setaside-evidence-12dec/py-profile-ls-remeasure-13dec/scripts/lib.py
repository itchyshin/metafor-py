import json, glob, math, re, csv, sys
W='<comparison folders>/'
TOL={'A':(1e-12,1e-10),'B':(1e-8,1e-6)}   # (atol, rtol) as in the lane TOLERANCE.md files
def num(z):
    if z is None: return None
    if isinstance(z,str):
        return {'NaN':float('nan'),'Inf':float('inf'),'-Inf':float('-inf')}.get(z)
    return float(z)
def flat(s, path=''):
    """dict path -> value for every numeric element of a serialised R object (ser format or dict of ser1)."""
    out={}
    if s is None: return out
    if isinstance(s,dict) and 't' in s:
        t=s['t']
        if t=='n':
            for i,z in enumerate(s['v']): out[f'{path}[{i}]']=num(z)
        elif t=='list':
            nm=s.get('names') or [''] * len(s['items'])
            for i,it in enumerate(s['items']): out.update(flat(it, f'{path}.{nm[i] or i}'))
        elif t=='df':
            for i,c in enumerate(s['cols']): out.update(flat(c, f'{path}.col{i}'))
        elif t=='s':
            for i,z in enumerate(s['v']): out[f'{path}[{i}]#s']=z
        return out
    if isinstance(s,dict):
        for k,v in s.items(): out.update(flat(v, f'{path}{k}' if not path else f'{path}.{k}'))
    return out
def isna(x): return x is None or (isinstance(x,float) and x!=x)
def load(f):
    return {r['id']:r for r in json.load(open(f))['results']}
def qof(r):
    if r is None: return None
    if 'error' in r: return 'ERR'
    if 'skipped' in r: return 'SKIP'
    q=r.get('q')
    return flat(q) if q is not None else {}
def analyse(cid, kind, Rst, Py, base, jits, only_fail=True):
    """Rst: stored R flat, Py: python flat (dict path->val) ; base: my seed0 R flat; jits: list of flats.
    returns dict summary"""
    atol,rtol=TOL[kind]
    res={'id':cid,'kind':kind}
    if isinstance(Rst,str) or isinstance(Py,str) or Rst is None or Py is None:
        res['note']=f'R:{Rst if isinstance(Rst,str) else "ok"} Py:{Py if isinstance(Py,str) else "ok"}'; return res
    # base reproduces stored R?
    bdiff=0.0
    for k,v in Rst.items():
        b=base.get(k) if isinstance(base,dict) else None
        if isinstance(v,float) and not isna(v) and isinstance(b,float) and not isna(b):
            bdiff=max(bdiff,abs(v-b)/max(abs(v),1e-300))
    res['base_vs_stored_maxrel']=bdiff
    fail=[]; nafail=[]
    for k,v in Rst.items():
        if k.endswith('#s'): continue
        if k not in Py: continue
        p=Py.get(k)
        if isna(v) and isna(p): continue
        if isna(v)!=isna(p): nafail.append((k,v,p)); continue
        if abs(v-p)>atol+rtol*abs(v): fail.append((k,v,p,abs(v-p)))
    res['n_fail_elems']=len(fail); res['n_na_mismatch']=len(nafail)
    res['gap_max']=max([g for *_,g in fail],default=0.0)
    res['na_mismatch']=[(k,str(v),str(p)) for k,v,p in nafail]
    # movement
    ok=0; nas=0; per={k:0.0 for k,*_ in fail}
    naflip_by_k={}
    allmove=0.0
    for j in jits:
        if isinstance(j,str) or j is None: continue
        ok+=1; flipped=False
        for k,v in Rst.items():
            if k.endswith('#s'): continue
            jv=j.get(k)
            if isna(jv) and not isna(base.get(k)): flipped=True; naflip_by_k[k]=naflip_by_k.get(k,0)+1; continue
            if isna(jv) or isna(base.get(k)): continue
            m=abs(jv-base[k]); allmove=max(allmove,m)
            if k in per: per[k]=max(per[k],m)
        nas+=flipped
    res['seeds']=ok; res['seeds_with_NA_flip']=nas; res['move_any_elem_max']=allmove
    unexpl=[(k,v,p,g,per[k]) for k,v,p,g in fail if per[k]<g]
    res['fail_elems_unexplained']=[(k,g,mv) for k,v,p,g,mv in unexpl]
    res['move_at_gap_elem']=max([per[k] for k,*_ in fail],default=0.0)
    # strict: ratio of movement/gap at the worst element
    ratios=[per[k]/g for k,v,p,g in fail if g>0]
    res['min_ratio']=min(ratios) if ratios else None
    res['naflip_elems']=naflip_by_k
    return res
