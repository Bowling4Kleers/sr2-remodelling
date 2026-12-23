"""Lay each desk's three cords: monitor video, monitor power, PC power.
Every cord starts on the real connector position of the model it leaves and ends on the port or outlet it feeds.
Coordinates are the office frame of source.json, metres. A settled rope decides the slack; writes routes.json."""
import json,numpy as np
from math import *
from pathlib import Path
from scipy.spatial import cKDTree
D=Path(__file__).resolve().parent;O=D.parents[1]
S=.00146;DESK_TOP,DESK_LOW=.751,.702
SEAT=.0695 # plug length from its boot to its face, plus the plate and socket it rests on
src=json.loads((O/'source.json').read_text())
mid=lambda i:np.array([(min(a)+max(a))/2 for a in zip(*src[str(i)]['v'])])
def rot(d):c,s=cos(radians(d)),sin(radians(d));return np.array([[c,-s,0],[s,c,0],[0,0,1]])
class Pose:
 def __init__(o,p,yaw):o.p=np.array(p,float);o.yaw=yaw;o.R=rot(yaw)
 def __call__(o,q):return o.p+o.R@np.array(q,float)
 def d(o,q):return o.R@np.array(q,float)
 def inv(o,q):return (np.asarray(q)-o.p)@o.R
cub=Pose((.048,.00184,0),1)
old=json.loads((O/'game/Tube.json').read_text())['poses']
def screen(i):
 x,y,z,a=old[str(i)];p=Pose((x,y,z),a);return Pose(p((0,-.19,0)),a) # R1 is built from its front seam, the draft from its middle
def tilt(p,desk=224,piv=(100,-190),t=5):
 a=radians(-t);y,z=p[1]-piv[0],p[2]-piv[1];return np.array((p[0],piv[0]+y*cos(a)-z*sin(a),piv[1]+y*sin(a)+z*cos(a)+desk))*S
BACK=np.array((0,cos(radians(5)),-sin(radians(5))))
# original duplex outlets on the cubicle panels: centre of the painted plate and its outward normal
bays={
 '1':dict(monitor=10460,pc=1228,py=-89,outlet=((.0006,1.1590,.3202),(-1,.0175,0)),g=(-.298,.302),run=[(-.085,.62),(-.125,.95),(-.07,1.45),(-.12,1.85),(-.09,2.2)]),
 '2':dict(monitor=10459,pc=1219,py=-89,outlet=((-1.1110,-.0482,.3202),(-.0175,-1,0)),g=(-.298,-.302),run=[(-.12,-.62),(-.16,-1.0),(-.11,-1.45),(-.16,-1.8),(-.15,-2.12)]),
 '3':dict(monitor=10458,pc=1218,py=97,outlet=((1.2075,.0476,.3202),(.0175,1,0)),g=(.298,.302),run=[(.215,.62),(.25,1.0),(.205,1.45),(.26,1.8),(.24,2.15)])}
panels={'1':[((.057,0,0),(-1,.0175,0)),((0,.10,0),(0,1,0))],'2':[((-.028,0,0),(-1,.0175,0)),((0,-.066,0),(-.0175,-1,0))],'3':[((.165,0,0),(1,-.0,0)),((0,.066,0),(.0175,1,0))]}
def spline(P,step=.0085):
 P=np.array(P,float);out=[]
 for i in range(len(P)-1):
  a,b=P[i],P[i+1];l=np.linalg.norm(b-a);p=P[max(i-1,0)];q=P[min(i+2,len(P)-1)]
  m0=(b-p);m0=m0/max(np.linalg.norm(m0),1e-9)*l;m1=(q-a);m1=m1/max(np.linalg.norm(m1),1e-9)*l
  t=np.linspace(0,1,40,endpoint=False)[:,None];out.append((2*t**3-3*t**2+1)*a+(t**3-2*t**2+t)*m0+(-2*t**3+3*t**2)*b+(t**3-t**2)*m1)
 c=np.vstack(out+[P[-1:]]);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];n=int(round(s[-1]/step));u=np.linspace(0,s[-1],n+1)
 return np.c_[[np.interp(u,s,c[:,k]) for k in range(3)]].T,s[-1]/n
