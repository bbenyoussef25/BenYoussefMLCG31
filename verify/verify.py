from pathlib import Path
from itertools import combinations
import numpy as np
import pandas as pd
from scipy.stats import t
R=Path(__file__).resolve().parents[1]
D=R/'data'
S=R/'stats/results'
A=62089911; M=2147483647
lines=(R/'ca/mpi/rngcheck/expected.txt').read_text().splitlines()
expected=[int(l.split()[0]) for l in lines if l.strip() and not l.startswith('rank')]
assert expected==[pow(A,j*P+r,M)*123%M for P,r in [(1,0)]+[(4,r) for r in range(4)] for j in range(1,5)]
rows=[]; raw=0
for study,folder,ref,arms in [('Emulation 210','emul210','serialb',['serial','serialb','leap','block','mrg']),('Emulation 2097','emul2097','serialb',['serial','serialb','leap','block','mrg']),('MPI 210','mpi210','serial',['serial','leap','block','mrg'])]:
 f=D/folder; x=pd.read_csv(S/folder/'per_run.csv'); y=pd.read_csv(f/'max_draws.csv'); assert len(x)==len(y)==20*len(arms)
 z=x.merge(y,on=['arm','rep'],validate='one_to_one',suffixes=('_x','_y')); assert len(z)==len(x); assert (z.max_draws_per_proc_x==z.max_draws_per_proc_y).all()
 for arm in arms:
  v=x[x.arm==arm]; assert sorted(v.rep)==list(range(20)); assert not v.overrun.astype(str).str.lower().isin(['true','t','1']).any()
  if arm!='mrg': assert v.max_draws_per_proc.max() <= (6499999 if arm=='leap' else 6500000 if arm=='block' else 104000000)
 for q in f.glob('runs/*/rep*/run_summary.dat'):
  a=q.read_text().split(); idx=10 if study.startswith('MPI') else 9; v=y[(y.arm==q.parent.parent.name)&(y.rep==int(q.parent.name[3:]))].iloc[0]; assert int(a[idx])==v.max_draws_per_proc; assert int(a[idx+1])==v.min_draws_per_proc; assert int(a[idx+2])==v.total_draws; raw+=1
 for a,b in combinations(arms,2):
  if a=='serial' and b=='mrg' and ref=='serialb': continue
  for metric in ['T_conf_days','t50_days','t90_days']:
   scale=100/x[x.arm==ref][metric].mean(); u=x[x.arm==a].sort_values('rep')[metric].to_numpy()*scale; v=x[x.arm==b].sort_values('rep')[metric].to_numpy()*scale; d=(u-v).mean(); s=u.var(ddof=1)/20; h=v.var(ddof=1)/20; se=np.sqrt(s+h); df=(s+h)**2/(s*s/19+h*h/19)
   def calc(se,df):
    w=t.ppf(.95,df)*se; return d-w,d+w,max(t.sf((d+1)/se,df),t.cdf((d-1)/se,df))
   w=calc(se,df); p=calc((u-v).std(ddof=1)/np.sqrt(20),19) if 'mrg' not in (a,b) else (np.nan,)*3
   rows.append([study,a,b,metric,d,*w,*p])
assert raw==180
# summary_all.dat (one run_summary.dat line per run, written by the analysis scripts) against the draw tables
nsum=0
for folder in ['emul210','emul2097','mpi210']:
 y=pd.read_csv(D/folder/'max_draws.csv'); i=10 if folder.startswith('mpi') else 9
 for l in (S/folder/'summary_all.dat').read_text().split('\n'):
  if not l.strip(): continue
  q=l.split(); arm='serial' if folder.startswith('mpi') and q[0]=='leap' and q[2]=='1' else q[0]
  v=y[(y.arm==arm)&(y.rep==int(q[1]))].iloc[0]; assert (int(q[i]),int(q[i+1]),int(q[i+2]))==(v.max_draws_per_proc,v.min_draws_per_proc,v.total_draws); nsum+=1
assert nsum==280
out=pd.DataFrame(rows,columns=['study','A','B','metric','diff','welch_lo','welch_hi','welch_p','paired_lo','paired_hi','paired_p']); old=pd.read_csv(R/'verify/tost.csv'); keys=['study','A','B','metric']; j=out.merge(old,on=keys,suffixes=('_new','_old'),validate='one_to_one'); assert len(j)==len(out)==len(old)==72
for c in out.columns[4:]: assert np.allclose(j[c+'_new'],j[c+'_old'],rtol=1e-6,atol=1e-9,equal_nan=True),c
print('20 reference states; 280 per-run records; 180 raw draw summaries; 280 summary_all.dat lines; 72 Welch and 45 paired TOST results matched.')
