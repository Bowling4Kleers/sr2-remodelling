"""Shared parts of the ward's steel wall and base cabinets: welded cases, proud steel doors, exposed five-knuckle hinges, bow pulls. Millimetres, wall at y 310, fronts look to -y."""
nn=lambda *v:v[min(lod,len(v)-1)]
CS='Case';FT='Fronts';WH='white';DR='door';HG='hinge';BR='brown'
FY=-310. # face of the frame; doors stand 16 mm proud of it as in the game
def face(x,z,y=FY,turn=0.):
 f=Fr((x,y,z),(1,0,0),(0,0,1));return f.at(turn=turn) if turn else f
def flat(name,kind,fr,L,z=0,mat=CS,dens=1.):q=np.asarray(L,float);poly(name,kind,fr(q[:,0],q[:,1],z),q,mat=mat,dens=dens)
def shell(name,xe,xi,y0,z0,z1,yo=0.):
 "One stile folded round its box edge: out of the joint (or along the end panel), 1.5 mm bend, then the visible stile."
 s=1 if xi>xe else -1;R=1.6;a=np.linspace(0,pi/2,5);f=FY+yo
 p=[(xe,y0)]+[(xe+s*R*(1-cos(t)),f+R-R*sin(t)) for t in a]+[(xi,f)]
 p=np.array(p[::1] if s>0 else p[::-1]);d=np.concatenate([[0],np.hypot(*np.diff(p,axis=0).T).cumsum()])
 with part(name):sheet('s',WH,np.array([[(x,y,z) for x,y in p] for z in(z0,z1)]),CS,.12 if lod<1 else 1.,least=(2,3),flat=np.array([[(u,z) for u in d] for z in(z0,z1)]))
def rail(name,x0,x1,z0,z1,yo=0.,lip=0):
 "Rail between two stiles; the lowest one is folded back under the box."
 with part(name,face=(0,-1,0)):
  f=FY+yo;r=1.6
  if lip and lod<3:
   a=np.linspace(0,pi/2,nn(4,2,2));p=[(f+18,z0)]+[(f+r-r*sin(t),z0+r-r*cos(t)) for t in a]+[(f,z1)];d=np.concatenate([[0],np.hypot(*np.diff(np.array(p),axis=0).T).cumsum()])
   sheet('r',WH,np.array([[(x,y,z) for x in(x0,x1)] for y,z in p]),CS,.12 if lod<1 else 1.,least=(3,2),flat=np.array([[(x,u) for x in(x0,x1)] for u in d]))
  else:L=np.array([(x0,z0),(x1,z0),(x1,z1),(x0,z1)],float);poly('r',WH,np.array([(x,f,z) for x,z in L]),L,mat=CS)
def door(name,x0,x1,z0,z1,out=0.,turn=0.,ajar=0.,drop=0.):
 "Hollow steel front, folded edges. ajar opens it round its hinge side by that many millimetres."
 w,h=x1-x0,z1-z0;a=np.arcsin(ajar/w) if ajar else 0;X=np.array([cos(a),sin(a),0]);c=np.array([x1,FY-16-out,(z0+z1)/2-drop])-X*w/2;f=Fr(tuple(c),tuple(X),(0,0,1));f=f.at(turn=turn) if turn else f
 with part(name):
  slab('d',DR,w,h,2.2,1.6,15.2+(out if out<4 else 0),f,FT)
 return f
PX=4.7 # pin of a hinge stands this far beside the door edge
def hinge(i,x,z,yo=0.):
 "Five-knuckle loose pin butt hinge 2-1/2 in, sizes off National drawing N504-2 1/2T: one leaf on the frame with three flat screws, the other let into the back of the door."
 f=face(x+PX,z,FY+yo)
 with part(f'hinge{i}',2):turn('b',HG,[(0,-31.75),(4.4,-31.75),(4.4,31.75),(4.75,32.),(4.5,33.),(0,34.)] if lod<1 else [(0,-31.75),(4.4,-31.75),(4.4,33.),(0,34.)],Fr((x+PX,FY+yo-4.5,z),(1,0,0),(0,1,0)),16,tol=.6 if lod<1 else .9,least=6)
 with part(f'leaf{i}',2,face=(0,-1,0) if lod else None):
  if lod<1: # the frame leaf holds knuckles 1, 3 and 5; dark windows stand beside the two of the door leaf
   k=[-31.75,-21.4,-6.7,6.65,21.4,31.75];L=[(31.75,-31.75),(31.75,31.75)]
   for j in range(4,-1,-1):e=3.4 if j%2<1 else 5.4;L+=[(e,k[j+1]),(e,k[j])]
   plate('l',HG,np.array(L+L[:1],float),1.96,f,.2,mat=FT)
  else:flat('l',HG,f,np.array([(3.4,-31.75),(31.75,-31.75),(31.75,31.75),(3.4,31.75)]),1.96,FT)
 for k,(a,b) in enumerate(((19.85,24.6),(24.6,0),(19.85,-24.6))):screw(f'hinge_screw{i}_{k}',f.at(a,b,1.9,20+67*i+k*31),3.5,.4,'zinc')
def bow(name,f,L=0.):
 "Wire pull bent from 3/8 in rod, brown powder coat, 4 in between its screws, 1-1/4 in out; the rod itself stands on the front."
 R=12.;e=50.8;q=4.76;H=31.75-q;a=np.linspace(0,pi/2,nn(4,3,2,2));p=[(-e,.1)]+[(-e+R-R*cos(t),H-R+R*sin(t)) for t in a]+[(e-R+R*sin(t),H-R+R*cos(t)) for t in a]+[(e,.1)];P=np.array([f(np.array([0.]),np.array([x]),np.array([c]))[0] for x,c in p]);n=nn(12,6,4,3);t=np.linspace(0,2*pi,n+1)+pi/n
 with part(name):along('rod',BR,np.stack([q*np.cos(t),q*np.sin(t)],1),P,f.x,caps=False,mat=FT,tol=.35 if lod<1 else .5 if lod<2 else .8,least=(nn(12,6,4,4),nn(9,7,5,4)))
def lock(name,fr,r=11.,h=3.):
 "Round face cam lock, 22 mm: rolled chrome ring, plain plug a hair lower with a dark slit round it, stepped keyway in a wafer lock's form."
 with part(name+'_ring',2):turn('r','chrome',[(r,-.4),(r,1.1),(10.5,2.2),(9.7,2.85),(8.9,2.9),(8.35,2.3)]+([(8.3,1.2)] if lod<1 else [(0,2.3)] if lod>2 else []),fr,24,tol=.12 if lod<1 else .5)
 with part(name+'_plug',1,face=fr.z):
  c=circle(8.1,n=24 if lod<1 else 12)[:-1];k=keyway(.9);z=2.25
  if lod<1:q=np.vstack([k,k[:1]]);loops('way','dark',[(q,z),(q*.92,z-6)],fr);poly('end','dark',fr(k[:,0]*.92,k[:,1]*.92,z-6),k*.92);poly('face','chrome',fr(c[:,0],c[:,1],z),c,[(fr(k[:,0],k[:,1],z),k)],grain='round',dens=1.6)
  else:poly('face','chrome',fr(c[:,0],c[:,1],z),c,grain='round',dens=1.6)
