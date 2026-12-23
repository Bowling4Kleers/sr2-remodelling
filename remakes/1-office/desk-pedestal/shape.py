"""Two drawer steel file with a wood board on top. Front faces -y, millimetres."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
HX,HY,Z0,Z1=303.,438.,5.,851.;FRONT=Fr((0,-HY,0),(1,0,0),(0,0,1));DRAWERS=(803.,417.);TALL=368.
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
 c='Case'
 with part('edge'):
  w,h=692,952;s=np.array([(21,881.7),(20.6,882.05),(12,882.5),(4,882.3),(1.2,880.9),(0,878.2),(18.6,853.9),(20.2,851.6),(22.5,851)]);keep=((0,2,3,4,5,6,7,8),(0,3,5,6,8),(0,5,8),(0,5,8))[lod]
  k=loops('m','edgev',[(rr(w-2*d,h-2*d,max(0,6-d*.9),4),z) for d,z in s],W,c,tol=1.,keep=keep)
 with part('wood',face=(0,0,1)):l=box(650,910)[:-1];poly('top','wood',W(l[:,0],l[:,1],881.8 if lod<2 else 881.7),l,mat=c,grain='v')
 with part('backer',face=(0,0,-1)):l=box(647,907)[:-1];q=box(2*HX-8,2*HY-8)[:-1];poly('under','backer',W(l[:,0],l[:,1],851),l,[(W(q[:,0],q[:,1],851),q)],c,dens=.62)
 with part('case'):
  H=Z1-Z0;zc=(Z0+Z1)/2
  for s in(-1,1):
   pressed(f'side{s}','enamelb',2*HY-6,H,Fr((s*HX,0,zc),(0,s,0),(0,0,1)),c)
   a=np.linspace(0,pi/2,5);st=[(s*281,-HY+22),(s*281,-HY)]+[(s*(HX-3+3*sin(t)),-HY+3-3*cos(t)) for t in a];q=np.array([[(x,y,z) for x,y in st] for z in(Z0,Z1)]);sheet(f'stile{s}','enamel',q,c,.6 if lod<2 else 1,'u',1.,(2,3),cols=None if lod<2 else (0,1,6))
   e=np.array([[(s*(HX-3+3*sin(t)),HY-3+3*cos(t),z) for t in a] for z in(Z0,Z1)]);sheet(f'rear{s}','enamel',e,c,.6 if lod<2 else 1,'u',1.,(2,2))
  pressed('back','enamelb',2*HX-6,H,Fr((0,HY,zc),(-1,0,0),(0,0,1)),c)
 with part('foot_fold',face=(0,0,-1)):
  o=rr(2*HX,2*HY,3,4);i=rr(2*HX-24,2*HY-24,0,4);loops('f','enamel',[(i,Z0),(o,Z0)],W,c,dens=.7)
 with part('pan',face=(0,0,-1)):l=box(2*HX-6,2*HY-6)[:-1];poly('p','rust',W(l[:,0],l[:,1],14 if lod<3 else Z0),l,mat=c,dens=.62)
 with part('gaps',face=(0,-1,0)):l=box(562,762,0,427)[:-1];poly('b','dark',FRONT(l[:,0],l[:,1],-21 if lod<2 else -3),l,mat=c)
 f=FRONT.at(0,828.5)
 with part('top_rail'):slab('t','enamel',562,45,.2,.6,20,f,c,[(box(38,13),.7,'plate'),(circle(9.5,255,0,12),2,'dark')])
 with part('mid_rail',3):slab('m','enamel',562,12,.2,.6,18,FRONT.at(0,426,-1.5),c)
 with part('base_rail'):slab('b','enamel',562,40,.2,.6,20,FRONT.at(0,26,-.5),c)
 for i,z in enumerate(DRAWERS):
  hw=(0,z-61),(0,z-155),(109,z-155)
  with part(f'drawer{i}'):slab('d','enamel',556,TALL,4,2.5,23.3,FRONT.at(0,z-TALL/2,3 if lod<3 else .6),c,[(box(5,24,116.5,TALL/2-155),1.6,'dark')])
  o=FRONT.at(0,0,3 if lod<3 else .6);label(f'label{i}',o.at(*hw[0]),'label');pull(f'pull{i}',o.at(*hw[1]),'pull');latch(f'latch{i}',o.at(*hw[2]),'latch')
 lock('lock',f.at(255,0))
 for s in(-1,1):
  for z in(12.,38.):rivet(f'base_rivet{s}{z:.0f}',FRONT.at(s*272,z,-.5),2.5,.8)
  for y in(-1,1):screw(f'corner_screw{s}{y}',Fr((s*HX,y*(HY-13),838),(0,s,0),(0,0,1)),4.25,2.4,'enamel');glide(f'glide{s}{y}',s*266,y*398,14,'glide')
