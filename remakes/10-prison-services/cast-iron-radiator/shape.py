"""Cast iron radiator of the prison: ten hollow castings, each four columns with three open slots between them, round bosses with hexagon plugs, legs cast on both end sections. Pipe end toward -y. Millimetres, floor at z 0. Row, heights and pipe follow the old model."""
PIECE=2500
YS=[-358+107.8*i for i in range(10)];ZL,ZU=124.,628. # sections along the row; lower and upper hub
SW=np.radians((0,16,31,46,61,76,90.)) # quarter roll from the flat face to the casting seam
SLOTS=((-74.,150.,622.),(0.,190.,566.),(74.,150.,622.)) # middle, lower and upper end of the openings
OC=(range(21),(0,2,4,5,7,9,10,12,14,15,17,19,20),(0,4,5,9,10,14,15,19,20),(0,4,5,9,10,14,15,19,20))
OR=(range(13),(0,2,4,6,8,10,12),(0,3,6,9,12),(0,6,12))
SC=(range(13),(0,1,2,4,5,7,8,10,11,12),(0,3,6,9,12),(0,3,6,9,12)) # corners kept round an opening
SR=(range(4),(0,3),(0,3),(0,3))
def loop(w,h,r,n):
 q=ring(w,h,r,n)[:4*(n+1)];return np.vstack([q,q[:1]])
def outline(k):
 "Outline of the casting, k 0 at the edge of the flat face and 1 at the seam: 34 in at the sides, 58 at crest and foot."
 q=loop(314-68*(1-k),726-116*(1-k),8+18*k,4);return q[:,0],q[:,1]+389
def opening(i,e):
 c,a,b=SLOTS[i];q=loop(28+2*e,b-a+2*e,2.2+e,2)[:-1];q=np.roll(q,-1,0);q=np.vstack([q,q[:1]]);return q[:,0]+c,q[:,1]+(a+b)/2
def section(y):
 open_=lod<3 or y in(YS[0],YS[-1]) # far away only the two end sections keep real openings, the inner ones close cream
 rows=[(35*cos(t),sin(t)) for t in SW]+[(-35*cos(t),sin(t)) for t in SW[::-1][1:]]
 P=np.array([(lambda q:np.stack([q[0],0*q[0]+y-d,q[1]],1))(outline(k)) for d,k in rows]);
 for j in range(4): # the rolled edge: a corner piece and a straight side, four of each
  sheet(f'c{j}','cream',P[:,5*j:5*j+5],tol=.001,rows=OR[lod],cols=[q-5*j for q in OC[lod] if 5*j<=q<=5*j+4],grain='u')
  Q=P[:,5*j+4:5*j+6];v=np.concatenate([[0],np.linalg.norm(np.diff(Q[:,0],axis=0),axis=1).cumsum()]);sheet(f'o{j}','cream',Q,tol=.001,rows=OR[lod],cols=(0,1),flat=np.stack([Q@unit(Q[6,1]-Q[6,0]),np.repeat(v[:,None],2,1)],-1),grain='u')
 H=[]
 if open_:
  for i in range(3):
   R=[(35.,4.),(31.,0.),(-31.,0.),(-35.,4.)];Q=np.array([(lambda q:np.stack([q[0],0*q[0]+y-d,q[1]],1))(opening(i,e)) for d,e in R]);sheet(f's{i}','cream',Q,tol=.001,rows=SR[lod],cols=SC[lod],grain='u',even=True);H.append(Q)
 else:
  for i in range(3):q=opening(i,4.);H.append(np.array([np.stack([q[0],0*q[0],q[1]],1)]*4))
 for nm,r,m in(('fa',0,1),('fb',-1,-1)):
  q=P[r][list(OC[lod])[:-1]];h=[(t,t[:,[0,2]]*A(m,1)) for t in [w[r][list(SC[lod])[:-1]] for w in H]] if open_ else [];poly(nm,'cream',q,q[:,[0,2]]*A(m,1),h)
  isl[cur['share']+'/'+nm].pop('holes',None)
def leg(x,y):
 "Leg of an end section, runs down out of the outer column and ends in a pad."
 P=np.array([(lambda q:np.stack([q[:,0]+np.sign(x)*c,q[:,1]+y,0*q[:,0]+z],1))(loop(2*w,2*d,7,2)) for z,c,w,d in((124.,117.,16.,29.),(84.,121.,19.,27.5),(42.,127.,17.5,22.5),(20.,130.,17.5,21.5),(9.,131.,21.,25.5),(0.,131.,21.,25.5))])
 c=sheet('l','cream',P,tol=(.5,1,1,1)[lod],cols=((range(13)),(0,2,3,5,6,8,9,11,12),(0,3,6,9,12),(0,3,6,9,12))[lod],grain='u',even=True)[1][:-1];q=P[-1][c];poly('u','cream',q,q[:,:2]*A(-1,1),dens=.6)
