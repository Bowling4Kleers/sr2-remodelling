"""Lay the keyboard and mouse cords of each spot into routes.json, beside the three cords already there.
They start on the stub of the keyboard and the sleeve of the mouse (Room/R1/poses.json), lie over the desk top round the monitor foot, drop through the
mouth of the cable ring with the other two and end in the PC's PS/2 sockets. At the desk set the older cords settle again with them: through the ring's mouth
instead of its cap, and round the outside of the desk legs. Their wall plugs are first pushed home in the desk set's own outlets (System/R1/shape.py), with the desk set turned 179 degrees.
python ps2route.py [desk ...]"""
import json,sys,heapq,numpy as np
from math import *
from pathlib import Path
from scipy.spatial import cKDTree
import route as Q
D=Path(__file__).resolve().parent;O=D.parents[1];S=.00146
PO=json.loads((O/'Room/R1/poses.json').read_text());IDS={'1':(1255,1253,1254),'2':(1240,1239,1238),'3':(1237,1236,1235),'4':(1190,1188,1189)}
RK,RM=.0023,.0022;PLUG=.27+40*S-.0006 # where the plug's sleeve hands over to the cord, along the PC's depth
TURNS=(179,) # how the desk set stands in the room (Room/R1/scene.py)
Y0={'1':(1,-1),'2':(1,1),'3':(-1,-1)} # corner of the desk set each spot belongs to
def mouth(b):
 """Middle of the ring's cable mouth and the way to the wall. """
 sx,sy=Y0[b];o=[]
 for t in TURNS:
  R=Q.rot(t)[:2,:2];u=R@(np.array((-sx,-sy))/2**.5);o.append((R@np.array((sx*.298,sy*.302))+(.048,.00184)+u*.0195,u))
 return o[0][0],o[0][1],[q[0]-q[1]*.0195 for q in o]
FACE=dict(monitor_power=42.,pc_power=42.47) # moulded face of the white and the black plug, in front of its origin (art/plugs_low.npz)
def sockets(b):
 """The two lower openings of this spot's outlet: middle between slots and earth, way out of the wall and way along it, in room metres."""
 src=(O/'System/R1/shape.py').read_text();RUN=[((-2.95,0),(1,0)),((-.95,0),(1,0)),((.95,0),(1,0)),((2.95,0),(1,0)),((0,-2.95),(0,1)),((0,-.95),(0,1)),((0,.95),(0,1)),((0,2.95),(0,1))]
 out=eval(src.split('OUTLETS=')[1].split('}')[0]+'}');x=float(src.split('PLATE[(i,s)]=')[1].split()[0].split('#')[0])/1000;R=Q.rot(TURNS[0]);want=np.array(Q.bays[b]['outlet'][1],float);best=[]
 for i,s in out:
  m,u=RUN[i];m=np.array([*m,0.]);u=np.array([*u,0.]);n=np.cross(u,(0,0,1))*(1 if s==0 else -1);a=np.cross((0,0,1),n);o=R@(m+n*.062+a*x+np.array((0,0,.32)))+(.048,.00184,0)
  if R@n@want>.5:best.append((np.linalg.norm(o-np.array(Q.bays[b]['outlet'][0])),i,o,R@n,R@a))
 _,_,o,n,a=min(best,key=lambda q:q[0]);return [o+a*g+n*.0042+np.array((0,0,-.0278)) for g in(-.05,.05)],n,a
def seat(b,r):
 """Push both wall plugs home: their face .15 mm before the socket face, blades and earth pin on the middle of their openings. The last 15 cm of cord follow."""
 so,n,a=sockets(b)
 for k,f in FACE.items():
  p=np.array(r[k]['points']);c=min(so,key=lambda q:np.linalg.norm((q-p[-1])@a));to=c+n*(f*S+.00015)+np.array((0,0,((3-4)+(-9+7.9))/2*.00146));d=to-p[-1]
  back=np.linalg.norm(p-p[-1],axis=1);s=np.r_[np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1)[::-1])[::-1],0];t=np.clip(1-(s-.02)/.15,0,1);w=t*t*(3-2*t);q=p+w[:,None]*d;r[k]['points']=q.round(5).tolist()
  print(b,k,'seated: forward %.1f mm, along the wall %.2f, up %.2f'%(-1000*d@n,1000*d@a,1000*d[2]))
