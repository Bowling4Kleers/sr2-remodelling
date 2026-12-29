"""Pair of brown harness boots. Millimetres; toes point to -x, right one at y < 0 is the mirror image of the other, folds differ. Floor 0.
Outline, lean of the shafts, heel, toe spring and the place of ring, band and side zip are measured on the old model. New: round leather form with real ankle folds, 2.6 mm leather edge, dark lining, band and strap looped round a steel ring with dome rivets, shaft slit for a side zip with sunk tape, teeth and slider, welt, stacked heel."""
PIECE=900
ip=np.interp
def ZS(x):x=np.asarray(x,float);return np.maximum(sum(ip(x+d,[-172,-158,-138,-116,-94,-22,0,16,40,73,110,150],[8.5,6,2.6,.8,0,0,7,16.5,29,42,45,46]) for d in(-14,-7,0,7,14))/5-.25,0) # under side of the sole
def YX(x):return ip(x,[-158,-80,-20,16,75,150],[-92,-101,-102.5,-106,-102,-100])
def lean(z):u=np.clip((z-95)/201,0,1);return 28*u*u*(1.6-.6*u)
# front point, back point, half width, bottom squareness of each cut through the boot, toe to top
CUT=[((-155.,26),(-155.,9.5),28,.9),((-152.5,37),(-152.5,7.5),38,.75),((-145,45.5),(-145,5.6),45.5,.55),((-131,52),(-131,3.8),52,.5),((-112,57),(-112,3),57,.46),((-90,60.5),(-90,2.4),60,.45),((-66,65),(-66,2.4),60.8,.45),((-44,73),(-44,2.4),60.3,.45),((-24,87),(-22,2.8),58.5,.46),((-10,102),(4,10.5),56.5,.4),((0,118),(36,28.5),54.5,.52),((7,131),(76,44.5),52.5,.6),((11,141),(120,47),51.5,.6),((13,149),(144,49),52,.6),((14,157),(148.2,68),53,.75),((14.5,166),(148.5,105),53.5,1),((14.5,177),(148.8,132),53.5,1),((14,191),(149.5,158),53.5,1),((13.5,210),(151,190),53.5,1),((13,236),(153,226),53.5,1),((13,266),(155.5,262),53.5,1),((13,297.),(158,298.2),53.7,1)]
K_=np.array([[*a,*b,c,d] for a,b,c,d in CUT],float)
def spline(q):
 "Smooth curve through the cuts (monotone pieces, nothing overshoots)."
 n=len(K_);d=np.diff(K_,axis=0);m=np.zeros_like(K_);s=d[:-1]*d[1:]>0;h=np.where(s,2*d[:-1]*d[1:]/np.where(s,d[:-1]+d[1:],1),0);m[1:-1]=h;m[0]=d[0]*[0,1.5,0,1,1.3,1];m[-1]=d[-1];i=np.clip(q.astype(int),0,n-2);t=(q-i)[:,None];a,b=K_[i],K_[i+1];return a*(1+2*t)*(1-t)**2+m[i]*t*(1-t)**2+b*t*t*(3-2*t)-m[i+1]*t*t*(1-t)
FOLD=(((141,-3.4,4.6,.10,1.5),(152,2.4,5.,.16,1.5),(163,-3.8,5.,.22,1.7),(176,2.2,6.,.24,1.6),(189,-2.8,6.,.30,1.4),(206,1.4,8.,.3,1.2)),((138,-2.8,4.6,.06,1.4),(149,2.6,5.,.14,1.6),(160,-3.6,5.2,.20,1.5),(173,2.0,6.,.30,1.7),(185,-3.2,6.,.34,1.6),(200,1.6,8.,.2,1.2)))
TOE=(((-58,-1.3,4.),(-47,1.1,5.),(-36,-1.7,4.5),(-25,1.,5.)),((-62,-1.5,4.5),(-50,1.2,5.),(-39,-1.4,4.5),(-28,1.,5.)))
def base(c,t):
 co,si=np.cos(t),np.sin(t);e=np.where(co<0,c[:,5:6],1.);s=.5-.5*np.sign(co)*np.abs(co)**e;x=c[:,0:1]+(c[:,2:3]-c[:,0:1])*s;z=c[:,1:2]+(c[:,3:4]-c[:,1:2])*s;return np.stack([x,YX(x)+lean(z)-c[:,4:5]*si,z],2)