def model():
 fwd=lambda y,x=0,z=ZL:Fr((x,y,z),(1,0,0),(0,0,1));back_=lambda y,z:Fr((0,y,z),(-1,0,0),(0,0,1));far=lod>1;n=(18,12,6,4)[lod]
 T=lambda nm,kind,q,f,k=n,tol=.8,**a:turn(nm,kind,q,f,k,tol=tol,**a)
 for i,y in enumerate(YS):
  with part(f'sec{i}',share='sece' if i in(0,9) else 'seca' if i%2 else 'secb'):section(y)
 with part('hubu'):T('h','cream',[(43.,0.),(43.,1050.)],fwd(652.,0,ZU))
 with part('hubl'):T('h','cream',[(43.,0.),(43.,1000.)],fwd(602.,0,ZL))
 for i,(x,y) in enumerate((x,y) for x in(-1,1) for y in(YS[0],YS[-1])):
  with part(f'foot{i}',share='foot'):leg(x,y)
 def hexagon(nm,f,r,z0,z1,kind='iron'):
  t=np.linspace(0,2*pi,7)+pi/6;c=lambda k,z:f(k*np.cos(t),k*np.sin(t),t*0+z);b=1.8;L=[c(r,z0),c(r,z1-b),c(r-b,z1)];sheet(nm,kind,np.array(L),tol=.001,rows=(0,1,2) if lod<2 else (0,2),cols=range(7),grain='u',even=True);q=L[-1][:-1];poly(nm+'c',kind,q,np.stack([(r-b)*np.cos(t[:-1]),(r-b)*np.sin(t[:-1])],1))
 for i,(f,h,boss) in enumerate(((fwd(-393.,0,ZU),20.,True),(back_(647.,ZU),30.,False),(fwd(-393.,0,ZL),28.,False),(back_(647.,ZL),20.,True))):
  with part(f'boss{i}',share='boss'):T('b','cream',[(50.,-3.),(50.,5.),(45.,9.5),(0.,9.5)],f,24,tol=.8)
  with part(f'plug{i}',3,share='plug'):hexagon('p',f,37.,9.,h)
  if boss:
   with part(f'plugb{i}',3,share='plugb'):hexagon('q',f,17.,19.5,29.)
 with part('vent',3):T('v','brass',[(14.,-2.),(14.,13.),(11.,18.),(5.,19.2),(0,19.2)],back_(677.,ZU),18)
 # union nut, valve body and collar in one row, then the pipe that bends to the wall. Every level uses the same outlines and the kit thins them
 with part('nut',3):hexagon('n',fwd(-419.,0,ZL),31.,-2.,29.)
 with part('body'):T('b','iron',[(18.,0.),(18.,10.),(26.,19.),(26.,52.),(21.,57.),(21.,67.),(24.5,67.),(24.5,84.),(17.,86.)],fwd(-446.,0,ZL),20,tol=(1.7,.8,.8,.8)[lod])
 up=lambda z:Fr((0,-480.,z),(1,0,0),(0,1,0))
 with part('stem',3):T('s','brass',[(15.,18.),(15.,33.),(12.,33.),(12.,43.),(5.,43.),(5.,58.)],up(ZL),12,tol=(.8,.8,.4,.4)[lod])
 with part('wheel',3):T('w','wheel',[(0,54.),(25.,54.),(29.6,56.),(31.,59.5),(29.,63.5),(24.,63.5),(21.,61.5),(0,61.5)],up(ZL),18,tol=(1.,1.,1.,.3)[lod])
 q=[(0,-529.),(0,-625.)]+[(46-46*cos(a),-625-46*sin(a)) for a in np.linspace(0,pi/2,9)[1:]]+[(152.,-671.)]
 with part('pipe'):
  a=np.linspace(0,2*pi,15);along('p','cream',np.stack([17*np.cos(a),17*np.sin(a)],1),[(x,y,ZL) for x,y in q],(0,0,1),tol=(.3,.8,.7,.5)[lod],least=(2,5))
 with part('plate',3):T('e','brass',[(17.,-9.),(22.,-9.),(29.,-1.),(29.,3.2),(0,3.2)],Fr((153.,-671.,ZL),(0,1,0),(0,0,1)),20)
