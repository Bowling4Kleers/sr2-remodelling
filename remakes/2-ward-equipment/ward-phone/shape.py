"""Wall telephone of the ward. Millimetres; wall at y 0, front toward -y, lower edge of the case at z 0.
Not in the original game (our ward addition). Built after a Western Electric 2554 touch-tone wall telephone of 1977."""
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
def wire(name,kind,P,r,n=(7,4,3,3),tol=1.,dens=1.,caps=True):P=np.asarray(P,float);along(name,kind,circle(r,n=nn(*n)),P,frames(P)[1],tol=tol,least=(2,nn(*n)+1),dens=dens,caps=caps)
def frames(P):
 T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];x=unit(np.cross(T[0],[.3,.9,.1]));X=[]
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
 m=max(1,int(np.ceil(dy[-1]/380)));J=[round(j*N/m) for j in range(m+1)];n=nn(9,6,5,4)
 for j,(g0,g1) in enumerate(zip(J,J[1:])):
  if lod<1:t,r=tk[3*g0:3*g1+1],rk[3*g0:3*g1+1]
  elif lod<2:t=np.arange(2*g0,2*g1+1)/2;r=np.where(t%1>.1,R,R-deep)
  elif lod<3:t=np.unique(np.r_[np.arange(g0,g1),g1]);r=np.where(t%2>.1,R,R-.8*deep)
  else:t=(thin(Q[:,None],1.5)*L/(len(Q)-1)-o)/(L-2*o)*(N+1);t=t[(t>g0+2)&(t<g1-2)];t=np.unique(np.r_[g0,t,g1]);t=np.unique(np.r_[t,[1.] if not g0 else [],[N-1.] if g1==N else []]);r=np.full(len(t),R-.2*deep)
  y=np.interp(t,tk,dy)-dy[3*g0];C=skin(t,r,n);sheet(f'{name}c{j}','coil',C,rows=range(len(t)),cols=range(n+1),dens=.9,flat=np.stack([np.broadcast_to(np.linspace(0,2*np.pi*(R-.35*deep),n+1),(len(t),n+1)),np.repeat(y[:,None],n+1,1)],-1))
 for e,(a,b) in enumerate(((0.,o+pitch*.6),(L-o-pitch*.6,L))):
  t=np.linspace(0,1,28);s=a+(b-a)*t;f=(b-s)/(b-a) if e else (s-a)/(b-a);rr_=(R-wr)*np.minimum(f*4,1);w=2*np.pi*3.1*t;wire(f'{name}w{e}',CO,at(s,Q)+(rr_*np.cos(w))[:,None]*at(s,X)+(rr_*np.sin(w))[:,None]*at(s,Y),wr,tol=nn(.6,1.6,1.4,1.2),caps=False)
sat_=lambda a:np.clip(a,0,1)
KX=(-18.,0,18.);KZ=(153.,134.4,115.8,97.2);SZ=186. # keys, cradle slot
_w=np.polyfit([0,60,130,170,236],[44,50.4,55.4,56,52.4],3);HW=lambda z:np.polyval(_w,z)
C0=6. # back edge of the case
F_=lambda z:C0+np.interp(z,(-5,9,50,86,164,206,227,241),(47.5,51.5,60,65.4,68.6,66.4,63,59)) # crowned front
HALF=((0,1,2,3,4,5,6,7,8,9,10,11,12,13),(0,2,3,5,6,8,9,10,11,13),(0,3,5,6,8,9,10,13),(0,3,5,6,8,9,10,13)) # corners each level keeps of one side of the outline
def outline():
 r=9.;a=np.radians(np.linspace(-90,0,4))[:-1];b=np.radians(np.linspace(0,90,4))[1:];o=[(HW(0)-r+r*np.cos(t),r+r*np.sin(t)) for t in a]+[(HW(q),q) for q in(9.,30,50,86,125,164,206,227.)]+[(HW(236)-r+r*np.cos(t),236-r+r*np.sin(t)) for t in b]
 o=np.array(o);o=np.vstack([o,o[::-1]*[-1,1]]);return np.vstack([o,o[:1]])
