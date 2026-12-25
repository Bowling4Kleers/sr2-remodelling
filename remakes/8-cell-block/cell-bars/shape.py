"""Fixed barred front of one prison cell with the opening for the sliding door: four flat posts, floor and top bars, header, six flat crossbars, round bars welded where they pass, strike plate for the lock bolt. Millimetres, front toward -y, floor z 0. Every bar sits where the old model has it."""
PIECE=2900
XZ=((639.,669.),(1340.,1370.),(2044.,2074.))
def flat(name,a,b,right,w,h,kind='paint',caps=False,share=None):
 with part(name,share=share):along('b',kind,ring(w,h,2.6 if lod<2 else 0,(2,1,0,0)[lod] or 1),[a,b],right,tol=.01,caps=caps)
def lathe(name,kind,prof,fr,n,shut=False):
 "Turned part whose sides are given per level. shut closes its first end at the far levels."
 if lod and shut:prof=[(0,prof[0][1])]+list(prof)
 turn(name,kind,prof,fr,n=n,tol=.001,shape=lambda t,r:1.)
def bar(name,x,z0,z1,ends=(1,1),share=None):
 "Round bar 23 across with a painted-over weld where it meets steel."
 Y=-1.;hit=[q for q in XZ if z0<q[0]-9 and q[1]+20<z1];W=((6.,11.5),(0.,14.4))
 R=[]
 if lod:R=[(11.5,0),(11.5,z1-z0)]
 else:
  R=[(r,d+5.) for d,r in W[::-1]] if ends[0] else [(11.5,0.)]
  for a,b in hit:R+=[(r,a-z0-d) for d,r in W]+[(r,b-z0+d) for d,r in W[::-1]]
  R+=[(r,z1-z0-5.-d) for d,r in W] if ends[1] else [(11.5,z1-z0)]
 with part(name,share=share):lathe('r','paint',R,Fr((x,Y,z0),(0,-1,0),(1,0,0)),n=(12,16,20,32)[lod])
def strike():
 "Steel plate with a slot where the lock bolt of the door goes in."
 f=Fr((922,2,884),(0,-1,0),(0,0,1))
 with part('strike',2):plate('p','bolt',ring(40,130,6,(4,2,1,1)[lod]),1.5,f,.6,holes=[ring(16,46,5,(3,1,1,1)[lod])] if lod<2 else [],dens=1.6)
 for i,z in enumerate((-48,48)):
  with part(f'sscrew{i}',1,share='sscrew'):lathe('s','bolt',[(5.5,-.3),(4.8,.9),(0,1.5)],Fr((920.5,2,884+z),(0,-1,0),(0,0,1)),n=(12,16,24,40)[lod])
def model():
 for i,(x,s,q) in enumerate(((-2034,-1,'outer'),(2034,1,'outer'),(-436,1,'inner'),(937,-1,'strikepost'))):flat(f'post{i}',(x,0,0),(x,0,2773),(s,0,0),30,88,caps=True,share=q)
 for i,(a,b) in enumerate(((-2019.6,-450.4),(951.4,2019.6))):
  flat(f'foot{i}',(a,0,15),(b,0,15),(0,0,1),30,86.8)
  for k,(u,v) in enumerate(XZ):flat(f'cross{i}{k}',(a,-1,(u+v)/2),(b,-1,(u+v)/2),(0,0,1),30,58)
 for i,(a,b) in enumerate(((-2019.6,-450.4),(-421.6,922.6),(951.4,2019.6))):flat(f'head{i}',(a,0,2758),(b,0,2758),(0,0,-1),30,86.8)
 flat('lintel',(-421.6,0,2297),(922.6,0,2297),(0,0,1),30,86.8)
 for i,x in enumerate((-1897.5,-1677,-1456.5,-1240,-1020,-799.5,-579.5,1170.5,1391,1611.5,1831.5)):bar(f'long{i}',x,25.,2748.,share=f'long{"abc"[i%3]}')
 for i,x in enumerate((-294,-74,142.5,363,583.5,803.5)):bar(f'top{i}',x,2307.,2748.,share=f'top{"ab"[i%2]}')
 strike()
