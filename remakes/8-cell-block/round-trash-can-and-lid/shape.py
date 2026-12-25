"""Galvanized garbage can of the prison with the lid on and a black bag inside. Millimetres, ground at z 0. Heights are the old model's; it is round where the old one has ten corners."""
UP=Fr((0,0,0),(1,0,0),(0,1,0))
def rad(z):return float(np.interp(z,[0,30,600,960],[299.,299.5,311.,329.]))
def disc(nm,kind,r,z,up=1,dens=.6):
 "Flat round end with as many sides as the turned parts have at this level."
 t=np.linspace(0,2*pi,(64,32,16,16)[lod]+1)[:-1];q=np.stack([r*np.cos(t),r*np.sin(t)],1)[::up];poly(nm,kind,np.column_stack([q,q[:,0]*0+z]),q,dens=dens)
PIECE=1100
def model():
 far=lod>1
 T=lambda nm,kind,q,**k:turn(nm,kind,q,UP,64,tol=k.pop('tol',1.1),**k)
 # can: foot band, tapered side with two beads, rim rolled round a wire
 if 1:
  bd=[(rad(z)+d,z) for c in(66.,96.) for z,d in((c-7,0),(c-3,3.2),(c+3,3.2),(c+7,0))] if lod<1 else []
  with part('body'):T('b','zinc',[(rad(31),31.)]+bd+[(rad(z),z) for z in(330.,600.,946.)],dens=1.)
  with part('band'):T('f','zinc',[(292.,17.),(293.,1.),(296.,0.),(301.,.0),(303.,2.),(303.,28.),(301.,31.5),(298.,32.5)] if lod<1 else [(293.,17.),(293.,0.),(303.,0.),(303.,31.),(298.,32.5)])
  with part('rim',2):T('r','zinc',[(rad(946)-3,934.)]+[(330.2+5.4*cos(radians(q)),954.4+5.4*sin(radians(q))) for q in range(-60,196,17)]+[(323.,925.)] if lod<1 else [(rad(946)-3,934.),(335.,951.),(331.,960.),(325.,955.),(323.,925.)],tol=.5 if lod<1 else 1.1)
  with part('floor',face=(0,0,-1)):disc('b','zinc',293.6,16.,-1,.5)
  with part('bagin',1):T('p','bag',[(324.6,931.),(310.,948.),(285.,966.),(200.,984.),(90.,1000.)] if lod<1 else [(324.6,931.),(285.,966.),(90.,1000.)],dens=.5);disc('q','bag',90.,1000.)
 else:
  with part('body'):T('b','zinc',[(301.,0.),(311.,600.),(331.,958.)])
  with part('floor',face=(0,0,-1)):disc('b','zinc',301.,.4,-1,.5)
 # the bag folded out over the rim, with a wavy edge
 N=128 if lod<1 else 64;th=np.linspace(0,2*pi,N+1)[::(1,2,2,4)[lod]];wv=lambda t:10*sin(3*t+.6)+6*sin(7*t+1.9);lie=lambda t:1.6*sin(9*t+1.3*sin(2*t))
 rows=[(lambda t:331.,lambda t:961.4),(lambda t:334.4,lambda t:960.3),(lambda t:336.7,lambda t:956.5),(lambda t:337.2,lambda t:944.),(lambda t:336.6+lie(t),lambda t:908.+.4*wv(t)),(lambda t:rad(866)+5.6+1.5*lie(t),lambda t:866.+wv(t))]
 if lod>0:rows=[rows[i] for i in((0,2,4,5),(2,4,5),(2,4,5))[lod-1]]
 if lod<2:rows.append((lambda t:rad(870)-2.5,lambda t:868.+wv(t)))
 if lod>1:rows[-1]=(lambda t:rad(866)-2.5,rows[-1][1])
 k=1.
 with part('bag'):sheet('o','bag',np.array([[(r(t)*k*cos(t),r(t)*k*sin(t),z(t)) for t in th] for r,z in rows])[::-1],tol=.01,dens=1.1,even=True)
 # lid: rolled edge, skirt over the rim, slope, cone with four pressed rings
 rg=[]
 for c in(236.,190.,146.,102.):
  z=float(np.interp(c,[60,268],[1061.5,1031.]));rg+=[(c+11,z-1.6),(c+4,z+3.4),(c-4,z+4.6),(c-11,z+1.6)]
 if lod<3:
  with part('lid'):T('e','lid',[(335.6,955.),(338.,948.5),(341.,946.),(344.5,947.5),(345.,951.5),(341.5,956.)])
 with part('lid2',share='lid'):T('k','lid',[(341.5,956.),(341.,979.),(339.,985.5)] if lod<1 else [(343.,947.),(340.,985.5)])
 with part('lid3',share='lid'):
  T('t','lid',[(339.,985.5),(333.,989.5),(272.,1028.5),(262.,1032.)]+rg+[(82.,1063.5)] if lod<1 else [(340.,985.5),(268.,1031.),(82.,1063.5)]);disc('c','lid',82.,1063.5)
 if lod<3:
  with part('lidin'):T('i','inside',[(60.,1058.),(268.,1027.),(330.,987.5),(336.5,983.),(338.3,951.)],dens=.45);disc('j','inside',60.,1058.,-1)
 if lod>0:
  with part('lidrim',share='lidin'):T('i','inside',[(300. if lod>1 else 326.,947.),(343.,947.)],dens=.45)
 # strap handle of the lid, along y as before
 path=[(-4.,y,z) for y,z in((-75,1064.5),(-56,1065.5),(-50,1068.),(-33,1096.),(-26,1099.6),(-14,1100.6),(14,1100.6),(26,1099.6),(33,1096.),(50,1068.),(56,1065.5),(75,1064.5))]
 sec=[(-13,-1.5),(13,-1.5),(13,1.5),(-13,1.5)]
 with part('grip'):along('s','zinc',square(sec) if lod>1 else np.asarray(rounded(sec,[1.3]*4,2 if lod<1 else 1),float),path if lod<2 else [path[i] for i in(0,2,4,7,9,11)] if lod<3 else [path[i] for i in(1,4,7,10)],(1,0,0),tol=.6 if lod<2 else .1,dens=1.3)
 if lod<3:
  for s in(-1,1):
   with part(f'rivet{s}',0,share='rivet'):turn('v','rust',[(4.8,-.6),(4.4,1.1),(2.8,2.2),(0,2.6)],Fr((-4.,s*66.,1066.6),(1,0,0),(0,1,0)),12,tol=.8,dens=1.4)
 # two drop handles of wire in riveted ears, left and right
 for s,k in((-1,'l'),(1,'r')):
  R=rad(775)
  def on(u,z,o):a=u/R;r=rad(z)+o;return (s*r*cos(a),r*sin(a),z)
  if 1:
   pts=rounded([(-56,772),(56,772),(56,694),(-56,694)],[13.]*4,(5,2,1)[lod]) if lod<3 else square([(-56,772),(56,772),(56,694),(-56,694)]);c=np.array([on(u,z,5.5+3.*(772-z)/78) for u,z in pts]);c=np.vstack([c[-1:]*0+(c[0]+c[-1])/2,c[1:-1] if np.allclose(c[0],c[-1]) else c,(c[0]+c[-1])/2]) if 0 else np.asarray(c)
   if not np.allclose(c[0],c[-1]):c=np.vstack([c,c[:1]])
   with part('wire'+k,share='wire'):along('w','wire',ring(7.,7.,3.49,(2,1)[lod]) if lod<2 else ring(7.,7.,0),c,(s,0,0),caps=False,tol=.7 if lod<2 else .1,dens=1.2)
  if 1:
   f=Fr((s*(R-2.2),0,772.),(0,s,0),(0,0,1))
   with part('ear'+k,share='ear'):plate('e','zinc',rounded([(-33,-15),(33,-15),(33,15),(-33,15)],[6.]*4,3 if lod<1 else 1),12.4,f,b=3.4)
   if lod<3:
    with part('flange'+k,share='earflange'):plate('e','zinc',rounded([(-49,-13),(49,-13),(49,13),(-49,13)],[6.]*4,3),3.4,f,b=.8)
    for g in(-1,1):
     with part(f'erivet{k}{g}',0,share='erivet'):turn('v','rust',[(4.6,-.6),(4.2,1.),(2.6,2.),(0,2.4)],f.at(g*41,0,3.4),12,tol=.8,dens=1.4)
