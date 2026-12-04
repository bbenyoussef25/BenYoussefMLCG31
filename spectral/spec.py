from fractions import Fraction as F
import math, sys, json
m=2**31-1
def lll(B,delta=F(3,4)):
    B=[list(b) for b in B]; n=len(B)
    def gs(B):
        Bs=[];mu=[[F(0)]*n for _ in range(n)]
        for i in range(n):
            v=[F(x) for x in B[i]]
            for j in range(i):
                mu[i][j]=sum(F(B[i][k])*Bs[j][k] for k in range(n))/sum(x*x for x in Bs[j])
                v=[v[k]-mu[i][j]*Bs[j][k] for k in range(n)]
            Bs.append(v)
        return Bs,mu
    k=1; Bs,mu=gs(B)
    while k<n:
        for j in range(k-1,-1,-1):
            q=round(mu[k][j])
            if q: B[k]=[B[k][i]-q*B[j][i] for i in range(n)]; Bs,mu=gs(B)
        nk=sum(x*x for x in Bs[k]); nk1=sum(x*x for x in Bs[k-1])
        if nk>=(delta-mu[k][k-1]**2)*nk1: k+=1
        else: B[k],B[k-1]=B[k-1],B[k]; Bs,mu=gs(B); k=max(k-1,1)
    return B
def svp(B):
    # exact shortest vector by enumeration on LLL-reduced basis (float GS fine for t<=8)
    n=len(B); Bf=[[float(x) for x in b] for b in B]
    Bs=[];mu=[[0.0]*n for _ in range(n)]
    for i in range(n):
        v=Bf[i][:]
        for j in range(i):
            mu[i][j]=sum(Bf[i][k]*Bs[j][k] for k in range(n))/sum(x*x for x in Bs[j]); v=[v[k]-mu[i][j]*Bs[j][k] for k in range(n)]
        Bs.append(v)
    bn=[sum(x*x for x in v) for v in Bs]
    R=min(sum(x*x for x in b) for b in B)*(1+1e-9); best=[R]
    x=[0]*n
    def rec(i,partial):
        c=-sum(x[j]*mu[j][i] for j in range(i+1,n))
        r=math.sqrt(max(best[0]-partial,0)/bn[i])
        for xi in range(math.ceil(c-r),math.floor(c+r)+1):
            x[i]=xi; p=partial+(xi-c)**2*bn[i]
            if p>best[0]: continue
            if i==0:
                if any(x):
                    v=[sum(x[j]*B[j][k] for j in range(n)) for k in range(n)]; L=sum(t*t for t in v)
                    if 0<L<best[0]: best[0]=L
            else: rec(i-1,p)
        x[i]=0
    rec(n-1,0.0)
    return math.sqrt(best[0])
gam={2:(4/3)**0.5,3:2**(1/3),4:2**0.5,5:8**0.2,6:(64/3)**(1/6),7:64**(1/7),8:2.0}
def S(a,t):
    B=[[m]+[0]*(t-1)]+[[(-pow(a,k,m))]+[1 if j==k-1 else 0 for j in range(t-1)] for k in range(1,t)]
    nu=svp(lll(B)); return nu/(math.sqrt(gam[t])*m**(1/t))
res={}
for name,a in [("a",62089911),("16807",16807),("48271",48271)]+[(f"a^{P}",pow(62089911,P,m)) for P in (4,16,64,256)]:
    v=[S(a,t) for t in range(2,9)]; res[name]=dict(mult=a,S=v,min26=min(v[:5]),min28=min(v))
    print(f"{name:7s} {a:11d} "+" ".join(f"{s:.4f}" for s in v)+f"  min2-6={min(v[:5]):.4f} min2-8={min(v):.4f}",flush=True)
json.dump(res,open("spec.json","w"),indent=1)
