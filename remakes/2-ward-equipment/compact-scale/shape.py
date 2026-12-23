"""Compact scale of the ward lab (SR2 ScaleDrug). Millimetres, on its feet at z 0, front toward +x (game mesh frame, z + 29).
Slab with 45-degree front strip, lit window right of two keys, trough across the top, raised rear platform, recess in the back and four ringed feet stand as in the game; pan, covering, base, battery door and socket follow the photographed Soehnle digital S and pocket scales of its time."""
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
CA='case';RB='rubber';ZN='zinc'
HY=154.;ZB,ZD=6.,41.;X0=-164.;P=[(X0,ZB),(157.4,ZB),(118.,ZD),(X0,ZD)] # rear bottom, tip, ridge, rear top
SM=(np.array(P[1])+np.array(P[2]))/2;SD=np.array(P[2])-np.array(P[1]);SL=np.linalg.norm(SD);SD=SD/SL
FS=Fr((SM[0],0,SM[1]),(0,1,0),(SD[0],0,SD[1]));FB=Fr((X0,0,22.6),(0,-1,0),(0,0,1))
def pol(name,kind,P,q,holes=(),dens=1.):poly(name,kind,P,q,holes,mat=M0,dens=dens)
def flat(name,kind,fr,L,z=0,holes=(),dens=1.):q=np.asarray(L,float);pol(name,kind,fr(q[:,0],q[:,1],z),q,[(fr(np.asarray(h)[:,0],np.asarray(h)[:,1],z),np.asarray(h)) for h in holes],dens)
def ringed(name,kind,L,z,w,h,fr,dens=1.6):
 "Small frame round a window: outer wall, flat rim, inner wall."
 i=inset(L,w) if 0 else L;loops(name,kind,[(L,z),(L,z+h),(inset(L,.35),z+h+.35),(inset(L,w),z+h+.35),(inset(L,w),z)] if lod<1 else [(L,z),(L,z+h),(inset(L,w),z+h),(inset(L,w),z)],fr,tol=.02,corners=False,dens=dens)

KEYS=((-48.,43.),(8.,43.));WY,WW,WH=66.,66.,26.;V0=1.2
def keyhole(y,w,d=0.):return rr(w+2*d,23+2*d,3.4+d,4)+[y,V0]
def shell():
 n=4;R=(1.6,1.5,5.,1.8);A=[]
 for k in range(4): # rounded edges of the profile, one list of points each
  p,a,b=(np.array(P[j%4],float) for j in(k,k-1,k+1))
  u,v=(a-p)/np.linalg.norm(a-p),(b-p)/np.linalg.norm(b-p);h=np.arccos(u@v)/2;d=R[k]/np.tan(h);c=p+(u+v)/np.linalg.norm(u+v)*R[k]/sin(h);s,e=p+u*d-c,p+v*d-c;w=np.arccos(np.clip(s@e/R[k]**2,-1,1));A.append(np.array([c+(s*sin((1-t)*w)+e*sin(t*w))/sin(w) for t in np.linspace(0,1,n+1)][::(1 if k==2 else 2,2 if k==2 else 4,4,4)[lod]]))
 e=1.3 if lod<2 else 0.;Y=HY-e;L=np.vstack(A);L=np.vstack([L,L[:1]])
 with part('case'):
  for k,a in enumerate(A):
   if len(a)>1:sheet(f'edge{k}',CA,np.array([[(x,y,z) for x,z in a] for y in(-Y,Y)]),tol=.02,grain='u',least=(2,len(a)))
  for s in(-1,1):
   f=Fr((0,s*HY,0),(-s,0,0),(0,0,1));o=inset(L,e) if e else L;q=o[:-1]*[-s,1];q=q[::-1] if (q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1]).sum()<0 else q;flat(f'end{s}',CA,f,q)
   if e:
    m=inset(L,e*.3);rows=np.array([[(x,s*yy,z) for x,z in l] for l,yy in((L,Y),(m,HY-.36*e),(o,HY))]);sheet(f'bev{s}',CA,rows,tol=.001,grain='u',least=(2,len(L)),rows=(0,1,2) if lod<1 else (0,2))
  a0,a1,a2,a3=A
  flat('low','under',Fr((0,0,ZB),(1,0,0),(0,-1,0)),np.array([(a0[-1][0],-Y),(a1[0][0],-Y),(a1[0][0],Y),(a0[-1][0],Y)]),0,dens=.65)
  h_=(a2[0]-SM)@SD;l_=(a1[-1]-SM)@SD;H=[keyhole(y,w,.7) for y,w in KEYS]+[rr(WW,WH,1.8,2)+[WY,V0]] if lod<2 else [];D=[]
  for i,q in enumerate(H):dp=-3. if i<2 else -1.6;c=loops(f'hole{i}',CA if i>1 else 'dark',[(q,0),(q,dp)],FS,tol=(.2,.8)[lod],corners=False);H[i]=q[c];flat(f'pit{i}','dark',FS,q[c[:-1]],dp,dens=1.3)
  flat('strip',CA,FS,np.array([(-Y,l_),(Y,l_),(Y,h_),(-Y,h_)]),0,[q[:-1][::-1] for q in H],1.5)
  d=20.96;g=[(rr(42-2*d,292-2*d,max(9-d*.5,1.),4)+[92,-2],ZD-z) for d,z in((0,0),(.5,.5),(3.2,3.3),(7.5,5.4),(13.5,6.2))];q=np.array([[(a,b,z) for a,b in l] for l,z in g])
  _,c=sheet('trough',CA,q,tol=(.5,1.,1.,.6)[lod],least=(3,5),even=True,flat=q[...,:2]);flat('floor',CA,W,g[-1][0][c[:-1]],g[-1][1])
  flat('deck',CA,W,np.array([(a3[0][0],-Y),(a2[-1][0],-Y),(a2[-1][0],Y),(a3[0][0],Y)]),ZD,[g[0][0][c[:-1]][::-1]])
  B_=rr(290,26,3,3);c=loops('recess',CA,[(B_,0),(B_-np.sign(B_)*.5,-3.)],FB,tol=(.3,1.,1.,1.)[lod],corners=False,least=(2,5));flat('rear',CA,FB,np.array([(-Y,a0[0][1]-22.6),(Y,a0[0][1]-22.6),(Y,a3[-1][1]-22.6),(-Y,a3[-1][1]-22.6)]),0,[B_[c[:-1]][::-1]])
  flat('recess_floor',CA,FB,(B_-np.sign(B_)*.5)[c[:-1]],-3.)
