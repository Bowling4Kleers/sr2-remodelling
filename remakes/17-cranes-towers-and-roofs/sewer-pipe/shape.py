"""Concrete storm sewer pipe with a broken steel grille set back in its mouth. Millimetres; stands on its rear end as the old model is stored: mouth up at z 1924, floor 0, axis at x 0 and y 0.
Diameter, length, lip with its joint groove, band lines, ring and every bar with its lean, length and break have the old model's place. New: true round pipe, raised form bands, broken lip edges, joint tongue at the rear, angle-steel ring with six riveted wall clips, round bars with rusted-through ends."""
PIECE=2600
BANDS=[135+197.7*k for k in range(9)];BODY=864.
CHIPS=((8,34.),(20,17.),(32,24.),(44,40.),(56,15.)) # place on the lip in 64ths of the round, depth
def turns():return (64,64,32,16)[lod]
def chip():
 c=np.zeros(65)
 for i,d in CHIPS:
  for k,f in((0,1.),(-1,.62),(1,.5),(2,.18)):c[(i+k)%64]=max(c[(i+k)%64],d*f)
 c[64]=c[0];return c
def rev(name,kind,prof,dens=1.,mat=None,shift=None,drop=()):
 "Four quarter strips round the axis. prof: (radius, height) rows; shift(row index) gives extra radius and height round the lip; drop: rows left out from the second far level on, the picture stays laid out by the full profile."
 q=np.array(prof,float);n=turns();ix=np.arange(0,65,64//n);t=2*pi*ix/64;s=np.r_[0,np.hypot(*np.diff(q,axis=0).T).cumsum()];rm=q[:,0].mean();m=n//4
 rows=[]
 for i,(r,z) in enumerate(q):
  dr,dz=shift(i) if shift else (0*t,0*t);R=r+dr;rows.append(np.stack([R*np.cos(t),R*np.sin(t),z+dz],1))
 P=np.array(rows);U=np.stack([np.repeat((t*rm)[None],len(q),0),np.repeat(s[:,None],len(t),1)],2)
 if shift:U[...,1]=np.where(np.arange(len(q))[:,None]==0,0,np.linalg.norm(P-P[:1],axis=2));U[...,1]-=U[-1:,:,1]/2
 if lod>1 and drop:g=[i for i in range(len(q)) if i not in drop];P,U,q=P[g],U[g],q[g]
 for k in range(4):
  a=slice(k*m,k*m+m+1);kw=dict(mat=mat) if mat else {};sheet(f'{name}{k}',kind,P[:,a],tol=.01,rows=list(range(len(q))),cols=list(range(m+1)),flat=U[:,a],dens=dens,**kw)
def pipe():
 c=chip()[::64//turns()];z=0*c;fine=lod<2
 w=[(BODY,125.)]
 if lod<1:
  for b in BANDS:w+=[(BODY,b),(870.,b+22),(BODY,b+82)]
 elif lod<3:w=[(866.,125.)]
 else:w=[(866.,125.)]
 top=(BODY if lod<1 else 866.,1911.)
 with part('pipe',orient=True):
  e=lambda i:(z,-c) if i==0 else (-.95*c,z) if i==(2 if fine else 1) else (-.38*c,-.42*c)
  up=lambda i:(z,-c) if i==len(w) else (z,z)
  q=np.array(w+[top]);n=turns();rev_wall(q,c)
  rev('edge','shell',[top,(top[0]-3.5,1920.4),(top[0]-12,1924)] if fine else [top,(top[0]-12,1924)],1.,None,e)
  rev('lip','shell',[(top[0]-12,1924),(804,1924),(799,1919)],1.,None,lambda i:(-.95*c,z) if i==0 else (z,z),drop=(1,))
  rev('groove','shell',[(799,1919),(799,1828)],1.)
  rev('step','shell',[(799,1828),(768,1828),(761,1820)],1.,drop=(1,))
  rev('bore','shell',[(761,1820),(761,60)],.8)
  t=2*pi*np.arange(n)/n;d=np.stack([np.cos(t),np.sin(t)],1)
  poly('back','shell',np.c_[761*d,np.full(n,60.)],761*d,dens=.35);poly('rear','shell',np.c_[778*d,np.zeros(n)][::-1],(778*d*[-1,1])[::-1],dens=.36)
  rev('tongue','shell',[(778,0),(790,119)],.4);rev('shoulder','shell',[(790,119),(w[0][0]-6,119),w[0]],.6,drop=(1,))
def rev_wall(q,c):
 "Outer wall; its picture is laid out by angle and height, so bands left out far away change nothing."
 n=turns();t=2*pi*np.arange(n+1)/n;m=n//4;P=np.array([np.stack([r*np.cos(t),r*np.sin(t),z-(c if i==len(q)-1 else 0*c)],1) for i,(r,z) in enumerate(q)]);U=np.stack([np.repeat((t*866)[None],len(q),0),P[...,2]],2)
 for k in range(4):a=slice(k*m,k*m+m+1);sheet(f'wall{k}','shell',P[:,a],tol=.01,rows=list(range(len(q))),cols=list(range(m+1)),flat=U[:,a])
BARS=(('ba',(-353.5,-363.5,1365.5),(532,-368,1464.5),(1,0)),('bb',(264,-598,1386.5),(297.5,576.5,1473.5),(0,0)),('bc',(-53,-650.5,1360.5),(28,651.5,1441),(0,0)),('bd',(-354.5,-4.2,1379),(386.5,-2,1434.5),(1,1)),('be',(-288.5,-585,1351.5),(-263.5,590.5,1409.5),(0,0)),('bf',(-547,335.5,1387),(579.5,280.5,1424.5),(0,0)),('bg',(-658.5,-5,1356),(-468,-5,1370.5),(0,1)),('bh',(559.5,-401,1447),(560,-223,1453.5),(0,1)))
def grille():
 with part('ring'):
  fine=lod<2;E='steel';M='Steel'
  rev('face',E,[(762,1555),(640,1555),(634,1549)],1.,M,drop=(1,));rev('sleeve',E,[(634,1549),(634,1250)],1.,M);rev('behind',E,[(634,1250),(646,1250),(762,1543),(762,1555)],.4,M,drop=(1,2))
 n=(14,8,4,3)[lod]
 for nm,a,b,torn in BARS:
  a,b=np.array(a,float),np.array(b,float);u=unit(b-a);P_=[a,b];S_=[1.,1.]
  if torn[0]:P_=[a+A(0,5,-6),a+u*11,a+u*34]+P_[1:];S_=[.52,.86,1.]+S_[1:]
  if torn[1]:P_=P_[:-1]+[b-u*34,b-u*11,b+A(1,-5,-6)];S_=S_[:-1]+[1.,.86,.52]
  with part(nm):along('b','steel',circle(16,n=n),P_,(0,0,1),scale=lambda i,q:np.asarray(q)*S_[i],tol=.01 if lod<1 else .5,mat='Steel')
 for k in range(6):
  t=radians(20+60*k);d=A(cos(t),sin(t),0);f=Fr(tuple(d*762+A(0,0,1584)),(-sin(t),cos(t),0),(0,0,1));f=f if f.z@d<0 else Fr(tuple(d*762+A(0,0,1584)),(sin(t),-cos(t),0),(0,0,1))
  L=rounded([(-42,-31),(42,-31),(42,31),(-42,31)],(8,8,8,8),(2,2,1,1)[lod])
  with part(f'clip{k}',2,share='clip'):plate('p','steel',L,14.,f,1.2,mat='Steel')
  for j,x in enumerate((-20,20)):
   g=Fr(tuple(f(x,6,13.8)),tuple(f.x),tuple(f.y))
   with part(f'riv{k}{j}',2,share='riv',face=g.z):
    if lod>1:c=circle(11,n=4)[:-1];poly('flat','stud',g(c[:,0],c[:,1],.5),c)
    else:rivet_(g)
def rivet_(g):
 q=[(11.5,-.5),(9.8,4.2),(5.6,7.4),(0,8.4)] if lod<1 else [(11.5,-.5),(8.4,5.6),(0,8.4)];turn('r','stud',q,g,n=(12,8)[lod],shape=lambda t,r:1.)
def model():pipe();grille()