def surf(q,t,k,normal=False):
 "Points of boot k (0: y < 0) for rows q (place among the cuts) and angles t: 0 front seam, positive outside, pi under the sole or up the heel."
 q=np.atleast_1d(np.asarray(q,float));t=np.atleast_1d(np.asarray(t,float));n_=len(K_)-1;h=.02;c=spline(q)
 def fold(q,t):
  c=spline(q);P=base(c,t);x,z=P[...,0],P[...,2];n=np.cross(base(spline(np.minimum(q+h,n_)),t)-base(spline(np.maximum(q-h,0)),t),base(c,t+h)-base(c,t-h));n/=np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-9);m=np.stack([(c[:,0]+c[:,2])/2,0*q,(c[:,1]+c[:,3])/2],1);m[:,1]=YX(m[:,0])+lean(m[:,2]);n=n*np.where(((P-m[:,None])*n).sum(2)<0,-1,1)[...,None]
  f=0*x;a=np.abs(np.arctan2(np.sin(t),np.cos(t)));near=np.clip(1.15-a/1.9,0,1)**.8;up=np.clip((q-9.5)/1.5,0,1)[:,None]*np.clip((20.5-q)/2.,0,1)[:,None]
  for j,(z0,A_,w,sl,r) in enumerate(FOLD[k]):f=f+1.25*A_*np.exp(-((z-z0+sl*(x-14)*1.1+2.5*np.sin(2*t+j*1.7+k))/w)**2)*near*up*(.75+.25*np.sin(r*t+j*2.1))
  tp=np.clip(1.25-a/1.3,0,1);lo=np.clip((9.5-q)/1.,0,1)[:,None]
  for j,(x0,A_,w) in enumerate(TOE[k]):f=f+A_*np.exp(-((x-x0-3*np.sin(2.2*t+j)-10*(a/1.4)**2)/w)**2)*tp*lo
  f=f-1.6*np.exp(-((q-19.3)/1.6)**2)[:,None]*np.exp(-((t-(.9 if k else -1.0))/.6)**2) # shaft pushed in a little on one side
  return P+f[...,None]*n
 P=fold(q,t)
 if not normal:return P
 n=np.cross(fold(np.minimum(q+h,n_),t)-fold(np.maximum(q-h,0),t),fold(q,t+h)-fold(q,t-h));n/=np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-9);m=np.stack([(c[:,0]+c[:,2])/2,0*q,(c[:,1]+c[:,3])/2],1);m[:,1]=YX(m[:,0])+lean(m[:,2]);return P,n*np.where(((P-m[:,None])*n).sum(2)<0,-1,1)[...,None]
def flatten(P):
 "Side panel laid flat like a boot maker's pattern: every edge and diagonal keeps its length as well as it can."
 r,c=P.shape[:2];I=np.arange(r*c).reshape(r,c);E=[]
 for a,b in((1,0),(0,1),(1,1),(1,-1),(2,0),(0,2)):
  A0=I[:r-a,(-b if b<0 else 0):(c-b if b>0 else c)];B0=I[a:,(0 if b<0 else b):(c+b if b<0 else c)];E.append(np.stack([A0.ravel(),B0.ravel()],1))
 E=np.concatenate(E);Q=P.reshape(-1,3);L=np.linalg.norm(Q[E[:,0]]-Q[E[:,1]],axis=1);w=1/np.maximum(L,.6);n=len(Q);V=np.zeros((n,n));np.add.at(V,(E[:,0],E[:,1]),-w);np.add.at(V,(E[:,1],E[:,0]),-w);V[range(n),range(n)]=-V.sum(1);R=np.linalg.inv(V+1/n)
 X=Q[:,[0,2]]+np.c_[0*L[:1].repeat(n),0*L[:1].repeat(n)]
 for _ in range(900):
  d=X[E[:,0]]-X[E[:,1]];g=(w*L/np.maximum(np.linalg.norm(d,axis=1),1e-6))[:,None]*d;Y=np.zeros_like(X);np.add.at(Y,E[:,0],g);np.add.at(Y,E[:,1],-g);X=R@Y
 return X.reshape(r,c,2)
