"""Bench air source of the ward lab (SR2 compressorTatA02..A05). Millimetres, bottom of the box at z 0 less its feet, front toward -y (game mesh turned half round, z + 47).
Gauge upper left, red name upper right, knob lower right as in the unmirrored game mesh; folded cover, printed back, inlet and hose fitting from the photographed Hokanson AG101/E20 and ACI units."""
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
along=_on(along);sheet=_on(sheet)
BX,BZ=120.,94.;YF,YB=-92.,91.5;FT=3.6
CV='cover';FP='front';BP='back';ZN='nickel';BK='black'
F0=Fr((0,YF,47+FT),(1,0,0),(0,0,1));B0=Fr((0,YB,47+FT),(-1,0,0),(0,0,1))
def flat(name,kind,fr,L,z=0,holes=(),dens=1.):q=np.asarray(L,float);poly(name,kind,fr(q[:,0],q[:,1],z),q,[(fr(np.asarray(h)[:,0],np.asarray(h)[:,1],z),np.asarray(h)) for h in holes],dens=dens)
ZM=7.5
HD=np.array([150.,156.,217.,278.,340.,347.,401.]);HW=np.array([84.,86.,114.,150.,205.,212.,295.]);HH=np.array([78.,80.,109.,145.,199.,206.,289.])
_w=np.polyfit((HD-270)/130,np.log(HW),4);_h=np.polyfit((HD-270)/130,np.log(HH),4)
OW=lambda d:np.exp(np.polyval(_w,(d-270)/130));OH=lambda d:np.exp(np.polyval(_h,(d-270)/130)) # game's stepped flare drawn as one curve through its own rings
FL=146.5;GR=208. # box face, throat plate
def slots(cx,cy,w,h,rows,n):
 "Rows of upright slots with round ends: (loop, depth, floor)."
 o=[]
 for j in range(rows):
  hh=(h-(rows-1)*4)/rows;y=cy-h/2+hh/2+j*(hh+4)
  for i in range(n):x=cx-w/2+1.1+i*(w-2.2)/(n-1);o.append((rr(2.2,hh,1.09,2)[::-1]+[x,y],1.2,'dark'))
 return o
def face(name,fr,w,h,H=()):
 L=box(w,h)[:-1];Q=[]
 for i,(q,d,fl) in enumerate(H):
  q=np.asarray(q,float);a=q[:-1];loops(f'{name}_s{i}','dark' if fl=='dark' else CV,[(q,0),(q,-d)],fr,tol=.02,corners=False,dens=2.4);poly(f'{name}_f{i}',fl,fr(a[:,0],a[:,1],-d),a,dens=2.4);Q.append((fr(a[:,0],a[:,1],0),a))
 poly(name,CV,fr(L[:,0],L[:,1],0),L,Q)
