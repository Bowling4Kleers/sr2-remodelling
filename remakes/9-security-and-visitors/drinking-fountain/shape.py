"""Wall drinking fountain: steel basin top, bowed apron with four push bars, sloped cabinet with louvers. Millimetres, wall at y 211, front toward -y, foot at z 0. The bow of the front, the fall of the top, the slope of the cabinet and the place of bars, louvers and bubbler are measured on the old model."""
PIECE=620
NF=48
def zt(y,d=0.):return 473+(np.asarray(y,float)+211)/422*16+d
def loop(a,yb,b,r,clip=None):
 "One closed outline, counter clockwise: wall corner, side, bowed front, side, wall corner."
 t=np.linspace(pi,2*pi,4001);g=lambda v:np.sign(v)*np.abs(v)**(2/2.9);x=a*g(np.cos(t));y=-54+b*g(np.sin(t));dx,dy=np.diff(x),np.diff(y);w=np.unwrap(np.arctan2(dy,dx));e=np.hypot(dx,dy).cumsum();e=np.concatenate([[0],(.75*e/e[-1]+.25*(w-w[0])/(w[-1]-w[0]))]);e=np.maximum.accumulate(e);k=np.linspace(0,1,NF+1)*e[-1];x,y=np.interp(k,e,x),np.interp(k,e,y);q=np.linspace(pi/2,pi,7);p=np.linspace(0,pi/2,7)
 L=np.vstack([np.stack([-a+r+r*np.cos(q),yb-r+r*np.sin(q)],1),np.stack([x,y],1),np.stack([a-r+r*np.cos(p),yb-r+r*np.sin(p)],1)])
 if clip is not None:d=A(.78,-.626);s=L@d;k=22.;n=-k*np.logaddexp(-s/k,-clip/k);L=L+(n-s)[:,None]*d # the raised corner that carries the bubbler
 return np.vstack([L,L[:1]])
EDGE_=lambda i,k=40:loop(275.5-i,211-min(i,k),157-i,4.)
BAS=lambda j:loop(249-j,168-j,130-j,36.-j*.5,204-j)
up=lambda q,z:np.stack([q[:,0],q[:,1],zt(q[:,1],z)],1)
def top():
 L=[(EDGE_(10,10),-17),(EDGE_(1,10),-17),(EDGE_(0,10),-16),(EDGE_(0,10),-7)]+[(EDGE_(7*(1-cos(t)),10),-7*(1-sin(t))) for t in radians(22.5)*np.arange(1,5)] if lod<1 else [(EDGE_(10,10),-17),(EDGE_(0,10),-16.5),(EDGE_(0,10),-4.5),(EDGE_(1.3,10),-1.3),(EDGE_(4.5,10),0)] if lod<2 else [(EDGE_(10,10),-17),(EDGE_(0,10),-17),(EDGE_(0,10),0)]
 ang=np.radians(np.linspace(0,65,5));R=[(BAS(-7+22*sin(t)),-22*(1-cos(t))) for t in ang]+[(BAS(16.9+22*(sin(ang[-1])-sin(t))),-34+22*(1-cos(t))) for t in ang[::-1]] if lod<1 else [(BAS(-7),0),(BAS(8),-6),(BAS(22),-26),(BAS(36.8),-34)] if lod<2 else [(BAS(-7),0),(BAS(36.8),-33)]
 with part('top',face=A(0,0,1)):
  sh=lambda n,L:sheet(n,'steel',np.array([up(q,z) for q,z in L]),tol=(.9,.6,.2,1.3)[lod],rows=range(len(L)),grain='u',least=(2,8),even=n=='wall',split=(3,11,17,22,31,40,45,51,59))[1][:-1]
  a=L[-1][0][sh('lip',L)];c=sh('wall',R);b=R[0][0][c];q=R[-1][0][c];poly('rim','steel',up(a,0),a,[(up(b,0),b)],dens=1.2);isl['top/rim'].pop('holes',None);poly('basin','steel',up(q,R[-1][1]),q,dens=1.2)
 f=Fr((-160,44,float(zt(44,-34 if lod<2 else -33))),(1,0,0),(0,1,16/422))
 with part('drain',2):turn('d','drain',[(34,-.6),(33,1.6),(28.5,1.9),(26.5,.9),(0,.7)] if lod<1 else [(34,-.6),(32.5,1.8),(0,1.2)],f,n=32,tol=(.6,.8,1,1)[lod])
