"""Half rack for barbells with six stored plates. Millimetres, open side toward -y, bar hooks at +y, ground at z 0. All positions are the old model's."""
PIECE=2300;FX=665.;PY=-377.;TOP=2019.;Y0=-733.;YP=567.
PEGS=[479.,903.,1252.,1602.]
# name, peg height less the play in the hole, radius, rim depth, hub depth, hub radius, rim width, field sunk by, rib width, turned by (the plates of the barbell)
PL=[('large',1600.4,188.,29.,42.,46.,28.,11.,27.,12.),('mid',901.4,170.,29.,38.,42.,25.,10.,25.,-31.),('small',477.4,125.,27.,34.,33.,18.5,8.,19.,47.)]
def sec(w,h,r=8.):
 q=[(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)];return square(q) if lod>1 else np.asarray(rounded(q,[r]*4,3 if lod<1 else 1),float)
def bead(w,h,fr,r=5.,corner=8.):
 "Weld bead in the corner round a tube w by h that meets the face fr."
 L=np.asarray(rounded([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)],[corner]*4,3 if lod<1 else 1),float);O=inset(L,-r);rows=[fr(O[:,0],O[:,1],-.6)]+([fr((O[:,0]+L[:,0])/2,(O[:,1]+L[:,1])/2,r*.62)] if lod<1 else [])+[fr(L[:,0],L[:,1],r)];sheet('w','weld',np.array(rows),grain='u',tol=.6,even=True,dens=1.1)
def lay(name,kind,P,rows,cols,dens=1.):
 "Grid of points; keeps the given rows and columns."
 u=np.concatenate([[0],np.linalg.norm(np.diff(P,axis=1),axis=2).mean(0).cumsum()]);v=np.concatenate([[0],np.linalg.norm(np.diff(P,axis=0),axis=2).mean(1).cumsum()]);uv=np.stack(np.meshgrid(u,v),-1);r,c=list(rows),list(cols);i=np.ix_(r,c);w=len(c)
 key=island(name,u[-1],v[-1],kind,'v',dens,M0);add(P[i].reshape(-1,3),[(a*w+b,a*w+b+1,a*w+w+b+1,a*w+w+b) for a in range(len(r)-1) for b in range(w-1)],uv[i].reshape(-1,2),key)
def disc(nm,s,x,z,R,T,hub,rh,rim,deep,wr,t):
 f=Fr((s*x,PY,z),(0,s,0),(0,0,1)).at(0,0,0,t);tol=(1.,1.,.75,.45)[lod];b=16.8 if lod<2 else 12.;F=T-deep
 with part(f'{nm}{s}',share=nm):
  back=[(b,0.),(R-5,0.)];rimw=[(R-5,0.),(R-1.4,1.5),(R,5.),(R,T-5.),(R-1.4,T-1.5),(R-5,T)] if lod<1 else [(R-5,0.),(R,3.),(R,T-3.),(R-5,T)] if lod<2 else [(R,0.),(R,T)]
  if lod>1:back[-1]=(R,0.)
  face=[(R-5,T),(R-rim+2,T),(R-rim-1,T-2),(R-rim-5,F+1.2),(R-rim-9,F),(rh+5,F),(rh+1.6,F+1.6),(rh,hub-3),(rh-3,hub),(b,hub)] if lod<1 else [(R-5,T),(R-rim,T),(R-rim-6,F),(rh+3,F),(rh,hub),(b,hub)] if lod<2 else [(R,T),(R-rim,T),(R-rim-6,F),(rh+3,F),(rh,hub),(b,hub)] if lod<3 else [(R,T),(R-rim-3,F),(b,hub)]
  even=dict(n=(40 if nm=='small' else 48,48,48,80)[lod],shape=lambda t,r:1.,tol=tol) # the same sides in every ring of a plate, so nothing gapes
  if 1:turn('b','iron',back,f,dens=.6 if nm=='large' else .35,**even)
  turn('e','iron',rimw,f,dens=.9,**even);turn('f','iron',face,f,dens={'large':1.1,'mid':1.,'small':1.5}[nm],**even)
 if lod<3:
  for k in range(3):
   a=radians(90+120*k);c,z=cos(a),sin(a);w=wr/2
   with part(f'rib{nm}{k}{s}',2,share='rib'+nm):
    q=[(-w-3.5,F-.8),(-w-.8,T-2.4),(-w+1.6,T-1.),(w-1.6,T-1.),(w+.8,T-2.4),(w+3.5,F-.8)];P=np.array([[f(r*c-o*z,r*z+o*c,h) for o,h in q] for r in(rh-4,R-rim+1.5)]);lay('r','iron',P,(0,1),(range(6),(0,2,3,5),(0,2,3,5))[lod])