def cover():
 n=2 if lod<1 else 1 if lod<2 else 0;R=3. if lod<2 else 0
 O=lambda d:rr(BX-2*d,BZ-2*d,max(R-d,.3) if R else 0,n)
 zc=47+FT;ym=(YF+YB)/2;L=YB-YF-1.
 with part('cover'):
  e=[(4.4,F0),(5.6,B0)]
  if lod<3:
   for nm,(dp,fr) in zip(('rimf','rimb'),e):loops(nm,CV,[(O(0),-.5),(O(.35),-.05),(O(.8),0),(O(1.2),-.4),(O(1.2),-dp)] if lod<1 else [(O(0),-.5),(O(.6),0),(O(1.2),-dp)] if lod<2 else [(O(0),-.5),(O(1.2),-dp)],fr,tol=.001,corners=False,least=((5,16),(3,8),(2,5))[lod],dens=1.2)
  # the punched vents are open slots on the near level and painted at the farther ones
  V=lambda c:slots(c,0,52.,31.8,2,8) if lod<1 else []
  T_=[(q[:,[1,0]][::-1],d,f_) for q,d,f_ in slots(42.75,-1.5,52.,40.4,2,8)] if lod<1 else []
  face('right',Fr((BX/2,ym,zc),(0,1,0),(0,0,1)),L,BZ-2*R,V(42.75));face('left',Fr((-BX/2,ym,zc),(0,-1,0),(0,0,1)),L,BZ-2*R,V(-42.75));face('top',Fr((0,ym,zc+BZ/2),(1,0,0),(0,1,0)),BX-2*R,L,T_)
  face('bottom',Fr((0,ym,zc-BZ/2),(-1,0,0),(0,1,0)),BX-2*R,L)
  if R:
   for i,(sx,sz,a0) in enumerate(((1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,1.5*pi))):
    a=np.linspace(a0,a0+pi/2,n+1);sheet(f'bend{i}',CV,np.array([[(sx*(BX/2-R)+R*cos(t),y,zc+sz*(BZ/2-R)+R*sin(t)) for t in a] for y in(ym+L/2,ym-L/2)]),tol=.001)
 if 1:
  j=0
  for s in(1,-1):
   for y in(YF+7,YB-12):
    for z in(-38,38):screw(f'cover_screw{j}',Fr((s*BX/2,y,zc+z),(0,s,0),(0,0,1)).at(turn=j*37%90),3.35,2.3,BK);j+=1
  for x in(-51,51):
   for y in(YF+7,YB-12):screw(f'cover_screw{j}',W.at(x,y,zc+BZ/2,j*29%90),3.35,2.3,BK);j+=1
def plates():
 f=F0.at(0,0,-3 if lod<3 else -.5);b=B0.at(0,0,-5 if lod<3 else -.5)
 with part('front_plate'):
  L=box(117.4,91.4)
  if lod<2:plate('p',FP,L,1.6,f.at(0,0,-1.6),0,holes=[circle(3.6,22,-18,8)[::-1],circle(19.8,-28.2,15.2,16)[::-1]] if lod<1 else [],tol=.2,dens=1.25)
  else:L=L if lod<3 else box(BX,BZ);poly('p_top',FP,f(L[:-1,0],L[:-1,1],0),L[:-1],dens=1.25)
 with part('back_plate'):
  L=box(117.4,91.4)
  if lod<1:flat('behind','dark',b,box(56,30)[:-1]+[8.,24],-1.3)
  if lod<2:
   H=[(rr(27.4,31.4,2.4,1)[::-1]+[-29,-16.6])]+([circle(5.2,25.5,-29,10)[::-1]]+[q for q,_,_ in slots(8.,24,40,24.,2,8)] if lod<1 else [])
   plate('p',BP,L,1.6,b.at(0,0,-1.6),0,holes=H,tol=.2,dens=1.25)
  else:L=L if lod<3 else box(BX,BZ);h=(box(27.4,31.4)[::-1]+[-29,-16.6])[:-1];poly('p_top',BP,b(L[:-1,0],L[:-1,1],0),L[:-1],[(b(h[:,0],h[:,1],0),h)] if lod<3 else (),dens=1.25)
 if 1:
  for i,(x,y) in enumerate(((-51,-38),(51,-38),(51,38),(-51,38))):screw(f'face_screw{i}',f.at(x,y,0,i*31+9),3.35,2.3,BK);screw(f'back_screw{i}',b.at(x,y,0,i*47+20),3.35,2.3,BK)
def inlet(w,h,c):
 "C14 outline: the two cut corners are on the side of the earth pin, here below."
 L=np.array([(w/2,h/2),(-w/2,h/2),(-w/2,-h/2+c*1.6),(-w/2+c*1.6,-h/2),(w/2-c*1.6,-h/2),(w/2,-h/2+c*1.6)]);return np.vstack([L,L[:1]])
