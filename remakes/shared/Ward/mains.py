"""Mains cord with a moulded NEMA 5-15 plug, for every ward device: exec this file in shape.py, then plug(frame) and cord(name, points).
Sizes in mm from the Volex drawing US15S3 (photo library plug-nema515-drawing): face 21.5 wide, blades 12.7 apart, 6.35 by 1.52, earth pin 4.8 thick and 11.89 from the blades, 21.4 long; body 23, strain relief 12 thick with 1.5 mm slots. Shape after photo ward-cord1."""
def plug(f,mat='rubber',metal='zinc',pre='plug'):
 "f.z points along the blades, f.y towards the earth pin; origin in the middle of the face."
 def face(s,rd):
  A=np.linspace(0,pi,7);b=5.7;P=[(b*cos(a),8+b*sin(a)) for a in A]+[(-7.6,3.8),(-10.75,1.6),(-10.75,-9.5),(-9.6,-10.7),(9.6,-10.7),(10.75,-9.5),(10.75,1.6),(7.6,3.8)];P=np.array(P);r=np.hypot(P[:,0],P[:,1]-0);t=np.arctan2(P[:,1],P[:,0]);C=np.stack([rd*np.cos(t),rd*np.sin(t)],1)
  P=P*(1-s)+C*s;P=P if lod<1 else P[[0,3,6,8,9,12,13]] if lod<2 else P[[0,3,6,9,12]];return np.vstack([P,P[:1]])
 with part(pre+'_body',3):
  if lod<2:R=[(face(.05,9),0),(face(0,9),-.7),(face(0,9),-15.5),(face(.35,7),-19),(face(.85,6.4),-22.5),(face(1,6.),-25)]
  elif lod<3:R=[(face(0,9),0),(face(0,9),-16),(face(1,6.),-25)]
  else:R=[(face(0,9),0),(face(0,9),-16),(face(.9,4.6),-41)] # reaches the cord, the ribbed sleeve is gone at this level
  loops('b',mat,R,f,tol=.02,corners=False,dens=1.2);L=R[0][0];flat('face',mat,f,L[:-1],0,dens=1.2)
 with part(pre+'_relief',2):
  Q=[(6.,-24.6)]
  for i in range(4):
   z=-26.6-2.9*i;q=6.1-.42*i;Q+=[(q,z),(q-1.7,z-.15),(q-1.8,z-1.3),(q-.2,z-1.45)]
  Q+=[(4.5,-39.2),(3.4,-39.8)];turn('r',mat,Q[::-1] if lod<1 else [(3.4,-39.8),(4.5,-39.2),(6.,-24.6)],f,16,tol=(1.,1.2,1.2,1.)[lod])
 for i,x in enumerate((-6.35,6.35)):
  with part(f'{pre}_blade{i}',3):
   g=Fr(f(x-.76,-3.89,8.6),f.y,f.z);L=[(-3.17,-9),(3.17,-9),(3.17,6.2),(1.9,7.8),(-1.9,7.8),(-3.17,6.2),(-3.17,-9)] if lod<3 else [(-3.17,-9),(3.17,-9),(3.17,7.6),(-3.17,7.6),(-3.17,-9)];plate('b',metal,L[::1] if np.cross(g.x,g.y)@g.z>0 else L[::-1],1.52,g,.25,[circle(1.6,0,3.1,10)[::-1]] if lod<1 else (),tol=.3,dens=1.6)
 with part(pre+'_earth',3):turn('e',metal,[(2.4,-.4),(2.4,18.),(1.7,20.),(.7,21.3),(0,21.4)],f.at(0,8,0),12,tol=(.6,.6,.6,1.2)[lod],dens=1.4)
def cord(name,pts,r=3.6,mat='rubber',sides=7):
 if lod>2:r*=1.28 # a four-sided tube of the same radius looks too thin
 "Round cord through the points in a smooth bow."
 P=np.array(pts,float);E=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);Q=[]
 for i in range(1,len(P)): # Catmull-Rom with even spacing in each stretch
  p,q,u,w=E[i-1:i+3];n=max(2,int(np.linalg.norm(u-q)/5));d1=np.linalg.norm(q-p);d2=np.linalg.norm(u-q);d3=np.linalg.norm(w-u);m1=d2*((q-p)/d1*d2+(u-q)/d2*d1)/(d1+d2);m2=d2*((u-q)/d2*d3+(w-u)/d3*d2)/(d2+d3)
  for t in np.arange(n)/n:Q.append(q*(2*t**3-3*t**2+1)+m1*(t**3-2*t**2+t)+u*(3*t**2-2*t**3)+m2*(t**3-t**2))
 Q=np.array(Q+[P[-1]])
 with part(name,3):along('c',mat,ring(r*2,r*2,r-.01,3),Q,(0,0,1),caps=True,tol=(.6,1.,.9,.7)[lod],least=(2,5))