def case():
 O=outline();h=HALF[lod];cs=np.array([*h]+[27-i for i in h[::-1]]+[28]);I=lambda d:inset(O,d) if d else O;Z=O[:,1];R=8.
 rows=[P3(*I(1.).T,C0),P3(*O.T,C0+.6),P3(*O.T,C0+12)]
 for t in np.radians(np.linspace(0,90,5)):q=I(.8+R*(1-np.cos(t)));rows.append(P3(*q.T,F_(Z)-R*(1-np.sin(t))))
 inn=I(.8+R)
 with part('case',3,orient=False):
  sheet('side',CR,np.array(rows),rows=(range(8),(1,3,5,7),(1,3,7),(1,4,7))[lod],cols=cs,even=True,split=[6,21])
  # front in bands, so the crown bends only where a line crosses it
  rt=inn[:14];lf=inn[14:28][::-1];ks=(0,5,6,8,9,13)
  for a,(k0,k1) in enumerate(zip(ks,ks[1:])):
   e_=[i for i in h if k0<=i<=k1];q=np.vstack([rt[e_],lf[e_][::-1]]);H=[];z0,z1=rt[k0][1],rt[k1][1];c0,c1=F_(O[k0,1]),F_(O[k1,1]);G=lambda z:np.interp(z,(z0,z1),(c0,c1))
   if z0<SZ<z1 and lod<2:H.append(rr(80,27,2.,1)+[0,SZ])
   if lod<1 and z0<125<z1:H+=[rr(14.6,14.2,1.4,1)+[x,z] for x in KX for z in KZ]
   poly(f'front{a}',CR,P3(q[:,0],q[:,1],np.r_[F_(O[e_,1]),F_(O[e_,1])[::-1]]),q,[(P3(e[:-1][::-1,0],e[:-1][::-1,1],G(e[:-1][::-1,1])),e[:-1][::-1]) for e in H],dens=1.)
   if lod<1:isl[f'case/front{a}'].update(root='case/front',at=(float(q[:,0].min()),float(q[:,1].min())),span=(110.,236.)) # one casting: its scans run on from band to band
   for i,e in enumerate(H):
    dp=16. if np.ptp(e[:,0])>70 else 5.;w_=P3(e[:,0],e[:,1],G(e[:,1]));g=P3(e[:,0],e[:,1],G(e[:,1])-dp)
    sheet(f'well{a}{i}',CR,np.array([w_,g]),tol=.02,least=(2,len(e)));poly(f'pit{a}{i}','dark',g[:-1],e[:-1],dens=1.3)
  b=I(1.);q=(inset(b,1.2) if lod<1 else b)*[-1,1];flat('back','pan',Fr((0,0,0),(-1,0,0),(0,0,1)),q[cs[:-1]][::-1],-(C0+(1. if lod<1 else 0.)),dens=.8)
  if lod<1:sheet('lip',CR,np.array([P3(*(inset(b,1.2).T),C0+1.),P3(b[:,0],b[:,1],C0)]),tol=.02,least=(2,len(b)),even=True)
 with part('wall_plate',2):plate('p',CR,rr(70,114,5,2),C0+.6,B.at(0,122,0),.6,tol=.8)
 G=lambda z:np.interp(z,(50,86),(F_(50),F_(86)))
 with part('card',3,face=(0,-1,0)):q=box(51,14,0,68.6)[:-1];poly('card','card',P3(q[:,0],q[:,1],G(q[:,1])+.3),q,dens=1.6)
 with part('lever',2):plate('l','clear',rounded([(-2,-3),(9.5,-2.4),(10.4,2.4),(-2,3)],[.8,1.6,1.6,.8],2),2.6,Fr(P3(HW(192)-.6,192,C0+20),(1,0,0),(0,1,0)),.5)
 with part('lever_slot',2,face=(1,0,0)):f=Fr(P3(HW(192)+.12,192,C0+20),(0,1,0),(0,0,1));L=rr(7,15,1.6,2);flat('s','dark',f,L[thin(L[:,None],TOL[lod]*.7)[:-1]],.2)
 f=Fr(P3(24,0,C0+16),(1,0,0),(0,-1,0))
 with part('cover_screw',2):turn('s','slotscrew',[(3.3,-.3),(3.3,.8),(2.6,1.8),(1.2,2.2),(0,2.3)],f,14,tol=nn(1.6,1.2,.8))
 f=Fr(P3(0,0,C0+13),(1,0,0),(0,-1,0))
 with part('jack',2):plate('j','clear',rr(15,11,1.4,2),3.2,f.at(0,0,-.4),.4)
 with part('jack_plug',2):plate('p','clear',rr(7.6,6.8,1,1),9.4,f.at(0,0,2.4),.5)
