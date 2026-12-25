"""Framed law certificate, hanging a little crooked as in the old model: four mitred strips, the print behind glass, brown paper at the back. Millimetres, z up.
Outline, frame width, depth of the print and the tilt are the old model's. New: molded front with a groove and a round inner edge, soft outer edge, rebate, paper back."""
O=Fr((-393,187,11),(761,-402,-11),(9,-2,748));WD,HT=861.,748. # x to the right, y up, z out of the wall
q=np.linspace(0,pi/2,7)
PROF=[(58,-33),(1.2,-33),(0,-31.8),(0,-3)]+[(3-3*cos(t),-3+3*sin(t)) for t in q[1:]]+[(45,0),(45.6,-1.3),(47.4,-1.3),(48,0),(50,0)]+[(50+13*sin(t),-13+13*cos(t)) for t in q[1:]]+[(63,-16),(58,-16),(58,-33)]
def model():
 with part('frame'):
  for k,(L,H,f) in enumerate(((WD,HT,O),(HT,WD,O.at(WD,0,0,90)),(WD,HT,O.at(WD,HT,0,180)),(HT,WD,O.at(0,HT,0,270)))):
   sheet(f's{k}','wood',np.array([[f(d,d,c),f(L-d,d,c)] for d,c in PROF]),'Frame',cols=[0,1],tol=(.3,1.,1.,1.)[lod])
 x0,x1,y0,y1,a,b=59,WD-59,59,HT-59,-15.9,-18.9;c=[(x0,y0),(x1,y0),(x1,y1),(x0,y1),(x0,y0)]
 with part('print'): # the print faces the room on its own sheet; edges and back of its board are hidden and stay coarse
  sheet('p','print',np.array([[O(x,y,a) for y in(y0,y1)] for x in(x0,x1)]),'Print')
  sheet('e','kraft',np.array([[O(x,y,z) for x,y in c] for z in(b,a)]),'Frame',cols=range(5),dens=.6)
  sheet('l','kraft',np.array([[O(x,y,b) for x in(x0,x1)] for y in(y0,y1)]),'Frame',dens=.6)
 with part('back'):plate('k','kraft',np.array([(9,9),(WD-9,9),(WD-9,HT-9),(9,HT-9),(9,9)],float),.6,O.at(0,0,-33.5),.0,mat='Frame',dens=.6)
