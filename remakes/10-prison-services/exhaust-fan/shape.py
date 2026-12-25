"""Three-blade steel ceiling fan of the prison halls. Millimetres, x right, y away, z up; lowest point of the motor cap at 0, ceiling at 796. The shaft is not in the middle of the box: three blades at 120 degrees reach unevenly.
Fixed: canopy, rod, two motor shells, inner core. Turning (parts whose name starts with rotor): ring, blade irons, blades, screws. The game keeps the two as separate objects on one shaft.
Outline, tilt and places are the old model's. New: round spun shells, steel blades with a pressed panel, shaped irons, screws."""
PIECE=1000
CX,CY=-148.6,116.8
ANG=(15.1,135.,255.) # blade directions
ZB,TILT=97.,.125 # middle of the blades at the shaft, rise per mm across a blade
AX=lambda z=0.:Fr((CX,CY,z))
def plane(k):
 "Lies in blade k: first direction outward, second across (rising), third up."
 a=radians(ANG[k]);return Fr((CX,CY,ZB),(cos(a),sin(a),0),(-sin(a),cos(a),TILT))
BLADE=[(153.,-101.),(1135.,-76.),(1125.,-7.),(1089.,62.),(153.,88.)]
def inner(d,r0,r1):
 "Pressed panel: follows the blade's sides at distance d."
 lo=lambda r:-101.+25.*(r-153.)/982.+d;hi=lambda r:88.-26.*(r-153.)/936.-d
 return [(r0,lo(r0)),(r1+16.,lo(r1)),(r1-20.,hi(r1)),(r0,hi(r0))]
def slab(name,kind,L,t,f,b,**k):plate(name,kind,L,t,f.at(0,0,-t/2),b=b,**k) # half above, half below the plane
def rotor():
 with part('rotorring'):turn('r','blade',[(97,78),(133.5,78),(136.5,81),(136.5,113),(133.5,116),(97,116)],AX(),**fine(48))
 for k in range(3):
  f=plane(k)
  with part(f'rotorblade{k}'):
   slab('b','blade',rounded(BLADE,(22,9,60,14,22),5),5.,f,1.5)
   slab('p','blade',rounded(inner(27.,318.,1052.),(16,14,14,16),4),9.4,f,2.)
  with part(f'rotoriron{k}'):slab('i','brown',rounded([(118,-26),(150,-26),(172,-33),(262,-33),(288,-7),(262,19),(172,19),(150,12),(118,12)],(1,14,14,12,20,12,14,14,1),4),20.,f,2.6)
  for j,(r,v) in enumerate(((190.,-20.),(190.,6.),(256.,-7.))):
   screw(f'rotorscrewup{k}{j}',f.at(r,v,10.),6.,3.2,'steel')
   o=f(r,v,-10.);screw(f'rotorscrewlow{k}{j}',Fr(o,f.x,-f.y),6.,3.2,'steel')
def fine(n):return dict(n=n,shape=lambda t,r:1) if lod==0 else {} # more sides close up than the kit gives small round parts
def motor():
 with part('shelllow'):turn('s','brown',[(0,0),(25,0),(31,2),(34.4,6.5),(35.5,13),(35.5,21.5),(99,21.5),(105,22.2),(110.5,24.2),(115.2,27.4),(118.8,31.4),(121.6,36.4),(133.5,63),(136.8,71),(136.8,73.2),(135,75),(90,75)],AX(),**fine(48))
 with part('core'):turn('c','dark',[(93,72),(93,124)],AX())
 with part('shellup'):turn('s','brown',[(90,121),(135,121),(136.8,122.8),(136.8,125),(133.5,133),(122.5,160),(120,165),(116.4,169.2),(112,172.2),(106.8,174.2),(101,175),(39,175.6),(36,177),(34.6,181),(33,183),(12,183)],AX(),**fine(48))
def bowl():
 "Spun canopy between collar and rim: one smooth curve."
 P=np.array([(23.,698.),(105.,706.),(154.,728.),(157.,785.)]);t=np.linspace(0,1,13)[:,None];return [tuple(q) for q in (1-t)**3*P[0]+3*(1-t)**2*t*P[1]+3*(1-t)*t*t*P[2]+t**3*P[3]]
def hanger():
 with part('rod'):
  t=np.linspace(0,2*pi,25);c=range(0,25,(1,2,4,4)[lod]);P=np.array([AX()(13.4*np.cos(t),13.4*np.sin(t),z) for z in(182.6,682.8)]);sheet('r','brown',P,tol=.001,rows=[0,1],cols=c,even=True)
 with part('coupling'):turn('c','brown',[(12,182),(18.5,182),(19.5,183),(19.5,214),(18.2,216),(12,216.5)],AX(),**fine(32))
 for i,s in enumerate((-1,1)):
  a=radians(35.);d=A(cos(a),sin(a),0)*s;screw(f'pin{i}',Fr(tuple(A(CX,CY,200.)+d*19.2),(-d[1],d[0],0),(0,0,1)),5.,3.,'steel')
 with part('canopy'):turn('c','brown',[(12,682),(14.2,682),(17.8,683.4),(19.6,687),(19.9,692)]+bowl()+[(158,789),(158,794.5),(156.6,796),(0,796)],AX(),**fine(48))
 a=radians(-70.);d=A(cos(a),sin(a),0);screw('setscrew',Fr(tuple(A(CX,CY,687.5)+d*19.2),(-d[1],d[0],0),(0,0,1)),3.4,2.,'steel')
def model():rotor();motor();hanger()