def cradle():
 c=F_(SZ);P=[(36.4,-16.6),(36.4,2),(35.6,8),(33.,17),(31.2,26),(31.4,33),(34.4,41.5)];hh=lambda i:np.interp(P[i][1],(-16.6,3,14,26,41.5),(24,24,17,13.4,12.4));sh=rr(3.,1,.35,1)
 for s in(-1,1):
  with part(f'arm{s}',3):along('a',CH,sh,[P3(s*x,SZ-(24-hh(i))/2*.7,c+d) for i,(x,d) in enumerate(P)],(1,0,0),tol=nn(1.5,1.2,1.,.7),least=(4,5),scale=lambda i,q:np.array(q)*[1,hh(i)],dens=1.4)
 with part('yoke',2):plate('y',CH,box(72.4,5.4),5.,B.at(0,SZ-9.6,c-3.4),.5,dens=1.3)
 with part('cradle_bar',2):turn('b','bar',[(4.2,-35.2),(4.2,35.2)],Fr(P3(0,SZ+2,c+1.5),(0,0,1),(0,1,0)),12,tol=1.)
def keys():
 L=lambda w,h,r,y=0:rr(w,h,r,1)+[0,y];rows=[(L(13.6,13.2,1.1),-3.),(L(13.6,13.2,1.1),1.4),(L(13.,12.6,1.),2.),(L(11.2,10.4,1.,-.3),2.4),(L(10.6,9.8,1.2,-.3),5.4),(L(9.6,8.8,1.4,-.3),5.7)];sl=(F_(164)-F_(86))/78;e=rows[-1][0]
 for i,z in enumerate(KZ):
  for j,x in enumerate(KX):
   g=Fr(P3(x,z,np.interp(z,(86,164),(F_(86),F_(164)))),(1,0,0),(0,-sl,1))
   if lod<3:
    with part(f'key{i}{j}',2,orient=False):c=loops('k','key',rows,g,tol=nn(.4,1.3,1.),corners=False,dens=2.,least=(2,5));flat('t','key',g,e[c[:-1]],rows[-1][1],dens=2.)
   else: # the coloured tops are all that is left of the keys
    with part(f'key{i}{j}',3,face=g.z):flat('t','key',g,e[thin(e[:,None],1.2)[:-1]],1.2,dens=2.)
