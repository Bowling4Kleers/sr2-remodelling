"""Wall telephone of the ward. Millimetres; wall at y 0, front toward -y, lower edge of the housing at z 0.
Not in the original game (our ward addition). Built after a Western Electric 2554BMP of 1980; names and numbers of the parts
from Cortelco section 50-554-107, sizes from the 3/4 inch spacing of the keys and square-on photographs."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
from contextlib import contextmanager
@contextmanager
def onto(m):
 global M0
 a,M0=M0,m;yield;M0=a
def _on(f):
 "Builders use the sheet that is current when they are called."
 import inspect
 i=list(inspect.signature(f).parameters).index('mat')
 def g(*a,**k):
  if len(a)<=i:k.setdefault('mat',M0)
  return f(*a,**k)
 return g
along,sheet,plate=_on(along),_on(sheet),_on(plate)
def pol(name,kind,P,q,holes=(),dens=1.):poly(name,kind,P,q,holes,mat=M0,dens=dens)
def flat(name,kind,fr,L,z=0,holes=(),dens=1.):q=np.asarray(L,float);pol(name,kind,fr(q[:,0],q[:,1],z),q,[(fr(np.asarray(h)[:,0],np.asarray(h)[:,1],z),np.asarray(h)) for h in holes],dens)
B=Fr((0,0,0),(1,0,0),(0,0,1)) # x to the right, up, out from the wall
P3=lambda x,z,c:np.stack(np.broadcast_arrays(np.asarray(x,float),-np.asarray(c,float),np.asarray(z,float)),-1)
CR='beige';CH='chrome';CO='cord'
nn=lambda *a:a[min(lod,len(a)-1)]
def arc(cx,cy,r,a0,a1,n):t=np.radians(np.linspace(a0,a1,n+1));return np.stack([cx+r*np.cos(t),cy+r*np.sin(t)],1)
def smooth(C,m=10):
 C=np.asarray(C,float);V_=np.vstack([2*C[0]-C[1],C,2*C[-1]-C[-2]]);Q=[]
 for i in range(1,len(V_)-2):
  a,b,c,d=V_[i-1:i+3]
  for t in np.arange(m)/m:Q.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
 return np.array(Q+[C[-1]])
def even(P,n):d=np.concatenate([[0],np.linalg.norm(np.diff(P,axis=0),axis=1).cumsum()]);t=np.linspace(0,d[-1],n);return np.stack([np.interp(t,d,P[:,k]) for k in range(3)],1),d[-1]
def wire(name,kind,P,r,n=(7,4,3,3),tol=1.,dens=1.,caps=True,ref=(.3,.9,.1)):P=np.asarray(P,float);along(name,kind,circle(r,n=nn(*n))*[1.136,.568],P,frames(P,ref)[1],tol=tol,least=(2,nn(*n)+1),dens=dens,caps=caps)
def frames(P,ref=(.3,.9,.1)):
 T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];x=unit(np.cross(T[0],ref));X=[]
 for t in T:x=unit(x-t*(x@t));X.append(x)
 X=np.array(X);return T,X,np.cross(T,X)
def coil(name,P,R,deep,pitch,wr=2.3):
 "Tightly wound cord as one helical skin: ridge and valley lines run round the cord like the real turns; a few open turns of bare wire at both ends."
 L=np.linalg.norm(np.diff(P,axis=0),axis=1).sum();Q,_=even(P,int(L)+1);T,X,Y=frames(Q);o=min(40.,.12*L);N=int((L-2*o)/pitch)
 at=lambda s,A:np.stack([np.interp(s,np.arange(len(Q))*L/(len(Q)-1),A[:,k]) for k in range(3)],-1)
 def skin(t,r,n):
  th=np.linspace(0,2*np.pi,n+1)[None];t=np.asarray(t,float)[:,None];s=o+(t+th/(2*np.pi))*(L-2*o)/(N+1);r=np.where((t<.01)|(t>N-.01),R*.12,np.asarray(r,float)[:,None]);f=s.ravel()
  return (at(f,Q)+r.repeat(n+1,1).ravel()[:,None]*(np.cos(np.broadcast_to(th,s.shape)).ravel()[:,None]*at(f,X)+np.sin(np.broadcast_to(th,s.shape)).ravel()[:,None]*at(f,Y))).reshape(len(t),n+1,3)
 k=np.arange(3*N+1);tk=k//3+np.array([0,.27,.73])[k%3];rk=np.where(k%3==0,R-deep,R);dy=np.r_[0,np.linalg.norm(np.diff(skin(tk,rk,12),axis=0),axis=2).mean(1).cumsum()] # places on the texture come from the full cord at every level
 m=max(1,int(np.ceil(dy[-1]/380)));J=[round(j*N/m) for j in range(m+1)];n=nn(10,6,5,4)
 for j,(g0,g1) in enumerate(zip(J,J[1:])):
  if lod<1:t,r=tk[3*g0:3*g1+1],rk[3*g0:3*g1+1]
  elif lod<2:t=np.arange(2*g0,2*g1+1)/2;r=np.where(t%1>.1,R,R-deep)
  elif lod<3:t=np.unique(np.r_[np.arange(g0,g1),g1]);r=np.where(t%2>.1,R,R-.8*deep)
  else:t=(thin(Q[:,None],1.5)*L/(len(Q)-1)-o)/(L-2*o)*(N+1);t=t[(t>g0+2)&(t<g1-2)];t=np.unique(np.r_[g0,t,g1]);t=np.unique(np.r_[t,[1.] if not g0 else [],[N-1.] if g1==N else []]);r=np.full(len(t),R-.2*deep)
  y=np.interp(t,tk,dy)-dy[3*g0];C=skin(t,r,n);sheet(f'{name}c{j}','coil',C,rows=range(len(t)),cols=range(n+1),dens=.9,flat=np.stack([np.broadcast_to(np.linspace(0,2*np.pi*(R-.35*deep),n+1),(len(t),n+1)),np.repeat(y[:,None],n+1,1)],-1))
 for e,(a,b) in enumerate(((0.,o+pitch*.6),(L-o-pitch*.6,L))):
  t=np.linspace(0,1,34);s=a+(b-a)*t;f=(b-s)/(b-a) if e else (s-a)/(b-a);rr_=(R-wr)*np.minimum(f*4,1);w=2*np.pi*3.1*t;wire(f'{name}w{e}',CO,at(s,Q)+(rr_*np.cos(w))[:,None]*at(s,X)+(rr_*np.sin(w))[:,None]*at(s,Y),wr,tol=nn(.2,1.,1.4,1.2),caps=False)
sat_=lambda a:np.clip(a,0,1)
P=19.05;KX=(-P,0.,P);KZ=(155.,136.,117.,98.);SZ=184. # keys stand 3/4 inch apart; cradle opening
HW=lambda z:np.interp(z,(0,8,28,50,88,126.5,167,200,222,230),(44.6,45.2,47.2,49.2,52.,53.6,54.,53.4,52.2,51.4))
C0=7.3 # rear edge of the housing, the steel base stands out behind it
F_=lambda z:np.interp(z,(0,8,28,50,88,126.5,167,200,222,230),(40.8,43.,47.6,51.8,56.2,57.,54.4,47.6,41.4,39.)) # crowned front
ZB=(8.,28.,50.,88.,126.5,167.,200.,222.);CA=4
def outline(d=0.,r=8.):
 "Right side from the bottom up, then the left side down; closed."
 a=np.radians(np.linspace(-90,0,CA+1))[:-1];b=np.radians(np.linspace(0,90,CA+1))[1:]
 o=np.array([(HW(0)-r+r*np.cos(t),r+r*np.sin(t)) for t in a]+[(HW(q),q) for q in ZB]+[(HW(230)-r+r*np.cos(t),230-r+r*np.sin(t)) for t in b]);o=np.vstack([o,o[::-1]*[-1,1]]);o=np.vstack([o,o[:1]]);return inset(o,d) if d else o
NH=2*CA+len(ZB) # corners on one side
HALF=(tuple(range(16)),(0,2,4,5,6,7,8,9,10,11,13,15),(0,2,4,7,9,10,11,13,15),(0,3,6,8,10,12,15)) # corners each level keeps of one side
JX,JW,JH=6.5,12.,12.7 # jack in the lower edge, read off the photo against the 7.62 mm plug
def case():
 O=outline();h=HALF[lod];up=np.array([*h]+[2*NH-1-i for i in h[::-1]]);Z=O[:,1];R=6.
 T=np.radians(np.linspace(0,90,5));ro=[P3(*outline(R*(1-np.cos(t))).T,F_(Z)-R*(1-np.sin(t))) for t in T];inn=outline(R);keep_=(range(5),(0,2,4),(0,4),(0,4))[lod]
 with part('housing',3,orient=False):
  S_=np.array([P3(*O.T,C0)]+ro);rw=[0]+[1+i for i in keep_]
  for nm,cs in (('sideR',list(h)),('sideL',[2*NH-1-i for i in h[::-1]]),('sideT',[NH-1,NH])):sheet(nm,CR,S_[:,cs],rows=rw,cols=range(len(cs)))
  # lower edge: flat strip with the open notch for the handset jack
  e0,e1=O[2*NH-1],O[0];y1=C0+JH;w=JW/2;ct=F_(0)-R
  if lod<2:q=np.array([(e0[0],C0),(JX-w,C0),(JX-w,y1),(JX+w,y1),(JX+w,C0),(e1[0],C0),(e1[0],ct),(e0[0],ct)])
  else:q=np.array([(e0[0],C0),(e1[0],C0),(e1[0],ct),(e0[0],ct)])
  poly('low',CR,P3(q[:,0],0*q[:,0],q[:,1]),q,dens=1.);sheet('lowedge',CR,np.array([[r_[2*NH-1],r_[0]] for r_ in ro]),rows=keep_,cols=range(2))
  if lod<2:n_=q[1:5];sheet('notch',CR,np.array([P3(n_[:,0],0*n_[:,0],n_[:,1]),P3(n_[:,0],0*n_[:,0]+2.,n_[:,1])]),tol=.02,least=(2,4))
  rt=inn[:NH];lf=inn[NH:2*NH][::-1];ks=(0,5,6,7,8,9,10,15) # front in bands, so the crown bends only where a line crosses it
  def on(k): # a corner this level left out: its place on the straight line between the two it kept
   lo,hi=max(i for i in h if i<=k),min(i for i in h if i>=k);t=0. if lo==hi else (O[k,1]-O[lo,1])/(O[hi,1]-O[lo,1]);return np.r_[rt[lo]+(rt[hi]-rt[lo])*t,lf[lo]+(lf[hi]-lf[lo])*t,F_(O[lo,1])+(F_(O[hi,1])-F_(O[lo,1]))*t]
  for a,(k0,k1) in enumerate(zip(ks,ks[1:]) if lod>1 else ()): # far away every band keeps its own picture
   e=np.array([on(k) for k in sorted({k0,k1}|{i for i in h if k0<i<k1})]);q=np.vstack([e[:,:2],e[::-1,2:4]]);poly(f'front{a}',CR,P3(q[:,0],q[:,1],np.r_[e[:,4],e[::-1,4]]),q,dens=1.)
   if lod>2 and a==5:w=box(85,25.4,0,SZ)[:-1];poly('pit50','dark',P3(w[:,0],w[:,1],np.interp(w[:,1],e[[0,-1],1],e[[0,-1],4])+.5),w,dens=1.3) # the dark opening behind the cradle stays to be seen
  for a,(k0,k1) in enumerate(zip(ks,ks[1:]) if lod<2 else ()):
   e_=[i for i in h if k0<=i<=k1]
   if k0 not in e_ or k1 not in e_:continue
   band(a,rt,lf,e_)
 card()
def band(a,rt,lf,e_):
 Z=outline()[:,1];k0,k1=e_[0],e_[-1];q=np.vstack([rt[e_],lf[e_][::-1]]);H=[];z0,z1=rt[k0][1],rt[k1][1];c0,c1=F_(Z[k0]),F_(Z[k1]);G=lambda z:np.interp(z,(z0,z1),(c0,c1))
 if z0<SZ<z1 and lod<2:H.append((rr(85,25.4,1.2,1)+[0,SZ],16.))
 if lod<1:H+=[(rr(15.4,15.4,1.,1)+[x,z],5.) for x in KX for z in KZ if z0<z<z1]
 if z0<67<z1 and lod<2:H.append((rr(51.2,12.,.8,1)+[0,67.],2.))
 poly(f'front{a}',CR,P3(q[:,0],q[:,1],np.r_[F_(Z[e_]),F_(Z[e_])[::-1]]),q,[(P3(e[:-1][::-1,0],e[:-1][::-1,1],G(e[:-1][::-1,1])),e[:-1][::-1]) for e,_ in H],dens=1.)
 if lod<1:isl[f'housing/front{a}'].update(root='housing/front',at=(float(q[:,0].min()),float(q[:,1].min())),span=(110.,230.))
 for i,(e,dp) in enumerate(H):
  w_=P3(e[:,0],e[:,1],G(e[:,1]));g=P3(e[:,0],e[:,1],G(e[:,1])-dp);sheet(f'well{a}{i}',CR,np.array([w_,g]),tol=.02,least=(2,len(e)))
  if dp>2.5:poly(f'pit{a}{i}','dark',g[:-1],e[:-1],dens=1.3)
def card():
 "Number card 087513 under its clear retainer 087514, in the window of the housing."
 Fw=lambda z:np.interp(z,(50,88),(F_(50),F_(88)));d=.9 if lod<2 else -.25
 with part('card',3,face=(0,-1,0)):q=rr(50.6,11.4,.6,1)[:-1]+[0,67.] if lod<2 else box(50.6,11.4,0,67.)[:-1];poly('card','card',P3(q[:,0],q[:,1],Fw(q[:,1])-d),q,dens=1.7)
def base():
 "Pressed steel base 182871 with the openings of the real one, plug block 182948 in its window, volume lever 182968."
 B_=Fr((0,0,0),(-1,0,0),(0,0,1));h=HALF[lod];cs=np.array([*h]+[2*NH-1-i for i in h[::-1]]+[2*NH]);m=[-1,1]
 with part('base',3,orient=False):
  R=nn([(.2,C0+3.),(1.6,C0+3.),(1.6,2.6),(2.3,.8),(4.2,0.)],[(.2,C0+3.),(1.6,C0+3.),(1.6,2.),(3.4,0.)],[(.2,C0+1.),(1.6,C0+1.),(2.6,0.)],[(.2,C0+1.),(2.,0.)])
  sheet('rim','pan',np.array([P3(*outline(d).T,c) for d,c in R[::-1]]),rows=range(len(R)),cols=cs,even=True)
  q=outline(R[-1][0])[cs[:-1]]*m;H=[]
  if lod<2:H=[rr(30.6,51.6,1.4,1)[:-1]+[0,113.]]
  if lod<1:
   key=lambda x,z,s:np.array([(x+s*4.6*np.sin(t),z+s*4.6*np.cos(t)) for t in np.radians([40,85,130,180,230,275,320])]+[(x-s*2.6,z+s*8.6),(x+s*2.6,z+s*8.6)])[::-1]
   tee=lambda z:np.array([(-2.7,z+17),(-2.7,z+5),(-7.,z+3),(-7.,z-5),(7.,z-5),(7.,z+3),(2.7,z+5),(2.7,z+17)])
   H+=[key(34.6,213.,1),key(-38.,47.,1),circle(5.5,34.,86.,10)[:-1],rr(7.6,17.6,3.7,2)[:-1]+[20.,161.],tee(156.),tee(48.)]
  H=[a_ if sum(a_[:,0]*np.roll(a_[:,1],-1)-np.roll(a_[:,0],-1)*a_[:,1])<0 else a_[::-1] for a_ in H]
  flat('back','pan',B_,q[::-1] if sum(q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1])<0 else q,0.,H,dens=1.)
  if lod<2:flat('inside','inside',B_,box(92,206,0,113)[:-1],-5.5,dens=.5)
 if lod<2:
  for s in(-1,1):
   with part(f'rail{s}',2):plate('r','pan',box(3.4,50.),2.6,B_.at(s*13.4,113.,-3.),.4)
 with part('plug_block',2):
  g=B_.at(0,113.5,-5.);HB=np.array([(11.6,12.8),(6.6,12.8),(6.6,16.),(4.2,16.),(4.2,12.8),(-11.6,12.8),(-11.6,6.1),(-9.5,6.1),(-9.5,-4.5),(-11.6,-4.5),(-11.6,-12.8),(11.6,-12.8),(11.6,-4.5),(9.5,-4.5),(9.5,6.1),(11.6,6.1),(11.6,12.8)]) # four ears over the rails, tab at the top, window for the wires
  if lod<1:plate('b','plugblue',HB,5.2,g,.4,[box(8.4,5.6,0,.9)[::-1]])
  else:plate('b','plugblue',rr(23.2,25.6,1.,1),5.2,g,.5)
  if lod<1:plate('c','plugblue',rr(10.4,9.4,.6,1),2.6,g.at(0,-7.4,5.2),.4)
 for i,(x,z) in enumerate(((-2.,211.),(-40.,180.))):
  with part(f'base_screw{i}',2,orient=False):turn('s','slotscrew',[(3.6,-.2),(3.6,1.1),(3.1,1.7),(0,1.9)],B_.at(x,z),12,tol=1.)
 with part('lever',2):
  if lod<1:plate('root','clear',rounded([(1.,-3.3),(6.2,-3.1),(6.2,3.1),(1.,3.3)],[.2,.5,.5,.2],2),2.3,Fr(P3(HW(195)-3.,195.,3.8)+np.array([0,1.2,0]),(1,0,0),(0,0,1)),.25) # thicker root, its step is seen through the clear plastic
  f=Fr(P3(HW(195)-3.,195.,3.8),(1,0,0),(0,0,1));plate('l','clear',rounded([(0,-2.8),(12.4,-2.2),(12.4,2.2),(0,2.8)],[.2,1.2,1.2,.2],3),1.8,Fr(f.o+np.array([0,.9,0]),(1,0,0),(0,0,1)),.4)
def cradle():
 "Chrome cradle 185482, one casting: plate with the slot for the plunger and two arms that lean toward each other."
 cb=52.6;b=B.at(0,SZ,cb-3.)
 with part('cradle',3,orient=False):
  L=box(69.,24.)
  if lod<2:
   f=B.at(0,SZ,cb);s_=rr(51.,7.4,.6,1)[:-1]+[0,-1.];flat('front',CH,f,L[:-1],0.,[s_[::-1]],dens=1.2);sheet('slot',CH,np.array([f(*np.vstack([s_,s_[:1]]).T,0.),f(*np.vstack([s_,s_[:1]]).T,-3.)]),tol=.02,least=(2,len(s_)+1))
  else:flat('front',CH,B.at(0,SZ,cb),L[:-1],0.)
  for s in(-1,1):
   Q=[(34.5,cb-1.5,-12.,12.),(37.,cb-.7,-12.,12.),(39.,cb+1.6,-12.,12.),(39.8,cb+5.5,-11.8,12.),(39.6,cb+13.,-8.4,11.6),(38.2,cb+23.,-5.6,10.),(36.8,cb+31.,-4.9,8.4),(36.6,cb+34.4,-4.8,7.8),(36.7,cb+35.9,-3.4,6.4)]
   keep_=(range(9),(0,2,3,4,5,8),(0,3,4,8),(0,3,8))[lod];rows=[]
   pts=np.array([(x,c) for x,c,_,_ in Q]);tg=np.gradient(pts,axis=0);tg/=np.linalg.norm(tg,axis=1)[:,None]
   for i,(x,c,z0,z1) in enumerate(Q):
    nx,nc=-tg[i][1],tg[i][0];w=1.5 if i<8 else .9;k=.7 if i<8 else .5 # inner side is (nx,nc)
    sec=[(w,z0+k),(w,z1-k),(w-k,z1),(-w+k,z1),(-w,z1-k),(-w,z0+k),(-w+k,z0),(w-k,z0),(w,z0+k)] if lod<1 else [(w,z0),(w,z1),(-w,z1),(-w,z0),(w,z0)]
    rows.append([P3(s*(x+nx*a_),SZ+z_,c+nc*a_) for a_,z_ in sec])
   A=np.array(rows)
   if s>0:A=A[:,::-1]
   sheet(f'arm{s}',CH,A,rows=keep_,cols=range(A.shape[1]),tol=.02,dens=1.3);e=A[-1][:-1];q=np.stack([e[:,0],e[:,2]],1);poly(f'tip{s}',CH,e,q,dens=1.5)
 if lod<3:
  with part('plunger',2):
   g=B.at(0,SZ-1.,cb-2.5);plate('stem','bar',rr(49.,4.4,.6,1),4.2,g.at(0,-.6),.3)
   if lod<3:plate('head','bar',rr(52.4,3.8,.5,1),2.,g.at(0,2.5,4.2),.4)
def keys():
 L=lambda w,h,r,y=0:rr(w,h,r,1)+[0,y];sl=(F_(167)-F_(88))/79
 rows=[(L(14.4,14.4,.8),-3.),(L(14.4,14.4,.8),.7),(L(13.8,13.8,.8),1.),(L(12.5,12.5,.9,.3),1.05),(L(12.1,12.1,1.,.3),4.4),(L(11.,11.,1.2,.3),5.1)];e=rows[-1][0]
 if lod==1:rows=[rows[0],rows[2],rows[3],rows[5]]
 if lod==2:rows=[(L(14.4,14.4,.1),0.),(L(11.6,11.6,.1,.3),5.)];e=rows[-1][0]
 for i,z in enumerate(KZ):
  s_=(F_(126.5)-F_(88))/38.5 if z<126 else (F_(167)-F_(126.5))/40.5
  for j,x in enumerate(KX):
   g=Fr(P3(x,z,F_(z)),(1,0,0),(0,-s_,1))
   if lod<3:
    with part(f'key{i}{j}',2,orient=False):c=loops('k','key',rows,g,tol=nn(.03,.05,.1),corners=False,dens=2.,least=(len(rows),5));flat('t','key',g,e[c[:-1]],rows[-1][1],dens=2.)
   else:
    with part(f'key{i}{j}',3,orient=False):loops('k','key',[(box(14.4,14.4),-2.5),(box(11.6,11.6,0,.3),4.)],g,tol=.03,corners=False,least=(2,5),dens=2.);flat('t','key',g,box(11.6,11.6,0,.3)[:-1],4.,dens=2.)
# handset 0065: a runs along it from the mouth end, n from its back toward the caps
HZ,HC,HT=-12.,118.,.029
def H(x,a,n):return P3(x,HZ+np.asarray(a,float),HC-HT*(184-np.asarray(a,float))-np.asarray(n,float))
HD=lambda a,n:np.array([0,HT*0-(HT*a-n),a+0*n])/np.hypot(a,n) # direction in the handset
OUT_=np.array([(1,54),(1.5,43),(3.3,30.5),(7.6,19.4),(17.5,12.2),(33,7.8),(51,4),(69,1.4),(88,0),(112,0),(130,1.2),(148,3.2),(166,5.4),(184,9),(198,14.6),(209,22.5),(216.6,33),(221.2,43.4),(222.4,53.6)],float)
INN=np.array([(69,32.4),(69.4,31.6),(70.2,30.4),(71.5,29.1),(73.6,27.8),(77,26.4),(82,25),(89.5,23.8),(99.5,23),(112,22.7),(126,23),(138,24),(147,26),(153,28.8),(157,31.4),(159,33.4),(160.6,35.4),(161.8,36.6),(162.3,37.3)],float)
WID=np.array([36,35.7,34.8,32.8,29.8,25.8,21.8,18.8,17.4,17.,17.2,18.4,20.8,24,27.2,29.4,30.6,31.,31.])
BL=np.array([0,.0,.0,.0,.07,.34,.74,1,1,1,1,1,.85,.55,.25,.06,.0,.0,0.]) # how far the section has become the grip
CR_=np.array([0,.55,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,.55,0.]) # how sharp the edge of the back strip is
STRIP=17.;GRIP=np.array([(0,.07),(.5,.07),(.76,.035),(.9,0),(.97,.1),(1,.36),(1,.56),(1,.76),(1,.92),(.5,.982),(0,1)])
CIR=np.array([(np.sin(t),.5-.5*np.cos(t)) for t in np.linspace(0,pi,11)])
def section(i):
 "Half of one section: round toward the caps, with the flat strip of the back 34 mm wide from end to end."
 W=WID[i];b=CIR.copy()*[W,1];k=CIR.copy()*[W,1];k[6]=(W*.972,.66);k[7]=((W+STRIP)/2+.13*(W-STRIP),.825);k[8]=(STRIP,.93);k[9]=(STRIP/2,.984);k[10]=(0,1);b=b*(1-CR_[i])+k*CR_[i];return b*(1-BL[i])+GRIP*[W,1]*BL[i]
CAPS=dict(mouth=(0,36.,1),ear=(36,31.2,-1))
def unroll(P):
 "Lays a curved strip of points (rows, columns) flat with its angles kept (least squares conformal map), in mm."
 n,m,_=P.shape;g=np.arange(n*m).reshape(n,m);T=np.concatenate([np.stack([g[:-1,:-1],g[1:,:-1],g[1:,1:]],-1).reshape(-1,3),np.stack([g[:-1,:-1],g[1:,1:],g[:-1,1:]],-1).reshape(-1,3)]);V=P.reshape(-1,3);A=np.zeros((2*len(T),2*n*m));S=0.
 for k,t in enumerate(T):
  a,b,c=V[t];x=np.linalg.norm(b-a);
  if x<1e-6 or np.linalg.norm(np.cross(b-a,c-a))<1e-6:continue
  u=(b-a)/x;w=unit(np.cross(np.cross(b-a,c-a),u));q=np.array([[0,0],[x,0],[(c-a)@u,(c-a)@w]]);ar=abs(q[1][0]*q[2][1])/2;S+=ar;W=np.array([q[2]-q[1],q[0]-q[2],q[1]-q[0]])/np.sqrt(2*ar)
  for j in range(3):A[2*k,2*t[j]]=W[j,0];A[2*k,2*t[j]+1]=-W[j,1];A[2*k+1,2*t[j]]=W[j,1];A[2*k+1,2*t[j]+1]=W[j,0]
 p,q=g[n//4,m//2],g[3*n//4,m//2];f=[2*p,2*p+1,2*q,2*q+1];v=np.array([0,0,0,1.]);r=[i for i in range(2*n*m) if i not in f];X=np.zeros(2*n*m);X[f]=v;X[r]=np.linalg.lstsq(A[:,r],-A[:,f]@v,rcond=None)[0];X=X.reshape(-1,2)
 ar=sum(abs((X[b]-X[a])[0]*(X[c]-X[a])[1]-(X[b]-X[a])[1]*(X[c]-X[a])[0])/2 for a,b,c in T);return (X*np.sqrt(S/ar)).reshape(n,m,2)
def handset():
 global OUT_,INN,WID,BL,CR_
 U=np.arange(37)/2.;up=lambda A:np.array([(lambda b,c,a,d,t:.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))(A[i],A[min(i+1,18)],A[i-1] if i else 2*A[0]-A[1],A[i+2] if i<17 else 2*A[18]-A[17],u-i) for u in U for i in [int(u)]]) # a corner between every two
 rows=[]
 if len(OUT_)<37:OUT_,INN,WID,BL,CR_=up(OUT_),up(INN),up(WID),np.clip(up(BL),0,1),np.clip(up(CR_),0,1)
 for i in range(37):
  q=section(i);q=np.vstack([q,q[-2:0:-1]*[-1,1]]);q=np.vstack([q,q[:1]]);p=INN[i]+(OUT_[i]-INN[i])*q[:,1:2];rows.append(H(q[:,0],p[:,0],p[:,1]))
 R_=np.array(rows)[:,::-1];C_=range(21) if lod<1 else (0,2,3,5,6,8,10,12,14,15,17,18,20) # never more than two steps apart: a wider flat would cut inside the neck of the cap and show it
 with part('handset',orient=False):
  rw=(range(37),(0,1,2,3,4,5,6,8,12,17,21,25,28,30,31,32,33,34,35,36),(0,2,4,6,8,12,17,21,28,30,32,34,36),(0,4,8,19,29,36))[lod]
  for nm,a_,b_ in (('back',8,12),('sideR',5,8),('sideL',12,15),('inR',0,5),('inL',15,20)):
   F_=unroll(R_[:,a_:b_+1]);r_=list(rw);c_=[c-a_ for c in C_ if a_<=c<=b_]
   sheet(nm,CR,R_[r_][:,a_:b_+1][:,c_],rows=range(len(r_)),cols=range(len(c_)),dens=1.1,tol=.02,flat=F_[r_][:,c_]) # each strip is rolled out flat with its angles kept; back and inner side bend with different lengths, so each has its own
 for nm,(i,R,s) in CAPS.items():
  o=(INN[i]+OUT_[i])/2;t=(OUT_[i]-INN[i])/np.linalg.norm(OUT_[i]-INN[i]);nrm=np.array([t[1],-t[0]])*(-1 if nm=='ear' else 1)
  c=H(0,*o)[...,:].reshape(3);z=(H(0,*(o+nrm))-H(0,*o)).reshape(3);f=Fr(c,(1,0,0),np.cross(unit(z),(1,0,0)))
  with part(f'{nm}_cap',3,orient=False):
   pr=[(R-1.6,-2.),(R-1.6,.5),(R-.2,.6),(R,1.4),(R-.7,10.6),(R-1.8,13.8),(R-4.2,15.8),(R-7.2,16.1),(R-10.4,14.7),(R-14.,13.5),(0,13.)] if nm=='mouth' else [(R-1.6,-2.),(R-1.6,.5),(R-.2,.6),(R,1.4),(R-.6,11.),(R-1.6,14.2),(R-3.8,16.4),(R-6.4,16.8),(R-9.,15.4),(R-14.,11.6),(R-21.,9.4),(0,9.)]
   turn('c',CR,pr,f,40,tol=nn(1.,1.,.5,1.),dens=1.2)
def PLUG(name,f,out,latch=2.4):
 "Modular plug 4P4C after drawing ASS 6448: 7.62 by 6.6 mm, latch 2.5 mm wide on the side away from the contacts."
 plate(name,'clear',rr(7.62,6.6,.5,1),out,f,.4)
 if lod<1:plate(name+'_latch','clear',box(2.5,.9),out+latch,f.at(0,4.7,-1.2),.15)
def two(P):P=np.array(P,float);return np.vstack([P,P[::-1]*[-1,1],P[:1]])
def jacks():
 f=Fr(P3(JX,2.,C0+JH/2),(-1,0,0),(0,1,0)) # looks down, y toward the wall
 with part('jack',2):
  flat('face','dark',f,box(JW,JH)[:-1],0. if lod<2 else 2.1,dens=1.2)
  if lod<1: # jack body: notches at the outer corners, wide foot over the rim of the base
   plate('body','jackgray',two([(5.5,-6.1),(5.5,-4.5),(3.7,-4.5),(3.7,-2.7),(5.5,-2.7),(5.5,JH/2),(7.9,JH/2),(7.9,JH/2+6.)]),1.6,f.at(0,0,0),.25)
   for k in range(4):y0=-4.7+1.7*(k%2);flat(f'slot{k}','dark',f.at((k-1.5)*1.05,(y0-.3)/2),box(.8,-.3-y0)[:-1],1.62);plate(f'pin{k}','gold',box(.42,-.5-y0),.25,f.at((k-1.5)*1.05,(y0-.5)/2,1.6),.08)
 with part('plug_low',2):PLUG('p',f.at(0,3.05,1.),5.)
 e=H(0,3.,38.).reshape(3);g=Fr(e,(-1,0,0),unit(np.array([0,1.,-.29]))) # end of the lower head, the plug sits in it nearly level
 if lod<3:
  with part('hand_hole',2):flat('hole','dark',g,two([(4.4,-3.9),(4.4,3.8),(3.2,3.8),(3.2,4.9),(1.8,4.9),(1.8,6.3)])[:-1] if lod<2 else box(8.8,8.4)[:-1],1.15)
 with part('plug_hand',2):PLUG('p',g.at(0,0,.2),1.7,.9)
def cords():
 a=P3(JX,-3.4,C0+JH/2-3.05);n_=unit(np.array([0,-.29,-1.]));b=H(0,3.,38.).reshape(3)+n_*2.;u=b+n_*13. # straight out of the plug first
 A_=smooth([a+[0,0,7],a+[0,0,-2],a+[-1,0,-10],a+[-4,-1,-20]],4);E=smooth([b+[3,1,-24],u,(u+b)/2,b+(b-u)*.6],4)
 for j,Q in enumerate((A_,E)):
  with part(f'lead{j}',3):wire('w',CO,Q if j<1 else Q[::-1],2.2,tol=nn(.8,1.,1.,1.),caps=False,ref=(0,1,0)) # lies flat, as it leaves the plug
 a2,b2=A_[-1],E[0];zb=-226.;mx=(a2+b2)/2;D=b2-a2
 C=smooth([a2,a2+[-3,-1,-46],[a2[0]-9,a2[1]-4,-130],[a2[0]-9,a2[1]-12,zb+26],[a2[0]-3,mx[1]+8,zb+3],[mx[0]+3,mx[1]-4,zb],[b2[0]+7,b2[1]+13,zb+14],[b2[0]+12,b2[1]+4,-165],[b2[0]+9,b2[1]+1,-98],b2],10)
 with part('coil',3,orient=False):coil('c',C,6.6,2.2,5.9,2.2)
def model():
 case();base();cradle();keys();handset();jacks();cords()