CACHE={}
ROWS=np.r_[0,.4,.75,1.1,1.55,2.1,3,4,5,6,6.6,7.2,8,9,9.6,10.2,10.9,11.6,12.3,13,13.6,14.2,14.8,15.4,16,16.7,17.5,18.6,20,21]
RI=(list(range(30)),[0, 1, 4, 6, 7, 9, 11, 13, 15, 17, 19, 21, 23, 25, 27, 28, 29],[0, 4, 7, 9, 13, 15, 17, 19, 22, 26, 29],[0, 4, 8, 12, 16, 19, 22, 29])
def angles(q):t=np.linspace(0,pi,21);return t-ip(np.asarray(q,float),[11.5,14],[-.05,.07])[:,None]*np.sin(2*t) # corners lie closer where the cut bends most
CI=(list(range(21)),list(range(0,21,2)),[0,4,8,12,16,20],[0,5,10,15,20])
def grid(k):
 if k in CACHE:return CACHE[k]
 q=np.linspace(0,21,190);t=np.linspace(-pi,pi,161);P,N_=surf(q,t,k,True);CACHE[k]=(q,t,P,N_);return CACHE[k]
def cross(k,al,be,c,cols,lo=0.,hi=21.):
 "Where the boot's skin meets the plane al*x+be*z=c, one point for each angle column; also its normal and the skin length per mm of c."
 q,t,P,N_=grid(k);i0,i1=int(lo/21*189),int(hi/21*189)+1;o=[]
 for j in cols:
  p,n=P[i0:i1,j%160],N_[i0:i1,j%160];g=al*p[:,0]+be*p[:,2]-c;h=np.nonzero(g[:-1]*g[1:]<=0)[0]
  if not len(h):o.append(None);continue
  i=h[0];f=g[i]/(g[i]-g[i+1]+1e-12);o.append((p[i]+f*(p[i+1]-p[i]),w:=unit(n[i]+f*(n[i+1]-n[i])),1/max(np.linalg.norm(A(al,0,be)-w*(w@A(al,0,be))),.35)))
 return o
def onskin(k,p):
 "Points moved onto the skin of the boot along its normal."
 _,_,P,N_=grid(k);F,G=P[:,:160].reshape(-1,3),N_[:,:160].reshape(-1,3);o=[]
 for v in p:i=((F-v)**2).sum(1).argmin();o.append(v-G[i]*((v-F[i])@G[i]))
 return np.array(o)
def line(k,al,be,c,cols,half,lo,hi):
 "Center line and both borders of a strip lying on the boot."
 m=[v for v in cross(k,al,be,c,cols,lo,hi) if v];C=np.array([v[0] for v in m]);d=np.r_[0,np.linalg.norm(np.diff(C,axis=0),axis=1).cumsum()];ok=np.r_[True,np.diff(d)>1e-3];C,N_,d=C[ok],np.array([v[1] for v in m])[ok],d[ok];s=np.linspace(0,d[-1],int(d[-1]/3)+2);C=np.stack([ip(s,d,C[:,i]) for i in range(3)],1);N_=np.stack([ip(s,d,N_[:,i]) for i in range(3)],1);N_/=np.linalg.norm(N_,axis=1,keepdims=True)
 T=np.gradient(C,axis=0);T=sum(T[np.clip(np.arange(len(T))+e,0,len(T)-1)] for e in range(-3,4));w=np.cross(N_,T);w/=np.linalg.norm(w,axis=1,keepdims=True);return C,N_,onskin(k,C-w*half),onskin(k,C+w*half)
def strip(name,k,L,s,h,full,cols=None,kind='strap',w1=.9,mat=None):
 "Strip of leather on the skin. s: places along it (mm), h: height of its upper face there."
 C,N_,E0,E1=L;d=np.r_[0,np.linalg.norm(np.diff(C,axis=0),axis=1).cumsum()];g=lambda Z:np.stack([ip(s,d,Z[:,i]) for i in range(3)],1);c,n,a,b=g(C),g(N_),g(E0),g(E1);h=np.asarray(h,float)[:,None]
 R=[a-n*1.5,a+n*np.maximum(h-w1,-1.5),a+(c-a)*.07+n*h,b+(c-b)*.07+n*h,b+n*np.maximum(h-w1,-1.5),b-n*1.5];R=np.array(R)
 sK,hK=full;U=ip(s,sK,np.r_[0,np.hypot(np.diff(sK),np.diff(hK)).cumsum()]);V=np.array([0,3.2,5.,24.5,26.3,29.5]);sheet(name,kind,M(R,k),tol=.01,rows=[0,1,2,3,4,5] if lod<2 else [0,2,3,5],cols=list(range(len(s))),flat=np.stack([np.repeat(U[None],6,0),np.repeat(V[:,None],len(s),1)],2));return c,n
