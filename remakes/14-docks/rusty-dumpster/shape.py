"""Rusty front-load steel dumpster with two steel lids, prison docks. Millimetres, low front to -y, floor at z 0.
Box, slope, rim, fork pockets, rod, ears and the crowned lids with their raised hinge housing sit where the old model has them. Beads, skids, base band, weld line and lid grips follow photos of front-load containers."""
PIECE=4000
HX,HY,RC=1547.,975.,20. # walls, bend radius
Z0=45. # underside of the box, on skids
top=lambda y:1565.+.1985*(np.asarray(y,float)+1000.) # top of the rim
BEAD=(610.,1090.)
ga=lambda a,b:np.exp(-(a/b)**2)
def out(k,u,z):
 "How far a long wall stands out of true: belly and the two pressed beads. Dents are in paint.py."
 u,z=np.asarray(u,float),np.asarray(z,float);W=HX-RC;T=1505. if k=='f' else 1892.
 return 5.*np.clip((W-abs(u))/45.,0,1)*np.clip((z-Z0)/60.,0,1)*np.clip((T-30-z)/60.,0,1)+22*np.cos(u/W*pi/2)*np.sin(np.clip((z-Z0)/(T-Z0),0,1)*pi)+(9.*sum(np.clip(1-abs(z-q)/16.,0,1) for q in BEAD)*np.clip((W-abs(u))/45.,0,1) if lod<2 else 0)
SIDE=dict(f=((0,-1),HY,(1,0),HX-RC),r=((1,0),HX,(0,1),HY-RC),b=((0,1),HY,(-1,0),HX-RC),l=((-1,0),HX,(0,-1),HY-RC))
def walls():
 for k,(n_,D,t_,W) in SIDE.items():
  nn,tt=np.array([*n_,0.]),np.array([*t_,0.])
  if k in'fb':
   u=np.array([-W,-W+45,-W/2,0,W/2,W-45,W]);zt=float(top(-HY if k=='f' else HY))-30;z=np.array([Z0,594,610,626,850,1074,1090,1106,1330 if k=='f' else 1480,zt])
   Z=np.repeat(z[:,None],7,1);R=(range(10),(0,2,4,6,9),(0,4,9),(0,9))[lod];C=(range(7),range(7),(0,3,6),(0,6))[lod]
  else:u=np.array([-W,W]);y=u if k=='r' else -u;Z=np.array([0*y+Z0,top(y)-30]);R=C=(0,1)
  U=np.repeat(u[None],len(Z),0);P=U[...,None]*tt+(D+(out(k,U,Z) if k in'fb' else 0*U))[...,None]*nn+Z[...,None]*np.array([0,0,1.]);sheet('w'+k,'steel',P,tol=.001,rows=R,cols=C,flat=np.stack([U,Z],-1),grain='v')
 for i,(sx,sy) in enumerate(((1,-1),(1,1),(-1,1),(-1,-1))):
  a=np.linspace(0,pi/2,4)+(i-1)*pi/2;x,y=sx*(HX-RC)+RC*np.cos(a),sy*(HY-RC)+RC*np.sin(a);P=np.array([np.column_stack([x,y,0*x+Z0]),np.column_stack([x,y,top(y)-30])]);sheet(f'c{i}','steel',P,tol=.001,rows=(0,1),cols=(range(4),(0,3),(0,3),(0,3))[lod],grain='v')
def loop(d,n=3):
 "Outline round the box, d out of the walls, counterclockwise from the front left."
 r=max(RC+d,14.);return ring(2*(HX+d),2*(HY+d),r,n)
