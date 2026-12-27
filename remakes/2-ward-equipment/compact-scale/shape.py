"""Compact scale of the ward lab (SR2 ScaleDrug). Millimetres, on its feet at z 0, front toward +x (game mesh frame, z + 29).
Outline, sloped front with a lit window right of two keys, trough, raised rear platform and four round feet stand as in the game. Construction after the Ohaus Scout II (service manual figure 5-1 and photographs of every side): inset front label, steel pan, base with battery cover, overload screw, catch windows and two screws, power jack after the PJ-002A drawing."""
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

JX=118.;KEYS=((-48.,43.),(8.,43.));WY,WW,WH=66.,66.,26.;V0=1.2
def keyhole(y,w,d=0.):return rr(w+2*d,23+2*d,3.4+d,4)+[y,V0]
def shell():
 n=4;R=(1.6,1.5,5.,1.8);A=[]
 for k in range(4): # rounded edges of the profile, one list of points each
  p,a,b=(np.array(P[j%4],float) for j in(k,k-1,k+1))
  u,v=(a-p)/np.linalg.norm(a-p),(b-p)/np.linalg.norm(b-p);h=np.arccos(u@v)/2;d=R[k]/np.tan(h);c=p+(u+v)/np.linalg.norm(u+v)*R[k]/sin(h);s,e=p+u*d-c,p+v*d-c;w=np.arccos(np.clip(s@e/R[k]**2,-1,1));A.append(np.array([c+(s*sin((1-t)*w)+e*sin(t*w))/sin(w) for t in np.linspace(0,1,n+1)][::(1 if k==2 else 2,2 if k==2 else 4,4,4)[lod]]))
 e=1.3;Y=HY-e;L=np.vstack(A);L=np.vstack([L,L[:1]])
 with part('case'):
  for k,a in enumerate(A):
   if len(a)>1:sheet(f'edge{k}',CA,np.array([[(x,y,z) for x,z in a] for y in(-Y,Y)]),tol=.02,grain='u',least=(2,len(a)))
  for s in(-1,1):
   f=Fr((0,s*(HY if lod<2 else Y),0),(-s,0,0),(0,0,1));o=inset(L,e) if lod<2 else L;q=o[:-1]*[-s,1];q=q[::-1] if (q[:,0]*np.roll(q[:,1],-1)-np.roll(q[:,0],-1)*q[:,1]).sum()<0 else q;flat(f'end{s}',CA,f,q)
   if lod<2:
    m=inset(L,e*.3);rows=np.array([[(x,s*yy,z) for x,z in l] for l,yy in((L,Y),(m,HY-.36*e),(o,HY))]);sheet(f'bev{s}',CA,rows,tol=.001,grain='u',least=(2,len(L)),rows=(0,1,2) if lod<1 else (0,2))
  a0,a1,a2,a3=A
  flat('low','under',Fr((0,0,ZB),(1,0,0),(0,-1,0)),np.array([(a0[-1][0],-Y),(a1[0][0],-Y),(a1[0][0],Y),(a0[-1][0],Y)]),0,dens=.65)
  h_=(a2[0]-SM)@SD;l_=(a1[-1]-SM)@SD;H=[keyhole(y,w,.7) for y,w in KEYS]+[rr(WW,WH,1.8,2)+[WY,V0]] if lod<2 else [];D=[]
  LZ=-.4 if lod<3 else 0.;LB=rr(300,44,2.6,3 if lod<2 else 1) if lod<3 else box(300,44)+[0,-.6]
  for i,q in enumerate(H):dp=-3. if i<2 else -1.6;c=loops(f'hole{i}','label' if i>1 else 'dark',[(q,LZ),(q,dp)],FS,tol=(.2,.8)[lod],corners=False);H[i]=q[c];flat(f'pit{i}','dark',FS,q[c[:-1]],dp,dens=1.3)
  S_=np.array([(-Y,l_),(Y,l_),(Y,h_),(-Y,h_)])
  if lod<3:c=loops('label_edge','label',[(LB,0),(LB,LZ)],FS,tol=(.15,.8,1.)[lod],corners=False);LB=LB[c]
  flat('strip',CA,FS,S_,0,[LB[:-1][::-1]],1.5)
  flat('label','label',FS,LB[:-1],LZ,[q[:-1][::-1] for q in H],1.6)
  d=20.96;g=[(rr(42-2*d,292-2*d,max(9-d*.5,1.),4)+[92,-2],ZD-z) for d,z in((0,0),(.5,.5),(3.2,3.3),(7.5,5.4),(13.5,6.2))];q=np.array([[(a,b,z) for a,b in l] for l,z in g])
  _,c=sheet('trough',CA,q,tol=(.5,1.,1.,.6)[lod],least=(3,5),even=True,flat=q[...,:2]);flat('floor',CA,W,g[-1][0][c[:-1]],g[-1][1])
  flat('deck',CA,W,np.array([(a3[0][0],-Y),(a2[-1][0],-Y),(a2[-1][0],Y),(a3[0][0],Y)]),ZD,[g[0][0][c[:-1]][::-1]])
  B_=rr(290,26,3,3);c=loops('recess',CA,[(B_,0),(B_-np.sign(B_)*.5,-3.)],FB,tol=(.3,.6,.6,1.)[lod],corners=False,least=(2,5));flat('rear',CA,FB,np.array([(-Y,a0[0][1]-22.6),(Y,a0[0][1]-22.6),(Y,a3[-1][1]-22.6),(-Y,a3[-1][1]-22.6)]),0,[B_[c[:-1]][::-1]])
  JH=(rr(9.9,11.9,.6,2)+[JX,0]) if lod<2 else None;flat('recess_floor',CA,FB,(B_-np.sign(B_)*.5)[c[:-1]],-3.,[JH[:-1][::-1]] if lod<2 else [])
  if lod<2:loops('jack_well',CA,[(JH,-3.),(JH,-7.)],FB,tol=.05,corners=False);flat('jack_floor','dark',FB,JH[:-1],-7.)