HOOK=lambda:[(612,992),(620,992),(736,1129),(735,1136),(716,1175),(709,1174)]+[tuple(p) for p in rounded([(709,1174),(636,1097),(612,1122)],[1.,17.,1.],(6,3,3,3)[lod])[:(7,4,4,4)[lod]]]+[(612,1122)]
def model():
 X=lambda x,y,z:Fr((x,y,z),(0,1,0),(0,0,1)) # third direction +x
 for s,k in((-1,'l'),(1,'r')):
  x=s*FX
  with part('frame'+k):along('t','tube',sec(100,100),[(x,Y0,50.),(x,YP,50.),(x,YP,TOP),(x,Y0,TOP)],(1,0,0),tol=.8,dens=.9)
  with part('post'+k):along('t','tube',sec(77,100),[(x,PY,97.),(x,PY,1972.)],(1,0,0),caps=False,tol=.8,dens=.9)
  for i in range(3):
   H=[(a,b+308.4*i) for a,b in(HOOK() if lod<2 else [(612,992),(736,1130),(713,1176),(640,1104),(612,1118)] if lod<3 else [(612,992),(736,1130),(713,1176),(612,1080)])]
   with part(f'hook{k}{i}',share='hook'):plate('h','hook',np.array(H+H[:1],float),46.,X(x-23,0,0),b=1.8,tol=.8)
   if lod<3:
    with part(f'mount{k}{i}',1,share='mount'):plate('m','tube',np.asarray(rounded([(-38,-92),(38,-92),(38,92),(-38,92)],[9.]*4,2 if lod<1 else 1),float),7.,Fr((x,616.5,1055+308.4*i),(-1,0,0),(0,0,1)),b=1.)
  if 1:
   for i,g in enumerate((-1,1)):
    q=[(PY+g*49,99.),(PY+g*205,99.),(PY+g*49,255.)] if lod>1 else [(PY+g*49,99.),(PY+g*205,99.),(PY+g*205,112.),(PY+g*62,255.),(PY+g*49,255.)]
    with part(f'gusset{k}{i}',share='gusset'+'ab'[i]):plate('g','tube',np.array((q if g>0 else q[::-1])+[(q if g>0 else q[::-1])[0]],float),8.,X(x-4,0,0),b=1.)
   for i,z in enumerate((50.,TOP)):
    with part(f'flap{k}{i}',3,share='flap'):plate('c','plastic',rounded([(-50,-50),(50,-50),(50,50),(-50,50)],[8.]*4,2 if lod<1 else 1),4.,Fr((x,Y0,z),(1,0,0),(0,0,1)),b=1.4)
  if lod<3:
   for i,(z,g) in enumerate(((100.,1),(1969.,-1))):
    with part(f'weldpost{k}{i}',0,share='weldpost'):bead(77,100,Fr((x,PY,z),(1,0,0),(0,g,0)),6.)
  for i,z in enumerate(PEGS):
   pass
   with part(f'peg{k}{i}',share='peg'):
    f=Fr((s*703.,PY,z),(0,s,0),(0,0,1))
    if 0:plate('p','peg',np.array([(24*cos(a),24*sin(a)) for a in np.linspace(.5,.5+2*pi,6 if lod<3 else 4)]),156.5,f)
    else:turn('p','peg',[(33.,-.5),(33.,18.5),(24.,19.),(24.,152.),(21.5,155.5),(0,156.5)] if lod<1 else [(33.,-.5),(33.,18.5),(24.,18.5),(24.,156.5),(0,156.5)] if lod<3 else [(24.,-.5),(24.,156.5),(0,156.5)],f,**(dict(n=32,shape=lambda t,r:1.) if lod>2 else dict(n=24)),tol=.9 if lod<1 else 1.4)
  for nm,z,*q in PL:
   if 0:
    with part(f'{nm}{s}',share=nm):R=q[0]*1.03;plate('f','iron',np.array([(R*cos(a),R*sin(a)) for a in np.linspace(0,2*pi,9)]),34.,Fr((s*722.5,PY,z),(0,s,0),(0,0,1)))
   else:disc(nm,s,722.5,z,*q)
  # bolted ends of the cross tubes
  for i,(y,z) in enumerate(((PY,58.),(-665.,2008.))):
   if lod<3:
    with part(f'crosscap{k}{i}',1,share='crosscap'):plate('e','tube',np.asarray(rounded([(-72,-46),(72,-46),(72,46),(-72,46)],[7.]*4,2 if lod<1 else 1),float),8.4,Fr((s*615.4,y,z),(0,-s,0),(0,0,1)),b=1.)
   if lod<3:
    for a in(-60,60):
     for b in(-33,33):bolt(f'bolt{k}{i}{a}{b}',Fr((s*607.,y+a,z+b),(0,-s,0),(0,0,1)).at(0,0,0,(a*7+b*5)%60),af=18.,h=8.,washer=False,kind='bolt',upto=0);bolt(f'nut{k}{i}{a}{b}',Fr((s*715.,y+a,z+b),(0,s,0),(0,0,1)).at(0,0,0,(a*11+b*3)%60),af=18.,h=10.,washer=False,kind='bolt',upto=0)
 E=607.5 if lod<2 else 616.
 with part('crosslow'):along('t','tube',sec(100,100),[(-E,PY,64.),(E,PY,64.)],(0,1,0),tol=.8,dens=.9)
 with part('crosstop'):along('t','tube',sec(100,100),[(-E,-665.,2003.),(E,-665.,2003.)],(0,1,0),tol=.8,dens=.9)
 if lod<3:
  with part('badge',1):plate('b','badge',np.asarray(rounded([(-43,-15),(43,-15),(43,15),(-43,15)],[3.]*4,3 if lod<1 else 1),float),1.6,Fr((714.8,YP,1450.),(0,1,0),(0,0,1)),b=.4)
  if lod<3:
   pass
