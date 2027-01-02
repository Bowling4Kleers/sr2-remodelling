"""Wall mounted pull-up bar of welded square tube. Millimetres, wall at y 279, front toward -y, lower tube ends at z 0. All positions are the old model's."""
X=514.5;BY,BZ=-196.,313.
def sec(w,h,r):
 if lod>1:return square([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)])
 q=np.asarray(rounded([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],[r]*4,3 if lod<1 else 1),float);return q
def bead(name,L,fr,r):
 "Weld bead in the corner round a slanted tube: L is its outline on the face fr; the tube leaves the face at 45 degrees, up the frame."
 L=np.asarray(L,float);O=inset(L,-r);sheet(name,'weld',np.array([fr(O[:,0],O[:,1],-.6),fr((O[:,0]+L[:,0])/2,(O[:,1]+L[:,1])/2+.3*r,r*.62),fr(L[:,0],L[:,1]+r,r)]) if lod<1 else np.array([fr(O[:,0],O[:,1],-.6),fr(L[:,0],L[:,1]+r,r)]),grain='u',tol=.6,even=True,dens=1.2)
def model():
 for s,nm in((-1,'l'),(1,'r')):
  x=s*X
  with part('wall'+nm):along('w','tube',sec(49,66,5),[(x,246,0.),(x,246,555.)],(1,0,0),tol=.8)
  with part('arm'+nm):along('a','tube',sec(49,68,5),[(x,213.6,312.),(x,-279,312.)],(1,0,0),tol=.8)
  d=unit(np.array([0,-1.,1.]));a=np.array([x,231.,130.5]);b=np.array([x,56.,305.5])
  with part('brace'+nm):along('b','tube',sec(25,33.5,2.5),[a,b],(1,0,0),caps=False,tol=.6)
  if lod<3:
   for e,z in((1,345.6),(-1,278.4)): # the arm is as wide as the wall tube, so there is a bead above and below only
    with part(f'weldarm{nm}{e}',1):along('w','weld',np.array([(-.8,1.),(7,1.),(4.2,-4.2),(-.8,-7.),(-.8,1.)][::e] if lod<1 else [(-.8,1.),(7,1.),(-.8,-7.),(-.8,1.)][::e],float)*(1,e),[(x-21.5,213,z),(x+21.5,213,z)],(0,-1,0),tol=.5,dens=1.2)
   h=33.5*2**.5/2;Q=np.asarray(rounded([(-12.5,-h),(12.5,-h),(12.5,h),(-12.5,h)],[3]*4,2 if lod<1 else 1),float)
   if lod<3:
    with part('weldlow'+nm,0):bead('w',Q,Fr((x,213,148.5),(1,0,0),(0,0,1)),4.5)
    with part('weldup'+nm,0):bead('w',Q,Fr((x,83.5,278),(1,0,0),(0,1,0)) if 0 else Fr((x,83.5,278),(-1,0,0),(0,1,0)),4.5)
    with part('weldbar'+nm,0):turn('w','weld',[(26.,-.6),(23.5,2.8),(20.,6.)],Fr((s*(X-24.5),BY,BZ),(0,-s,0),(0,0,1)),24,tol=.8,dens=1.2)
  for i,z in enumerate((42.,222.,512.)):
   f=Fr((x,213.4,z),(1,0,0),(0,0,1)).at(0,0,0,(11,37,52)[i]+(17 if s>0 else 0));bolt(f'bolt{nm}{i}',f.at(0,0,1.6 if lod==1 else 2.5),af=18.,h=8.4 if lod==1 else 7.5,washer=False,kind='bolt',upto=3) # M12: 18 across, 7.5 high, washer 24 x 2.5
   if lod<2:
    with part(f'bolt{nm}{i}',1):turn('w','bolt',[(12.,-.4),(12.,2.2),(11.7,2.5),(0,2.5)],f,24,tol=1.4 if lod<1 else 2.2)
 with part('bar'):
  k=dict(n=(24,24,24,32)[lod],shape=lambda t,r:1.,tol=.6,dens=1.1);turn('b','pipe',[(20.,-X+20),(20.,X-20)],Fr((0,BY,BZ),(0,1,0),(0,0,1)),**k)