def lay(b,B):
 M=screen(B['monitor']);c=mid(B['pc']);T=Pose((c[0],c[1],0),B['py']);wall=np.array(B['outlet'][0]);n=np.array(B['outlet'][1],float);n/=np.linalg.norm(n);side=np.array((-n[1],n[0],0))
 near=1 if side@(T.p-wall)>0 else -1;rec=.05;low=np.array((0,0,-.0278))
 g=cub((*B['g'],0));f=lambda x,y,z=.0062:np.array((x,y,z));gz=lambda dx,dy,z:np.array((g[0]+dx,g[1]+dy,z))
 up=np.array((0,0,1.))
 e=M(tilt((15,274,-137.4)));ed=M.d(BACK);w=M(tilt((67.5,302,-133.5)))
 toward=(g-e)*(1,1,0);toward/=np.linalg.norm(toward)
 vga=T((.046,.3490,.193));vd=T.d((0,1,0));iec=T((.064,.360,.583))
 mp=wall+n*SEAT-near*side*rec+low;pp=wall+n*SEAT+near*side*rec+low
 run=B['run'];cz=np.array(run[0]);corner=f(cz[0],cz[1])
 out={}
 a=toward
 out['video']=dict(r=.0048,p=[e,e+ed*.03+(0,0,-.012),e+ed*.06+a*.05+(0,0,-.09),np.r_[(e+a*.17)[:2],DESK_TOP+.008],np.r_[(e*.45+g*.55+np.array((-a[1],a[0],0))*.05)[:2],DESK_TOP+.006],gz(-a[0]*.04,-a[1]*.04,DESK_TOP+.03),gz(.006,-.008,DESK_TOP-.02),gz(.0,.0,DESK_LOW-.08),gz(.01,.012,.32),(f(*g[:2])+corner)/2+(0,0,.02),corner]+[f(*q) for q in run[1:]]+[vga+vd*.075+(0,0,-.1),vga+vd*.035+(0,0,-.012),vga],pin=[0,1,2],end=[1,2,3],hole=[(gz(.008,-.01,DESK_TOP),5)])
 # monitor power: down the same hole, one loop of slack on the floor, up to the outlet
 mpf=mp+n*.05;mid_=(g+mpf)/2;q=np.array((mpf-g)[:2]);ql=np.linalg.norm(q);q/=ql;pv=np.array((-q[1],q[0]))
 if pv@(T.p-wall)[:2]>0 and b!='2':pv=-pv
 if (np.r_[pv,0]@n)<0:pv=-pv
 h=lambda t,s:f(*(g[:2]+q*ql*t+pv*s))
 out['monitor_power']=dict(r=.0046,p=[w,w+ed*.03+(0,0,-.01),w+ed*.05+a*.04+(0,0,-.08),np.r_[(w+a*.13)[:2],DESK_TOP+.008],np.r_[(w*.5+g*.5+np.array((a[1],-a[0],0))*(.035 if b!='3' else -.035))[:2],DESK_TOP+.006],gz(-a[0]*.045,-a[1]*.045,DESK_TOP+.028),gz(-.016,.014,DESK_TOP-.02),gz(-.014,.016,DESK_LOW-.09),gz(-.02,.02,.3),h(.12,.03),h(.42,.13),h(.72,.10),h(.70,-.01),h(.46,.03),h(.55,.17),mpf*(1,1,0)+n*.03+(0,0,.02),mpf*(1,1,0)+n*.02+(0,0,.14),mp+n*.03+(0,0,-.02),mp],hole=[(gz(-.016,.012,DESK_TOP),5)])
 if b=='1':path=[f(-.15,2.36),f(-.05,2.12),f(-.115,1.72),f(-.05,1.44)]
 elif b=='2':path=[f(-.22,-2.25),f(-.205,-2.0),f(-.225,-1.62),f(-.10,-1.12),f(-.20,-.62),f(-.24,-.26),f(-.52,-.13),f(-.82,-.19)]
 else:path=[f(.31,2.30),f(.30,2.02),f(.325,1.6),f(.20,1.12),f(.30,.60),f(.35,.27),f(.66,.13),f(.95,.20)]
 pf=pp+n*.05
 out['pc_power']=dict(r=.0050,p=[iec,iec+vd*.03+(0,0,-.012),iec+vd*.05+(0,0,-.10),iec+vd*.03+(0,0,-.33)]+path+[pf*(1,1,0)+n*.05+(0,0,.02),pf*(1,1,0)+n*.03+(0,0,.13),pp+n*.03+(0,0,-.02),pp],hole=[])
 E={k:(ed if k!='pc_power' else vd,-vd if k=='video' else -n) for k in out}
 def push(X,W,R,above):
  for o_,n_ in panels[b]:
   n_=np.array(n_,float);n_/=np.linalg.norm(n_);h_=(X-np.array(o_))@n_-R;m=(h_<0)&(W>0);X[m]-=h_[m,None]*n_
 legs=[cub((sx*u_,sy*w_,0))[:2] for sx,sy in [{'1':(-1,1),'2':(-1,-1),'3':(1,1)}[b]] for u_,w_ in ((1.815,.192),(2.08,.192),(1.815,.706),(2.08,.706),(.192,1.815),(.192,2.08),(.706,1.815),(.706,2.08))]
 res=settle(b,out,E,T,push,DESK_TOP,legs)
 res['frames']=dict(monitor=dict(p=M.p.tolist(),yaw=M.yaw),pc=dict(p=T.p.tolist(),yaw=T.yaw),outlet=dict(p=wall.tolist(),yaw=degrees(atan2(n[1],n[0]))+90,near=near,gang=rec),grommet=[*g[:2],DESK_TOP]);return res
