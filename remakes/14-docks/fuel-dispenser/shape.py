"""Lying fuel storage tank, 10.3 m long and 2.95 m across: a pale ribbed shell with rolled grooves between nine rings, dished ends, two manholes and two vents on top, a flanged rusty pipe stub low at each end.
Millimetres, ground at z 0, lengthwise along x. Rings, grooves, ends, manholes, vents and pipes stand where the old model has them. The shell is the same after half a turn, so both halves share one texture. New: 48 sides instead of 14, rounded grooves, dished ends, lids with bolts, hinge and handles, grated caps with real spokes, bolted flanges."""
R0=1474.;MID=240.;GROOVE=[MID+955.2*k for k in range(-4,5)]
def profile():
 "(place along the left end or barrel, radius, last level that keeps it)"
 o=[(x,r,k) for x,r,k in DISH[-1:]]+[(-4622,1318,1),(-4554,1370,1),(-4530,1360,1),(-4511,1392,2),(-4430,1430,1),(-4345,1459,0),(-4249,1474,3)]
 for c in GROOVE:o+=[(c-64,R0,2),(c,1427,2),(c+64,R0,2)]
 return o+[(2*MID-x,r,k) for x,r,k in o[7::-1]]
def dish():
 "Dished end from its middle to the knuckle, no more than 8.5 degrees from one row to the next."
 g=np.radians([89.4,82.5,75,67.5,60,52.5,45]);l=A(640,190,115,95,85,75,105);x=np.r_[0,(l*np.cos(g)).cumsum()];r=np.r_[0,(l*np.sin(g)).cumsum()]
 return [(-4921+float(a)*225/x[-1],float(b)*1250/r[-1],k) for a,b,k in zip(x,r,(3,3,1,1,2,1,0,3))]
DISH=dish()
def half(s):
 "Front half (s 0) or the same turned half round (s 1)."
 n=24;st=(1,2,3,4)[lod];c=range(0,n+1,st);f=np.linspace(0,pi,n+1);T=lambda x,y,z:np.stack([2*MID-x if s else x,-y if s else y,z],-1)
 pr=profile();cut=[i for i,q in enumerate(pr) if abs(q[0]-GROOVE[5])<1][0]
 for k,q in enumerate((pr[:cut+1],pr[cut:])):
  X,Y=np.array([(x,r) for x,r,_ in q]).T;u=np.r_[0,np.hypot(np.diff(X),np.diff(Y)).cumsum()];row=[i for i,p in enumerate(q) if p[2]>=lod or i in(0,len(q)-1)]
  sheet(f'b{k}','shell',T(np.repeat(X[:,None],n+1,1),-Y[:,None]*np.sin(f),R0-Y[:,None]*np.cos(f)),flat=np.stack(np.broadcast_arrays(u[:,None],f*1450.),-1),rows=row,cols=c)
 row=[i for i,p in enumerate(DISH) if p[2]>=lod]
 for k,m in(('l',0),('r',1)):
  X,Y=np.array([(2*MID-x if m else x,r) for x,r,_ in DISH]).T;l=np.r_[0,np.hypot(np.diff(X),np.diff(Y)).cumsum()][:,None];a,b=Y[:,None]*np.sin(f),Y[:,None]*np.cos(f);u,v=l*np.sin(f)*(-1 if m else 1),-l*np.cos(f)
  b[0]=.6*b[1];v[0]=.6*v[1] # the middle is a line, not a point where 48 triangles meet
  sheet('e'+k,'shell',T(np.repeat(X[:,None],n+1,1),-a,R0-b),flat=np.stack([u,v],-1),rows=row,cols=c)
def shell():
 with part('shell0',share='shell'):half(0)
 with part('shell1',share='shell'):half(1)
def head(name,f,r=17.,h=15.,share='nut'):
 with part(name,1,share=share,face=f.z if lod>0 else None):
  q=circle(r*1.15,n=4);p=lambda c:f(q[:,0],q[:,1],q[:,0]*0+c);stamp_(name,f,r,'bolt')
  if lod<1:sheet('s','bolt',np.array([p(-1.),p(h)]),grain='u',even=True,least=(2,5),cols=range(5))
  t=p((h,3.,2.,2.)[lod])[:-1];poly('t','bolt',t,q[:-1])
def manhole(i,x):
 f=Fr((x,0,0),(1,0,0),(0,1,0)) if i<1 else Fr((x,0,0),(-1,0,0),(0,-1,0))
 with part(f'neck{i}',share='neck'):turn('n','lid',[(400,2895),(380,2942),(380,3040),(402,3043),(402,3070)],f,48,tol=(1.8,1.8,3.,3.)[lod])
 with part(f'lid{i}',share='lid'):turn('l','lid',[(402,3070),(402,3106),(345,3108),(170,3140),(0,3150)],f,48,tol=1.8)
 for k in range(12):
  a=k*pi/6+pi/12
  if k!=0 and k!=11:head(f'mb{i}_{k}',f.at(373*cos(a),373*sin(a),3107.5,degrees(a)))
 with part(f'hinge{i}',share='hinge'):along('h','lid',[(-30,-7),(30,-7),(30,7),(-30,7),(-30,-7)],np.array([f(230,0,3138),f(452,0,3107)]),f.y,least=(2,5),tol=.01)
 with part(f'pin{i}',1,share='pin'):turn('p','bolt',[(0,-62),(16,-62),(16,62),(0,62)],Fr(tuple(f(448,0,3086)),tuple(f.x),(0,0,1)),16,tol=.8)
 with part(f'lug{i}',share='lug'):along('l','lid',[(-50,-15),(50,-15),(50,15),(-50,15),(-50,-15)],np.array([f(398,0,3058),f(466,0,3058)]),f.y,least=(2,5),tol=.01)
 for k,y in enumerate((-190,190)):
  g=f.at(-60,y,3100)
  with part(f'grip{i}{k}',share='grip'):along('g','lid',circle(11.,n=(12,6,3,3)[lod]),np.array([g(-80,0,15),g(-80,0,95),g(80,0,95),g(80,0,15)]),f.y,caps=False,least=(4,4),tol=.6)