def gauge():
 g=F0.at(-28.2,15.2,-3 if lod<3 else -1.8)
 with part('gauge_ring'):turn('r',BK,[(19.2,1.),(19.2,3.4),(19.8,4.2),(20.8,4.5),(22.,3.9),(22.5,2.8),(22.5,-.2),(17.6,-.2),(17.6,1.)] if lod<1 else [(19.,1.),(20.2,4.4),(22.5,3.),(22.5,-.2),(17.6,-.2)] if lod<2 else [(18.8,2.),(20.2,4),(22.5,-.2)],g,28,tol=(.3,.7,1,.5)[lod],least=(32,16,10,12)[lod],dens=1.4)
 with part('gauge_face',face=F0.z):q=circle(19.4,0,0,(32,16,10,12)[lod])[:-1];poly('g','dial',g(q[:,0],q[:,1],1. if lod<2 else 2.2),q,dens=2.2)
 if 1:
  a=np.radians(222);d=np.array([cos(a),sin(a)]);t=np.array([-d[1],d[0]]);P=np.array([d*15.+t*.25,-d*5.5+t*1.1,-d*5.5-t*1.1,d*15.-t*.25]);z=1.9 if lod<2 else 2.8
  P=P if np.cross(P[1]-P[0],P[2]-P[1])>0 else P[::-1]
  with part('needle',3,face=F0.z):poly('n_top',BK,g(P[:,0],P[:,1],z+.4),P,dens=1.4)
  if lod<3:
   with part('needle_hub',2,face=F0.z):q=circle(1.9,0,0,(10,6,4)[lod])[:-1];poly('h',"brass",g(q[:,0],q[:,1],z+.8),q,dens=1.4)
  with onto('Clear'):
   with part('lens',2,face=F0.z):
    if lod<3:turn('l','glass',[(19.3,3.),(11,3.75),(0,4.)] if lod<1 else [(19.3,3.+(lod>1)*.6),(0,4.+(lod>1)*.6)],g,(32,14,10,8)[lod],tol=(.5,2.,.5)[lod],least=(16,8,8)[lod])
def knob():
 "Davies 1110 instrument knob: flared skirt 32.5 mm, scalloped body 29.4 mm, 16.7 mm high, spun metal disc in the top, white line from the disc to the rim."
 k=F0.at(22,-18.2,-3);t0=np.radians(194)
 nl=10;m_=(5,3,2,1)[lod]
 def ring(R,cut_):
  if lod>2:return circle(R,0,0,10)
  t=t0+np.arange(nl*m_)*2*pi/(nl*m_);r=R-cut_*np.clip(np.cos((t-t0-pi/nl)*nl),0,1)**.8;q=np.c_[r*np.cos(t),r*np.sin(t)];return np.vstack([q,q[:1]])
 with part('knob'):
  P=[(16.2,0,-.1),(16.25,0,1.3),(15.6,0,2.2),(14.9,.5,3.6),(14.5,1.5,5.6),(14.2,1.6,15.2),(13.9,1.5,16.2),(13.2,1.1,16.7)] if lod<1 else [(16.2,0,-.1),(16.2,0,1.6),(14.6,1.2,4.6),(14.2,1.5,15.6),(13.2,1.1,16.7)] if lod<2 else [(16.2,0,-.1),(14.6,1.2,4.2),(13.6,1.2,16.7)] if lod<3 else [(16.,0,-.1),(14.,0,16.7)]
  c=loops('body',GR,[(ring(R,q),z) for R,q,z in P],k,tol=.1,dens=1.6);e=ring(P[-1][0],P[-1][1])[:-1]
  i_=circle(10.6,0,0,(24,20,8,6)[lod])[:-1];h=i_[::-1];flat('rim',GR,k,e,16.7,[h],dens=1.8)
 if lod<4:
  with part('knob_disc',3,face=F0.z):poly('d','spun',k(i_[:,0],i_[:,1],16.62),i_,dens=2.)
  if lod>2:return
  f=Fr(k(0,-14.1,7.),k.x,k.z*-1.) # set screw deep in its hole, underneath
  if f.z@np.array([0,0,-1.])<0:f=Fr(f.o,-k.x,-k.z)
  with part('set_screw',0):turn('s',BK,[(2.,-.2),(1.6,-.2),(1.6,-.9),(0,-.9)] if 0 else [(1.6,.45),(1.2,.45),(1.2,.1),(0,.1)],f,8,tol=1.,least=(8,4,3)[lod])