def platform():
 n=4;L=lambda d:rr(163-2*d,272-2*d,7-d*.6,n)+[-81.6,0]
 if lod<3:
  with part('carrier',2):plate('c','dark',rr(140,250,6,2),1.6,W.at(-81.6,0,ZD-.1),0,dens=1.3)
 with part('pan',orient=False):
  R=[(1.2,42.2),(0,42.2),(0,55.),(.35,56.2),(1.1,56.95),(2.4,57.2)]
  c=loops('s','pan',[(L(d),z) for d,z in R],W,tol=(.4,.8,1.,1.)[lod],least=(3,5))
  flat('t','pan',W,L(R[-1][0])[c[:-1]],57.2,[rr(154,263,5,n)[:-1][::-1]+[-81.6,0]] if 0 else [])
  if lod<3:flat('u','dark',Fr((0,0,42.2),(1,0,0),(0,-1,0)),(L(1.4)[c[:-1]]*[1,-1])[::-1],0,dens=1.3)
 if True:
  with part('covering',3):plate('v','cover',rr(154,263,5,3),1.5,W.at(-81.4,.4,57.),.35,tol=.7,dens=1.3)
def strip():
 for i,(y,w) in enumerate(KEYS):
  with part(f'key{i}',3,orient=False):
   z=2.4-.5*(i==0);L=lambda d:rr(w-2*d,23-2*d,max(3.4-d,.8),4)+[y,V0];c=loops('k','key',[(L(0),-2.),(L(0),z-1.1),(L(.25),z-.75),(L(1.15),z-.1),(L(1.6),z)],FS,tol=(.12,.7,.6,.5)[lod],corners=False,dens=1.7);r_=(L(1.6)[c],L(2.7)[c],L(2.9)[c])
   if lod<2:flat('rim','key',FS,r_[0][:-1],z,[r_[1][:-1][::-1]],dens=1.7);loops('in','key',[(r_[1],z),(r_[2],z-.35)],FS,tol=.02,corners=False,dens=1.7);flat('t','key',FS,r_[2][:-1],z-.35,dens=1.7)
   else:flat('t','key',FS,r_[0][:-1],z,dens=1.7)
 with onto('Lamp'):
  with part('window',3,face=FS.z):q=rr(WW-.7,WH-.7,1.5,(2,1,1,1)[lod])[:-1]+[WY,V0];flat('window_top','window',FS,q,-.35 if lod<2 else .3)
