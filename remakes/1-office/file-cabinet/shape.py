"""Four drawer steel letter file. Front faces -y, millimetres."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
HX,HY,Z0,Z1=303.,438.,5.,1696.;FRONT=Fr((0,-HY,0),(1,0,0),(0,0,1));TALL=392.25;DRAWERS=[1648-(TALL+10)*i for i in range(4)];CAP=Z1-45
kit_lock=lock
def lock(*q,**k):
 "The shared lock. Near by its ring keeps 32 sides, the shared one falls to 12 and looks cut."
 global turn
 old=turn;turn=lambda *a,**w:old(*a,**(w if lod else dict(w,shape=lambda t,r:1.+0*t)))
 try:kit_lock(*q,**k)
 finally:turn=old
kit_pull=pull
def pull(name,fr,share=None):
 "The shared strap pull. Far away the shared one folds flat onto itself and loses half its faces, so the last level keeps a real bar here."
 if lod<3:return kit_pull(name,fr,share)
 with part(name,3,share=share):along('strap','alu',rr(16,4,0,1),np.array([fr(x,-2.2*min(1,c/30),c) for x,c in((-62,0),(-52,35),(52,35),(62,0))]),fr.y,caps=False,grain='v',tol=.01,least=(4,5))
def model():
 c='Case';a=np.linspace(0,pi/2,5)
 with part('cap'):
  o=.8;R=[(rr(2*(HX+o)-2*d,2*(HY+o)-2*d,max(0,5-d),4),z) for d,z in [(3*(1-sin(t)),Z1-3*(1-cos(t))) for t in a]+[(0,CAP),(.8,CAP)]]
  # the front side of the cap is the top rail, so its flat part is left open there for the rail with plate and lock
  k=loops('fold','enamel',R[:len(a)],W,c,tol=.8 if lod<2 else 2.,keep=((0,1,2,4),(0,4),(0,4),(0,4))[lod],least=(2,5) if lod<2 else (2,2))
  q=R[0][0][k[:-1]];poly('top','top',W(q[:,0],q[:,1],Z1),q,mat=c)
 zc=(Z0+CAP)/2;H=CAP-Z0
 with part('skirt'):
  o=.8;L=rr(2*(HX+o),2*(HY+o),5,4);n=(len(L)-2)//4;z1=Z1-3
  # sides and rear of the cap, from the front left corner round the back to the front right one
  g=np.array([(x,y) for x,y in L[:-1]]);g=np.roll(g,-(1+n//2),0);g=np.vstack([g[g[:,1]>-HY+4.2] if lod<9 else g]);j=[p for p in g];f0=[(HX+o,-HY+4.2-0)];path=np.array([(HX+o,-HY-o+5)]+[tuple(p) for p in j]+[(-HX-o,-HY-o+5)])
  sheet('s','enamel',np.array([[(x,y,z) for x,y in path] for z in(CAP,z1)]),c,.8 if lod!=2 else .35,'u',1.,(2,4))
  for s in(-1,1):
   r_=5;x0,y0=s*(HX+o-r_),-HY-o+r_;e=[(s*281,y0-r_)]+[(x0+s*r_*sin(t),y0-r_*cos(t)) for t in a];sheet(f'corner{s}','enamel',np.array([[(x,y,z) for x,y in e] for z in(CAP,z1)]),c,.6,'u',1.,(2,3),cols=None if lod<2 else (0,1,5))
  if lod<3: # small fold under the lower edge of the cap
   sheet('lap','enamel',np.array([[(x*k_,y*k_y,CAP) for x,y in path] for k_,k_y in((1,1),(HX/(HX+o),HY/(HY+o)))]),c,.8,'u',.5,(2,4))
 with part('rail'):slab('t','enamel',562,42,.2,.01,20,FRONT.at(0,CAP+21,.8),c,[(box(38,13,0,1.5),.7,'plate'),(circle(9.5,255,1.5,12),2,'dark')])
 with part('case'):
  for s in(-1,1):
   l=box(2*HY-6,H)[:-1];poly(f'side{s}','enamelb',Fr((s*HX,0,zc),(0,s,0),(0,0,1))(l[:,0],l[:,1],0),l,mat=c)
   st=[(s*281,-HY+22),(s*281,-HY)]+[(s*(HX-3+3*sin(t)),-HY+3-3*cos(t)) for t in a];sheet(f'stile{s}','enamel',np.array([[(x,y,z) for x,y in st] for z in(Z0,CAP)]),c,.6 if lod<2 else 1,'u',1.,(2,3),cols=None if lod<2 else (0,1,6))
   sheet(f'rear{s}','enamel',np.array([[(s*(HX-3+3*sin(t)),HY-3+3*cos(t),z) for t in a] for z in(Z0,CAP)]),c,.6 if lod<2 else 1,'u',1.,(2,2))
  l=box(2*HX-6,H)[:-1];poly('back','enamelb',Fr((0,HY,zc),(-1,0,0),(0,0,1))(l[:,0],l[:,1],0),l,mat=c)
 with part('foot_fold',face=(0,0,-1)):loops('f','enamel',[(rr(2*HX-24,2*HY-24,0,4),Z0),(rr(2*HX,2*HY,3,4),Z0)],W,c,dens=.7)
 with part('pan',face=(0,0,-1)):l=(box(2*HX-6,2*HY-6) if lod<3 else box(2*HX-24,2*HY-24))[:-1];poly('p','rust',W(l[:,0],l[:,1],14 if lod<3 else Z0),l,mat=c,dens=.62)
 with part('gaps',face=(0,-1,0)):l=box(562,CAP-46+4,0,(CAP+46)/2)[:-1];poly('b','dark',FRONT(l[:,0],l[:,1],-21 if lod<2 else -3),l,mat=c)
 with part('base_rail'):slab('b','enamel',562,40,.2,.6,20,FRONT.at(0,26,-.5),c)
 for i,z in enumerate(DRAWERS):
  if i:
   with part(f'mid_rail{i}',3):slab('m','enamel',562,8,.2,.6,18,FRONT.at(0,z+5,-1.5),c) # 1 mm clear of the folded fronts
  with part(f'drawer{i}'):slab('d','enamel',556,TALL,4,2.5 if lod!=2 else 1.,23.3,FRONT.at(0,z-TALL/2,3 if lod<3 else .6),c,[(box(5,24,114.5,TALL/2-160),1.6,'dark')])
  o=FRONT.at(0,0,3 if lod<3 else .6);label(f'label{i}',o.at(0,z-61),'label');pull(f'pull{i}',o.at(0,z-160),'pull');latch(f'latch{i}',o.at(107,z-160),'latch')
 lock('lock',FRONT.at(255,1673.5,.8))
 for s in(-1,1):
  for z in(12.,38.):rivet(f'base_rivet{s}{z:.0f}',FRONT.at(s*272,z,-.5),2.5,.8)
  for y in(-1,1):screw(f'case_screw{s}{y}',Fr((s*(HX+.8),y*(HY-28),1673),(0,s,0),(0,0,1)),4.25,2.4,'enamel');glide(f'glide{s}{y}',s*266,y*398,14,'glide')
