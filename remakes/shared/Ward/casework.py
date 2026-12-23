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
def hinge(i,x,z,yo=0.):
 "Five-knuckle hinge on the edge of a proud door: barrel in the corner, one leaf on the frame with two flat screws."
 f=face(x,z,FY+yo)
 with part(f'hinge{i}',2):turn('b',HG,[(0,-33.4),(2.2,-33.4),(3.9,-32),(3.9,32),(2.2,33.4),(0,33.4)],Fr((x+4.3,FY+yo-4.1,z),(1,0,0),(0,1,0)),12,tol=.9,least=6)
 with part(f'leaf{i}',2,face=(0,-1,0) if lod else None):
  L=rr(15,64,1.6,1)
  if lod<1:plate('l',HG,L,1.1,f.at(15.4,0),.25,mat=FT)
  else:flat('l',HG,f.at(15.4,0),L[:-1],1.1,FT)
 for k in(-1,1):screw(f'hinge_screw{i}{k}',f.at(17.,k*21,1.0,20+67*i+k*31),3.6,.75,'zinc')
def bow(name,f,L=112.):
 "Bow pull bent from 9 mm rod, brown enamel, standing on two flanges."
 R=12.;e=L/2-4.5;H=23.6;a=np.linspace(0,pi/2,nn(5,3,2,2));p=[(-e,.2)]+[(-e+R-R*cos(t),H-R+R*sin(t)) for t in a]+[(e-R+R*sin(t),H-R+R*cos(t)) for t in a]+[(e,.2)];P=np.array([f(0*x,x,c).reshape(3) if 0 else f(np.array([0.]),np.array([x]),np.array([c]))[0] for x,c in p]);n=nn(8,6,4,3);t=np.linspace(0,2*pi,n+1)+pi/n
 with part(name):along('rod',BR,np.stack([4.5*np.cos(t),4.5*np.sin(t)],1),P,f.x,caps=False,mat=FT,tol=.5 if lod<2 else .8,least=(nn(8,6,4,4),nn(9,7,5,4)))
 for k in(-1,1):
  with part(f'{name}_flange{k}',2,face=f.z):turn('g',BR,[(8.2,-.2),(7.6,1.5),(0,2.)],f.at(0,k*e),12,tol=.9)
