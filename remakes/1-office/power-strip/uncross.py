"""Lift the upper cord wherever two cords, or one cord and itself, sink into each other. Works on routes.json.
python -X utf8 uncross.py [fix]"""
import json,sys,numpy as np
from pathlib import Path
from scipy.spatial import cKDTree
import cords as K
P=Path(__file__).resolve().parent/'routes.json'
def dense(p,n=5):
 p=np.asarray(p,float);u=np.arange(0,len(p)-1+1e-9,1/n);i=np.minimum(u.astype(int),len(p)-2);f=(u-i)[:,None];return p[i]*(1-f)+p[i+1]*f
def clashes(b):
 """Every place two cords overlap: depth in metres, arc position on each, which is on top."""
 R=K.R[b];ks=K.kinds(b);out=[]
 for i,k in enumerate(ks):
  A=dense(R[k]['points']);sa=np.r_[0,np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=1))]
  for l in ks[i:]:
   B=dense(R[l]['points']);sb=np.r_[0,np.cumsum(np.linalg.norm(np.diff(B,axis=0),axis=1))];need=R[k]['r']+R[l]['r'];hits=cKDTree(B).query_ball_point(A,need-2e-4)
   rows=[(np.linalg.norm(A[m]-B[n]),m,n) for m,h in enumerate(hits) for n in h if k!=l or sb[n]-sa[m]>.06]
   while rows:
    d,m,n=min(rows);out.append((need-d,k,sa[m],l,sb[n],A[m],B[n]));rows=[r for r in rows if abs(sa[r[1]]-sa[m])>.03 or abs(sb[r[2]]-sb[n])>.03]
 return out
if __name__=='__main__':
 for b in K.R:
  c=clashes(b);print('desk',b,'before',[(k,l,round(1000*d,1)) for d,k,_,l,_,_,_ in c])
  if 'fix' not in sys.argv:continue
  for _ in range(60):
   c=clashes(b)
   if not c:break
   for d,k,s,l,t,pa,pb in c:
    k_,s_=(k,s) if pa[2]>=pb[2] else (l,t);p=np.asarray(K.R[b][k_]['points'],float);a=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];up=1.1*d+2e-4
    w=np.exp(-((a-s_)/.03)**2)*np.clip(np.minimum(a,a[-1]-a)/.05,0,1);e=(pa-pb)*(1 if k_==k and s_==s else -1);e/=max(np.linalg.norm(e),1e-9);e=np.array((0,0,1.)) if abs(e[2])>.35 or np.linalg.norm(pa-pb)<1e-4 else e;p+=(w*up)[:,None]*e;K.R[b][k_]['points']=p.tolist()
  print('desk',b,'after',[(k,l,round(1000*d,1),x.round(2).tolist()) for d,k,_,l,_,x,_ in clashes(b)])
 if 'fix' in sys.argv:P.write_text(json.dumps(K.R))
