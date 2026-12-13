"""Re-measure of three profile_rma_ls cases against the post-fix record (py-profile-family-postfix-13dec/rp), kind B tolerance 1e-8 + 1e-6*|R|."""
import json, glob, sys, csv
N='<this folder>/'
L='<comparison folders>/py-profile-family-postfix-13dec/rp/'
sys.path.insert(0,N+'scripts')
from lib import flat, isna
IDS=[l.strip() for l in open(N+'out/ids.txt') if l.strip()]
def ld(f): return {r['id']:r for r in json.load(open(f))['results']}
Rst=ld(L+'out-r.json'); Py=ld(L+'out-py.json'); base=ld(N+'out/rp-rel0-seed0.json')
jf=sorted(glob.glob(N+'out/rp-rel1e-12-seed*.json'),key=lambda f:int(f.split('seed')[-1].split('.')[0]))
J=[ld(f) for f in jf]; assert len(J)==20
def q(r):
    assert not r.get('error'), r.get('error')
    return flat(r['q'])
ATOL,RTOL=1e-8,1e-6
out={}; rows=[]
for cid in IDS:
    R0=q(Rst[cid]); P=q(Py[cid]); B=q(base[cid]); Js=[q(j[cid]) for j in J]
    nerr=sum(1 for j in J if j[cid].get('error'))
    bd=max((abs(R0[k]-B[k])/max(abs(R0[k]),1e-300) for k in R0 if not k.endswith('#s') and not isna(R0[k])),default=0)
    nabase=[k for k in R0 if not k.endswith('#s') and isna(R0[k])!=isna(B.get(k))]
    str_diff=[k for k in R0 if k.endswith('#s') and R0[k]!=P.get(k)]
    fails=[]
    for k,v in R0.items():
        if k.endswith('#s') or k not in P: continue
        p=P[k]
        if isna(v)!=isna(p) or (not isna(v) and abs(v-p)>ATOL+RTOL*abs(v)):
            fails.append(k)
    missing=[k for k in R0 if k not in P]; extra=[k for k in P if k not in R0]
    els=[]
    for k in fails:
        v=R0[k];p=P[k]
        sv=[j.get(k) for j in Js]
        nums=[s for s in sv if not isna(s)]
        nna=len(sv)-len(nums)
        gap=abs(v-p) if not isna(v) and not isna(p) else None
        mv=max((abs(s-v) for s in nums),default=0.0)
        ratio=mv/gap if gap else None
        els.append(dict(el=k,R0=v,port=p,gap=gap,move=mv,ratio=ratio,R_NA_seeds=nna,found=bool(gap is not None and mv>=gap and nna==0),seeds=sv))
    out[cid]=dict(seed0_vs_stored_maxrel=bd,seed0_na_mismatch=nabase,seed_errors=nerr,n_fail=len(fails),string_diffs=str_diff,missing_in_port=missing,extra_in_port=extra,elements=els,
                  min_ratio=min(e['ratio'] for e in els),all_found=all(e['found'] for e in els))
    for e in els: rows.append((cid,e))
json.dump(out,open(N+'out/analysis.json','w'),indent=1)
with open(N+'evidence/profile_rma_ls-seeds.tsv','w') as f:
    w=csv.writer(f,delimiter='\t'); w.writerow(['record','case id','element','R seed0 (oracle)','port (post-fix record)']+['R seed%d'%i for i in range(1,21)])
    for cid,e in rows: w.writerow(['profile_ls',cid,e['el'],repr(e['R0']),repr(e['port'])]+[repr(s) for s in e['seeds']])
with open(N+'evidence/profile_rma_ls.tsv','w') as f:
    w=csv.writer(f,delimiter='\t'); w.writerow(['record','case id','element','gap (R seed0 - port)','R max move over 20 seeds','move/gap','R NA seeds','FOUND'])
    for cid,e in rows: w.writerow(['profile_ls',cid,e['el'],'%.4e'%e['gap'],'%.4e'%e['move'],'%.3f'%e['ratio'],e['R_NA_seeds'],'FOUND' if e['found'] else 'NOT FOUND'])
for cid in IDS:
    o=out[cid]; print(cid,'seed0 maxrel',o['seed0_vs_stored_maxrel'],'nabase',o['seed0_na_mismatch'],'errs',o['seed_errors'],'nfail',o['n_fail'],'strdiff',o['string_diffs'],'miss',o['missing_in_port'][:3],o['extra_in_port'][:3],'minratio %.3f'%o['min_ratio'],'ALL FOUND' if o['all_found'] else 'NOT ALL')
    for e in o['elements']: print('  %-22s gap %.3e move %.3e ratio %.3f NA %d %s'%(e['el'],e['gap'],e['move'],e['ratio'],e['R_NA_seeds'],'FOUND' if e['found'] else 'NOT FOUND'))