def M(P,k):return np.asarray(P)*[1,-1 if k else 1,1]
BA=np.radians([0,17,33,48,62,75.]);OUT_X=np.r_[-158.3,-157,-153,-146,-134,-116,-96,-74,-48,-22,4,30,56,80,110+39.5*np.sin(BA)];OUT_W=np.r_[29,35,42.5,49,54.5,60,62.6,63,63,60.5,55,49,45,44,44*np.cos(BA)]
def sole(k):
 n=len(OUT_X);far=(list(range(n)),[0,1,3,5,7,9,10,11,12,13,14,15,16,17,18,19],[0,2,4,7,9,11,13,14,16,18,19],[0,3,7,10,13,17,19])[lod];x,w=OUT_X,OUT_W;c=YX(x);z=ZS(x);a=np.r_[0,np.hypot(np.diff(x),np.diff(z)).cumsum()]
 with part(f'b{k}sole'):
  def face(name,d,h,kind):
   ww=np.maximum(w-d,4);xx=x+d*np.r_[1,.8,.5,.2,np.zeros(n-8),-.1,-.3,-.7,-1];P=np.stack([np.stack([xx,c+s*ww,z+h],1) for s in(-1,1)],1);sheet(name,kind,M(P,k),tol=.01,rows=far,cols=[0,1],flat=np.stack([np.stack([a+(xx-x),c+s*ww],1) for s in(-1,1)],1));return P
  lo=face('under',1.5,0,'sole');up=face('welt',1.0,8.6,'welt');loop=lambda P:np.concatenate([P[:,0],P[::-1,1],P[:1,0]])
  def rim(d,h):ww=w-d;xx=x+d*np.r_[1,.8,.5,.2,np.zeros(n-8),-.1,-.3,-.7,-1];return loop(np.stack([np.stack([xx,c+s*ww,z+h],1) for s in(-1,1)],1))
  ix=sorted(set(far)|{2*n-1-i for i in far}|{2*n});R=np.array([loop(lo),rim(0,1.8),rim(0,7.6),loop(up)]);sheet('edge','edge',M(R,k),tol=.01,rows=[0,1,2,3] if lod<2 else [0,3],cols=ix,even=True)
def heel(k):
 x=np.r_[74.5,92,108+38.5*np.sin(BA)];w=np.r_[42,42.6,42.5*np.cos(BA)];far=(range(8),range(8),[0,2,4,5,7],[0,3,7])[lod];far=list(far);c=YX(x)
 def lp(sx,sw,z):xx=78.+(x-74.5)*sx;P=np.stack([np.stack([xx,c+s*w*sw,z(xx) if callable(z) else z+0*xx],1) for s in(-1,1)],1);return P
 up=lp(1.,1.,lambda q:ZS(q)+1.5)+[-3.5,0,0];cap=lp(.915,.945,9.);dn=lp(.90,.93,0.);loop=lambda P:np.concatenate([P[:,0],P[::-1,1],P[:1,0]]);ix=sorted(set(far)|{15-i for i in far}|{16})
 dn[-2:,:,2]+=[[.6],[1.6]] # rear edge worn round
 with part(f'b{k}heel'):
  sheet('stack','heel',M(np.array([loop(cap),loop(up)]),k),tol=.01,rows=[0,1],cols=ix,even=True);sheet('cap','sole',M(np.array([loop(dn),loop(cap)]),k),tol=.01,rows=[0,1],cols=ix,even=True)
  for nm,P in(('foot',dn),('seat',up))[:2 if lod<3 else 1]:sheet(nm,'sole',M(P,k),tol=.01,rows=far,cols=[0,1],flat=P[...,:2],dens=1. if nm=='foot' else .6)
