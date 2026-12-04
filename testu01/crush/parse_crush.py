import re,glob,json,os
out={}
for f in sorted(glob.glob(os.path.join(os.path.dirname(__file__),'crush_out','c_*.txt'))):
    _,s,P,i,a=os.path.basename(f)[:-4].split('_')
    t=open(f).read(); blk=t.split('Summary results of Crush')[1]
    cpu=re.search(r'Total CPU time:\s+(\S+)',blk).group(1)
    rows=[]
    for L in blk.split('-----\n',1)[1].split('All other')[0].splitlines():
        m=re.match(r'\s*(\d+)\s+(.*?)\s{2,}(\S.*?)\s*$',L)
        if not m: continue
        n,name,p=m.groups(); ps=p.replace(' ','')
        if ps=='eps': v=0.0
        elif ps=='1-eps1': v=1.0
        elif ps.startswith('1-'): v=1-float(ps[2:])
        else: v=float(ps)
        rows.append([int(n),name,p.replace('1 -  ','1 − ').replace('1 - ','1 − '),v])
    out[f"{a}|{P}"]=dict(a=a,P=int(P),i=int(i),seed=s,cpu=cpu,rows=rows)
json.dump(out,open(os.path.join(os.path.dirname(__file__),'crush_summary.json'),'w'),indent=0)
for k,d in out.items():
    v=[r[3] for r in d['rows']]; clear=sum(1 for x in v if x<1e-10 or x>1-1e-10)
    print(k,len(v),'clear',clear,'suspicious',len(v)-clear,d['cpu'])
