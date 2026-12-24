"""Alarm keypad on the wall: moulded case with a parting groove, twelve keys in raised metal frames, two lamps in rings, two screws. Millimetres, front toward -y, wall at y 8.1, lowest edge z 0. Outline, keys and lamps sit where the old model and its picture have them."""
PIECE=400
W_,H_=90.2,129.4;FY=-5.6
KX=(-27.,0.,27.);KZ=(83.,62.,41.,20.)
NAMES=('1','2','3','4','5','6','7','8','9','star','0','hash')
def loop(cx,cz,w,h,r,y,n=2):q=ring(w,h,r if r>.05 else 0,n);return np.stack([cx+q[:,0],q[:,0]*0+y,cz+q[:,1]],1)
def lathe(name,kind,prof,fr,n,**k):turn(name,kind,prof,fr,n=n,tol=.001,shape=lambda t,r:1.,**k)
def case():
 n=(5,3,1,1)[lod];box=lambda i,r,y:loop(0,H_/2,W_-2*i,H_-2*i,r,y,n)
 S=[(0,5,8.1),(0,5,4.6),(.9,4.1,4.3),(.9,4.1,3.5),(0,5,3.2),(0,5,-2.6),(.35,4.7,-3.9),(1.3,3.8,-5.),(2.8,2.6,FY)] if lod<1 else [(0,5,8.1),(0,5,-2.8),(2.6,2.6,FY)] if lod<2 else [(0,3,8.1),(0,3,-3.),(2.4,2,FY)]
 with part('case'):
  P=np.array([box(*k) for k in S]);sheet('side','case',P,tol=.01,rows=range(len(S)),grain='u',even=True,dens=.9);q=P[-1][:-1];poly('front','case',q,q[:,[0,2]],dens=1.5);q=P[0][:-1][::-1];poly('back','case',q,np.stack([-q[:,0],q[:,2]],1),dens=.5)
def keys():
 f=Fr((0,FY+.3,0),(1,0,0),(0,0,1))
 for i,nm in enumerate(NAMES):
  x,z=KX[i%3],KZ[i//3];g=f.at(x,z,0)
  if 1:
   with part('frame_'+nm,3):
    if lod<2:plate('p','frame',ring(21.6,15.6,1.8,(3,1)[lod]),1.7,g,.35,holes=[ring(17.,11.,1.2,(2,1)[lod])],dens=1.7)
    else:plate('p','frame',ring(21.6,15.6,0),1.7,g,0,dens=1.7)
  with part('key_'+nm,face=(0,-1,0)):
   R=[(0,FY+.4),(0,-7.0),(.3,-7.6),(1.1,-8.0)] if lod<1 else [(0,FY+.4),(.5,-8.)] if lod<2 else [(.6,-7.9)]
   P=np.array([loop(x,z,16.-2*a,10.-2*a,max(1.6-a,.5) if lod<2 else 0,y,(3,1,1,1)[lod]) for a,y in R]);q=P[-1][:-1]
   if len(R)>1:sheet('s','key',P,tol=.01,rows=range(len(R)),grain='u',even=True)
   poly('t','key',q,q[:,[0,2]],dens=2.2)
def lamps():
 f=Fr((0,FY,0),(1,0,0),(0,0,1))
 for nm,x in(('green',-24.),('red',24.)):
  g=f.at(x,111.5)
  with part('ring_'+nm,3,share='ring'):lathe('r','frame',[(6.4,-.4),(6.4,.9),(5.9,1.4),(5.1,1.4),(4.7,.9),(4.7,-.3)] if lod<1 else [(6.4,-.4),(6.1,1.4),(4.8,1.4),(4.6,-.3)] if lod<2 else [(6.4,-.4),(5.4,1.4),(4.,.8)],g,(24,24,32,48)[lod],dens=1.5)
  with part('lamp_'+nm):lathe('l',nm,[(4.9,.2),(4.7,1.),(4.1,1.6),(2.9,2.1),(1.5,2.35),(0,2.42)] if lod<1 else [(4.9,.2),(4.6,1.2),(2.9,2.1),(0,2.42)] if lod<2 else [(5.,.2),(5.,.9),(0,2.3)],g,(24,24,32,40)[lod],dens=2.)
def screws():
 for i,z in enumerate((121.4,7.2)):
  with part(f'screw{i}',2,share='screw'):lathe('s','screw',[(3.6,-.3),(3.6,.5),(3.1,1.2),(2.,1.7),(0,1.9)] if lod<1 else [(3.6,-.3),(2.9,1.3),(0,1.9)] if lod<2 else [(3.6,-.3),(3.6,.5),(0,1.7)],Fr((0,FY,z),(cos(.5+i),0,sin(.5+i)),(-sin(.5+i),0,cos(.5+i))),(16,16,24,40)[lod],dens=2.)
def model():case();keys();lamps();screws()
