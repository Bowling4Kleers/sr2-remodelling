"""Ceiling canopy of the operating lamp. Millimetres, z = 0 is the ceiling, everything hangs down; the lamp's column meets the neck at z = -177.
Steps and heights from SR2's own Hos_OptLightBseB02 (flange 34 high, drum to 154, slope to 166). Its eight sides are the old polygon limit: every photographed
operating lamp has a round canopy, so it is round here, with the same area as the original's outline (radius 334 and 291)."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
C_='Canopy';RF=334.;RD=291.
@contextmanager
def onto(m):
 global M0
 a,M0=M0,m;yield;M0=a
AN=np.linspace(0,2*pi,145);KEEP=lambda:range(0,145,(2,4,6,9)[lod])
def facet(a,r):
 "Radius of this level's own flat side at angle a."
 g=2*pi/144*(2,4,6,9)[lod];return r*cos(g/2)/np.cos((a%g)-g/2)
def wall(name,kind,rows,n,tol=1.,dens=1.,only=None):
 "Walls of a round part from (radius, height) rows; gives back the angles it kept so a flat face can meet them."
 _,c=sheet(name,kind,np.array([[(r*cos(t),r*sin(t),z) for t in AN] for r,z in rows]),C_,tol,'u',dens,(2,4),even=True,rows=only,cols=KEEP());return AN[c]
def down(a,r,z,turned=0.):
 "Seat on the underside: c points at the floor."
 return Fr((r*cos(a),r*sin(a),z),(cos(a),sin(a),0),(sin(a),-cos(a),0)).at(0,0,0,turned)
def out(a,z,r=RD):r=float(facet(a,r));return Fr((r*cos(a),r*sin(a),z),(-sin(a),cos(a),0),(0,0,1))
N=(65,33,25,19)
bolt_=bolt
def bolt(name,fr,af=13.,h=5.5,washer=True,kind='zinc',upto=1): # big bolts need a rounder washer than the shared one has
 if washer and lod<3:
  with part(name+'_washer',2):turn('w',kind,[(af*.72,-.4),(af*.72,1.3),(af*.68,1.6),(0,1.6)],fr,32,tol=(.4,.9,1.,1.)[lod])
 bolt_(name,fr if not(washer and lod<3) else fr.at(0,0,1.6),af,h,washer and lod>2,kind,upto)
def flange():
 "Ceiling ring and hanging ring, 12 mm each, with a 10 mm gap held by the bolts."
 q=[(333,0),(334,-1.2),(334,-10.8),(333,-12),(291,-12),(291,-22),(333,-22),(334,-23.2),(334,-32.8),(333,-34),(289,-34)]
 with part('flange'):
  a=wall('f','iron',q,N[lod],.4,only=[0,3,4,6,9,10] if lod>2 else None);t=a[:-1];P=np.stack([q[0][0]*np.cos(t),q[0][0]*np.sin(t)],1);poly('top','plain',np.c_[P,np.zeros(len(P))],P,mat=C_,dens=1.3)
def drum():
 "Folded cover: straight wall, soft edge, slope as on the original, flat bottom with the hole for the neck."
 q=[(291,-33),(291,-151),(290.2,-153.6),(288,-155.6),(277,-162.8),(273.6,-164.8),(270,-165.6)]
 with part('drum'):
  a=wall('d','iron',q,N[lod],.4);t=a[:-1][::-1];o=np.stack([q[-1][0]*np.cos(t),q[-1][0]*np.sin(t)],1)
  n=(40,20,12)[lod] if lod<3 else 0;h=[]
  if n:s=np.linspace(0,2*pi,n,endpoint=False)[::-1];i=np.stack([107*np.cos(s),107*np.sin(s)],1);h=[(np.c_[i,np.full(n,-165.6)],i)]
  poly('b','cover',np.c_[o,np.full(len(o),-165.6)],o,h,mat=C_)
  if lod<3:
   u=np.linspace(0,2*pi,n+1);sheet('h','dark',np.array([[(r*cos(t),r*sin(t),z) for t in u] for r,z in([(107,-165.6),(107,-152),(99,-152)])]),C_,.4,'u',1.6,(3,n+1),even=True)
def neck():
 with onto(C_),part('neck'):turn('n','bare',[(0,-176.7),(101.6,-176.7),(103,-175.4),(103,-171.4),(101.4,-170.4),(101.4,-168.6),(103,-167.6),(103,-151)],W,tol=(1.,1.3,.5,.3)[lod])
def small():
 with onto(C_):
  for k in range(8):
   a=radians(22.5+45*k)
   bolt(f'plate_bolt{k}',down(a,312,-34,(11,47,83,24,5,66,38,92)[k]),24.,10.,lod<3,'bolt',3)
   if lod<3:
    with part(f'spacer{k}',0):turn('s','bare',[(17,-22.4),(17,-11.6)],W.at(312*cos(a),312*sin(a),0),tol=.4)
  if lod<3:
   for k in range(6):screw(f'cover_screw{k}',down(radians(14+60*k),254,-165.6,(20,71,33,115,58,8)[k]),6.,3.4,'black')
   for k in range(4):screw(f'side_screw{k}',out(radians(-38+90*k),-52).at(0,0,0,(12,64,101,37)[k]),6.,3.4,'bolt')
  if 1: # rating plate, bent round the drum
   a0=radians(-90);t=a0+np.linspace(-31,31,9)/RD;u=lambda r,z:[(facet(x,r)*cos(x),facet(x,r)*sin(x),z) for x in t]
   with part('plate',3,face=A(0,-1,0)):sheet('p','plate',np.array([u(RD-.2,-128.7),u(RD+.8,-128.7),u(RD+.8,-103.3),u(RD-.2,-103.3)]),C_,.25,'u',1.,(4,5),even=True)
   for s in(-1,1):
    with part(f'rivet{s}',0):turn('r','bolt',[(2.2,-.4),(2.2,.5),(1.4,1.2),(0,1.4)],out(a0+s*27/RD,-116,RD+.8),tol=.8)
def model():
 flange();drum();neck();small()