def cabinet():
 R=[(EDGE_(7),None),(EDGE_(7),327),(EDGE_(8.4),324),(EDGE_(12),323)] if lod<1 else [(EDGE_(7),None),(EDGE_(7),325),(EDGE_(9),323)] if lod<2 else [(EDGE_(7),None),(EDGE_(7),323)]
 with part('apron'):
  P=[up(q,-12) if z is None else np.stack([q[:,0],q[:,1],0*q[:,0]+z],1) for q,z in R];_,c=sheet('band','vinyl',np.array(P),tol=(.6,.6,.2,1.3)[lod],rows=range(len(R)),grain='u',least=(2,8),split=(3,11,17,22,31,40,45,51,59));q=R[-1][0][c[:-1]];poly('under','vinyl',P[-1][c[:-1]],q,dens=.5)
 with part('body'):plate('b','vinyl',np.array([(207,0),(207,341 if lod<2 else 326),(-58.6 if lod<2 else -54.8,341 if lod<2 else 326),(29,0),(207,0)],float),535.,Fr((-267.5,0,0),(0,1,0),(0,0,1)),3.,grain='v')
 f=Fr((0,29,0),(1,0,0),(0,-83/323,1))
 with part('panel'):plate('p','vinyl',ring(488,310,5,3) if lod<2 else ring(488,310,0),4.,f.at(0,164,-1.),1.2,grain='v')
 with part('label',3):plate('l','label',ring(62,22,2,2) if lod<1 else ring(62,22,0),1.4,f.at(196,32,2.6),.3,dens=1.6)
 for i,x in enumerate((-226.,226.)):
  with part(f'pscrew{i}',2,share='dome'):dome(f.at(x,17,2.8))
 with part('wallframe'):plate('w','galv',ring(500,440,0),6.,Fr((0,211,240),(1,0,0),(0,0,1)),1. if lod<3 else 0,dens=.5)
 for i,s in enumerate((1,-1)):
  for k in range(7):
   z=184+20.*k;q=np.array([(-.6,9),(6.6,-2.6),(5.6,-4),(-.6,-4),(-.6,9)] if lod<1 else [(-.6,9),(6.6,-3),(-.6,-4),(-.6,9)][:4 if lod<3 else 3],float);e=lambda m:np.stack([s*(267.5+q[:,0]),95.5+s*m*(59.5-.8*q[:,0]),z+q[:,1]],1)
   with part(f'louver{i}{k}',3,share='louver'):
    sheet('v','vinyl',np.array([e(-1),e(1)]),tol=.05,least=(2,4 if lod<3 else 3),even=True)
    if lod<3:
     for m,t in((-1,'a'),(1,'b')):poly('v'+t,'vinyl',e(m)[:-1][::m],(q*A(m,1))[:-1][::m])
  for k,(y,z) in enumerate(((190,440),(6,434),(-38,432),(190,345))):
   with part(f'dome{i}{k}',2,share='dome'):dome(Fr((s*268.5,y,z),(0,s,0),(0,0,1)))