# handset: ear end in the cradle, mouth end on the lower cover. a runs along it, n away from the case
_ad=np.array([160.,18.5]);_ad=_ad/np.hypot(*_ad)
H=Fr((0,0,0),(1,0,0),(0,-_ad[1],_ad[0]));H=Fr(P3(0,26-31*_ad[0],F_(26)+2.2-31*_ad[1]),H.x,H.y)
STICK=11.2 # half the width of the strip that carries the sticker
def handset():
 sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));N=16
 A=(0,.6,1.6,3.4,6,9.4,14,20,28,38,48,55,61,68,80,111,142,155,161,167,174,184,194,201,207.6,212.6,216.5,219.2,221,222)
 ch=lambda a,c,R:np.sqrt(np.maximum(R*R-(a-c)**2,0));lo=lambda a:18+19*sm(a,60.5,74)*(1-sm(a,155,168.6));hi=lambda a:np.interp(a,(0,1,3,7,14,27,45,70,111,152,178,197,209,216,220,221.3,222),(20,29,35.6,42,48.6,54.4,58.4,61.6,63.4,61.6,58,52.6,46,39.6,33.2,27.5,20))
 def half(a):q=max(ch(a,31,30.6),ch(a,195,26.6));return max(q,17.6) if 31<a<195 else max(q,1.2)
 def soft(a): # the back flows from the caps into the grip
  if 48<a<84:return 17.6+(ch(48,31,30.6)-17.6)*(1-sm(a,48,84))
  if 142<a<181:return 17.6+(ch(181,195,26.6)-17.6)*sm(a,142,181)
  return half(a)
 rows=[]
 for a in A:
  w,l,h=half(a),lo(a),max(hi(a),lo(a)+1.5);t=np.linspace(0,np.pi,N+1);wa=sm(a,55,68)*(1-sm(a,155,168));e=.62-.22*wa;x=(w+(soft(a)-w)*np.sin(t)**.5)*np.sign(np.cos(t))*np.abs(np.cos(t))**e;n=l+(h-l)*np.sin(t)**(.78-.34*wa);k=2.2*wa;x[0]-=k*.3;x[-1]+=k*.3
  # the sticker on its back lies between two straight columns, so its edges stay straight at every level: points 4 and 12 are always the same distance from the middle
  T_=np.linspace(0,np.pi,801);X_=(w+(soft(a)-w)*np.sin(T_)**.5)*np.sign(np.cos(T_))*np.abs(np.cos(T_))**e;tq=np.interp(-STICK*min(1,w/16.3),-X_,T_);t=np.r_[np.linspace(0,tq,5),np.linspace(tq,np.pi-tq,9)[1:],np.linspace(np.pi-tq,np.pi,5)[1:]]
  x=(w+(soft(a)-w)*np.sin(t)**.5)*np.sign(np.cos(t))*np.abs(np.cos(t))**e;x[8]=0;n=l+(h-l)*np.sin(t)**(.78-.34*wa);x[0]-=k*.3;x[-1]+=k*.3
  q=[(x[i],n[i]) for i in range(N+1)]+[(-w+k+.4,l),(w-k-.4,l)]
  q[0]=(x[0],l+k);q[N]=(x[-1],l+k)
  q.append(q[0]);q=np.array(q);rows.append(H(q[:,0],a,q[:,1]))
 rows=np.array(rows)
 with part('handset',orient=False):
  R_=rows[:,::-1];C_=(range(20),(0,3,5,7,9,11,13,15,17,19),(0,3,5,7,11,15,17,19),(0,3,5,7,11,15,17,19))[lod] # counted the other way round: 19, 3 and 0 are the edges of the grip, 11 its ridge
  i0,i1=4,26;sheet('body',CR,R_[i0:i1+1],rows=(range(23),(0,2,4,6,7,9,11,13,15,16,18,20,22),(0,3,5,7,9,11,13,15,18,22),(0,4,7,9,13,15,18,22))[lod],cols=C_,dens=1.1,split=[7,15])
  for nm,q in(('end0',R_[:i0+1]),('end1',R_[i1:])): # the rounded ends keep a round picture of their own, unrolled from the tip
   t=q if nm=='end0' else q[::-1];o=t[0].mean(0);e=t[0]-o;a_=np.arctan2(e@H.z,e@H.x);d=np.linalg.norm(e,axis=1)+np.r_[[np.zeros(t.shape[1])],np.linalg.norm(np.diff(t,axis=0),axis=2).cumsum(0)];fl=np.stack([d*np.cos(a_),d*np.sin(a_)],-1);m=len(q)-1;r_=(range(m+1),(0,2,m) if nm=='end0' else (0,m-2,m),(0,2,m) if nm=='end0' else (0,m-2,m),(0,m))[lod]
   sheet(nm,CR,q,rows=r_,cols=C_,flat=fl if nm=='end0' else fl[::-1],dens=1.1)
  for i,s in((0,1),(-1,-1)):q=R_[i][list(C_)[:-1]][::-s];poly(f'tip{i}',CR,q,np.stack([q@H.x,q@H.z],1))
 for nm,a,R in(('mouth',31,30.8),('ear',195,26.8)):
  f=Fr(H(0,a,18),H.x,-H.y)
  with part(f'{nm}_cap',3):
   pr=[(R-9,-.4),(R-1.2,-.4),(R-1.2,.7),(R,1.2),(R,3),(R-.5,10),(R-2.4,14.6),(R-5.4,16.8),(R-7.6,17.),(R-9.6,16.),(0,15.4)] if nm=='mouth' else [(R-9,-.4),(R-1.2,-.4),(R-1.2,.7),(R,1.2),(R,3),(R-.4,10),(R-1.1,13.2),(R-2.4,15.8),(R-4.1,17.2),(R-5.5,17.6),(R-6.9,17.2),(R-8.3,15.6),(R-10.6,13.5),(R-13.6,12.4),(0,11.4)]
   turn('c',CR,pr,f,32,tol=nn(1.9 if nm=='ear' else 2.7,1.5,1.5,1.),dens=1.)
 with part('cord_boss',2):turn('b','clear',[(3.6,-3.5),(3.6,3.),(2.6,5.4),(2.4,9),(0,9)],Fr(H(0,2.6,29),(1,0,0),H.z),12,tol=nn(1.,1.2,1.))
def cords():
 a=P3(0,-11,C0+13);b=H(0,-1.6,29);u=H(0,-14.,29)
 A_=smooth([a+[0,0,14],a+[0,0,-2],a+[-1,0,-10],a+[-4,-1,-20]],4);E=smooth([b+[3,1,-24],u,(u+b)/2,b+(b-u)],4)
 for j,Q in enumerate((A_,E)):
  with part(f'lead{j}',3):wire('w',CO,Q,2.2,tol=nn(.8,1.,1.,1.),caps=False)
 a2,b2=A_[-1],E[0];zb=-262.;mx=(a2+b2)/2;D=b2-a2
 C=smooth([a2,a2+[-3,-1,-46],[a2[0]-9,a2[1]-4,-150],[a2[0]-9,a2[1]-12,zb+26],[a2[0]-3,mx[1]+8,zb+3],[mx[0]+3,mx[1]-4,zb],[b2[0]+7,b2[1]+13,zb+14],[b2[0]+12,b2[1]+4,-190],[b2[0]+9,b2[1]+1,-110],b2],10)
 with part('coil',3,orient=False):coil('c',C,6.6,2.2,5.9,2.2)
def model():
 case();cradle();keys();handset();cords()
