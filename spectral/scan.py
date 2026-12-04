import json
exec(open('spec.py').read().split('res={}')[0])
a=62089911; out=[]
for P in range(1,257):
    A=pow(a,P,m); v=[S(A,t) for t in range(2,7)]; out.append((P,A,v))
json.dump(out,open('scan.json','w'))
good=[(P,round(min(v),3)) for P,A,v in out if min(v)>=0.8]
print("P with min S2-6 >= 0.8:",good)
print("P with min >= 0.7:",[(P,round(min(v),3)) for P,A,v in out if 0.7<=min(v)<0.8])
import statistics; print("median min over P=2..256:",statistics.median(min(v) for P,A,v in out[1:]))
for P in (2,4,8,16,32,64,128,256): v=out[P-1][2]; print(P, " ".join(f"{x:.3f}" for x in v), f"{min(v):.3f}")