def degrees(a):return a*180/pi
def grate(k,f):
 "Grated cap on a pipe 228 across; f sits on its top."
 with part(f'cap{k}',orient=False,share='cap'):turn('c','rusty',[(114,0),(89,0),(89,-26),(0,-26)],f,48,tol=(1.,1.,2.3,.8)[lod])
 with part(f'hub{k}',share='hub',face=f.z if lod>1 else None):
  if lod>1:q=circle(22,n=6)[:-1];poly('h_t','rusty',f(q[:,0],q[:,1],q[:,0]*0-4),q)
  else:turn('h','rusty',[(22,-26.2),(22,-4),(0,-4)],f,16,tol=.8)
 for i in range(6):
  g=f.at(0,0,0,60*i)
  with part(f'spoke{k}{i}',2,share='spoke',face=f.z if lod>1 else None):
   q=A((16,-7),(89,-7),(89,7),(16,7));p=lambda c:g(q[:,0],q[:,1],q[:,0]*0+c)
   if lod<2:
    for j,(a,b) in enumerate(((0,1),(2,3))):P=np.array([p(-26.2)[[a,b]],p(-7.)[[a,b]]]);sheet(f's{j}','rusty',P,grain='u',least=(2,2))
   poly('t','rusty',p(-7.),q)
def stub(k,f,z0,z1,dens=1.,weld=None):
 "Upright pipe 228 across from z0 to z1 with its grated cap; weld: height of the seam at its foot."
 w=[(134,weld-14),(114,weld+14)] if weld else [(114,z0)]
 with part(f'stub{k}'):turn('p','rusty',w+[(114,z1)],f,48,tol=1.)
 grate(k,f.at(0,0,z1))
def ends():
 for k,(s,y,face,x) in enumerate(((-1,15,5139,4996),(1,14,5612,5484))):
  f=Fr((0,y,407),(0,s,0),(0,0,1));c0=4740 if k<1 else 5220 # c runs outward
  with part(f'pipe{k}'):turn('p','rusty',[(178,c0-60),(178,face-64)],f,48,tol=1.)
  with part(f'flange{k}'):turn('f','rusty',[(178,face-64),(197,face-64),(197,face),(0,face)],f,48,tol=1.)
  if k:
   with part('blind'):turn('b','rusty',[(150,face-.2),(150,face+14),(0,face+14)],f,48,tol=1.)
  for i in range(8):
   a=i*pi/4+pi/8;head(f'fb{k}{i}',f.at(174*cos(a),174*sin(a),face-.2,degrees(a)),11.,13.);b=Fr(tuple(f(187*cos(a),187*sin(a),face-63.8)),tuple(f.x),tuple(-f.y));head(f'fc{k}{i}',b,9.,13.)
  stub(k,Fr((s*x,y+(4 if k<1 else -4),0),(1,0,0),(0,1,0)),500,725)
 f=Fr((0,20,371),(0,-1,0),(0,0,1))
 with part('neckx'):turn('n','rusty',[(116,5138.8),(93,5166),(93,5530)],f,32,tol=1.2)
 with part('ringx'):turn('r','rusty',[(93,5530),(123,5530),(123,5582),(114,5582),(114,5626)],f,48,tol=1.)
 grate(2,f.at(0,0,5626))
def vents():
 for k,x in((3,-3096),(4,3596)):stub(k,Fr((x,0,0),(1,0,0),(0,1,0)),2900,3198,weld=2948)
def signs():
 "Thin plates across the ribs and on the ends, as on the old model."
 n=(8,4,2,2)[lod];r=40.;q=[(c[0]+r*cos(a),c[1]+r*sin(a)) for c,m in(((255,-207),-30),((0,209),90),((-255,-207),210)) for a in np.radians(np.linspace(m-60,m+60,n+1) if n>1 else [m])]
 for k,s in enumerate((1,-1)):
  with part(f'burst{k}',share='burst'):plate('p','sign',A(*q,q[0]),14,Fr((MID,-1466*s,1495),(s,0,0),(0,0,1)),0)
 for k,(x,s) in enumerate(((-4917,-1),(5397,1))):
  with part(f'diamond{k}',share='diamond'):plate('p','diam',A((249,0),(0,249),(-249,0),(0,-249),(249,0)),17,Fr((x,0,1450),(0,s,0),(0,0,1)),0)
def model():
 shell();signs();manhole(0,-2148);manhole(1,2628);vents();ends()
