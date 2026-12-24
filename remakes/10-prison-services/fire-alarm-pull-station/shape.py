"""Fire alarm pull station with T handle. Millimetres, front toward -y, wall at y 27. Outer sizes are the old model's."""
CX,CZ,FX,FZ=0.,119.5,1.5,90.5
def loop(cx,cz,w,h,i,r,y):
 "Rounded outline as a row of points; every one has the same count."
 q=ring(w-2*i,h-2*i,r,5);return np.stack([cx+q[:,0],q[:,0]*0+y,cz+q[:,1]],1)
def box(i,r,y):return loop(CX,CZ,196.,239.,i,r,y)
def fra(i,r,y):return loop(FX,FZ,151.,139.,i,r,y)
def flat(name,kind,q,c,dens=1.):q=q[c[:-1]];poly(name,kind,q,q[:,[0,2]],dens=dens)
CO=lambda:dict(cols=(0,5,6,11,12,17,18,23,25)) if lod>1 else {} # both ends of each corner, so that neighbours share their points
def model():
 with part('housing'):
  a=[(9*(1-cos(t)),9*sin(t)) for t in np.linspace(0,pi/2,5)];rows=[(0,9,27.)]+([(.6,9,3.),(1.8,8,2.6),(1.8,8,1.4),(.8,9,1.)] if lod<3 else [])+[(2+i,max(9-.4*i,5),-12-y) for i,y in a]
  globals()['PIECE']=1300 # the side in one piece, so that its corners are the corners of the face
  P=np.array([box(*k) for k in rows]);r,c=sheet('side','red',P,grain='u',tol=.8,even=True,**CO(),**(dict(rows=(0,1,2,3,4,5,7,9)) if lod==2 else {}));back=P[0][c[:-1]][::-1];globals()['PIECE']=430
  P=np.array([box(11,5.4,-21.),fra(0,9,-21.),fra(4.,8,-25.8),fra(6.,7.5,-27.),fra(12.5,6.5,-27.),fra(14.5,6,-26.)]);r,c=sheet('face','red',P,tol=.8,**CO(),flat=P[...,[0,2]],dens=1.25)
  P=np.array([fra(14.5,6,-26.),fra(15.5,6,-24.),fra(18.,5.5,-4.),fra(19.,5,-1.8),fra(21.,4,-1.)]);r,c=sheet('tray','red',P,grain='u',tol=.8,even=True,**CO());flat('floor','red',P[-1],c)
  q=back;poly('back','red',q,np.stack([-q[:,0],q[:,2]],1),dens=.35)
 with part('step',face=(0,-1,0)):
  y=[(-1.,88.),(-9.5,86.),(-11.5,85.),(-12.,83.),(-12.,35.)];sheet('s','red',np.array([[(x,a,b) for x in(FX-58,FX+58)] for a,b in y]),grain='u',tol=.8)
 with part('handle'):
  T=rounded([(-50,94),(-13,94),(-13,40.5),(15,40.5),(15,94),(51,94),(51,120),(-50,120)],[3,2,2.5,2.5,2,3,3,3],3);plate('t','white',T,9.,Fr((0,-16,0),(1,0,0),(0,0,1)),b=1.4,tol=.8,dens=1.4)
 with part('lever',3):
  L=ring(20,8,1,1)[:-1];L=np.vstack([L,L[:1]])+A(1,46);plate('l','dark',L,5.,Fr((0,-11.5,0),(1,0,0),(0,0,1)),b=0)
 with part('lock',3):turn('k','chrome',[(15,-.5),(15,4.6),(14.2,5.7),(13.,6.),(10.9,6.),(9.4,5.),(0,5.)] if lod==0 else [(15,-.5),(14.2,5.8),(0,5.8)],Fr((0,-21,176),(1,0,0),(0,0,1)),n=32,dens=1.6)
 for i,x in enumerate((-83.,83.)):
  with part(f'screw{i}',2,share='screw'):turn('s','screw',[(3.6,-.5),(3.6,.9),(2.8,2.),(0,2.4)],Fr((x,-21,15.5),(1,0,0),(0,0,1)),n=12,dens=1.6)