def settle(b,out,E,T,push,DESK_TOP,legs):
 """Let the drawn cords hang, lie and slide until they rest. E gives each cord's direction out of its first and last connector."""
 vd=T.d((0,1,0));ropes=[]
 for k,o in out.items():
  X,L=spline(o['p']);N=len(X);w_=np.ones(N);w_[[0,1,2,N-3,N-2,N-1]]=0
  d0,d1=E[k]
  for i in range(3):X[i]=X[0]+d0*L*i;X[N-1-i]=X[N-1]-d1*L*i
  ropes.append(dict(k=k,X=X,L=L,w=w_,r=o['r'],hole=[(int(np.argmin(np.linalg.norm(X-h_[0],axis=1))),h_[0]) for h_ in o['hole']]))
 cut=np.cumsum([0]+[len(o['X']) for o in ropes]);X=np.vstack([o['X'] for o in ropes]);W=np.concatenate([o['w'] for o in ropes]);R=np.concatenate([np.full(len(o['X']),o['r']) for o in ropes]);idx=np.concatenate([np.full(len(o['X']),i) for i,o in enumerate(ropes)]);node=np.concatenate([np.arange(len(o['X'])) for o in ropes])
 Lr=np.array([o['L'] for o in ropes])[idx];holes=[(cut[i]+j,h) for i,o in enumerate(ropes) for j,h in o['hole']]
 above=np.zeros(len(X),bool)
 for j,h in holes:above[cut[idx[j]]:j-1]=True
 def pairs(s):i=np.arange(len(X)-s);return i[idx[i]==idx[i+s]]
 link=[pairs(1)[pairs(1)%2==m] for m in (0,1)];bend=[(s,pairs(s)) for s in (2,5,9)]
 V=np.zeros_like(X);near_=np.zeros((0,2),int)
 for it in range(3000):
  old_=X.copy();V*=.93;V[:,2]-=.000012;X=X+V*W[:,None]
  if it%6==0:
   P=cKDTree(X).query_pairs(max(.0125,2*R.max()+.0005),output_type='ndarray');near_=P[(idx[P[:,0]]!=idx[P[:,1]])|(abs(node[P[:,0]]-node[P[:,1]])>5)]
  for _ in range(5):
   for i in link:
    d=X[i+1]-X[i];l=np.linalg.norm(d,axis=1);ww=W[i]+W[i+1];q_=np.where(ww>0,(l-Lr[i])/np.maximum(l,1e-9)/np.maximum(ww,1),0)[:,None]*d;X[i]+=q_*W[i,None];X[i+1]-=q_*W[i+1,None]
   for s,i in bend:
    d=X[i+s]-X[i];l=np.linalg.norm(d,axis=1);want=Lr[i]*s*(.996,.978,.94)[(2,5,9).index(s)];q_=np.where(l<want,(l-want)/np.maximum(l,1e-9)*.30,0)[:,None]*d
    np.add.at(X,i,q_*W[i,None]);np.add.at(X,i+s,-q_*W[i+s,None])
   if len(near_):
    a_,b_=near_.T;d=X[b_]-X[a_];l=np.linalg.norm(d,axis=1);want=R[a_]+R[b_]+.0002;q_=np.where(l<want,(l-want)/np.maximum(l,1e-9)*.4,0)[:,None]*d
    np.add.at(X,a_,q_*W[a_,None]);np.add.at(X,b_,-q_*W[b_,None])
   push(X,W,R,above)
   u=T.inv(X);m=(abs(u[:,0])<.126+R)&(u[:,1]<.286+R)&(u[:,1]>0)&(u[:,2]<.655)&(W>0);X[m]+=((.286+R-u[:,1])[:,None]*vd)[m]
   floor=np.where(above,DESK_TOP,0)+R;X[:,2]=np.where(W>0,np.maximum(X[:,2],floor),X[:,2])
   for j,h in holes:X[j]+=(h-X[j])*.5
  V=np.clip(X-old_,-.004,.004);on=X[:,2]<np.where(above,DESK_TOP,0)+R+.0004;V[on,:2]*=.35
 P=cKDTree(X).query_pairs(max(.0125,2*R.max()+.0005),output_type='ndarray');P=P[(idx[P[:,0]]!=idx[P[:,1]])|(abs(node[P[:,0]]-node[P[:,1]])>5)]
 gap=min([np.linalg.norm(X[a_]-X[b_])-R[a_]-R[b_] for a_,b_ in P] or [1])
 res={}
 for i,o in enumerate(ropes):
  x=X[cut[i]:cut[i+1]].copy()
  for _ in range(6):y=x.copy();y[2:-2]=x[2:-2]*.5+(x[1:-3]+x[3:-1])*.25;x=y
  d=np.diff(x,axis=0);l=np.linalg.norm(d,axis=1);t=d/l[:,None];ang=np.arccos(np.clip((t[1:]*t[:-1]).sum(1),-1,1));res[o['k']]=dict(r=o['r'],points=x.round(5).tolist())
  lo_=x[x[:,2]<.65];lg=min(np.linalg.norm(lo_[:,:2]-q_,axis=1).min() for q_ in legs)-.027-o['r']
  print(b,o['k'],'length %.2f m = %.2f m real'%(l.sum(),l.sum()/1.46),'stretch %.3f'%(l.max()/o['L']),'tightest bend %.0f mm'%(1000*(l[1:]/np.maximum(ang,1e-6)).min()),'low %.4f'%x[:,2].min(),'leg gap %.3f'%lg,'still %.5f'%abs(V[cut[i]:cut[i+1]]).max())
 print(b,'closest cords gap %.4f'%gap)
 return res