GAP,DEEP=4.6,2.4 # the shaft is slit for the zip: half the opening, and how far the tape lies behind the leather
CO=([*range(24)],[0,2,4,6,8,10,11,12,13,15,17,19,21,23],[0,4,7,10,11,12,13,16,19,23],[0,5,10,13,18,23]) # columns of the outer half: 10 and 13 are the lips, 11 and 12 the foot of the slit
def slit(k,q,s=1):
 "Outer half of the shaft at rows q: angles of 24 columns, closed below row 14.2, open from row 14.8 up."
 q=np.asarray(q,float);t=angles(q);d=np.linspace(1.15,2.,86);P=surf(q,d,k);h=GAP*np.clip((q-14.2)/.6,0,1);m=t[:,10:11].copy();a,b=m.copy(),m.copy()
 for i in range(len(q)):
  if q[i]>14.1:
   g=P[i,:,0]-(80+.03*(P[i,:,2]-127));a[i],b[i]=ip([-h[i],h[i]],g,d)
 return np.concatenate([t[:,:10],a,a,b,b,t[:,11:]],1),(a+b)/2
def upper(k):
 R,C,D=RI[lod],CI[lod],CO[lod];one=[j for j in D if j not in(11,12,13)]
 with part(f'b{k}up'):
  E_={}
  for nm in('out','in'):
   if nm=='out':
    T,mid=slit(k,ROWS);P,n=surf(ROWS,T,k,True)
    if (k,nm) not in CACHE: # the pattern is laid flat closed, then the slit is given its own width in it
     t1=np.concatenate([T[:,:10],mid,T[:,14:]],1);F=flatten(surf(ROWS,t1,k));u=F[:,11]-F[:,9];u/=np.linalg.norm(u,axis=1,keepdims=True);w=np.clip((ROWS-14.2)/.6,0,1)[:,None];CACHE[k,nm]=np.concatenate([F[:,:10],*[(F[:,10]+u*w*e)[:,None] for e in(-5.6,-3.4,3.4,5.6)],F[:,11:]],1)
    P[:,11:13]-=n[:,11:13]*DEEP*np.clip((ROWS-14.2)/.6,0,1)[:,None,None];d_=P[-2,11:13]-P[-1,11:13];P[-1,11:13]+=1.8*d_/np.linalg.norm(d_,axis=1,keepdims=True)+n[-1,11:13]*.25;CACHE['slit',k]=(P[:,11:13].mean(1),unit(n[-1,11]),n[:,11:13].mean(1)) # the tape ends just under the rim
   else:
    P=surf(ROWS,-angles(ROWS),k)
    if (k,nm) not in CACHE:CACHE[k,nm]=flatten(P)
   if lod>1:P=P.copy();g=[[0,2,4,7,9,11,13,14,16,18,19],[0,3,7,10,13,17,19]][lod-2];P[...,2]=np.maximum(P[...,2],np.interp(P[...,0],OUT_X[g],ZS(OUT_X[g]))+3.2) # the coarser sole cuts the hollow of the arch: stay above it
   sheet(nm,'leather',M(P,k),tol=.01,rows=R,cols=D if nm=='out' else C,flat=CACHE[k,nm]);E_[nm]=P
  L=[E_['out'][0][i] for i in one]+[E_['in'][0][i] for i in C[::-1]][1:-1];L=np.array(L);poly('toe','leather',M(L,k),L[:,1:])
  q=np.array([21,20.2,18.6,16.8,15.,13.6,12.4]);ri=([0,1,2,4,6],[0,1,2,4,6],[0,2,6],[0,6])[lod];floor=[];deep=np.array([3,3,3.6,6.5,7.5,7.5,7.5])[:,None,None]+(0,1,4,7)[lod]
  for nm,s in(('out',1),('in',-1)):
   c_=D if s>0 else C;ts=slit(k,q)[0] if s>0 else -angles(q)
   if lod>2 and s>0 and (k,'l'+nm) in CACHE:ts[:,10:14]=ts[:,10:14].mean(1,keepdims=True) # one edge behind the slit is enough far away
   Q,n=surf(q,ts,k,True);I=Q-n*np.array([3,3,3.6,6.5,7.5,7.5,7.5])[:,None,None];I[0]=Q[0]-n[0]*[1,1,0]*2.6-[0,0,.6]
   if (k,'l'+nm) not in CACHE:CACHE[k,'l'+nm]=flatten(I)
   I[1:]=(Q-n*deep)[1:];sheet('rim'+nm,'edge',M(np.array([E_[nm][-1],(E_[nm][-1]+I[0])/2+[0,0,.5],I[0]]),k),tol=.01,rows=[0,1,2] if lod<1 else [0,2],cols=c_,even=True);sheet('lin'+nm,'lining',M(I,k),tol=.01,rows=ri,cols=c_,flat=CACHE[k,'l'+nm],dens=.7);floor.append(I[-1])
  L=np.array([floor[0][i] for i in one]+[floor[1][i] for i in C[::-1]][1:-1]);v=unit((L[len(one)-1]-L[0])*[1,0,1]);poly('insole','lining',M(L,k),np.c_[L@v,L[:,1]],dens=.5)
