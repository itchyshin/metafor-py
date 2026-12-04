import ctypes as C, numpy as np, sys
R="/Library/Frameworks/R.framework/Resources"
C.CDLL(R+"/lib/libR.dylib", mode=C.RTLD_GLOBAL)
st=C.CDLL(R+"/library/stats/libs/stats.so", mode=C.RTLD_GLOBAL)
I=C.c_int
def divset(iv,v):
    liv,lv=len(iv),len(v); iv1=np.zeros(liv+1,dtype=np.int32); # 1-based view
    iv1[21]=0; iv1[51]=2
    alg1=I(1+ (2-1)%2); lvc=I(lv)
    vv=np.zeros(lv,dtype=np.float64)
    st.dv7dfl_(C.byref(alg1),C.byref(lvc),vv.ctypes.data_as(C.POINTER(C.c_double)))
    iv1[1]=12; iv1[3]=0; iv1[44]=59; iv1[45]=71; iv1[42]=72; iv1[17]=200; iv1[18]=150; iv1[19]=0
    iv1[20]=1; iv1[58]=60; iv1[22]=0; iv1[23]=0; iv1[4]=0; iv1[24]=1
    iv1[16]=0; iv1[25]=1; iv1[52]=0; iv1[53]=0; iv1[50]=25; iv1[49]=47
    vv[31-1]=0.0
    iv[:]=iv1[1:]; v[:]=vv
def nlminb_f(f,x0):
    n=len(x0); x=np.array(x0,float); iv=np.zeros(78+3*n,dtype=np.int32); v=np.zeros(130+(n*(n+27))//2)
    divset(iv,v); d=np.ones(n); fx=C.c_double(np.inf)
    liv,lv,nn=I(len(iv)),I(len(v)),I(n); P=lambda a:a.ctypes.data_as(C.POINTER(C.c_double))
    nf=0
    while True:
        st.drmnf_(P(d),C.byref(fx),iv.ctypes.data_as(C.POINTER(I)),C.byref(liv),C.byref(lv),C.byref(nn),P(v),P(x))
        if iv[0]>=3: break
        fx.value=f(x); nf+=1
    return x, fx.value, iv[0], iv[30], iv[5]
rb=lambda x: 100*(x[1]-x[0]**2)**2+(1-x[0])**2
x,f,code,it,nfc=nlminb_f(rb,[-1.2,1.0])
if __name__ == "__main__": print(repr(x[0]),repr(x[1]),repr(f),code,it,nfc)
