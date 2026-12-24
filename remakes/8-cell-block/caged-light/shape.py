"""Caged bulb light for a ceiling. Millimetres, bottom hoop at z 0, ceiling at z 234. Heights and radii are the old model's; the guard is built like Hubbell's welded wire guard."""
DOWN=Fr((0,0,234),(1,0,0),(0,-1,0)) # its third direction points down from the ceiling
def lay(name,kind,P,rows,cols,dens=1.):
 "Grid of points; keeps the given rows and columns."
 u=np.concatenate([[0],np.linalg.norm(np.diff(P,axis=1),axis=2).mean(0).cumsum()]);v=np.concatenate([[0],np.linalg.norm(np.diff(P,axis=0),axis=2).mean(1).cumsum()]);uv=np.stack(np.meshgrid(u,v),-1);r,c=list(rows),list(cols);i=np.ix_(r,c);w=len(c)
 key=island(name,u[-1],v[-1],kind,'v',dens,M0);add(P[i].reshape(-1,3),[(a*w+b,a*w+b+1,a*w+w+b+1,a*w+w+b) for a in range(len(r)-1) for b in range(w-1)],uv[i].reshape(-1,2),key)
SIDES=((0,1,2,3,4,5,6,7,8),(0,1,2,3,4,5,6,7,8),(0,3,5,8),(0,3,5,8))
def wire(name,path,out,rad,rows):
 "Round wire along a path; out is the direction its seam faces, one per point."
 path=np.asarray(path,float);t=np.gradient(path,axis=0);t/=np.linalg.norm(t,axis=1,keepdims=True);o=np.asarray(out,float);o=o-t*(o*t).sum(1,keepdims=True);o/=np.linalg.norm(o,axis=1,keepdims=True);s=np.cross(t,o);a=np.linspace(0,2*pi,9)
 k=(1,1.05,1.2,1.3)[lod];P=path[:,None]+rad*k*(np.cos(a)[None,:,None]*o[:,None]+np.sin(a)[None,:,None]*s[:,None]);lay(name,'wire',P,rows,SIDES[lod],1.3)
def hoops():
 for nm,R,z,rad in(('top',98.,190.,2.5),('mid',85.2,80.,2.5),('low',48.4,3.1,3.)):
  for k in range(8):
   a=np.radians(45*k+np.linspace(0,45,13));o=np.stack([np.cos(a),np.sin(a),a*0],1)
   with part(f'{nm}{k}',share=nm):
    # exact ends, so neighbouring arcs meet without a gap
    c=(1,1.05,1.2,1.3)[lod];b=np.linspace(0,2*pi,9);P=np.array([[(( R-rad*c*np.cos(t))*np.cos(q),(R-rad*c*np.cos(t))*np.sin(q),z+rad*c*np.sin(t)) for t in b] for q in a])
    lay('h','wire',P,(range(0,13,3),(0,3,6,9,12),(0,3,6,9,12),(0,6,12))[lod],SIDES[lod],1.3)
def ribs():
 k0=np.array([(102.4,193.4),(102.2,187.),(90.6,89.)]);q0,q1,q2=np.array([(90.6,89.),(89.4,79.5),(85.4,70.5)]);t=np.linspace(0,1,7)[1:,None];bend=(1-t)**2*q0+2*t*(1-t)*q1+t*t*q2
 Q=np.vstack([k0,bend,[(56.,6.8),(53.,.9)]])
 rows=((0,2,4,6,8,9,10),(0,2,4,6,8,9,10),(0,2,5,8,10),(0,5,10))[lod]
 for k in range(8):
  a=radians(45*k);o=np.array([cos(a),sin(a),0]);b=Q.copy()
  if k==5:b[2:9,0]-=5*np.array([.6,.8,.9,1,1,.9,.8]) # one rib has been knocked in a little
  with part(f'rib{k}',share='rib'):
   P=[(r*o[0],r*o[1],z) for r,z in b];wire('r',P,[-o]*len(P),2.5,rows)
   if lod<2:
    c=np.array(P[-1]);t=unit(np.array(P[-1])-np.array(P[-2]));x=np.array([-o[1],o[0],0]);f=Fr(c,x,np.cross(t,x));an=np.linspace(0,2*pi,9)[:-1][::(1,2)[lod]];q=np.stack([2.5*np.cos(an),2.5*np.sin(an)],1);poly('end','wire',f(q[:,0],q[:,1],0),q)
