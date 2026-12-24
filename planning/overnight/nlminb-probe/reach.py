import re,sys
src=open(sys.argv[1]).read().split('\n')
units={};cur=None;body={}
hdr=re.compile(r'^ {6,}(?:SUBROUTINE|DOUBLE PRECISION FUNCTION|INTEGER FUNCTION|LOGICAL FUNCTION|REAL FUNCTION)\s+(\w+)',re.I)
for ln in src:
    m=hdr.match(ln)
    if m: cur=m.group(1).upper(); units[cur]=0; body[cur]=[]
    if cur: units[cur]+=1; body[cur].append(ln)
# C glue externals (implemented in port.c)
cglue=set('DD7TPR DITSUM DV7DFL DIVSET DN2CVP DN2RDP DS7CPR DV2AXY DV2NRM DV7CPY DV7IPR DV7PRM DV7SCL DV7SCP DV7SWP I7COPY I7PNVR STOPX'.split())
names=set(units)|cglue
calls={}
for u,b in body.items():
    txt='\n'.join(l for l in b if l and l[0] not in 'Cc*')
    toks=set(t.upper() for t in re.findall(r'\b[A-Za-z]\w*\b',txt))
    calls[u]=(toks&names)-{u}
def closure(roots):
    seen=set();st=list(roots)
    while st:
        x=st.pop()
        if x in seen: continue
        seen.add(x); st+=calls.get(x,())
    return seen
for grp in (['DRMNF'],['DRMNG'],['DRMNH'],['DRMNFB'],['DRMNGB'],['DRMNHB'],['DRMNF','DRMNG','DRMNH','DRMNFB','DRMNGB','DRMNHB','DIVSET']):
    s=closure(grp)
    f=[x for x in s if x in units]
    print('+'.join(grp), 'units',len(f),'lines',sum(units[x] for x in f),'cglue',sorted(s&cglue))
s=closure(['DRMNG'])
print(sorted((units[x],x) for x in s if x in units))
s=closure(['DRMNGB'])-closure(['DRMNG'])
print('extra for B:',sorted((units[x],x) for x in s if x in units))
print('total units',len(units),'lines',sum(units.values()))
def code(u): return sum(1 for l in body[u] if l.strip() and l[0] not in 'Cc*')
for g in ['DRMNGB','DRMNHB','DRMNFB','DRMNH','DRMNF']:
    s=closure([g])-closure(['DRMNG'])
    print(g,'extra over DRMNG:',sorted((code(x),x) for x in s if x in units))
for g in (['DRMNG'],['DRMNGB'],['DRMNF','DRMNG','DRMNH','DRMNFB','DRMNGB','DRMNHB']):
    s=[x for x in closure(g) if x in units]; print(g,'code lines',sum(code(x) for x in s))
print('drmngb calls',sorted(calls['DRMNGB']))
s=[x for x in closure(['DRMNF']) if x in units]; print('DRMNF closure code', sum(code(x) for x in s), sorted((code(x),x) for x in s))
s=[x for x in closure(['DRMNG']) if x in units]; print('DRMNG closure', sorted((code(x),x) for x in s))
