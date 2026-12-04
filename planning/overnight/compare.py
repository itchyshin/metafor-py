import json,sys
S=sys.argv[1]; SPEC='/Users/z3437171/metafor-work/metafor-py-m2/docs-port/examples/'
smd={'yi (':'yi','vi (':'vi','sei,':'sei','zi,':'zi','pval (per':'pval','ci.lb (per':'ci.lb','ci.ub (per':'ci.ub',
 'tau2 (':'tau2','se of tau2':'se.tau2','I2 (%)':'I2','H2 (':'H2','Q (df':'QE','Q p-value':'QEp','pooled estimate':'estimate',
 'se of pooled':'se','z (':'zval','pooled p-value':'pval_model','pooled ci_lb':'ci.lb_model','pooled ci_ub':'ci.ub_model',
 '95% prediction interval lower':'pi.lb','95% prediction interval upper':'pi.ub'}
def flat(x): return x if isinstance(x,list) else [x]
for ex in ['escalc-rr-bcg','escalc-smd-normand','leave1out-bcg','regtest-ranktest-bcg','rma-moderators-bcg','rma-reml-confint-predict-bcg']:
    sp=json.load(open(SPEC+ex+'.json')); a=json.load(open(f'{S}/out534/{ex}.json'))['values']; b=json.load(open(f'{S}/out501/{ex}.json'))['values']
    vv=max((abs(x-y) for k in a for x,y in zip(flat(a[k]),flat(b[k])) if x is not None and y is not None),default=0)
    wf=(0,None,0); wr=(0,None); bad=[]; n=0
    for c in sp['comparison']:
        q=c['quantity']; key=q
        if ex=='escalc-smd-normand': key=next(v for p,v in smd.items() if q.startswith(p))
        if key not in a: bad.append('MISSING '+q); continue
        for r,x in zip(flat(c['r']),flat(a[key])):
            if r is None or x is None:
                if (r is None)!=(x is None): bad.append(f'NULL mismatch {q}')
                continue
            n+=1
            if 'rounded' in c.get('r_provenance',''):
                if abs(x-r)>0.5e-4+1e-12: bad.append(f'{q}: stored {r}, 5.3-4 {x}')
                if abs(x-r)>wr[0]: wr=(abs(x-r),q)
            else:
                dif=abs(x-r); rel=dif/max(abs(r),1e-300)
                if rel>wf[0]: wf=(rel,q,dif)
    print(ex,'n=',n,'| full: max rel',wf,'| rounded: max abs',wr,'| 534vs501 max abs',vv,'| problems',bad)
