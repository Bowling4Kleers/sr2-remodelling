"""Barred door of a prison cell: flat steel frame, four flat crossbars, round bars welded where they pass, open food slot, lock box with a keyhole that goes right through. Millimetres, front toward -y, floor z 0. Every bar, crossbar and the lock box sits where the old model has it."""
PIECE=2400
XZ=((333.,363.),(1025.,1055.),(1225.,1255.),(1730.,1760.))
def flat(name,a,b,right,w,h,kind='paint',caps=False,share=None):
 with part(name,share=share):along('b',kind,ring(w,h,2.6 if lod<2 else 0,(2,1,0,0)[lod] or 1),[a,b],right,tol=.01,caps=caps)
def lathe(name,kind,prof,fr,n,shut=False):
 "Turned part whose sides are given per level. shut closes its first end at the far levels."
 if lod and shut:prof=[(0,prof[0][1])]+list(prof)
 turn(name,kind,prof,fr,n=n,tol=.001,shape=lambda t,r:1.)
def bar(name,x,z0,z1,ends=(1,1),share=None):
 "Round bar 23 across with a painted-over weld where it meets steel."
 Y=-10.5;hit=[q for q in XZ if z0<q[0]-20 and q[1]+20<z1];W=((7.,11.5),(2.6,12.6),(0.,14.4)) if lod<1 else ((6.,11.5),(0.,15.))
 R=[]
 if lod>1:R=[(11.5,0),(11.5,z1-z0)]
 else:
  R=[(r,d+5.) for d,r in W[::-1]] if ends[0] else [(11.5,0.)]
  for a,b in hit:R+=[(r,a-z0-d) for d,r in W]+[(r,b-z0+d) for d,r in W[::-1]]
  R+=[(r,z1-z0-5.-d) for d,r in W] if ends[1] else [(11.5,z1-z0)]
 with part(name,share=share):lathe('r','paint',R,Fr((x,Y,z0),(0,-1,0),(1,0,0)),n=(12,16,24,32)[lod])
def keyhole():
 k=(9,4)[min(lod,1)];t=np.radians(np.linspace(-62,242,k+3));c=np.stack([9*np.cos(t),9*np.sin(t)],1);q=np.vstack([c,[(-8.2,-27),(8.2,-27)]]);return np.vstack([q,q[:1]])
def lock():
 f=Fr((492,8,884),(1,0,0),(0,0,1));g=Fr((492,-23.2,884),(1,0,0),(0,0,1));o=A(44,-34);H=[keyhole()+o] if lod<2 else []
 n=(4,2,1,1)[lod]
 with part('box'):plate('p','lock',ring(294,284,9,n),32,f,2.,holes=H,dens=1.)
 with part('cover'):plate('p','lock',ring(276,264,13,n) if lod<3 else ring(276,264,0),4.8,g,1.6,holes=H,dens=1.3)
 for i,(sx,sy) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))):
  with part(f'bolt{i}',2,share='bolt'):lathe('b','bolt',[(9,-.6),(9,1.4),(7.4,4.4),(4,6),(0,6.4)] if lod<1 else [(9,-.6),(7,4.6),(0,6)] if lod<2 else [(9,-.6),(0,5)],Fr((492+sx*121,-28,884+sy*114),(1,0,0),(0,0,1)),n=(14,18,24,40)[lod])
  with part(f'back{i}',2,share='bolt'):lathe('b','bolt',[(9,-.6),(9,1.4),(7.4,4.4),(4,6),(0,6.4)] if lod<1 else [(9,-.6),(7,4.6),(0,6)] if lod<2 else [(9,-.6),(0,5)],Fr((492+sx*121,8,884+sy*114),(-1,0,0),(0,0,1)),n=(14,18,24,40)[lod])
 with part('collar',2):
  L=ring(34,62,15,(5,2,1,1)[lod]);plate('p','lock',L,2.6,Fr((536,-27.6,843),(1,0,0),(0,0,1)),.8,holes=[keyhole()+A(0,7)] if lod<2 else [])
def model():
 for i,s in enumerate((-1,1)):flat(f'post{i}',(s*654.3,0,0),(s*654.3,0,2280),(s,0,0),31.4,62,caps=True)
 flat('foot',(-640,0,16),(640,0,16),(0,0,1),32,62);flat('head',(-640,0,2264),(640,0,2264),(0,0,-1),32,62)
 for i,(a,b) in enumerate(XZ):flat(f'cross{i}',(-640,-.5,(a+b)/2),(640,-.5,(a+b)/2),(0,0,1),30,57)
 for i,x in enumerate((-544.,333.5)):bar(f'long{i}',x,27.,2253.,share='long')
 for i,x in enumerate((-323.5,-107.,113.5)):bar(f'low{i}',x,27.,1030.,share='low');bar(f'up{i}',x,1250.,2253.,share='up')
 bar('lockbelow',553.5,27.,746.,(1,0));bar('lockabove',553.5,1050.,2253.)
 lock()