def rim():
 n=(6,1,1,1)[lod];m=n+1;R=[(0.,-58.),(24.,-54.),(27.,-48.),(27.,-7.),(20.,0.),(-36.,0.),(-40.,-5.),(-40.,-60.)];R=[R[i] for i in(range(8),(0,1,3,4,5,7),(0,3,5,7),(0,3,5,7))[lod]]
 v=np.append(0,np.hypot(*np.diff(np.array(R),axis=0).T)).cumsum()
 for i,k in enumerate('rblf'): # a corner and the side after it
  c=[(i*m+e)%(4*m) for e in range(m+1)];w=1910. if k in'rl' else 3054.;U=[];X=np.array(());L=[]
  for d,h in R:
   p=loop(d,n)[c];p=np.vstack([p[:m],[(x,p[-1][1]) for x in X],p[m:]]) if len(X) else p;f=(np.clip(1-abs(p[:,0]+40)/290.,0,1) if len(X) else 0*p[:,0])*(p[:,1]<-900);f=f*f*(3-2*f) # crushed where bags go in
   g=(RC+(10. if h<-55 and d==0 else max(d,-6.)))*pi/2;U.append(np.append(43+np.linspace(-.5,.5,m)*g,74+w));L.append(np.column_stack([p[:,0],p[:,1]-9*f*(d>0),top(p[:,1])+h-13*f*(1. if h>-30 else .45)]))
  P=np.array(L);sheet('r'+k,'steel',P,tol=.001,rows=range(len(R)),cols=range(P.shape[1]),flat=np.stack([np.array(U),np.repeat(v[:,None],P.shape[1],1)],-1),grain='u')
def band():
 q=loop(5.,(3,1,1,1)[lod]);i=loop(-1.,(3,1,1,1)[lod]);sheet('band','steel',np.array([np.column_stack([q,0*q[:,0]+Z0]),np.column_stack([q,0*q[:,0]+142.]),np.column_stack([i,0*i[:,0]+149.])]),tol=.001,rows=range(3),cols=range(len(q)),even=True,grain='u')
 q=q[:-1];poly('u','under',np.column_stack([q,0*q[:,0]+Z0])[::-1],(q*A(-1,1))[::-1],dens=.5)
def inside():
 X,Y=HX-39.5,HY-39.5
 for k,a,b in(('f',(X,-Y),(-X,-Y)),('l',(-X,-Y),(-X,Y)),('b',(-X,Y),(X,Y)),('r',(X,Y),(X,-Y))):
  w=np.hypot(b[0]-a[0],b[1]-a[1]);za,zb=float(top(a[1]))-50,float(top(b[1]))-50;poly('i'+k,'inner',np.array([(*a,119.),(*b,119.),(*b,zb),(*a,za)]),np.array([(0,119.),(w,119.),(w,zb),(0,za)]),dens=.45)
 q=np.array([(-X,-Y),(X,-Y),(X,Y),(-X,Y)]);poly('floor','inner',np.column_stack([q,0*q[:,0]+119.]),q,dens=.45)
def pockets():
 T=11.
 for s,k in((1,'r'),(-1,'l')):
  O=np.array([(1539.,1109.),(1730.,1016.),(1730.,789.),(1539.,696.)]);I=np.array([(1539.,1109-T*1.12),(1730-T,1016-T*.62),(1730-T,789+T*.62),(1539.,696+T*1.12)]);y0,y1=-707.,-112.
  with part('pocket'+k):
   f=lambda q,y,e=0.:np.column_stack([s*q[:,0],0*q[:,0]+y,q[:,1]]);v=lambda P:P if s>0 else P[:,::-1]
   ys=(y0,-520.,-300.,y1);dz=(0,-9.,-5.,0) # the lower wall is bent by the forks
   def g(q,j):p=f(q,ys[j]);w=(q[:,1]<800);p[:,2]+=w*dz[j]*(q[:,0]>1600);return p
   J=(0,3)
   for nm,q,kd in(('o',O[::-1],'steel'),('i',I,'mouth')):
    P=np.array([g(q,j) for j in range(4)]).transpose(1,0,2);u=np.append(0,np.hypot(*np.diff(q,axis=0).T)).cumsum();F=np.stack(np.meshgrid(ys,u),-1);P,F=(P,F) if s>0 else (P[:,::-1],F[:,::-1]*A(-1,1))
    sheet(nm,kd,P,tol=.001,rows=range(4),cols=J if s>0 else [3-j for j in J][::-1],flat=F,grain='u')
   for e,y in((0,y0),(1,y1)):
    P=np.array([f(O,y),f(I,y)]);P=P[:,::-1] if (s>0)==(e==1) else P;sheet(f'e{e}','mouth',P[::-1],tol=.001,rows=(0,1),cols=range(4),even=True,grain='u')
