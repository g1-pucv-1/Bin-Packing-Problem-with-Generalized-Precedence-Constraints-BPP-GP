import csv,sys,statistics as st
from math import comb
R={}
for r in csv.DictReader(open(sys.argv[1],encoding='utf-8')):
    R.setdefault((r['instance'],r['family']),{})[r['arm']]=r
def T(r): return float(r['solver_s']) if r['status']=='OPTIMAL' else 75.0
def cert(r): return r['status']=='OPTIMAL'
def sign(a,b):
    n=a+b;k=min(a,b);return min(1,2*sum(comb(n,i) for i in range(k+1))/2**n)
# gap at hook
gaps={}
for k,a in R.items():
    g=a['guided']; 
    gaps[k]=(int(g['hook_ub'])-int(g['hook_lb'])) if g['hook_ub'] else 0
from collections import Counter
print('gap al correr (guiada):',Counter(gaps.values()))
# consistency of gap across arms
inc=sum(1 for k,a in R.items() if len({(x['hook_ub'],x['hook_lb']) for x in a.values() if x['hook_ub']})>1)
print('pares con hook distinto entre brazos:',inc)
# UB worsening: final upper guided > baseline upper
for arm in ['random','guided']:
    w=[k for k,a in R.items() if int(a[arm]['upper'])>int(a['baseline']['upper'])]
    b=[k for k,a in R.items() if int(a[arm]['upper'])<int(a['baseline']['upper'])]
    ww=[k for k,a in R.items() if a[arm]['repair_ub'] and a[arm]['hook_ub'] and int(a[arm]['repair_ub'])>int(a[arm]['hook_ub'])]
    print(arm,'UB final peor que original:',len(w),'mejor:',len(b),'repair_ub>hook_ub:',len(ww))
# cost when all certify
d=[T(a['guided'])-T(a['baseline']) for a in R.values() if all(cert(x) for x in a.values())]
d.sort();print('todos certifican:',len(d),'mediana %.2f p90 %.2f max %.2f'%(st.median(d),d[int(0.9*len(d))-1 if len(d)>1 else 0],max(d)))
# secondary: only gap1 at run
for ref in ['baseline','extra_init','random']:
    ks=[k for k in R if gaps[k]==1]
    a=sum(1 for k in ks if cert(R[k]['guided']) and not cert(R[k][ref]))
    b=sum(1 for k in ks if cert(R[k][ref]) and not cert(R[k]['guided']))
    print('secundario n=%d guiada vs %s: %d-%d p=%.4g'%(len(ks),ref,a,b,sign(a,b)))
nc=[k for k,a in R.items() if not cert(a['guided'])]
print('guiada no certifica:',len(nc),'brecha final',Counter(int(R[k]['guided']['upper'])-int(R[k]['guided']['lower']) for k in nc))
print('max solver_s',max(float(x['solver_s']) for a in R.values() for x in a.values()))
