"""Folding wooden A-frame barricade with a battery warning lamp, from the coal road of the prison island. Millimetres, front toward -y, ground at z 0.
The game keeps the front half and the rear half (with the lamp) as two objects that fall apart when hit: parts named f... are the front half, r... the rear half with the lamp.
Sizes are the old model's: legs 39 x 54, boards 37 thick, which is plain two inch lumber."""
PIECE=1400
C_,S_=.94155,.33686 # slope of the legs
LX={-1:(-296.5,284.),1:(-337.,324.5)} # middle of the legs: front half, rear half
HZ=1118. # hinge bolt
def at(s,x,t,n):
 "Place on half s (-1 front, 1 rear): x across, t up along the leg, n outward from the middle of the leg."
 x,t,n=np.broadcast_arrays(np.asarray(x,float),t,n);return np.stack([x,-3+s*(211.3-S_*t+C_*n),558.4+C_*t+S_*n],-1)
def bar(nm,kind,pt,w,h,u0,u1,dens=1.):
 "Sawn lumber: pt(u,v,k) with u along the length, v across, k through the thickness; u0 may depend on (v,k)."
 n=(2,1,1,1)[lod];r=2.6 if lod<1 else .001;q=ring(w,h,r,n);q=q if lod<1 else q[[i for i in range(len(q)) if i==0 or np.linalg.norm(q[i]-q[i-1])>.1]]
 a=u0 if callable(u0) else (lambda v,k:u0+0*v);c=1.8;I=ring(w-2*c,h-2*c,max(r-c,.8),n) if lod<1 else q
 R=[(I,0),(q,c),(q,-c),(I,0)] if lod<1 else [(q,0),(q,0)];m=len(R)//2;P=[];Y=[]
 for i,(z,d) in enumerate(R):e=a(z[:,0],z[:,1])+d if i<m else u1+d+0*z[:,0];P.append(pt(e,z[:,0],z[:,1]));Y.append(e)
 g=np.concatenate([[0],np.linalg.norm(np.diff(q,axis=0),axis=1).cumsum()]);g=g/g[-1]*2*(w+h);P=np.array(P)
 sheet('s',kind,P,tol=.001,rows=range(len(R)),cols=range(len(q)),grain='v',flat=np.stack([np.repeat(g[None],len(R),0),np.array(Y)],-1),dens=dens)
 for e_,k in((0,'a'),(-1,'b')):z=R[e_][0][:-1];poly('e'+k,kind,P[e_][:-1],z,dens=dens*.8)
def half(s):
 h='fr'[s>0]
 for i,x in enumerate(LX[s]):
  with part(f'{h}leg{i}'):bar('l','white',lambda u,v,k:at(s,x+v,u,k),39.,54.,lambda v,k:-(558.4+S_*k)/C_,624.)
 for nm,kind,w,t0,t1 in(('top','stripe',367.,292.,529.),('low','white',345.,*((-289.,-180.) if s<0 else (-304.,-195.)))):
  tm=(t0+t1)/2
  with part(h+nm):bar('b',kind,lambda u,v,k:at(s,u,tm+v,45.4+k),t1-t0,37.,-w,w,1.25 if nm=='top' else 1.)
  for i,x in enumerate(LX[s]):
   for j,t in enumerate((tm-62,tm+62) if nm=='top' else (tm,)):
    n=np.array([0,s*C_,S_]);u=np.array([0,-s*S_,C_])
    with part(f'{h}{nm}bolt{i}{j}',3 if nm=='top' else 2,share='dome'):turn('d','steel',[(11.,-.5),(10.6,1.2),(8.6,3.4),(5.,4.9),(0,5.4)] if lod<1 else [(11.,-.5),(9.4,2.8),(0,5.4)],Fr(at(s,x,t,63.9),(1,0,0),-u*s),16,tol=(.8,1.,.6,.6)[lod],dens=1.6)
    f=Fr(at(s,x,t,-27.),(1,0,0),u*s);bolt(f'{h}{nm}nut{i}{j}',f,af=16.,h=7.,washer=True,kind='steel',upto=1)
