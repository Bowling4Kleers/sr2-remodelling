"""Alarm keypad on a thin plastic wire trunking. Millimetres, front toward -y, floor z 0. Outline, key block, small key row, window and the six slots are measured on the old model and its picture."""
PIECE=700
CUT=lambda n:tuple(k*(n+1)+e for k in range(4) for e in((0,n) if n else (0,)) if k*(n+1)+e)
DIG=[(str(i+1),52.+25*(i%3),1402.-20.4*(i//3),17.,11.) for i in range(9)]+[('0',52.,1340.8,17.,11.),('com',89.5,1340.8,42.,11.)]
MEN=[(n,47.2+18.9*i,1303.,14.5,9.6) for i,n in enumerate(('esc','prev','next','ent'))]
SLOTS=[(1359.,90.),(1345.8,112.),(1332.6,131.),(1319.4,131.),(1306.2,112.),(1293.,90.)]
def loop(cx,cz,w,h,r,y,n=2):q=ring(w,h,r if r>.05 else 0,n);return np.stack([cx+q[:,0],q[:,0]*0+y,cz+q[:,1]],1)
def pit(name,cx,cz,w,h,r,y,d,floor,n=2,dens=1.):
 "Sunk place in the front: its walls and its floor. Gives back the edge as a hole for the front."
 if lod>1:r=0
 if d:
  _,c=sheet(name+'w','case',np.array([loop(cx,cz,w,h,r,y,n),loop(cx,cz,w,h,r,y+d,n)]),tol=.01,grain='u');b=loop(cx,cz,w,h,r,y+d,n)[c[:-1]]
 else:b=loop(cx,cz,w,h,r,y,n)[:-1];c=np.arange(len(b)+1)
 poly(name+'f',floor,b,b[:,[0,2]],dens=dens);q=loop(cx,cz,w,h,r,y,n)[c[:-1]];return q,q[:,[0,2]]
def case():
 box=lambda i,r,y:loop(0,1353.,263-2*i,184-2*i,r if lod<2 else 0,y,(4,2,1,1)[lod])
 if lod==1:
  b0=box;q=b0(0,6,0);LS=int(np.argmax((np.abs(q[:-1,0]-q[1:,0])<.01)&(q[:-1,0]<0)&(np.abs(q[:-1,2]-q[1:,2])>50)));box=lambda i,r,y:np.insert(b0(i,r,y),LS+1,b0(i,r,y)[LS:LS+2].mean(0)*A(1,1,0)+A(0,0,1316.),0) # one more point on the long left edge
 R=[(3,3,16.),(3,3,7.6),(0,6,7.6),(0,6,-12.4),(.9,5.1,-14.9),(3.2,2.8,-16.)] if lod<1 else [(3,3,16.),(3,3,7.6),(0,6,7.6),(0,6,-13.),(2.2,3.8,-16.)] if lod<2 else [(0,0,16.),(0,0,-16.)] if lod<3 else [(0,0,16.),(0,0,-14.6)]
 with part('case'):
  P=np.array([box(*k) for k in R]);_,c=sheet('side','case',P,tol=.01,rows=range(len(R)),grain='u',dens=.8,split=CUT(4) if lod<1 else tuple(k+(k>LS) for k in CUT(2))+(LS+1,) if lod<2 else ())
  if lod<3:P2=np.array([P[-1]]+[box(*k) for k in((9,1.6,-16.),(10.6,1.4,-14.6))]);sheet('rim','case',P2,tol=.01,rows=range(3),split=(LS+1,) if lod==1 else (),flat=P2[...,[0,2]],dens=.9)
  else:P2=P
  q=P2[-1][c[:-1]]
  H=[pit('kp',76,1376,80,86,3.5,-14.6,1.9,'panel',dens=2.),pit('mp',76,1306.5,80,24,3.5,-14.6,1.9,'panel',dens=2.),pit('win',-43,1402.5,146,32,3,-14.6,1.4,'window',dens=2.)]
  H+=[pit(f'slot{i}',-48,z,w,3.4,1.65 if lod<1 else 0,-14.6,4.,'dark',2 if lod<1 else 1) for i,(z,w) in list(enumerate(SLOTS if lod<3 else ()))[::-1]]
  poly('front','case',q,q[:,[0,2]],H,dens=1.5);q=P[0][c[:-1]][::-1];poly('back','case',q,np.stack([-q[:,0],q[:,2]],1),dens=.6)
def keys():
 for n,x,z,w,h in DIG+MEN:
  with part('key_'+n,face=(0,-1,0)):
   R=[(0,-12.4),(.25,-15.),(.9,-15.7)] if lod<1 else [(0,-12.4),(.5,-15.7)] if lod<2 else [(.5,-14.4)]
   P=np.array([loop(x,z,w-2*i,h-2*i,max(1.8-i,.6) if lod<2 else 0,y,3 if lod<1 else 1) for i,y in R]);q=P[-1][:-1]
   if len(R)>1:_,c=sheet('s','key',P,tol=.01,rows=range(len(R)),grain='u',split=CUT(3 if lod<1 else 1));q=P[-1][c[:-1]]
   poly('t','key',q,q[:,[0,2]],dens=2.4)
def post():
 r=(2.6,2.6,0,0)[lod];sec=ring(24.6,22.,r,(3,1,1,1)[lod])
 with part('post'):
  for n,a,b in(('a',3.,633.),('b',633.,1264.)) if lod<3 else (('a',3.,1264.),):along(n,'tube',sec,[(0,5.,a),(0,5.,b)],(1,0,0),tol=.05,caps=False)
 with part('foot'):plate('p','tube',ring(82,32,4,3) if lod<1 else ring(82,32,4,1) if lod<2 else ring(82,32,0),5.,Fr((0,0,0),(1,0,0),(0,1,0)),1.)
 for i,x in enumerate((-29.,29.)):
  with part(f'fix{i}',2,share='fix'):turn('d','zinc',[(5.6,-.5),(5.4,1.4),(3.6,3.),(0,3.6)] if lod<1 else [(5.6,-.5),(3.8,3),(0,3.4)] if lod<2 else [(5.6,-.5),(0,3.4)],Fr((x,0,5),(1,0,0),(0,1,0)),n=14 if lod<1 else 8,tol=(.5,1,2,3)[lod],least=(3,2))
def model():case();keys();post()
