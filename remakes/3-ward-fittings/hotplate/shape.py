"""Double hotplate of the ward's drug kitchen (SR2 burnerDrugA02, object 717, nine copies). Millimetres, z 0 on the counter, x along the long side, controls toward -y.
Slab size, two plates that fill the top and four feet in the corners are the game's. Folded steel box, louvred screwed-on ends, cast plates in bright skirts, dial knobs, pilot lamps,
rocker switch and small rubber feet follow the photographed Cadco CDR-2C (g3-hot-front, g3-hot-side, g3-hot-side2) and E.G.O. plates (g3-hot-plate-top)."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
M0='Body';ST='shell';PIECE=1300
nn=lambda *v:v[min(lod,len(v)-1)]
HX,HY,ZB,ZT=288.,149.,19.,69.;CX=(-143.,143.);B=2.4
FRONT=Fr((0,-HY,0),(1,0,0),(0,0,1));KN=((-146.,0.),(136.,0.));KZ=41.
def flat(name,kind,fr,L,z=0,dens=1.,holes=()):q=np.asarray(L,float);poly(name,kind,fr(q[:,0],q[:,1],z),q,holes,mat=M0,dens=dens)
def quad(x0,y0,x1,y1):return np.array([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],float)
def housing():
 a=np.linspace(0,pi/2,5);b=B if lod<3 else 0
 with part('housing',orient=False):
  flat('top',ST,W,quad(-HX,-HY+b,HX,HY-b),ZT)
  for n_,s in(('front',1),('back',-1)):
   f=Fr((0,-s*HY,0),(s,0,0),(0,0,1));flat(n_,'panel' if s>0 else ST,f,quad(-HX,ZB,HX,ZT-b),0,dens=2. if s>0 else 1.)
   if lod<3:P=np.array([[f(x,ZT-B+B*sin(t),-B+B*cos(t)) for x in(-HX,HX)] for t in a]);sheet('bend_'+n_,ST,P,tol=.001,least=(2,2),grain='u',rows=nn((0,1,2,3,4),(0,2,4),(0,4)))
  for i,s in enumerate((-1,1)): # screwed end, set a little inside the wrapper so its cut edge shows
   f=Fr((s*(HX-(1.2 if lod<2 else 0)),0,0),(0,s,0),(0,0,1));flat(f'end{i}',ST,f,quad(-HY,ZB,HY,ZT),0) if lod>1 else flat(f'end{i}',ST,f,quad(-HY+1,ZB,HY-1,ZT-1),0)
   if lod<2:L=np.array([(HY,ZB),(HY,ZT),(-HY,ZT),(-HY,ZB)],float);J=np.array([(HY-1,ZB),(HY-1,ZT-1),(-HY+1,ZT-1),(-HY+1,ZB)],float);g=Fr((s*HX,0,0),(0,s,0),(0,0,1));sheet(f'cut{i}',ST,np.array([g(L[:,0],L[:,1],0),g(J[:,0],J[:,1],0),g(J[:,0],J[:,1],-1.2)]),tol=.001,least=(3,4),grain='u')
  flat('floor','under',Fr((0,0,0),(-1,0,0),(0,1,0)),quad(-HX,-HY,HX,HY),-ZB,dens=.7)
def louvres():
 "Two groups of four lanced slits in each end; the metal is pushed out and open below."
 m=nn(9,5,3);u=np.linspace(-1,1,m);k=np.sqrt(np.maximum(1-np.abs(u)**(4 if lod<2 else 40),0));k[[0,-1]]=0
 for i,s in enumerate((-1,1)):
  for j,y in enumerate((-72.,72.)):
   for r in range(4):
    f=Fr((s*(HX-(1.2 if lod<2 else 0)),y,26.2+r*10.4),(0,s,0),(0,0,1))
    with part(f'louvre{i}{j}{r}',2,share='louvre',orient=False):
     x=-u*38;R=[(6.4,0.),(4.6,1.9),(.6,3.6)] if lod<1 else [(6.4,0.),(.6,3.6)] if lod<2 else [(6.4,0.),(.6,3.6),(.5,0.)];sheet('l',ST,np.array([f(x,.6+(h-.6)*(.35+.65*k),d*k) for h,d in R]),tol=.001,least=(len(R),m),grain='u',dens=1.4)
     if lod<2:sheet('gap','dark',np.array([f(x,.6*np.ones(m),3.6*k),f(x,2.6*np.ones(m),0*k)]),tol=.001,least=(2,m),grain='u',dens=.8)
def ends():
 for i,s in enumerate((-1,1)):
  for j,(y,z) in enumerate(((-139,30),(-139,58),(139,30),(139,58))):screw(f'end_screw{i}{j}',Fr((s*(HX-(1.2 if lod<2 else 0)),y,z),(0,s,0),(0,0,1)).at(turn=37*j+20*i),3.6,2.2)
def plates():
 for i,x in enumerate(CX):
  f=Fr((x,0,0),(1,0,0),(0,1,0))
  with part(f'skirt{i}',orient=False):turn('s','skirt',[(111,68.6),(111,72.4),(117.8,73.4),(118.8,75.),(118.8,80.6),(118.2,81.6),(117.,82.)] if lod<1 else [(111,68.6),(111,72.4),(118.8,75.),(118.8,81.),(117.,82.)] if lod<2 else [(111,68.6),(111,72.4),(118.8,75.),(118.8,81.4),(117.,82.)],f,64,tol=.8)
  with part(f'plate{i}',orient=False):
   p=[(117.4,81.6),(117.4,83.6),(116.8,85.),(115.4,85.8),(113.6,86.),(31.,86.),(29.4,85.4),(27.8,85.2)] if lod<1 else [(117.4,81.6),(117.,84.6),(113.6,86.),(31.,86.),(28.4,85.2)] if lod<2 else [(117.4,81.6),(117.4,84.4),(114.6,86.),(27.8,nn(86,86,84.4,81.))]
   turn('p','iron',p,f,64,tol=.8);n=SIDES();flat('mid','iron',f,circle(p[-1][0],0,0,n)[:-1],p[-1][1])
def SIDES():
 "Sides the turned plate has at this level, so the middle meets it corner to corner."
 big=nn(117.4,117.4,118.,118.);n=next(k_ for k_ in(12,16,24,32,48,64) if big*(1-cos(pi/k_))<=TOL[0]*.8 or k_==64);low=(10,8,6,5)[lod];s=max([k_ for k_ in range(1,n//low+1) if n%k_==0 and big*(1-cos(pi*k_/n))<=TOL[lod]*.8] or [1]);return n//s
def controls():
 for i,(x,t) in enumerate(KN): # round knob with a bar across it, its line at OFF
  g=FRONT.at(x,KZ,0,t)
  with part(f'knob{i}',3,orient=False):
   turn('k','knob',[(13.6,-.2),(13.6,3.6),(12.8,4.8),(11.8,5.)] if lod<1 else [(13.6,-.2),(13.6,4.),(12.4,5.)] if lod<2 else [(13.6,-.2),(12.6,5.)],g,32,tol=.8);lid=nn(24,12,8,6)
   n=len(circle(1,0,0,1)) if 0 else None
  with part(f'dial{i}',3,orient=False):flat('d','knob',g,circle(nn(11.8,12.4,12.6,12.6),0,0,nn(32,16,12,8))[:-1],nn(4.9,4.9,4.9,4.9),dens=1.4)
  with part(f'grip{i}',2,orient=False):
   L=lambda w,h:rr(w,h,min(w,h)/2-.4,nn(3,1,1));R=[(L(8.6,24.6),4.4),(L(7.2,23.6),16.6),(L(5.8,22.2),17.6)] if lod<1 else [(L(8.6,24.6),4.4),(L(6.8,23.),17.2)]
   c=loops('g','knob',R,g,tol=.05,corners=False,least=(len(R),len(R[0][0])),dens=1.5);flat('face','knob',g,R[-1][0][c[:-1]],R[-1][1],dens=2.)
 for i,x in enumerate((-196.,184.)):
  g=FRONT.at(x,KZ)
  with part(f'pilot{i}',2,orient=False):turn('b','chrome',[(5.4,-.2),(5.4,.9),(4.6,1.5),(4.,1.5)] if lod<1 else [(5.4,-.2),(5.2,1.1),(4.,1.5)],g,16,tol=.8,dens=1.4);turn('l','lens',[(4.,1.2),(3.7,3.),(2.6,4.3),(1.2,4.9),(0,5.)] if lod<1 else [(4.,1.2),(3.4,3.7),(0,5.)],g,16,tol=.8,dens=2.)
 g=FRONT.at(232.,KZ)
 with part('switch_frame',3,orient=False):
  o=rr(17,27,1.4,nn(2,1,1,1));q=rr(12.4,21.4,.6,nn(2,1,1,1));R=[(o,0),(o,1.4),(rr(15.8,25.8,.9,nn(2,1,1,1)),2.),(q,2.),(q,-2.)] if lod<1 else [(o,0),(o,2.),(q,2.),(q,0.)]
  c=loops('f','bezel',R,g,tol=.05,corners=False,least=(len(R),len(o)),dens=1.4)
 with part('rocker',3,orient=False): # pressed at its lower half: off
  h=10.4;Q=[(-h,-2.4),(-h,.8),(0,1.4),(h,4.8),(h,-2.4)];x=(-5.9,5.9);sheet('r','rocker',np.array([[g(a,y,z) for a in x] for y,z in Q]),tol=.001,least=(5,2),grain='u',dens=2.)
  for k_,a in enumerate(x if lod<3 else ()):
   q=np.array(Q)[:,::1];q=q if k_ else q[::-1];flat(f's{k_}','rocker',Fr(g(a,0,0),(0,0,1),g.z) if k_==0 else Fr(g(a,0,0),(0,0,1),g.z),Q if k_==0 else Q,0) if 0 else poly(f's{k_}','rocker',np.array([g(a,y,z) for y,z in q]),np.array(q))
def feet():
 for i,(x,y) in enumerate(((-262,-122),(262,-122),(262,122),(-262,122))):
  f=Fr((x,y,0),(-1,0,0),(0,1,0))
  with part(f'foot{i}',share='foot',orient=False):
   turn('f','rubber',[(16,-ZB),(16,-3.),(14.,-1.),(11.,0)] if lod<1 else [(16,-ZB),(15.4,-1.4),(12,0)] if lod<2 else [(16,-ZB),(13,0)],f,24,tol=1.4)
   if lod<1:turn('hole','rubber',[(5.4,0),(5.,-8.)],f,16,tol=1.4);flat('ring','rubber',f,circle(11.,0,0,FS(16.))[:-1],0,holes=[(lambda q:(f(q[:,0],q[:,1],0),q))(circle(5.4,0,0,FS(5.4))[:-1])]);flat('deep','rubber',f,circle(5.,0,0,FS(5.4))[:-1],-8.)
   else:flat('ring','rubber',f,circle(nn(11,12,13,13),0,0,FS(16.))[:-1],0)
  screw(f'foot_screw{i}',f.at(0,0,-8.,50*i+12),3.6,2.2) if lod<1 else None
def FS(big):n=next(k_ for k_ in(12,16,24,32,48,64) if big*(1-cos(pi/k_))<=TOL[0]*1.4 or k_==64);low=(10,8,6,5)[lod];s=max([k_ for k_ in range(1,n//low+1) if n%k_==0 and big*(1-cos(pi*k_/n))<=TOL[lod]*1.4] or [1]);return n//s
def rear():
 b=Fr((-214,HY,34.),(-1,0,0),(0,0,1)) # moulded strain relief; the cord is laid for each place
 with part('relief',2,orient=False):turn('r','bushing',[(8.6,-.2),(8.6,2.2),(7.8,3.),(6.4,3.2),(6.2,15.),(5.6,16.2),(4.8,16.4),(4.6,8.),(0,8.)] if lod<1 else [(8.6,-.2),(8.2,3.),(6.3,3.2),(5.8,16.4),(0,16.4)],b,16,tol=1.)
 for j,(x,z) in enumerate(((-270,28),(270,28),(0,28))):screw(f'back_screw{j}',Fr((x,HY,z),(-1,0,0),(0,0,1)).at(turn=50*j),3.6,2.2)
def model():housing();louvres();ends();plates();controls();feet();rear()