def lamp():
 X,Y=-229.,-14.3;B0=1081.6
 with part('rbracket'): # bent strip: lies across both boards, screwed to the rear one
  a=at(1,0,529.,63.9)[1:];b=at(1,0,455.,63.9)[1:];n=np.array([C_,S_]);p=[(-103.,1078.4),(a[0]+2.,1078.4),tuple(b)];o=[(-103.,B0),(a[0]+4.,B0),tuple(b+3.2*n)]
  L=np.array(p+o[::-1]+[p[0]]);W_=40.;P=np.array([[(X+k,y,z) for k in(-W_,W_)] for y,z in L]);sheet('s','steel',P,tol=.001,rows=range(len(L)),grain='u',even=True)
  for k in(-1,1):
   for q,ids in enumerate(((0,1,4,5),(1,2,3,4))):e=L[list(ids)][::k];poly(f'e{"ab"[k>0]}{q}','steel',np.array([(X+k*W_,y,z) for y,z in e]),e*A(k,1))
 u=np.array([0,-S_,C_])
 for i,k in enumerate((-24,24)):bolt(f'rscrew{i}',Fr(at(1,X+k,484.,67.1),(1,0,0),-u),af=13.,h=5.,washer=False,kind='steel',upto=2)
 with part('rbox'):
  n=(4,2,1,1)[lod];rr=lambda i,z:np.column_stack([X+(q:=ring(92-2*i,149-2*i,max(13-i,2.) if lod<3 else .001,n))[:,0],Y+q[:,1],0*q[:,0]+z]);T=1190.
  R=[(3.,B0),(0.,B0+3),(0.,B0+58),(-2.2,B0+59.),(-2.2,B0+70.),(0.,B0+71.),(0.,T-26),(1.6,T-17),(7.,T-8),(15.,T-2.),(23.,T)]
  U_=(range(11),(0,2,3,5,7,9,10),(0,6,8,10),(0,6,10))[lod];P=np.array([rr(i,z) for i,z in R]);sheet('w','box',P,tol=.001,rows=U_,cols=range(P.shape[1]),even=True,grain='u',dens=1.5)
  for e_,k,d in((0,'lo',.6),(-1,'hi',1.3)):z=P[e_][:-1];z=np.array([p for j,p in enumerate(z) if np.linalg.norm(p-z[j-1])>.05]);poly(k,'box',z,z[:,:2]*A(1 if e_ else -1,1),dens=d)
 H=Fr((X,Y,1293.5),(1,0,0),(0,0,1));K=Fr((X,Y,1293.5),(-1,0,0),(0,0,1))
 with part('rneck',2):
  n=(3,2,1,1)[lod];P=np.array([np.column_stack([X+(q:=ring(64-2*i,34-2*i,9-i,n))[:,0],Y+q[:,1],0*q[:,0]+z]) for i,z in((0,1189.),(1.5,1197.),(3.,1207.))]);poly('t','rim',P[-1][:-1],P[-1][:-1,:2],dens=.5);sheet('n','rim',P,tol=.001,rows=(0,1,2) if lod<1 else (0,2),cols=range(P.shape[1]),even=True,grain='u',dens=1.3)
 with part('rring'):turn('r','rim',[(84.,14.),(86.5,17.),(93.,16.5),(98.5,12.),(103.5,6.),(103.5,-6.),(98.5,-12.),(93.,-16.5),(86.5,-17.),(84.,-14.)],H,48,tol=(.6,.7,1.,.9)[lod],dens=1.3)
 for k,f in enumerate((H,K)):
  with part(f'rlens{k}'):turn('l','lens',[(87.,12.),(80.,18.5),(62.,25.),(40.,28.8),(18.,30.3),(0,30.5)],f,48,tol=(.6,.7,1.,.9)[lod],dens=2.)
  for i in range(5):
   a=radians(90+72*i);q=f.at(95.*cos(a),95.*sin(a),14.6)
   with part(f'rear{k}{i}',1,share='ear'):turn('e','rim',[(5.2,-4.),(5.2,1.6),(4.4,2.6),(0,2.6)] if lod<1 else [(5.2,-4.),(5.2,2.6),(0,2.6)],q,12,tol=.9,dens=1.6)
def hinge(i):
 a,b=((-356.5,-277.) if i<1 else (344.,264.5));d=1 if i else -1
 bolt(f'hinge{i}',Fr((a,-3.,HZ),(0,1,0),(0,0,d)),af=16.,h=7.,washer=True,kind='steel',upto=2)
 bolt(f'hingenut{i}',Fr((b,-3.,HZ),(0,1,0),(0,0,-d)),af=16.,h=8.,washer=True,kind='steel',upto=2)
 with part(f'hingeplate{i}',1,share='hingeplate'):turn('w','steel',[(15.,-1.4),(15.,1.4)],Fr((((-316.75) if i<1 else 304.25),-3.,HZ),(0,1,0),(0,0,1)),16,tol=1.)
def model():
 half(-1);half(1);hinge(0);hinge(1);lamp()