def platform():
 n=4;L=lambda d:rr(163-2*d,272-2*d,7-d*.6,n)+[-81.6,0]
 if lod<3:
  with part('carrier',2):plate('c','dark',rr(140,250,6,2),1.6,W.at(-81.6,0,ZD-.1),0,dens=1.3)
 with part('pan',orient=False):
  R=[(1.4,42.2),(0,42.2),(0,55.6),(.5,56.7),(1.7,57.2)]
  c=loops('s','pan',[(L(d),z) for d,z in R],W,tol=(.4,.8,1.,1.)[lod],least=(3,5))
  flat('t','pan',W,L(R[-1][0])[c[:-1]],57.2,[rr(154,263,5,n)[:-1][::-1]+[-81.6,0]] if 0 else [])
  if lod<3:flat('u','dark',Fr((0,0,42.2),(1,0,0),(0,-1,0)),(L(1.4)[c[:-1]]*[1,-1])[::-1],0,dens=1.3)
 if True:
  with part('covering',3):plate('v','cover',rr(154,263,5,3),1.5,W.at(-81.4,.4,57.),.35,tol=.7,dens=1.3)
def strip():
 for i,(y,w) in enumerate(KEYS):
  with part(f'key{i}',3,orient=False):
   z=2.4-.5*(i==0);L=lambda d:rr(w-2*d,23-2*d,max(3.4-d,.8),4)+[y,V0];c=loops('k','key',[(L(0),-2.),(L(0),z-.6),(L(.25),z-.15),(L(.8),z),(L(2.2),z-.12),(L(5.),z-.45)],FS,tol=(.3,.7,.6,.5)[lod],corners=False,dens=1.7);flat('t','key',FS,L(5.)[c[:-1]],z-.45,dens=1.7)
 with onto('Lamp'):
  with part('window',3,face=FS.z):q=rr(WW-.7,WH-.7,1.5,(2,1,1,1)[lod])[:-1]+[WY,V0];flat('window_top','window',FS,q,-.35 if lod<2 else .3)
def under():
 g=Fr((0,0,3.4),(1,0,0),(0,-1,0))
 if lod<3:
  with part('base',2):plate('b','under',rr(302,300,9,3)+[-6.,0],ZB-3.4+.2,Fr((0,0,ZB+.2),(1,0,0),(0,-1,0)),1.2,tol=1.)
 for i,(x,y) in enumerate(((-128,-108),(-128,108),(126,-108),(126,108))):
  f=g.at(x,-y,-.1)
  with part(f'foot{i}',2,share='foot0' if i else None):turn('f',RB,[(25.,0),(25.,2.8),(24.,3.5),(17.6,3.5),(16.4,1.),(0,1.)],f,32,tol=(2.6,2.6,1.6,1.)[lod])
 for i,(x,y) in enumerate(((-100,-60),(-100,62),(96,-62),(96,60),(2,96))):
  with part(f'boss{i}',2,share='boss0' if i else None,orient=False):turn('b','under',[(7.4,-.2),(7.,.9),(4.6,.9),(4.2,.1)],g.at(x,y),20,tol=(3.,1.6,1.2,1.)[lod])
  screw(f'base_screw{i}',g.at(x,y,.0,31*i+12),2.9,.8,ZN)
 with part('door',2):plate('d','under2',rr(72,44,2.4,2),.9,g.at(-24,0,-.1),.3,dens=1.3)
 for i in range(5):
  with part(f'grip{i}',2,share='grip0' if i else None):plate('r','under2',box(1.1,20),.7,g.at(-6+2.6*i,0,.7),.25)
 with part('tongue',2):plate('t','under2',rr(9,16,1.6,1),1.3,g.at(15.,0,-.1),.4)
def rear():
 if True:
  with part('rating',3,face=FB.z):q=box(56,22)[:-1];pol('r_top','rating',FB.at(-112,0,-2.8)(q[:,0],q[:,1],0),q,dens=2.2)
 k=FB.at(118,0,-3.)
 with part('socket',2,orient=False):turn('s','black',[(8.2,-.1),(8.2,1.6),(7.6,2.2),(5.8,2.2),(5.6,1.6),(3.,1.6),(2.75,1.2),(2.75,-7.),(0,-7.)],k,20,tol=(1.2,1.,1.,1.)[lod],dens=1.4)
 with part('socket_pin',2):turn('p',ZN,[(1.05,-7.2),(1.05,.2),(.7,.6),(0,.6)],k,12,tol=.6)
def model():
 shell();platform();strip();under();rear()
