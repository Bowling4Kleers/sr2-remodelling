"""Tall open bookcase with a waved top rail and a waved ledge below. Millimetres, floor at z 0. Written in its own straight frame (open front toward +y, empty recess behind the back boards) and turned at the end, because the game stores it turned by 28.25 degrees.
Every size is the old model's: sides, four boards, back 196 mm in front of the rear edge, plinth, ends of the top rail. New: the wave is a smooth curve through the old points, real board edges, turned half columns with rings, the plinth is a frame with glue blocks."""
PIECE=3000
T_=np.radians(28.25);CT,ST=cos(T_),sin(T_)
def turned(P):P=np.asarray(P,float);return np.stack([P[...,0]*CT+P[...,1]*ST,P[...,1]*CT-P[...,0]*ST,P[...,2]],-1)
XI,XO,YB,YF=867.,919.,-357.,277. # inner and outer side of the side boards, rear and front edge
YP=-161. # front of the back boards
def at(L,z):L=np.asarray(L,float);return turned(np.stack([L[:,0],L[:,1],L[:,0]*0+z],1))
def rect(x0,x1,y0,y1,r=0.):
 q=ring(x1-x0,y1-y0,r,3) if r and lod<1 else ring(x1-x0,y1-y0,.001,1) if lod>1 or not r else ring(x1-x0,y1-y0,r,1);return q+A((x0+x1)/2,(y0+y1)/2)
def board(name,kind,L,z0,z1,b=2.,low=1.,top=1.,dens=1.,faces='lt',lowkind=None):
 "Flat board lying between z0 and z1 with softened edges."
 L=np.asarray(L,float);b=b if lod<1 else 0;I=inset(L,b) if b else L;R=[(I,z0),(L,z0+b),(L,z1-b),(I,z1)] if b else [(L,z0),(L,z1)]
 _,c=sheet(name+'_e',kind,np.array([at(q,z) for q,z in R]),M0,1.,'u',dens,(len(R),4),even=True);q=I[c[:-1]]
 if 'l' in faces:poly(name+'_l',lowkind or kind,at(q,z0)[::-1],q[::-1]*A(-1,1),dens=low)
 if 't' in faces:poly(name+'_t',kind,at(q,z1),q,dens=top)
def wave(n=(12,6,3,2)):
 "Front line from the left end of the bulge to its right end: a smooth curve through the old model's points."
 K=[(-613.,0.,0.),(-331.,51.,.118),(0.,80.,0.),(331.,51.,-.118),(613.,0.,0.)];o=[]
 for (a,p,m),(b,q,k) in zip(K,K[1:]):
  h=b-a
  for t in np.linspace(0,1,13)[:-1]:o.append((a+h*t,YF+(2*t**3-3*t*t+1)*p+(t**3-2*t*t+t)*h*m+(3*t*t-2*t**3)*q+(t**3-t*t)*h*k))
 return o+[(613.,YF)]
def waved(y0):return np.array([(-XI,YF)]+[(-XI,y0),(XI,y0),(XI,YF)]+wave()[::-1]+[(-XI,YF)])
def sides():
 for i,s in enumerate((-1,1)):
  with part(f'side{i}'):board('b','side',rect(*sorted((s*XI,s*XO)),YB,YF-1.,5.),97.,1902.,1.5,.4,.3)
def top():
 with part('top'):board('b','top',rect(-920.,920.,YB,YF,4.),1902.,1947.,4.,.6,1.)
def rail():
 with part('rail'):board('b','rail',waved(YP-1.),1798.,1902.,2.5,.6,.45)
 for i,s in enumerate((-1,1)):
  with part(f'cap{i}',share='cap'):
   n=(16,8,5,4)[lod];e=lambda k:np.array([(s*856.+(54.-k)*cos(a),YF-2.+(41.5-k)*sin(a)) for a in np.linspace(0,pi,n+1)]);R=[(0.,1797.),(0.,1804.),(3.,1806.5),(3.,1894.),(0.,1896.5),(0.,1901.9)] if lod<1 else [(0.,1797.),(0.,1901.9)]
   sheet('w','cap',np.array([at(e(k),z) for k,z in R]),tol=.001,rows=range(len(R)),cols=range(n+1),grain='u',even=True,dens=1.2)
   for j,z in(('l',1797.),('t',1901.9)):q=e(0.);q=q if j=='t' else q[::-1];poly(j,'cap',at(q,z),q*A(1 if j=='t' else -1,1),dens=.8)
def bottom():
 with part('ledge'):board('b','rail',waved(YP-1.),213.,253.,3.,.6,1.)
 with part('apron'):board('b','rail',rect(-XI,XI,YP-1.,YF-1.),97.,213.5,1.5,.65,.6,faces='l',lowkind='raw')
 with part('cove'):
  S=np.array([(YP-.5,252.5),(-119.,252.5),(YP-.5,287.)]);P=np.array([[(x,y,z) for y,z in S[[1,2]]] for x in(-XI,XI)]);sheet('f','inner',turned(P),tol=.001,rows=(0,1),cols=(0,1))
  q=np.array([[(x,y,z) for y,z in S[[2,0,1]]] for x in(-XI,XI)]);sheet('b','inner',turned(q),tol=.001,rows=(0,1),cols=(0,1,2),dens=.6)
  for j,x in enumerate((-XI,XI)):poly(f'e{j}','inner',turned(np.column_stack([S[:,0]*0+x,S])),S,dens=.6)
def shelves():
 for i,z in enumerate((555.,960.,1369.)):
  with part(f'shelf{i}',share='shelf'):board('b','shelf',rect(-XI-.5,XI+.5,YP-.5,216.),z,z+21,2.2,.6,.9)
def back():
 with part('back'):
  q=lambda y:turned(np.array([(-XI-.5,y,96.8),(XI+.5,y,96.8),(XI+.5,y,1902.2),(-XI-.5,y,1902.2)],float));u=np.array([(-XI-.5,96.8),(XI+.5,96.8),(XI+.5,1902.2),(-XI-.5,1902.2)])
  f=lambda n,k,y,s,d:poly(n,k,q(y) if s<0 else q(y)[::-1],u if s<0 else u[::-1]*A(-1,1),dens=d)
  f('f','inner',YP,1,.8);f('r','raw',YP-9.,-1,.75)
  L=np.vstack([u,u[:1]]);sheet('e','raw',turned(np.array([np.column_stack([L[:,0],L[:,0]*0+y,L[:,1]]) for y in(YP-9.,YP)])),tol=.001,rows=(0,1),cols=range(5),grain='u',even=True,dens=.6)
def plinth():
 O,Y,t=890.,248.,24.
 with part('plinth'): # three boards, mitred at the front corners
  for n,q in(('f',[(O,Y),(-O,Y),(-O+t,Y-t),(O-t,Y-t)]),('r',[(O,YB),(O,Y),(O-t,Y-t),(O-t,YB)]),('l',[(-O,Y),(-O,YB),(-O+t,YB),(-O+t,Y-t)])):board(n,'plinth',np.array(q+q[:1]),0.,97.2,0,.6,.6)
 for i,s in enumerate((-1,1)):
  with part(f'block{i}'):q=np.array([(s*(O-t+.5),Y-t+.5),(s*(O-t-46.),Y-t+.5),(s*(O-t+.5),Y-t-46.)]);q=q if s<0 else q[::-1];q=q if np.cross(np.append(q[1]-q[0],0),np.append(q[2]-q[1],0))[2]>0 else q[::-1];board('b','raw',np.vstack([q,q[:1]]),14.,97.1,0,.6,.6)
def model():sides();top();rail();bottom();shelves();back();plinth()