DR=(-63.,78.);LH,LW=61.,32. # battery cover: middle and size, photo with the 171 mm wide base as its scale
FEET=((-128,-108),(-128,108),(126,-108),(126,108))
def under():
 g=Fr((0,0,3.4),(1,0,0),(0,-1,0));O=[] # a = toward the front, b = -y
 R=lambda w,h,r,a,b:rr(w,h,r,2)+[a,b]
 # opening with one round end, the brass screw stands near it
 OV=np.array([(-57.4,8.5),(-42.6,8.5)]+[(-50+7.4*cos(t),25.6+7.4*sin(t)) for t in np.linspace(0,pi,9)]+[(-57.4,8.5)])
 if lod<2:
  O=[('door_well',R(LH+1.,LW+1.,1.3,*DR)),('catch_well',R(5.4,14.,.5,DR[0]-34.6,DR[1])),('slot0',R(8.5,23.,.5,-90,-77)),('slot1',R(8.5,23.,.5,-90,9)),('overload',OV),('window0',R(11.,16.,.5,118,-24)),('window1',R(11.,16.,.5,118,57))]
  if lod<1:O+=[('screw_well0',circle(4.3,66,-86,20)),('screw_well1',circle(4.3,64,82,20)),('pins0',R(5.,5.,.8,41,67)),('pins1',R(5.,5.,.8,41,75)),('peg0',circle(1.6,41,59.5,12)),('peg1',circle(1.6,41,82.5,12)),('peg2',circle(2.6,-49,-116,14)),('peg3',circle(2.6,-49,-102,14))]
 if lod<3:
  with part('base',2):
   plate('b','under',rr(302,300,9,3)+[-6.,0],ZB-3.4+.2,Fr((0,0,ZB+.2),(1,0,0),(0,-1,0)),1.2,[q[::-1] for _,q in O],tol=1.)
   for nm,q in O:flat(nm,'under' if nm[:5]=='screw' else 'cell' if nm=='overload' else 'dark',g,q[:-1],-2.5,dens=1.3)
 for i,(x,y) in enumerate(FEET):
  f=g.at(x,-y,-.1)
  if lod<3:
   with part(f'foot_ring{i}',2,share='foot_ring0' if i else None):turn('r','under',[(25.,0),(24.7,1.6),(23.9,2.2),(17.4,2.2),(16.6,1.6),(16.4,.05),(12.,.05)],f,32,tol=(1.4,2.,1.6,1.)[lod])
  with part(f'foot{i}',3,share='foot0' if i else None):turn('f',RB,[(15.6,0 if lod<3 else -5.),(15.6,1.2),(14.7,2.3),(11.2,3.2),(5.8,3.5),(0,3.5)],f,32,tol=(.4,1.6,1.2,1.)[lod],shape=(lambda t,q:1.) if lod<1 else None)
 if lod<2:
  for i,(a,b) in enumerate(((66,-86),(64,82))):screw(f'base_screw{i}',g.at(a,b,-2.4,31*i+12),2.9,1.7,ZN)
  with part('door',2):plate('d','under2',R(LH,LW,1.,0,0),1.7,g.at(*DR,-1.9),.25,[(rr(7.,9.,.3,1)+[4.,1.])[::-1]] if lod<1 else (),tol=.6,dens=1.6)
  with part('door_catch',2):plate('t','under2',R(6.6,8.6,.5,0,0),1.1,g.at(DR[0]-32.6,DR[1],-1.5),.25,dens=1.4)
  hx=np.array([(6.06*cos(t),6.06*sin(t)) for t in np.linspace(0,2*pi,7)+pi/6+.03])
  with part('overload_screw',2,orient=False):
   h0=g.at(-50,25.2,-2.45);hs=[circle(1.5,0,0,12)[::-1]] if lod<1 else ();plate('h','brass',hx,1.7,h0,.15,dens=1.6)
  with part('overload_face',2,orient=False):
   rd=circle(5.3,0,0,(20,10,10,8)[lod]);loops('r','brass',[(rd,1.7),(rd,2.1),(rd*.93,2.45)],h0,tol=.03,corners=False,dens=1.6);flat('f','brass',h0,rd[:-1]*.93,2.45,[q[:-1] for q in hs],dens=1.6)
   if lod<1:loops('w','brass',[(hs[0],.9),(hs[0],2.45)],h0,tol=.02,corners=False);flat('b','dark',h0,hs[0][:-1][::-1],.9)
  for i,b in enumerate((-24,57)):
   with part(f'snap{i}',2,share='snap0' if i else None):plate('s','under2',R(5.2,8.4,.4,0,0),1.5,g.at(116.4,b,-2.45),.3)
 if True:
  if lod>2:g=Fr((0,0,ZB),(1,0,0),(0,-1,0))
  with part('item_label',3,face=g.z):q=rr(22,96,1.6,1)[:-1]+[-18.,-24.];pol('i_top','item',g(q[:,0],q[:,1],.12),q,dens=1.4)
def rear():
 with part('serial_label',3,face=FB.z):q=rr(48,14.8,1.5,(3,2,1,1)[lod])[:-1];pol('r_top','serial',FB.at(-108,0,-2.85)(q[:,0],q[:,1],0),q,dens=1.4)
 k=FB.at(JX,0,-4.);q=rr(9.,11.,.4,1)
 with part('jack',2,orient=False):
  bo=circle(3.25,0,1.,(24,12,8,6)[lod])
  if lod<2:loops('j','black',[(q,-3.),(q,0)],k,tol=.05,corners=False,dens=1.4);flat('jf','black',k,q[:-1],0,[bo[:-1][::-1]],dens=1.6);loops('jb','black',[(bo,0),(bo,-9.7)],k,tol=.02,corners=False,dens=1.2);flat('je','dark',k,bo[:-1],-9.7)
  else:flat('jf','black',k,q[:-1],1.08,dens=1.6)
 if lod<2:
  with part('jack_pin',2):turn('p',ZN,[(1.,-9.7),(1.,-2.),(.7,-1.6),(0,-1.5)],k.at(0,1.),12,tol=.6)
def model():
 shell();platform();strip();under();rear()