GR='grey'
def rear():
 b=B0.at(0,0,-5)
 p=b.at(-29,-16.6,0);Y=-5.8 # middle of the frame, height of the socket under it
 O_=lambda w,h,r:rr(w,h,r,3 if lod<1 else 1) if lod<2 else box(w,h)
 i=inlet(24.2,16.6,2.9)+[0,Y];c=i[::-1][:-1];dr_=(rr(22.6,8.4,1.,1) if lod<1 else box(22.6,8.4))+[0,9.3];dc=dr_[::-1][:-1]
 with part('inlet',3,orient=False):
  loops('rim',BK,[(O_(30,34,4),0),(O_(30,34,4),1.6),(O_(29,33,3.6),2.2)] if lod<1 else [(O_(30,34,4),0),(O_(30,34,4),2.2)],p,tol=.05,corners=False);a=O_(29,33,3.6)[:-1] if lod<1 else O_(30,34,4)[:-1]
  flat('front',BK,p,a,2.2,([c]+([dc] if lod<2 else [])) if lod<3 else [],dens=1.3)
  if lod<3:loops('well',BK,[(i,2.2),(i,-13)],p,tol=.01,corners=False);flat('floor',BK,p,i[:-1],-13)
  if lod<2:loops('nest',BK,[(dr_,2.2),(dr_,.4)],p,tol=.01,corners=False);flat('nest_floor',BK,p,dr_[:-1],.4)
 with part('fuse_drawer',3,face=B0.z): # lies in its nest, pulled out by the notch in the middle
  if lod<2:
   q=(rr(21.8,7.6,.7,1) if lod<1 else box(21.8,7.6))+[0,9.3];t_=box(4.4,2.4)+[0,11.4]
   loops('d_side',BK,[(q,.4),(q,2.)],p,tol=.01,corners=False);flat('d_top',BK,p,q[:-1],2.,[t_[::-1][:-1]] if lod<1 else [],dens=1.4)
   if lod<1:loops('notch',BK,[(t_,2.),(t_,.9)],p,tol=.01,corners=False);flat('notch_floor',BK,p,t_[:-1],.9)
  else:q=box(21.8,7.6)+[0,9.3];flat('d_top',BK,p,q[:-1],2.5,dens=1.4)
 if lod<3:
  for j,(x,y) in enumerate(((-7,2),(7,2),(0,-2.2))):
   with part(f'blade{j}',2):plate('b',ZN,box(2,4),11.5,p.at(x,Y+y,-13),0,dens=1.2)
 # outlet: zinc washer, bulkhead nut and reusable hose end with collar, after Milton S-615
 q=b.at(25.5,-29,0)
 if lod<3:
  with part('washer',2):turn('w',ZN,[(11.1,-.3),(11.1,1.),(10.7,1.4),(5,1.4)] if lod<1 else [(11.1,-.3),(11.1,1.4),(5,1.4)],q,16,tol=1.)
 with part('port_hex',3):hexnut('h',q,17.46,1.4 if lod<3 else 0,7.4)
 hose_end('end',q.at(0,0,7.4),0)
def hexnut(n,f,af,a,b,top=True,foot=False):
 "Hexagon a..b along the frame, corners broken on the outer face."
 h=circle(af/2/cos(pi/6),0,0,6);e=h*.93;loops(n,ZN,[(h,a),(h,b-.9),(e,b)] if lod<1 else [(h,a),(h,b)],f,tol=.05,corners=False,least=(2,7),dens=1.5)
 if top:flat(n+'t',ZN,f,(e if lod<1 else h)[:-1],b)
 if foot:flat(n+'b',ZN,f,h[:-1][::-1],a)