def skids():
 for i,x in enumerate((-900.,900.)):
  with part(f'skid{i}'):
   w=80.;P=np.array([[(x-w,y,Z0+.5) for y in(-930.,930.)],[(x-w,y,0) for y in(-885.,885.)],[(x+w,y,0) for y in(-885.,885.)],[(x+w,y,Z0+.5) for y in(-930.,930.)]]);u=np.array([0,45,205,250.]);sheet('s','raw',P,tol=.001,rows=range(4),cols=(0,1),flat=np.stack([P[...,1],np.repeat(u[:,None],2,1)],-1),grain='u',dens=.6)
   for e,y in((0,-1),(1,1)):q=[(x-w,930*y,Z0+.5),(x+w,930*y,Z0+.5),(x+w,885*y,0),(x-w,885*y,0)];q=q if e else q[::-1];poly(f'e{e}','raw',np.array(q),np.array([(0,0),(160,0),(160,63),(0,63)])[::1 if e else -1]*A(-1 if e else 1,1),dens=.6)
def lid(k,x0,x1):
 "Crowned steel plate with four pressed panels, turned-down edge, housing over the rod, bar grip."
 F=lambda y:top(y)+27.;H=lambda y:70.-3.3e-5*(np.asarray(y,float)+100.)**2
 Y=np.array([-976,-938,-560,-150,300,752,792.]);B=np.array([0,1,1,1,1,1,0.]);X=[(x0+34,0),(x0+64,1)];w=(x1-x0-128)/4
 for i in(1,2,3):c=x0+64+w*i;X+=[(c-44,1),(c-24,.72),(c+24,.72),(c+44,1)]
 X=np.array(X+[(x1-64,1),(x1-34,0)]);a=np.minimum(X[None,:,1],B[:,None]);G=np.stack([np.repeat(X[None,:,0],7,0),np.repeat(Y[:,None],len(X),1)],-1);Z=F(G[...,1])+a*H(G[...,1])
 run=lambda q,b,h:np.append(0,np.hypot(np.diff(q),np.diff(b)*h)).cumsum()
 with part('lid'+k):
  e=len(X)-1;sheet('t','lid',np.dstack([G,Z]),tol=.001,rows=(range(7),(0,1,3,5,6),(0,1,3,5,6),(0,1,3,5,6))[lod],cols=(range(e+1),range(e+1),(0,1,e-1,e),(0,1,e-1,e))[lod],flat=np.stack(np.meshgrid(run(X[:,0],X[:,1],42.),run(Y,B,28.)),-1),grain='v')
  q=np.array([(x0,-990.),(x1,-990.),(x1,812.),(x0,812.)]);z=np.array([(x0+34,-976.),(x1-34,-976.),(x1-34,792.),(x0+34,792.)])
  for i in range(4): # turned-down edge and the flat flange, side by side
   o=[i,(i+1)%4];b=q[o];c=z[o];l=np.hypot(*(b[1]-b[0]));sheet(f's{i}','lid',np.array([np.column_stack([b,top(b[:,1])-.4]),np.column_stack([b,F(b[:,1])])]),tol=.001,rows=(0,1),cols=(0,1),flat=np.array([[(0,0),(l,0)],[(0,27.4),(l,27.4)]],float),grain='u')
   m=np.vstack([b,c[::-1]]);t=(b[1]-b[0])/l;v=np.array([-t[1],t[0]]);poly(f'f{i}','lid',np.column_stack([m,F(m[:,1])]),np.column_stack([(m-b[0])@t,(m-b[0])@v]))
  poly('u','under',np.column_stack([q,top(q[:,1])+8.])[::-1],(q*A(-1,1))[::-1],dens=.5)
  if lod<2:
   for i,x in enumerate(((x0+x1)/2,)):
    s=turnring(9.);d=unit(np.array([0,-.75,.66]));o=np.array([x,-953.,float(F(-953))+22]);n=(5,2)[lod];w=[(-85,-6)]+[(-85+26*(1-cos(t)),44+26*sin(t)-26) for t in np.linspace(0,pi/2,n+1)];w+=[(-a_,b_) for a_,b_ in w[::-1]]
    along('g','raw',s,[tuple(o+np.array([a_,0,0])+d*b_) for a_,b_ in w],(0,0,1),tol=.05,caps=False,dens=1.2)
 h0,h1=(x0+62,-75.) if k=='a' else (75.,x1-62)
 with part('hinge'+k):
  S=[(806.,1949.),(842.,1957.),(862.,2010.),(966.,2028.),(997.,1960.)];S=np.vstack([S[:2],fold(*S[1:4]),fold(*S[2:5]),S[4:]]) if lod<1 else np.array(S);u=np.append(0,np.hypot(*np.diff(S,axis=0).T)).cumsum();P=np.array([[(x,y,z) for x in(h0,h1)] for y,z in S]);sheet('h','lid',P,tol=.001,rows=range(len(S)),cols=(0,1),flat=np.stack([np.repeat([[h0,h1]],len(S),0),np.repeat(u[:,None],2,1)],-1),grain='u')
  E=np.vstack([S,[(996.,float(top(996))-3),(806.,float(top(806))-3)]])
  for e,x in((0,h0),(1,h1)):q=E[::-1] if e else E;poly(f'e{e}','lid',np.array([(x,y,z) for y,z in q]),q*A(1 if e else -1,1))