PLATE=[(153,0),(154,1),(154,8.5),(153,9.8),(148.5,10.2),(147.4,11.4),(147,18),(145.8,19.8),(141.5,20.6),(126,33),(112,38.4),(102,41.4),(80,46.6),(62,50.2),(58.6,52),(57.6,54)]
NECK=[(57.6,54.),(48,56.6),(40.5,61),(36.4,67),(35,72),(37,73),(38.2,75),(38.2,77),(37,79),(34.4,80),(33.6,82),(28.4,99),(27.2,104.2),(28.2,105),(28.2,107.2),(27.2,108),(24.2,108),(23.2,106.6),(23.2,100)]
def dish(r):
 q=np.array(PLATE[8:15]);return float(np.interp(-r,-q[:,0],q[:,1]))
def bulb():
 global M0
 R,h0=39.,185.;a=np.linspace(56,-90,(16,12,9,4)[lod]);ball=[(R*cos(radians(t)),h0-R*sin(radians(t))) for t in a];neck=[(16.6,100.5),(16.6,113.),(16.9,120.),(17.7,130.),(19.3,142.)]
 M0='Bulb'
 with part('bulb'):turn('b','glass',neck+ball[1:-1]+[(0.,224.)],DOWN,32,tol=(.9,1.2,.5,.5)[lod],dens=1.4)
 M0='Body'
def model():
 # plate and neck share their sides, so the neck meets the hole of the plate at every level: 48, 24, 24, 12
 N_=(48,48,96,96)[lod];one=lambda t,r:1+0*t
 with part('plate'):
  turn('p','steel',PLATE,DOWN,N_,tol=(1.6,.6,.7,.3)[lod],shape=one);q=np.array(cur['v']);q=q[(np.abs(q[:,2]-234)<1e-3)&(np.hypot(q[:,0],q[:,1])>150)];q=q[np.unique(np.round(np.degrees(np.arctan2(q[:,1],q[:,0]))%360,2)%360,return_index=True)[1]];poly('back','steel',q,q[:,:2]*A(-1,1),dens=.35)
 with part('neck'):turn('n','steel',NECK,DOWN,N_,tol=(1.6,1.,.35,.7)[lod],dens=1.3,shape=one)
 with part('holder',3):turn('h','porcelain',[(23.6,98.),(23.6,109.6),(22.4,111.),(19.4,111.),(18.4,110.),(18.4,102.),(16.3,101.6)],DOWN,32,tol=.8,dens=1.4)
 hoops();ribs();bulb()
 for k in range(4):
  a=radians(90*k+22.5);C,S_=cos(a),sin(a);z=lambda r:234-dish(r)
  with part(f'clip{k}',3,share='clip'):
   Q=[(89,z(89)+(.7 if lod>1 else -.7)),(93.2,z(93)-1.1),(95.4,186.4),(100.8,185.9),(104.6,z(104)-1.4),(108,z(108)-.7),(123,z(123)+(1.5 if lod>1 else -.7))];path=[(r*C,r*S_,h) for r,h in Q];along('c','strap',[(-5,-1),(5,-1),(5,1),(-5,1),(-5,-1)],path,(-S_,C,0),tol=.5,least=(2,5) if lod<3 else (2,3))
  r=115.5;n=np.array([.3714,-.9285]);p=np.array([r*C,r*S_,z(r)-1.4]);nn=np.array([n[0]*C,n[0]*S_,n[1]]);x=np.array([-S_,C,0])
  with part(f'cscrew{k}',2,share='cscrew'):turn('s','zinc',[(3.9,-.6),(3.9,1.5),(3.2,2.5),(0,2.9)],Fr(p,x,np.cross(nn,x)),12,dens=1.4)
 for k in range(8):
  a=radians(45*k);C,S_=cos(a),sin(a);n=np.array([.6247,-.7809]);nn=np.array([n[0]*C,n[0]*S_,n[1]]);x=np.array([-S_,C,0]);p=np.array([133.75*C,133.75*S_,234-26.8])
  with part(f'rivet{k}',2,share='rivet'):turn('r','steel',[(3.,-.6),(2.8,.5),(1.8,1.3),(0,1.6)],Fr(p,x,np.cross(nn,x)),12,dens=1.2)
 for k in range(2):
  a=radians(180*k+45);C,S_=cos(a),sin(a);nn=unit(np.array([.23*C,.23*S_,-.973]));x=np.array([-S_,C,0]);p=np.array([74*C,74*S_,234-dish(74)])
  with part(f'pscrew{k}',2,share='pscrew'):turn('s','steel',[(4.6,-.6),(4.3,1.),(3.,2.4),(0,3.)],Fr(p,x,np.cross(nn,x)),12,dens=1.4)