def hose_end(n,f,plug):
 "Reusable hose end: small hexagon on the body, large hexagon and collar on the ferrule. The hose goes 14 mm into the collar."
 with part(n+'_body',2):
  if lod<3:hexnut('b',f,14.29,0,5.4,False,bool(plug))
 with part(n+'_collar',3):
  a,b=(5.4,11.4) if lod<3 else (0,11.4);hexnut('h',f,17.46,a,b,True,lod<3 or bool(plug))
  turn('c',ZN,[(8.1,11.4),(8.1,24.2),(7.7,25.),(6.3,25.)] if lod<1 else [(8.1,11.4),(8.1,25.),(5.7,25.)] if lod<3 else [(8.1,11.4),(8.1,25),(5,25)],f,14,tol=(.5,.9,1.4,1.2)[lod],least=(3,12,8,6)[lod] if 0 else (14,10,8,6)[lod],dens=1.4)
def hose():
 from math import tau
 z0=6.4;cx,cy=-222.,18.;P0=[(-25.5,YB+16,18.+FT),(-25.5,YB+27,18.+FT),(-25.5,YB+38,17.9+FT),(-29,YB+56,18.),(-43,YB+73,13.),(-70,YB+79,8.),(-106,YB+68,z0),(-146,YB+40,z0)] # straight out of the ferrule before it may bend
 n=26;S=[]
 for t in np.linspace(0,1,n):a=np.radians(62+t*690);r=96-28*t;S.append((cx+r*cos(a)*1.04,cy+r*sin(a),z0))
 E=[(cx+q*cos(np.radians(752+j)),cy+q*sin(np.radians(752+j)),6.6+1.2*i) for i,(q,j) in enumerate(((58,22),(45,48),(28,74)))]
 C=np.array(P0+S+E,float);m=3;Q=[]
 V_=np.vstack([2*C[0]-C[1],C,2*C[-1]-C[-2]])
 for i in range(1,len(V_)-2):
  a,b,c,dd=V_[i-1:i+3]
  for t in np.arange(m)/m:Q.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-dd)*t*t+(3*b-a-3*c+dd)*t**3))
 Q.append(C[-1]);Q=np.array(Q);Q[:,2]=np.maximum(Q[:,2],6.35)
 with part('hose'):along('h','hose',circle((6.35,6.4,6.6,7.)[lod],0,0,(12,8,6,4)[lod]),Q,(0,0,1),tol=(.22,.9,.95,.45)[lod],least=(20,(11,7,6,5)[lod]),dens=.8)
 if 1:
  a,b=Q[-2],Q[-1];d=unit(b-a);f=Fr(b-d*2,unit(np.cross((0,0,1),d)),(0,0,1))
  if f.z@d<0:f=Fr(f.o,-f.x,(0,0,1))
  f=f.at(0,0,14+2) # end of the ferrule lies 14 mm behind the end of the hose
  G=Fr(f(0,0,-3.),-f.x,f.y);G=G if G.z@d<0 else Fr(f(0,0,-3.),f.x,f.y)
  hose_end('plug',G,1)
  g=Fr(G.o,-G.x,G.y);g=g if g.z@d>0 else Fr(G.o,G.x,G.y)
  with part('plug',3):turn('p',ZN,[(5.4,0),(5.4,1.4),(5.95,1.9),(5.95,9.2),(3.95,11.2),(3.95,14.),(5.5,15.7),(5.5,16.6),(3.95,18.),(3.95,23.3),(3.5,23.8),(2.6,23.8),(2.6,18.),(0,18.)] if lod<1 else [(5.95,0),(5.95,9.2),(3.95,11.4),(3.95,14.),(5.5,16.1),(3.95,18.),(3.95,23.8),(2.6,23.8),(2.6,18.),(0,18.)] if lod<2 else [(5.7,0),(4.4,23.8),(0,23.8)],g,14,tol=(.4,.9,1.3,1.)[lod],dens=1.3) # 1/4 in industrial plug
def feet():
 if lod>2:return
 for i,(x,y) in enumerate(((-49,-80),(49,-80),(49,80))):
  with part(f'foot{i}',2):turn('f','rubber',[(0,0),(5.5,0),(6.2,.5),(6.35,FT+.2)] if lod<1 else [(0,0),(6.35,0),(6.35,FT)],W.at(x,y,0),12,tol=1.)
def model():cover();plates();gauge();knob();rear();hose();feet()
