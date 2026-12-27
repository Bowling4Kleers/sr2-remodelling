"""Ward: glass measuring cylinder, 1 litre, glued into a brown six-sided plastic foot. Millimetres, origin on the table under the tube, scale toward -y, spout toward -x.
Outer size, brown foot and sleeve from the game mesh; form from the photographed Kimax 20025H, scale from the Eisco CH0341O."""
exec(compile((K/"steel_file.py").read_text(encoding="utf8"),"steel_file.py","exec"))
exec(compile((K/"vessel.py").read_text(encoding="utf8"),"vessel.py","exec"))
PROF=[(24,88.6,1),(30.5,88.9,0),(33.6,92,3),(33.65,448,2),(35.7,465,3),(34.9,466,1),(32.6,463.6,1),(31.75,448,2),(31.75,98.5,3),(30.4,94.6,1),(16,93.8,1)]
AP=56.;CR=5.
def hexagon(t):
 "Distance from the middle to the edge of the foot: flats 112 mm apart, corners rounded with 5 mm."
 a=np.abs((t-pi/2+pi/6)%(pi/3)-pi/6);R=(AP-CR)/cos(pi/6);b=pi/6-a;flat=AP/np.cos(a-pi/6) # a: from the nearest corner
 d=R*np.cos(a)+np.sqrt(np.maximum(CR**2-(R*np.sin(a))**2,0));return flat if R*np.sin(a)>CR*sin(pi/6) and flat<d+9 and R*np.sin(a)/CR>.5 else min(flat,d)
FAR=float(hexagon(pi/2))
def foot(t,r):
 k=np.clip((r-40.5)/14,0,1);k=k*k*(3-2*k);return 1+(hexagon(t)/FAR-1)*k
@contextmanager
def onto(m):
 global M0
 a,M0=M0,m;yield;M0=a
def model():
 g=Vessel(PROF,spout=dict(reach=10,half=14,round=1,drop=2.6,z0=444,pow=1.8,top=462),turn=180,n=24)
 with part('glass'):g.skin('wall','glass',1.3)
 g.liquid('residue','amber',101.5,1.6)
 q=FAR
 with onto('Foot'),part('foot'):turn('f','brown',[(0,21.5),(35.6,21.5),(q-3.6,0),(q-.3,0),(q,7),(q-1.2,8.4),(56,11.8),(46.5,17.6),(41,25),(39,35),(38.7,98.6),(37.6,100),(34.5,98.6),(34.3,89),(0,88.5)],W,(24,24,24,48)[lod],start=pi/2,shape=foot,tol=(.7,.7,1.1,1.3)[lod],dens=1.1)
 for i in range(6):
  a=pi/2+i*pi/3;d=A(cos(a),sin(a),0);t=A(-sin(a),cos(a),0)
  with onto('Foot'),part(f'rib{i}',0,share='rib'):
   L=np.array([(37,1.2),(q-4.5,1.2),(q-4.5,4.4),(47,12.2),(37,20.4),(37,1.2)]);P=np.array([[x*d+z*A(0,0,1)+s*t for x,z in L] for s in(-1.1,1.1)]);sheet('r','brown',P,mat='Foot',rows=(0,1),cols=range(6));[poly(n_,'brown',P[k][:-1],L[:-1],mat='Foot') for k,n_ in((0,'a'),(1,'b'))]
