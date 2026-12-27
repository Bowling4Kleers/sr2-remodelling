"""Ceiling cover of the operating lamp. Millimetres, z = 0 is the ceiling, everything hangs down; the lamp's column meets the neck at z = -177.
Heights and widths from SR2's own Hos_OptLightBseB02 (rim 34 high, drum to 154, slope to 166). Its eight sides are the old polygon limit: the real cover is round,
so it is round here, with the same area as the original's outline (radius 334 and 291).
Built like the LFSLFS cover of Skytron: upper cover in two halves screwed to the ceiling, lower cover in two halves inside it, screws with trim washers along the joint
(installation instructions rev 9/08, figure 17 and page 17; part B2-450-04-1)."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
C_='Canopy';RF=334.;RD=291.
@contextmanager
def onto(m):
 global M0
 a,M0=M0,m;yield;M0=a
J0=radians(17);NN=60 # direction of the joint; steps of one half at the closest level
def half(name,kind,q,side,gap,tol,back=()):
 "One half of a round cover from (radius, height) rows. Gives the angles this level keeps."
 st=(1,2,4,6)[lod];t=lambda r:J0+pi*side+np.linspace(gap/r,pi-gap/r,NN+1);rows=range(len(q))
 P=np.array([[(r*cos(a),r*sin(a),z) for a in t(r)[::-1]] for r,z in q]);sheet(name,kind,P,C_,tol,'u',1.,(2,4),even=True,cols=range(0,NN+1,st));return t,st
def down(a,r,z,turned=0.):
 "Seat on the underside: c points at the floor."
 return Fr((r*cos(a),r*sin(a),z),(cos(a),sin(a),0),(sin(a),-cos(a),0)).at(0,0,0,turned)
G_=.55 # half the open joint; far away it is only painted
def upper():
 "Two ring halves: soft seal clamped on the upper edge and flaring out to the ceiling, plain rim, flat underside, inner edge turned up."
 q=[(334,-15),(334,-31.4),(333.2,-33.2),(331.4,-34),(297,-34),(295.4,-33.2),(295,-31.6),(295,-17),(295,-1)]
 if lod==1:q=[q[i] for i in(0,1,3,4,6,8)]
 if lod==2:q=[q[i] for i in(0,1,3,4,8)]
 if lod>2:q=[(334,-15),(334,-32.6),(332,-34),(290.6,-34),(290.6,-1)]
 for s in(0,1):
  with part(f'upper{s}',3,orient=False):half('u','iron',q,s,G_,.01)
  with part(f'seal{s}',3,orient=False):
   half('f','seal',[(340.6,0),(337,-2.2),(335.2,-6.4),(335.1,-9.2),(336.1,-9.8),(336.1,-18),(335.5,-18.1),(333.8,-18.1)] if lod<1 else [(340.6,0),(336,-4),(336.1,-18.1),(333.8,-18.1)] if lod<3 else [(340.6,0),(336,-18.1)],s,0.,.01)
   if lod<3:half('t','plain',[(295,-1),(340.6,0)],s,0.,.01)
def lower():
 "Two halves of the drum: straight wall, soft edge, slope as on the original, flat bottom, round hole for the lamp's column with a turned-up collar."
 q=[(291,-17),(291,-150),(290.5,-153),(289,-155.2),(286.6,-157),(277,-163.4),(273.6,-165),(270,-165.6)]
 if lod>1:q=[q[i] for i in(0,1,4,6,7)]
 if lod>2:q=[q[i] for i in(0,1,2,4)]
 for s in(0,1):
  with part(f'lower{s}'):
   t,st=half('w','iron',q,s,G_,.01);r1,r0=q[-1][0],107. if lod<3 else 99.4;c=range(0,NN+1,st);nh=(2,4,6,12)[lod];o=np.array([(r1*cos(a),r1*sin(a)) for a in t(r1)[::st]]);a_=t(r0)[::nh];i_=np.array([(r0*cos(a),r0*sin(a)) for a in a_])
   L=np.vstack([o,i_[::-1]])[::-1];poly('b','cover',np.c_[L,np.full(len(L),-165.6)],L,mat=C_)
   if lod<3:sheet('h','dark',np.array([[(r*cos(a),r*sin(a),z) for a in a_] for r,z in([(107,-165.6),(107,-151)])]),C_,.01,'u',1.6,(2,len(a_)))
  with part(f'lid{s}',3,orient=False): # closes the cover against the ceiling void
   a=J0+pi*s+np.linspace(0,pi,NN+1)[::st];n_=len(a)//2;L=np.stack([295*np.cos(a),295*np.sin(a)],1);Q=np.stack([L[:n_+1],L[::-1][:n_+1]],1) # strips from end to end, no fan
   sheet('l','plain',np.dstack([Q,np.full(Q.shape[:2],-17.)]),C_,.01,'u',.5,(n_+1,2),flat=Q-Q.min((0,1)))
 # lip of one half that reaches behind the other and closes the joint from inside
 if lod<3:
  for s in(0,1):
   b=J0+pi*s;e=A(cos(b),sin(b),0);f=A(-sin(b),cos(b),0);k=lambda r,z,d:e*r+f*d+A(0,0,z)
   for n,Q,bk in((f'lip{s}',[(289.2,-19),(289.2,-151),(285.4,-155.4),(272,-163.6),(108,-163.8)],1),(f'uplip{s}',[(332.2,-3),(332.2,-32.2),(297,-32.2)],0)):
    with part(n,1,orient=False):sheet('l','iron',np.array([[k(r,z,d) for d in(8,-8)] for r,z in Q]),C_,.01,least=(len(Q),2),dens=.6)
def neck():
 "Hub of the lamp in the hole of the cover, with the spacer ring that keeps the cover off the turning arm."
 with onto(C_):
  with part('hub'):
   a=np.linspace(0,2*pi,49);st=(1,2,3,4)[lod];c=range(0,49,st);d=np.stack([np.cos(a),np.sin(a)],1)
   sheet('n','bare',np.array([np.c_[d[::-1]*r,np.full(49,z)] for r,z in((99.6,-151),(99.6,-175.8),(98.6,-176.7))]),C_,.01,'u',least=(3,8),even=True,cols=c)
   F_=d[::st][:-1]*98.6;poly('e','bare',np.c_[F_,np.full(len(F_),-176.7)],F_[:,::-1],mat=C_)
  with part('spacer_ring',2,orient=False):turn('r','ring_',[(99.6,-172.2),(108.8,-172.2),(109.6,-171.4),(109.6,-165.7)],W,48,tol=(.6,1.2,1.2,1.2)[lod],least=8)
def trim(n,fr):
 "Countersunk screw in a cupped trim washer."
 with part(f'dished{n[-2:]}',2 if lod<3 else 0):turn('w','bright',[(5.5,-.3),(5.5,.12),(4.15,2.42),(4.,2.5),(3.85,2.42),(3.3,1.9)],fr,24,tol=.1 if lod<1 else .4,least=8)
 screw(f'cover_{n}',fr.at(0,0,1.95),3.75,.5,'bright')
def small():
 with onto(C_):
  if lod<3:
   for s in(0,1):
    b=J0+pi*s
    for j,r in enumerate((232.,132.)):trim(f'screw{s}{j}',down(b+(8 if s else -8)/r,r,-165.6,(20,71,33,115)[2*s+j]))
    screw(f'joint_screw{s}',down(b+8/314,314,-34,(64,17)[s]),4.,3.1,'bright')
   for k in range(4):screw(f'ceiling_screw{k}',down(radians(17+45+90*k),314,-34,(12,64,101,37)[k]),5.,3.8,'bright')
def model():
 global G_;G_=.55 if lod<2 else 0.
 upper();lower();neck();small()