# --- the guard desk by the caged window: steel desk against the wall, power strip on the floor in the kneehole
DESK4=Pose((-3.573,9.498,0),8.25);TOP4=.881;STRIP=Pose((-3.478,9.727,0),10.5);WALL4=Pose((-3.1293,9.80,.3202),degrees(atan2(-.1683,1.)))
STRIP_BLADES=[-32.5+28.5*i for i in range(6)];STRIP_DECK=35 # mm, shared with strip.py
def guard():
 M=Pose((-3.71475,10.32760,.881),-30.616);T=Pose((-3.673,9.119,0),-89)
 up=np.array((0,0,1.));t=np.array((-.1683,1.,0));t/=np.linalg.norm(t);n=np.array((-t[1],t[0],0));w0=np.array((-3.062,9.4,0));wall=w0+t*((9.80-9.4)/t[1])+up*.3202
 f=lambda x,y,z=.0062:np.array((x,y,z));low=np.array((0,0,-.0278))
 e=M(tilt((15,274,-137.4)));ed=M.d(BACK);w=M(tilt((67.5,302,-133.5)))
 vga=T((.046,.3490,.193));vd=T.d((0,1,0));iec=T((.064,.360,.583))
 sock=lambda i:STRIP((0,(STRIP_BLADES[i]+4)*S,STRIP_DECK*S+.0616));tail=STRIP((0,-.2235,.0225));td=STRIP.d((0,-1,0));mp=wall+n*SEAT+low
 gap=lambda y,z:np.array(((-3.1009-.1435*(y-9.5665)/.9897-3.062-.1683*(y-9.4))/2,y,z))
 A,B,C_=sock(4),sock(1),TOP4
 out={}
 out['video']=dict(r=.0048,p=[e,e+ed*.03+(0,0,-.012),e+ed*.055+(.02,-.03,-.09),f(-3.40,10.52,C_+.01),f(-3.33,10.25,C_+.006),f(-3.27,9.98,C_+.006),f(-3.19,9.70,C_+.006),gap(9.53,C_+.006)-(.012,0,0),gap(9.50,C_-.02),gap(9.49,.72),f(-3.11,9.46,.35),f(-3.12,9.38),f(-3.20,9.40),f(-3.26,9.30),f(-3.20,9.16),vga+vd*.085+(0,0,-.11),vga+vd*.035+(0,0,-.012),vga],hole=[(gap(9.50,C_-.01),5)])
 out['monitor_power']=dict(r=.0046,p=[w,w+ed*.03+(0,0,-.01),w+ed*.045+(.02,-.03,-.08),f(-3.36,10.56,C_+.01),f(-3.30,10.28,C_+.006),f(-3.23,10.0,C_+.006),f(-3.16,9.75,C_+.006),gap(9.57,C_+.006)-(.010,0,0),gap(9.54,C_-.02),gap(9.54,.72),f(-3.14,9.56,.35),f(-3.17,9.62),f(-3.23,9.86),f(-3.31,9.95),f(-3.37,9.92,.05),f(-3.42,9.89,.14),A+(.02,.01,.085),A+(0,0,.03),A],hole=[(gap(9.54,C_-.01),5)])
 out['pc_power']=dict(r=.0050,p=[iec,iec+vd*.03+(0,0,-.012),iec+vd*.05+(0,0,-.10),iec+vd*.04+(0,0,-.35),f(-3.25,9.20),f(-3.19,9.40),f(-3.21,9.56),f(-3.29,9.66),f(-3.36,9.70,.05),f(-3.41,9.715,.14),B+(.02,-.002,.085),B+(0,0,.03),B],hole=[])
 out['strip']=dict(r=.0070,p=[tail,tail+td*.03,tail+td*.07+(0,0,-.012),f(-3.36,9.36,.0072),f(-3.22,9.44,.0072),f(-3.19,9.62,.0072),f(-3.27,9.74,.0072),f(-3.37,9.66,.0072),f(-3.33,9.53,.0072),f(-3.23,9.60,.0072),f(-3.19,9.74,.0072),mp*(1,1,0)+n*.05+(0,0,.02),mp*(1,1,0)+n*.03+(0,0,.14),mp+n*.03+(0,0,-.02),mp],hole=[])
 E={'video':(ed,-vd),'monitor_power':(ed,-up),'pc_power':(vd,-up),'strip':(td,-n)}
 def push(X,W,R,above):
  h=(X-w0)@n-R;m=(h<0)&(W>0);X[m]-=h[m,None]*n
  q=DESK4.inv(X);under=~above&(W>0) # below the top: behind the apron, and between the two pedestals
  edge=np.where(q[:,2]>.846,.477,.438)+R;m=under&(q[:,2]>.70)&(q[:,2]<TOP4+.004)&(q[:,0]<edge);q[m,0]=edge[m]
  q[under,1]=np.clip(q[under,1],-.589+R[under],.589-R[under]);X[under]=DESK4.p+q[under]@DESK4.R.T
  q=STRIP.inv(X);k=(W>0)&(abs(q[:,0])<.0423+R)&(abs(q[:,1])<.2175+R)&(q[:,2]<STRIP_DECK*S+.004+R);side=k&(q[:,2]<.03)
  q[side,0]=np.sign(q[side,0])*(.0423+R[side]);top=k&~side;q[top,2]=STRIP_DECK*S+.004+R[top];X[k]=STRIP.p+q[k]@STRIP.R.T
 res=settle('4',out,E,T,push,TOP4,[(9.,9.)])
 res['frames']=dict(monitor=dict(p=M.p.tolist(),yaw=M.yaw),pc=dict(p=T.p.tolist(),yaw=T.yaw),outlet=dict(p=wall.tolist(),yaw=degrees(atan2(n[1],n[0]))+90,near=1,gang=0),strip=dict(p=STRIP.p.tolist(),yaw=STRIP.yaw,sockets=[4,1]),grommet=gap(9.52,TOP4).tolist());return res
def run(b):return guard() if b=='4' else lay(b,bays[b])
if __name__=='__main__':
 import sys
 from concurrent.futures import ProcessPoolExecutor
 k=sys.argv[1:] or [*bays,'4']
 p=D/'routes.json';out=json.loads(p.read_text()) if p.exists() else {}
 with ProcessPoolExecutor(3) as ex:
  for b,r in zip(k,ex.map(run,k)):out[b]=r
 p.write_text(json.dumps(out))