RX,RZ=72.,101. # ring
def harness(k):
 q,t,P,N_=grid(k);z=RZ;half=10.5
 side=[j for j in range(84,158)];ln=cross(k,-.0,1.,RZ,side,9,19);j0=min((abs(v[0][0]-RX),j) for v,j in zip(ln,side) if v)[1];C0,n0=[(v[0],v[1]) for v,j in zip(ln,side) if j==j0 and v][0]
 # band right round the ankle, one end on each side of the ring
 L=line(k,.085,1.,RZ+.085*RX,list(range(j0,j0+161)),half,8.5,18.);tot=np.linalg.norm(np.diff(L[0],axis=0),axis=1).sum()
 e=[9.,10.,13.4,17.,20.6,25.];h=[-1.4,1.5,6.2,7.3,6.0,3.];mid=np.linspace(34,tot-34,(30,13,8,5)[lod]);s=np.r_[e,mid,tot-np.array(e)[::-1]];H=np.r_[h,0*mid+3.,h[::-1]]
 if lod>1: # far away the leather is a coarse polygon: the strap bends exactly over its corners, else it sinks in
  js={80+4*c for c in(0,4,7,10,13,16,20)}|{80-4*c for c in(4,8,12,16)} if lod<3 else {80+4*c for c in(0,5,15,20)}|{80-4*c for c in(5,10,15)}
  dc=np.r_[0,np.linalg.norm(np.diff(L[0],axis=0),axis=1).cumsum()];cs=[dc[((L[0]-v[0])**2).sum(1).argmin()] for v in cross(k,.085,1.,RZ+.085*RX,sorted(js),8.5,18.) if v];mid=np.array(sorted({round(float(c),1) for c in cs if 27<c<tot-27}));s=np.r_[e,mid,tot-np.array(e)[::-1]];H=np.r_[h,0*mid+(3.6 if lod<3 else 3.6),h[::-1]]
 if lod==1:pick=[0,1,3,5]
 elif lod>1:pick=[0,3,5] if lod==2 else [1]
 else:pick=list(range(6))
 g=np.r_[pick,6+np.arange(len(mid)),len(s)-1-np.array(pick)[::-1]].astype(int)
 with part(f'b{k}band',3):strip('band',k,L,s[g],H[g],(np.r_[e,34.,tot-34.,tot-np.array(e)[::-1]],np.r_[h,3.,3.,h[::-1]]))
 up=[j for j in range(j0,159)];D=line(k,1.,-.22,RX-.22*RZ,up,half,4.,18.);d=np.r_[0,np.linalg.norm(np.diff(D[0],axis=0),axis=1).cumsum()];zz=D[0][:,2];end=d[np.nonzero(zz<ZS(D[0][:,0])+13)[0][0]] if (zz<ZS(D[0][:,0])+13).any() else d[-1]-3
 m2=np.linspace(33,end,(5,3,2,2)[lod]);s2=np.r_[e,m2];H2=np.r_[h,0*m2+3.];g2=np.r_[pick,6+np.arange(len(m2))].astype(int)
 with part(f'b{k}drop',3):strip('drop',k,D,s2[g2],H2[g2],(np.r_[e,34.,end],np.r_[h,3.,3.]))
 # ring: bent a little with the boot
 a=unit(np.cross([0,0,1.],n0));a=a if a[0]>0 else -a;b=np.cross(n0,a);b=b if b[2]>0 else -b;u=np.linspace(0,2*pi,(20,12,8,5)[lod]+1);wv=np.linspace(0,2*pi,(7,6,4,3)[lod]+1);R=17.
 T=np.array([[C0+a*(R+2.1*cos(p))*cos(v)+b*(R+2.1*cos(p))*sin(v)+n0*(3.6+2.1*sin(p)-((R*cos(v))**2)/118.) for v in u] for p in wv])
 with part(f'b{k}ring',3):sheet('ring','steel',M(T,k),tol=.01,rows=list(range(len(wv))),cols=list(range(len(u))),mat='Steel',even=True)
 for i,(Q,s_) in enumerate(((L,31.),(L,tot-31.),(D,31.))):
  dd=np.r_[0,np.linalg.norm(np.diff(Q[0],axis=0),axis=1).cumsum()];G=lambda Z:np.array([ip(s_,dd,Z[:,c]) for c in range(3)])
  for v in(0,1):
   o=(G(Q[0])*.5+G(Q[2+v])*.5)+G(Q[1])*2.9;n=M(G(Q[1]),k);o=M(o,k);x_=unit(np.cross([0,0,1.],n));f=Fr(tuple(o),tuple(x_),tuple(np.cross(n,x_)))
   with part(f'riv{k}{i}{v}',3,share='riv',face=n):
    if lod>1:c=circle(4.2,n=4)[:-1];poly('flat','stud',f(c[:,0],c[:,1],.5),c)
    else:turn('r','stud',[(4.4,-.6),(3.6,1.6),(0,2.8)],f,n=(10,6)[lod])