def fold(a,b,c,r=13.,n=4):
 "Points of a soft bend of radius r at b."
 a,b,c=[np.array(q,float) for q in(a,b,c)];u,v=unit(a-b),unit(c-b);h=np.arccos(u@v)/2;m=b+unit(u+v)*r/sin(h);p,q=b+u*r/np.tan(h)-m,b+v*r/np.tan(h)-m;w=np.arccos(p@q/r/r);return np.array([m+(p*sin((1-t)*w)+q*sin(t*w))/sin(w) for t in np.linspace(0,1,n+1)])
def turnring(r):
 n=(10,5,4,4)[lod];t=np.linspace(0,2*pi,n+1);return np.column_stack([r*np.cos(t),r*np.sin(t)])
def ears():
 for i,x in enumerate((-1522.,0.,1522.)):
  with part(f'ear{i}'):
   a=np.linspace(0,pi,12 if lod<1 else 4 if lod<2 else 3);o=np.array([(31.,-88.)]+[(31*cos(t),31*sin(t)*1.) for t in a]+[(-31.,-88.)]) if lod<2 else square([(-31,-88),(31,-88),(31,26),(-31,26)]);o=np.vstack([o,o[:1]]) if lod<2 else o
   plate('e','raw',o,18.,Fr((x-9.,931.,2030. if lod<2 else 2030.),(0,1,0),(0,0,1)),1.2,tol=.6)
 n=(12,8,5,4)[lod];t=np.linspace(0,2*pi,n+1);X=(-1552.,-700.,700.,1552.) if lod<1 else (-1552.,1552.)
 with part('rod'):
  r=[20]*len(X);P=np.array([[(x,934+q*cos(v),1993-(7 if abs(x)<800 else 0)+q*sin(v)) for x,q in zip(X,r)] for v in t]);sheet('r','raw',P,tol=.001,rows=range(n+1),cols=range(len(X)),flat=np.stack(np.meshgrid(np.array(X),t*20),-1),grain='u')
  for e in(0,1):q=P[:-1,-e];q=q if e else q[::-1];poly(f'c{e}','raw',q,q[:,1:]*A(1 if e else -1,1))
def drain():
 with part('drain',1):
  f=Fr((-1180.,HY+out('b',1180.,230.)*0+0.,232.),(-1,0,0),(0,0,1));turn('b','raw',[(45.,-3.),(45.,17.),(40.,22.),(26.,22.),(26.,17.),(0,17.)] if lod<1 else [(45.,-3.),(45.,22.),(0,22.)],f,24,tol=.8);plate('h','raw',square([(-17,-17),(17,-17),(17,17),(-17,17)]),18.,f.at(0,0,16.),1.5,dens=1.4)
def model():
 with part('shell',orient=False):walls();band()
 with part('rim',orient=False):rim()
 with part('inside',orient=False):inside()
 pockets();skids();lid('a',-1545.,-7.);lid('b',7.,1545.);ears();drain()