def slots(b):
 """Each cord's own place in the mouth: the two thin ones side by side nearest the desk, then the thick ones toward the wall."""
 c,u,_=mouth(b);v=np.array((-u[1],u[0]));near=lambda i:np.sign((np.array(PO[str(IDS[b][i])][:2])-c)@v);k=near(0) if near(0)!=near(1) else np.sign((np.array(PO[str(IDS[b][0])][:2])-PO[str(IDS[b][1])][:2])@v)
 a,z=('monitor_power','video') if b!='1' else ('video','monitor_power');return {'keyboard':c-u*.0040+v*k*.0024,'mouse':c-u*.0040-v*k*.0024,a:c+u*.0027,z:c+u*.0119}
def tuck(b,route):
 """Slide the two old cords into the mouth of the ring, fading out along the cord."""
 sl=slots(b)
 for k in('video','monitor_power'):
  p=np.array(route[k]['points']);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];j=next(i for i in range(len(p)-1) if p[i,2]>=.745>p[i+1,2]);to=sl[k];d=to-p[j,:2]
  hang=(p[:,2]<.80)&(p[:,2]>.6);w=np.exp(-((s-s[j])/.11)**2);near=abs(s-s[j])<.012 # straight through the board
  q=p.copy();q[:,:2]+=w[:,None]*d
  for i in np.nonzero(abs(s-s[j])<.05)[0]:
   f=np.clip((.05-abs(s[i]-s[j]))/.02,0,1);q[i,:2]=q[i,:2]*(1-f)+to*f if p[i,2]<.7534+.012 else q[i,:2]
  for _ in range(4):y=q.copy();y[2:-2]=q[2:-2]*.5+(q[1:-3]+q[3:-1])*.25;q=y
  route[k]['points']=q.round(5).tolist();print(b,k,'moved at the ring %.1f mm, longest step %.4f'%(1000*np.linalg.norm(d),np.linalg.norm(np.diff(q,axis=0),axis=1).max()))
def legs(b):
 sx,sy=Y0[b];o=[]
 for t in TURNS:
  R=Q.rot(t)[:2,:2]
  for a in(1.8,2.1):
   for d in(.199,.697):o+=[R@np.array((sx*u,sy*w))+(.048,.00184) for u,w in((a,d),(d,a))]
 return np.array(o)
def aside(b,P):
 "Move a cord on the floor to the open side of the two legs beside the PC."
 P=P.copy();y=abs(P[:,1]);f=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1));w=f((y-1.40)/.26)*f((2.36-y)/.16)*(P[:,2]<.05);P[:,0]+=(1 if b=='3' else -1)*.215*w;return P
def path(a,b_,solid,box,step=.01):
 """Shortest way over the desk top that keeps clear of things; solid gives metres of clearance for points."""
 lo,hi=box;n=np.ceil((hi-lo)/step).astype(int)+1;X=lo+np.stack(np.meshgrid(np.arange(n[0]),np.arange(n[1]),indexing='ij'),-1)*step;c=solid(X.reshape(-1,2)).reshape(n);cost=1+6*np.exp(-np.maximum(c,0)/.02);cost[c<.006]=1e6
 i=tuple(np.round((a-lo)/step).astype(int));e=tuple(np.round((b_-lo)/step).astype(int));best={i:0};came={};h=[(0,i)]
 while h:
  g,p=heapq.heappop(h)
  if p==e:break
  if g>best[p]:continue
  for dx in(-1,0,1):
   for dy in(-1,0,1):
    q=(p[0]+dx,p[1]+dy)
    if q==p or not(0<=q[0]<n[0] and 0<=q[1]<n[1]):continue
    v=g+hypot(dx,dy)*cost[q]
    if v<best.get(q,1e18):best[q]=v;came[q]=p;heapq.heappush(h,(v,q))
 o=[e]
 while o[-1]!=i:o.append(came[o[-1]])
 P=X[tuple(np.array(o[::-1]).T)];P[0],P[-1]=a,b_
 for _ in range(12):P[1:-1]=(P[:-2]+P[2:]+2*P[1:-1])/4
 return P,best[e]
def every(P,d):
 P=np.asarray(P);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];t=np.linspace(0,s[-1],max(2,int(round(s[-1]/d))+1));return np.stack([np.interp(t,s,P[:,i]) for i in range(P.shape[1])],1)
