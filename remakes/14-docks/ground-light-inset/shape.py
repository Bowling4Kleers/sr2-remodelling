"""Ground light of the prison dock: round light metal casting with a lit glass dome. Millimetres, ground at z 0. Outer sizes are the old model's."""
UP=Fr((0,0,0),(1,0,0),(0,1,0))
BODY=[(108.,4.6),(113.6,4.6),(115.8,7.),(115.8,73.5),(114.6,76.4),(85.,93.6),(82.4,94.6),(80.2,93.8),(78.6,91.),(78.,83.)]
def model():
 global M0
 far=lod>1
 with part('body'):turn('b','cast',BODY if lod<2 else [(108.,0.),(115.8,0.),(115.8,75.5),(82.5,94.6),(76.,80.)],UP,48,tol=(1.2,.75,1.5,1.5)[lod])
 if 1:
  with part('ring'):turn('r','ring',[(78.6,81.2),(77.,83.4),(60.,83.4)],UP,40,tol=(1.2,.5,.9,1.5)[lod])
 if lod<3:
  with part('gasket',2):turn('g','rubber',[(103.,3.),(103.,.0),(114.2,.0),(115.2,2.2),(114.2,4.8),(108.,4.8)] if lod<1 else [(103.,3.),(103.,0.),(114.6,0.),(114.6,4.8),(110.,4.8)],UP,40,tol=2.2)
 with part('cover'):
  R=(104.,106.,109.,109.)[lod];k=(32,16,16,8)[lod];t=np.linspace(0,2*pi,k+1)[:-1];q=np.stack([R*np.cos(t),R*np.sin(t)],1);poly('c','cast',np.column_stack([q[:,0],q[:,1],q[:,0]*0+(1.2 if lod<2 else .4)])[::-1],q[::-1],dens=.45)
 M0='Lens'
 with part('dome'):turn('d','glass',[(64.8,79.),(64.,84.5),(61.,89.4),(55.,94.6),(47.,99.),(37.,102.2),(25.,104.),(12.,104.6),(0,104.7)] if lod<1 else [(64.8,79.),(63.4,87.),(54.,95.4),(37.,102.2),(18.,104.4),(0,104.7)] if lod<2 else [(64.8,78.),(61.5,90.),(37.,102.8),(0,104.7)],UP,40,tol=(1.,.5,.7,.4)[lod],dens=1.3)
 M0='Body'
 if lod<2:
  pass
 if 1:
  for s,k in((-1,'l'),(1,'r')):
   with part('boss'+k,3,share='boss'):turn('b','cast',[(12.6,-14.),(12.6,-1.),(11.6,0.),(0,0.)] if lod<1 else [(12.6,-14.),(12.6,0.),(0,0.)],Fr((s*100.,0,87.6),(s,0,0),(0,s,0)),24,tol=.9,dens=1.1)
   bolt('bolt'+k,Fr((s*100.,0,87.6),(s,0,0),(0,s,0)).at(0,0,0,20+s*9),af=17.,h=6.4,washer=False,kind='bolt',upto=2)
 if 0:
  for s,k in((-1,'l'),(1,'r')):
   with part('boss'+k,share='boss'):t=np.linspace(0,2*pi,6)+.3;plate('b','bolt',np.stack([10.5*np.cos(t),10.5*np.sin(t)],1),20.,Fr((s*100.,0,74.),(1,0,0),(0,1,0)))
 if lod<3:
  for i in range(6):
   a=radians(60*i+30);c,s=cos(a),sin(a)
   with part(f'screw{i}',0,share='screw'):turn('s','bolt',[(4.7,-.5),(4.7,1.6),(3.6,2.9),(0,3.3)],Fr((71.8*c,71.8*s,83.4),(c,s,0),(-s,c,0)),12,tol=(.6,1.2,1.5,1.5)[lod],dens=1.3)