def zipper(k):
 "Row of teeth on the tape in the slit, flush with the leather, closed up to the rim; slider and pull at the top."
 P,_,N_=CACHE['slit',k];R_=[r for r in RI[lod] if ROWS[r]>14.5];r0=[r for r in RI[lod] if ROWS[r]<14.5][-1];lo=.4*P[r0]+.6*P[R_[0]];nl=N_[r0]*.4+N_[R_[0]]*.6
 C=np.array([lo,*[P[r] for r in R_]])[::-1];n=np.array([nl,*[N_[r] for r in R_]])[::-1];n/=np.linalg.norm(n,axis=1,keepdims=True);C[0]+=unit(C[1]-C[0])*.6;zs=C[:,2];r=np.cross(n,unit(C[0]-C[-1]));r/=np.linalg.norm(r,axis=1,keepdims=True);U=np.clip(296.6-zs,0,None)
 def bar(name,w,h,kind,mat):
  R=np.array([C+r*s*w+n*g for s,g in((-1.12,-.6),(-1.,h),(1.,h),(1.12,-.6))]);kw=dict(mat=mat);V=np.array([0,h+.6,h+.6+2*w,2*h+1.2+2*w]);sheet(name,kind,M(R,k),tol=.01,rows=[0,1,2,3] if lod<3 else [1,2],cols=list(range(len(zs))),flat=np.stack([np.repeat(U[None],4,0),np.repeat(V[:,None],len(zs),1)],2),**kw)
  for e,s in(('a',0),('b',-1))[:2 if lod<3 else 0]:poly(name+e,kind,M(R[:,s],k),np.stack([(R[:,s]-C[s])@r[s],(R[:,s]-C[s])@n[s]],1),**kw)
 with part(f'b{k}chain',3,face=M(n[0],k) if lod>2 else None):bar('chain',2.6,2.1 if lod<3 else 3.2,'chain','Steel')
 dn=unit(P[27]-P[29]);m0=n[0];c0=P[29]
 f=Fr(tuple(M(c0+dn*11+m0*1.5,k)),tuple(M(r[0],k)),tuple(M(np.cross(n[0],r[0]),k)));f=f if f.z@M(m0,k)>0 else Fr(tuple(f.o),tuple(-f.x),tuple(f.y));sg=1 if f.y[2]<0 else -1
 with part(f'b{k}slide',2):plate('s','steel',rounded([(-3.9,-6),(3.9,-6),(3.1,6),(-3.1,6)],(1.5,)*4,(2,1,1,1)[lod]),2.6,f,.5,mat='Steel')
 with part(f'b{k}pull',3,face=f.z if lod>2 else None):
  if lod>2:c=np.array([(-2.6,-1.),(2.6,-1.),(3.2,23.),(-3.2,23.)])*[1,sg];c=c if sg>0 else c[::-1];poly('p_top','steel',f.at(0,0,2.5)(c[:,0],c[:,1],1.5),c,mat='Steel')
  else:plate('p','steel',rounded([(-2.6,sg*-1.) ,(2.6,sg*-1.),(3.2,sg*23),(-3.2,sg*23)][::sg],(1.2,)*4,(2,1,1,1)[lod]),1.5,f.at(0,0,2.5),.4,mat='Steel')
def model():
 for k in(0,1):upper(k);sole(k);heel(k);harness(k);zipper(k)
