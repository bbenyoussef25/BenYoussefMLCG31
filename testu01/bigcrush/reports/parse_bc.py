import re,glob,json,os,collections
D=os.path.dirname(os.path.abspath(__file__))
out={}
for f in sorted(glob.glob(os.path.join(D,'bc_out','bc_*.txt'))):
    _,s,P,i,a=os.path.basename(f)[:-4].split('_')
    t=open(f).read(); blk=t.split('Summary results of BigCrush')[1]
    cpu=re.search(r'Total CPU time:\s+(\S+)',blk).group(1)
    nstat=int(re.search(r'Number of statistics:\s+(\d+)',blk).group(1))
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
    out[f"{a}|{P}"]=dict(a=a,P=int(P),i=int(i),seed=s,cpu=cpu,nstat=nstat,rows=rows)
json.dump(out,open(os.path.join(D,'bc_summary.json'),'w'),indent=0)
for k,d in sorted(out.items(),key=lambda kv:(kv[1]['a']!='62089911',kv[1]['P'])):
    v=[r[3] for r in d['rows']]; clear=sum(1 for x in v if x<1e-10 or x>1-1e-10)
    tests=len(set(r[0] for r in d['rows']))
    fam=collections.Counter(r[1].split(',')[0].split(' ')[0] for r in d['rows'] if r[3]<1e-10 or r[3]>1-1e-10)
    print(k,'nstat',d['nstat'],'outside',len(v),'tests',tests,'clear',clear,'susp',len(v)-clear,d['cpu'])
    print('   ',dict(fam))
    print('   susp:',[(r[0],r[1],r[2]) for r in d['rows'] if not(r[3]<1e-10 or r[3]>1-1e-10)])