def lay(b,routes):
 r=routes[b];top=r['frames']['monitor']['p'][2];kb,ms,pd=[Q.Pose(PO[str(i)][:3],PO[str(i)][3]) for i in IDS[b]];Mo=Q.Pose(r['frames']['monitor']['p'],r['frames']['monitor']['yaw']);T=Q.Pose(r['frames']['pc']['p'],r['frames']['pc']['yaw']);vd=T.d((0,1,0))
 if b!='4':seat(b,r);tuck(b,r)
 foot=Mo((0,.146,0))[:2];pad_top=pd.p[2]+.0073
 def box(X,p,hx,hy):q=(np.c_[X,np.zeros(len(X))]-(*p.p[:2],0))@p.R;d=np.abs(q[:,:2])-(hx,hy);return np.linalg.norm(np.maximum(d,0),axis=1)+np.minimum(d.max(1),0)
 disc=lambda X:np.linalg.norm(X-foot,axis=1)-.176
 desk4=Q.Pose((-3.573,9.498,0),8.25)
 def limit(X): # stay on the desk
  if b=='4':q=(np.c_[X,np.zeros(len(X))]-(*desk4.p[:2],0))@desk4.R;return np.where(X[:,1]>9.40,9,(9.60-X[:,1])*0-1) if 0 else np.minimum(.52-q[:,0],9)
  c,u,_=mouth(b);sx,sy=Y0[b];R=Q.rot(180)[:2,:2];w=np.stack([-sx*(X[:,0]-.048)*1.,-sy*(X[:,1]-.002)],1);return np.minimum(w[:,0],w[:,1])-.062
 if b=='4':
  h=np.array(r['frames']['grommet'][:2]);gap=lambda y:np.array((-3.1009-.1435*(y-9.5665)/.9897-3.062-.1683*(y-9.4))/2);slot={'keyboard':np.array((float(gap(9.505)),9.505)),'mouse':np.array((float(gap(9.485)),9.485))}
  rack=[Q.Pose((-3.245,9.335,0),8.25)]
 else:slot=slots(b);rack=[]
 E={'keyboard':(kb.d((0,1,0)),-vd),'mouse':(ms.d((0,1,0)),-vd)};out={}
 floorv=np.array(r['video']['points']) if b=='4' else aside(b,np.array(r['video']['points']));j=next(i for i in range(len(floorv)) if floorv[i,2]<.02);je=len(floorv)-next(i for i in range(len(floorv)) if floorv[::-1][i,2]<.02);low=every(floorv[j:je],.30)
 for k,start,rad,x,sg in(('keyboard',kb((0,.0851,.0039)),RK,.085,1),('mouse',ms((0,.0544,.0104)),RM,.057,-1)):
  d=E[k][0];s0=start+d*.05;clear=lambda X:np.minimum.reduce([box(X,kb,.238,.0885),disc(X),limit(X)]+([box(X,pd,.125,.091),box(X,ms,.04,.06)] if k=='keyboard' else [])+[box(X,q,.15,.125) for q in rack])
  lo=np.minimum.reduce([s0[:2],slot[k],foot])-.35;hi=np.maximum.reduce([s0[:2],slot[k],foot])+.35
  P,_=path(s0[:2],slot[k],clear,(lo,hi));P=every(P,.24);n_=len(P)
  # lazy lie: gentle sideways waves, kept clear of everything
  t=np.gradient(P,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];nrm=np.stack([-t[:,1],t[:,0]],1);g=np.random.default_rng(70*int(b)+(k=='mouse'));wav=g.uniform(.012,.026,n_)*np.where(np.arange(n_)%2,1,-1);wav[[0,-1]]=0;P2=P+nrm*wav[:,None];P=np.where((clear(P2)>.012)[:,None],P2,P)
  z=np.full(n_,top+rad+.012);z[-1]=top+rad+.004;desk=np.c_[P,z][1:-1]
  if k=='mouse':on=box(desk[:,:2],pd,.123,.0894)<.01;desk[on,2]=pad_top+rad+.004
  a=slot[k];back=(P[-2]-a)/max(np.linalg.norm(P[-2]-a),1e-6);hole=np.r_[a,top-.006]
  desk=desk[np.linalg.norm(desk[:,:2]-a,axis=1)>.07]
  tail=T((x,PLUG,.463));side=np.stack([-np.gradient(low[:,1]),np.gradient(low[:,0])],1);side/=np.linalg.norm(side,axis=1)[:,None]
  F=low.copy();F[:,:2]+=side*(sg*g.uniform(.018,.05,len(low)))[:,None];F[:,2]=rad+.004
  pts=[start,start+d*.02,*([] if k=='mouse' else []),*desk,np.r_[a+back*.035,top+rad+.012],np.r_[a+back*.008,top+rad+.004],hole,np.r_[a,top-.075],np.r_[a*.6+low[0,:2]*.4,top*.5],*F[1:-1],tail+vd*.12+(0,0,-.44),tail+vd*.09+(0,0,-.2),tail+vd*.045+(0,0,-.02),tail]
  out[k]=dict(r=rad,p=pts,hole=[(hole,5)])
 OLD=('video','monitor_power','pc_power') if b!='4' else ()
 if OLD:
  n=np.array(Q.bays[b]['outlet'][1],float);n/=np.linalg.norm(n);ed=Mo.d(Q.BACK);LG=legs(b);QD=[(Q.Pose((.048,.00184,0),t),t) for t in TURNS]
  for k in OLD:
   P=aside(b,np.array(r[k]['points']));P=np.r_[P[:1],every(P,.03)[1:-1],P[-1:]];out[k]=dict(r=r[k]['r'],p=P,hole=[(np.r_[slot[k],top-.006],5)] if k in slot else []);E[k]=(ed if k!='pc_power' else vd,-vd if k=='video' else -n)
 names=['keyboard','mouse',*(k for k in OLD if k in slot)];RS=np.array([out[k]['r'] for k in names]);sl=np.array([slot[k] for k in names])
 fixed={k:dict(r=v['r'],points=np.array(v['points'])) for k,v in r.items() if isinstance(v,dict) and 'points' in v and k not in('keyboard','mouse',*OLD)} or dict(none=dict(r=0.,points=np.array([[0,0,-9.],[0,0,-9.01]])))
 FX=np.vstack([v['points'] for v in fixed.values()]);FX=np.vstack([FX,(FX[1:]+FX[:-1])/2]);FR=np.concatenate([np.full(len(v['points']),v['r']) for v in fixed.values()]);FR=np.r_[FR,FR[:-1]];ok=np.r_[True,np.linalg.norm(np.diff(FX,axis=0),axis=1)<.02];FX,FR=FX[ok],FR[ok];tree=cKDTree(FX)
 wall=np.array((-3.062,9.4,0));wn=np.array((-1.,-.1683,0));wn/=np.linalg.norm(wn)
 def push(X,W,R,above):
  free=W>0;who=abs(R[:,None]-RS).argmin(1);drop=abs(R[:,None]-RS).min(1)<1e-6;new=drop&(who<2)
  if b=='4':
   h=(X-wall)@wn-R;m=(h<0)&free;X[m]-=h[m,None]*wn;q=desk4.inv(X);under=~above&free;edge=np.where(q[:,2]>.846,.477,.438)+R;m=under&(q[:,2]>.70)&(q[:,2]<top+.004)&(q[:,0]<edge);q[m,0]=edge[m];q[under,1]=np.clip(q[under,1],-.589+R[under],.589-R[under]);X[under]=desk4.p+q[under]@desk4.R.T
   st=Q.STRIP;q=st.inv(X);m=free&(abs(q[:,0])<.0423+R)&(abs(q[:,1])<.2175+R)&(q[:,2]<.06);q[m,0]=np.sign(q[m,0])*(.0423+R[m]);X[m]=st.p+q[m]@st.R.T
  else:
   sx,sy=Y0[b]
   for P_,t in QD:
    q=P_.inv(X)
    for ax,sg in((0,sx),(1,sy)):
     h=sg*q[:,ax]-np.where(X[:,2]<.05,.063,.058)-R;m=(h<0)&free&(X[:,2]<.69)&((X[:,2]<.05)|(t==179));X[m]-=(h[m]*sg)[:,None]*P_.R[:,ax]
   for l in LG:
    d=X[:,:2]-l;e=np.linalg.norm(d,axis=1);need=np.where(X[:,2]<.022,.051,.027)+R;m=free&(e<need)&(X[:,2]<.69);X[m,:2]+=d[m]/np.maximum(e[m],1e-6)[:,None]*(need-e)[m,None]
   # through ring and board: a straight drop in its own place in the mouth
   to=sl[who]-X[:,:2];far_=np.linalg.norm(to,axis=1);dd=np.linalg.norm(X[:,:2]-mouth(b)[2][0],axis=1);cap=top+.0060+R
   m=free&drop&(X[:,2]>.69)&(X[:,2]<cap)&((X[:,2]<top)|(far_<.007));X[m,:2]+=to[m]*.8
   m=free&drop&above&(dd<.047)&(far_>=.007);X[m,2]=np.maximum(X[m,2],cap[m])
  hi=X[:,2]>top-.02;m=free&new&above&(np.linalg.norm(X[:,:2]-sl[who],axis=1)<.25)&(X[:,2]>top+.015+R);X[m,2]+=(top+.015+R[m]-X[m,2])*.2 # thin cords bend over the edge without a hump
  q=(X-(*kb.p[:2],0))@kb.R;m=free&hi&(X[:,2]<top+.05)&(abs(q[:,0])<.236+R)&(abs(q[:,1])<.0862+R)
  if m.any():
   dx,dy=.236+R[m]-abs(q[m,0]),.0862+R[m]-abs(q[m,1]);a=q[m].copy();sx=dx<dy;a[sx,0]+=(np.sign(a[:,0])*dx)[sx];a[~sx,1]+=(np.sign(a[:,1])*dy)[~sx];X[m,:2]=(kb.p+a@kb.R.T)[:,:2]
  d=X[:,:2]-foot;l=np.linalg.norm(d,axis=1);m=free&hi&(X[:,2]<top+.075)&(l<.1755+R);X[m,:2]=foot+d[m]/l[m,None]*(.1755+R[m])[:,None]
  q=(X-(*pd.p[:2],0))@pd.R;in_=free&above&(abs(q[:,0])<.1235)&(abs(q[:,1])<.0898);m=in_&~(new&(who==0));X[m,2]=np.maximum(X[m,2],pad_top+R[m])
  m=in_&new&(who==0)
  if m.any():a=q[m];dx=.1265-abs(a[:,0]);dy=.0928-abs(a[:,1]);sx=dx<dy;a[sx,0]+=(np.sign(a[:,0])*dx)[sx];a[~sx,1]+=(np.sign(a[:,1])*dy)[~sx];X[m,:2]=(pd.p+a@pd.R.T)[:,:2]
  for p_ in rack:
   q=(X-(*p_.p[:2],0))@p_.R;m=free&hi&above&(abs(q[:,0])<.165)&(abs(q[:,1])<.137)
   if m.any():q[m,1]=.137;X[m,:2]=((p_.p+q@p_.R.T)[m])[:,:2]
  dist,i=tree.query(X,distance_upper_bound=.012);m=free&np.isfinite(dist)
  if m.any():
   need=R[m]+FR[i[m]]+.0004;v=X[m]-FX[i[m]];l=np.maximum(dist[m],1e-6);k_=l<need;f=(v/l[:,None]*(need-l)[:,None]*.7)*k_[:,None];lift=k_&(above[m])&(v[:,2]>-.002);f[lift,2]=np.maximum(f[lift,2],(need-l)[lift]*.5);X[m]+=f
 res=Q.settle(b,out,E,T,push,top,[(9.,9.)] if b=='4' else legs(b)[::1])
 for k in('keyboard','mouse'):
  p=np.array(res[k]['points']);dn=p[(p[:,2]>top-.02)];print('  ',k,'foot gap %.1f mm, keyboard gap %.1f, pad gap %.1f, PC end off %.2f mm'%(1000*(disc(dn[:,:2]).min()-res[k]['r']),1000*(box(dn[4:,:2],kb,.235,.0855).min()-res[k]['r']),1000*(box(dn[4:,:2],pd,.123,.0894).min()-res[k]['r']),1000*np.linalg.norm(p[-1]-T((dict(keyboard=.085,mouse=.057)[k],PLUG,.463)))))
 r.update(res)
 fr=r.pop('frames');r['frames']=fr;return r
if __name__=='__main__':
 p=D/'routes.json';R=json.loads(p.read_text())
 ks=sys.argv[1:] or [*'1234']
 if any('keyboard' in R[b] for b in ks):raise SystemExit('these desks already have the new cords; start from the routes.json of route.py')
 from concurrent.futures import ProcessPoolExecutor
 with ProcessPoolExecutor(3) as ex:
  for b,r in zip(ks,ex.map(lay,ks,[R]*len(ks))):R[b]=r
 p.write_text(json.dumps(R))