def dome(f):turn('d','screw',[(4.6,-.4),(4.3,1.1),(2.8,2.1),(0,2.5)] if lod<1 else [(4.6,-.4),(3,2),(0,2.4)] if lod<2 else [(4.6,-.4),(0,2.4)],f,n=12,tol=(.5,1,2,3)[lod],least=(3,2))
BOW=EDGE_(7)[6:-7];ARC=np.concatenate([[0],np.linalg.norm(np.diff(BOW,axis=0),axis=1).cumsum()]);S0=float(ARC[-1]/2)
def pad(kind,sc,w,zc,h,c,e):
 "Low pillow that follows the bow of the apron. sc is its middle along the front, e its edge: (distance in, height) pairs."
 E=[(0,-1.5)]+list(e);G=16/422;n=(9,5,4,3 if kind=='bar' else 2)[lod] if abs(sc)<200 else 2;at=lambda x:np.stack([np.interp(x,ARC,BOW[:,i]) for i in(0,1)],-1)
 yc=at(np.array([S0+sc]))[0,1];d=at(np.array([S0+sc-6,S0+sc+6]));k=G*float(unit(d[1]-d[0])[1]) # the rim falls toward the front: long edges run along it, short ends stand square to it
 def P(s,v,b):u=S0+sc+s-k*v;p=at(u);t=at(u+6)-at(u-6);t/=np.linalg.norm(t,axis=1)[:,None];p=p+b*np.stack([t[:,1],-t[:,0]],1);return np.stack([p[:,0],p[:,1],(p[:,1]-yc)*G+zc+v],1)
 R=[]
 for a,b in E:l=np.linspace(-w/2+a,w/2-a,n);lo,hi=P(l,-h/2+a,b),P(l[::-1],h/2-a,b);R.append(np.vstack([lo,hi,lo[:1]]))
 sheet(c,kind,np.array(R),tol=.001,rows=range(len(E)),least=(2,5),split=(n-1,n,2*n-1));sheet(c+'top',kind,np.array([lo,hi[::-1]]),flat=np.stack(np.meshgrid(l+w/2-a,[0,h-2*a]),-1),tol=.001,least=(2,2))
def bars():
 e1=[(.8,1.6),(2.4,2.4)] if lod<2 else [(1,2.4)];e2=[(1.4,4.6),(4.5,6.6),(7,7.)] if lod<1 else [(2,5.),(6,7.)] if lod<2 else [(3,7.)]
 for i,(c,z) in enumerate(((-148.,411.),(148.,411.),(side_at(-1)-S0,422.),(side_at(1)-S0,422.))):
  with part(f'frame{i}',share='frame'):pad('rubber',c,202,z,60,'f',e1)
  with part(f'bar{i}',share='bar'):pad('bar',c,188,z,46,'b',e2)
def side_at(s):
 "Place along the outline of the middle of a side bar, y 52."
 return float(ARC[0]+abs(BOW[0,1]-52)) if s<0 else float(ARC[-1]-abs(BOW[-1,1]-52))
def bubbler():
 f=Fr((211,-114,float(zt(-114,-.4))),(-.86,.5,0),(-.5,-.86,0))
 with part('foot'):turn('t','chrome',[(21,0),(20.4,2.6),(17,4.2),(13.4,9),(12.6,30),(14.6,34),(14.6,45),(11.5,50),(0,51)],f,n=24,tol=(.5,.8,.8,.6)[lod])
 z=unit(f.x+.9*f.z);g=Fr(f(3,0,44),f.y,np.cross(z,f.y))
 with part('mouth',2):turn('m','chrome',[(6.4,-2),(6.4,10),(5.2,11.4),(3.6,11.4),(3.2,8),(0,8)] if lod<1 else [(6.4,-2),(6,11.4),(0,10.5)],g,n=12,tol=(.5,1,1.5,2)[lod],least=(3,2))
 L=[(-13.5,26)]+[(20-35.5*cos(t),52+40.6*sin(t)) for t in np.linspace(-.12,1.29,10)] if lod<1 else [(-13.5,26),(-15.5,46),(-11,72),(10,92.6)] if lod<3 else [(-13.5,26),(-13,66),(10,92.6)];w=(.8,1,1,1,1,1,1,.97,.9,.78,.52) if lod<1 else (.8,1,1,.55)
 with part('guard'):along('g','chrome',ring(25,2.6,1.,1) if lod<1 else ring(25,2.6,0),[f(a,0,c) for a,c in L],f.y,scale=lambda i,s:s*A(w[i],1),tol=.4,least=(2,5),caps=True)
def model():top();cabinet();bars();bubbler()
