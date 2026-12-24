"""Wall pay phone: aluminum shell bent from one sheet with a rolled front lip, cream sign box in its top, raised step behind the floor, black board, single-slot phone with steel plate, handset in a chrome cradle, armored cord hanging over the lip. Millimetres, front toward -y, wall at y 226, lowest point of the cord z 0."""
PIECE=1500
def lathe(name,kind,prof,fr,n,**k):turn(name,kind,prof,fr,n=n,tol=.001,shape=lambda t,r:1.,**k)
def up(x,y,z):return Fr((x,y,z),(1,0,0),(0,0,1))            # faces the visitor: across, up, toward -y
def loop(w,h,r,n):return ring(w,h,max(r,.5),n) if n else ring(w,h,0)
def wall(name,kind,fr,S,n,**k):
 "Bands round a rounded rectangle: (width, height, corner radius, distance toward the front)."
 P=np.array([fr(*loop(w,h,r,n).T,c) for w,h,r,c in S]);sheet(name,kind,P,tol=.01,rows=range(len(P)),grain='u',even=True,**k);return P
def block(name,kind,w,h,r,t,fr,b=.6,upto=3,share=None,dens=1.,n=None,back=False,face=None):
 "Flat piece standing on a face: walls with a soft front edge and the front face; its back is never seen."
 n=((3,1,0,0) if n is None else n)[lod];e=-.6
 with part(name,upto,share=share,orient=False):
  if lod>2 and name[:3]=='key': # far away only the tops of the keys are left
   q=loop(w,h,r,n)[:-1];poly('f',kind,fr(*q.T,1.),q,dens=dens);return
  S=[(w,h,r,e),(w,h,r,t-b),(w-2*b,h-2*b,r-b,t)] if lod<1 else [(w,h,r,e),(w,h,r,t)];P=wall('w',kind,fr,S,n,dens=dens*.8);q=loop(S[-1][0],S[-1][1],S[-1][2],n)[:-1];poly('f',kind,P[-1][:-1],q,dens=dens)
ZC=558.;SH=up(0,0,ZC)                                          # shell: 452 x 960 about z 558
def shell():
 n=(8,4,2,1)[lod];s=lambda i,c:(452-2*i,960-2*i,60-i,c)
 O=[s(0,-226),s(0,106)];R=[(0,106),(1.2,110.4),(4.4,113),(8.2,112.2),(10.2,108.6),(9.4,104.6),(6.4,102),(3.2,100.6)] if lod<1 else [(0,106),(3.5,113),(9.6,110),(8.,103),(3.2,100.6)] if lod<2 else [(0,106),(5.,113),(3.2,101)];I=[s(3.2,R[-1][1]),s(3.2,-222.8)]
 if lod>2:O=[s(0,-226),s(0,113)];I=[s(5,113),s(5,-222.8)]
 with part('shell',orient=False):
  P=wall('out','shell',SH,O,n,dens=.62);q=loop(452,960,60,n)[:-1];poly('back','shell',P[0][:-1][::-1],(q*A(-1,1))[::-1],dens=.45)
  wall('lip','shell',SH,[s(i,c) for i,c in R] if lod<3 else [s(0,113),s(5,113)],n,dens=.7);P=wall('in','shell',SH,I,n,dens=.62);a,b,r,_=I[-1];poly('rear','shell',P[-1][:-1],loop(a,b,r,n)[:-1],dens=.5)
def canopy():
 z0,x1=895.,223.2;zt=1035.2;r=57.;n=(8,4,2,1)[lod];t=np.linspace(0,pi/2,n+1);arc=np.stack([x1-r+r*np.cos(t),zt-r+r*np.sin(t)],1);q=np.vstack([[(-x1,z0),(x1,z0)],arc,(arc*A(-1,1))[::-1]])
 with part('sign',face=(0,-1,0)):poly('f','sign',np.column_stack([q[:,0],np.full(len(q),-90.),q[:,1]]),q,dens=1.1)
 with part('soffit',face=(0,0,-1)):q=np.array([(-x1,-90.),(x1,-90.),(x1,223.),(-x1,223.)]);poly('s','board',np.column_stack([q,np.full(4,z0)]),q,dens=.5)
 block('channel','steel',444,13,1.2,5,up(0,-88.6,900.5),.8,n=(1,1,0,0))
def step():
 "Raised step of bent sheet behind the floor, on which the board stands."
 n=(8,4,2,1)[lod];t=np.linspace(0,pi/2,n+1);r=46.;x1,y1,z1=182. if lod<3 else 164.,92.,150.;a=np.stack([x1-r+r*np.sin(t),y1+r-r*np.cos(t)],1);o=np.vstack([[(-x1,223.)],(a*A(-1,1))[::-1],a,[(x1,223.)]]);S=[(0,80.5),(0,z1-4),(1.2,z1-1.2),(4,z1)] if lod<1 else [(0,80.5),(0,z1-2),(3,z1)] if lod<2 else [(0,80.5),(0,z1)]
 P=[]
 for i,z in S:
  k=(x1-i)/x1;P.append(np.column_stack([o[:,0]*k,np.where(o[:,1]>222,223.,o[:,1]+i),np.full(len(o),z)]))
 with part('step',orient=False):sheet('w','shell',np.array(P),tol=.01,rows=range(len(P)),grain='u',even=True,dens=.8);poly('t','shell',P[-1],P[-1][:,:2],dens=.8)
def board():block('board','board',254,740,3,20,up(0,223,523),1.2,n=(1,1,0,0),dens=.8)
Y0=55.;PH=up(0,Y0,200)                                          # front of the phone: across, up from its lower edge, forward
def body():
 n=(4,2,1,0)[lod]
 for name,h,zc in(('upper',367,396.5),('lower',210,105)):
  R=[(0,-149),(0,-9),(1.6,-3.6),(5,-.6),(8,0)] if lod<1 else [(0,-149),(0,-5),(5,0)] if lod<2 else [(0,-149),(0,0)];f=PH.at(0,zc,0)
  if name=='upper':R=R+([(10.,-.6),(10.6,-2),(10.6,-4.4)] if lod<1 else [(10.6,0),(10.6,-4.4)] if lod<2 else [(10.6,0)])
  with part(name,orient=False):
   P=wall('w','paint',f,[(210-2*i,h-2*i,13-i,c) for i,c in R],n,dens=1.2);i=R[-1][0]
   if name=='lower':q=loop(210-2*i,h-2*i,13-i,n)[:-1];poly('f','paint' if name=='lower' else 'plate',P[-1][:-1],q,dens=1.5 if name=="lower" else 1.8)
 if lod<2:
  with part('plate',face=(0,-1,0)):q=loop(189.2,346.2,2.6,n)[:-1];poly('f','plate',PH.at(0,396.5,-4.)(q[:,0],q[:,1]),q,dens=1.7)
 else:
  with part('plate',face=(0,-1,0)):q=loop(188.8,345.8,13-10.6,(4,2,1,0)[lod])[:-1];poly('f','plate',PH.at(0,396.5,0)(q[:,0],q[:,1]),q,dens=1.7)
def pz():return (-4.,-4.,0.,0.)[lod]
def at(x,z,c=0.):return PH.at(x,z,pz()+c)
KEYS=[(x,z) for z in(368,346,324,302) for x in(-22.,0.,22.)]
def fittings():
 block('slot','steel',11,38,5,3.4,at(-24,539),.9,2,dens=1.6,n=(5,2,0,0))
 with part('hub',2):lathe('h','chrome',[(17,-.6),(17,1.4),(15.4,3.2),(9.4,8.6),(8.,9.4),(0,10)] if lod<1 else [(17,-.6),(16,2.8),(8.6,9.4),(0,10)] if lod<2 else [(17,-.6),(0,10)],at(44,539),(24,24,28,40)[lod],dens=1.3)
 a=radians(-4);f=at(44,539,6.);f=Fr(f.o,f.x*cos(a)+f.y*sin(a),-f.x*sin(a)+f.y*cos(a));block('lever','chrome',46,10,1.4,6.4,f.at(21,0,0),1.,2,dens=1.5,n=(1,1,0,0))
 block('panel','board',78,120,2,1.4,at(3,342),.5,3,n=(1,1,0,0),dens=1.2)
 for i,(x,z) in enumerate(KEYS):block(f'key{i}','key',17,15.4,1.6,4.6,at(x,z,1.4),.9,3,share=None,dens=1.7,n=(1,0,0,0))
 with part('eye',2):lathe('r','chrome',[(11,-.6),(11,1.2),(9.4,2.8),(7.4,2.6),(6.2,-.2),(0,-.3)] if lod<1 else [(11,-.6),(9.6,2.6),(0,1.)],at(-76,312),(20,20,20,40)[lod],dens=1.5)
 with part('button',2):lathe('b','chrome',[(9,-.6),(9,1.),(7.8,2.),(0,2.4)] if lod<1 else [(9,-.6),(7.8,2.),(0,2.4)],at(77,287),(20,16,20,40)[lod],dens=1.5)
 block('door','door',114,146,8,4,PH.at(-37,103,0),1.2,3,dens=1.7,n=(4,2,0,0))
 with part('lock',2):lathe('l','chrome',[(9,-.6),(9,2.2),(7.6,3.2),(0,3.2)] if lod<1 else [(9,-.6),(8,3.2),(0,3.2)],PH.at(-37,103,4),(20,16,20,40)[lod],dens=1.6)
 block('return','steel',42,94,3,3,PH.at(66,92,0),.8,3,dens=1.6,n=(2,1,0,0))
 g=PH.at(66,86,3.4);t=radians(4);g=Fr(g.o,g.x,g.y*cos(t)-g.z*sin(t));block('flap','flap',31,62,1.6,2.6,g,.7,2,dens=1.6,n=(1,1,0,0))
 with part('side lock',2):lathe('l','chrome',[(11,-.6),(11,3),(9.6,4.4),(0,4.4)] if lod<1 else [(11,-.6),(10,4.4),(0,4.4)],Fr((105,128,610),(0,1,0),(0,0,1)),(20,16,20,40)[lod],dens=1.2)
 for i,(x,y) in enumerate(((-150,-70),(150,-70),(-150,60),(150,60))):
  with part(f'screw{i}',2,share='screw'):lathe('s','steel',[(5.4,-.4),(5.,1.4),(3,2.4),(0,2.6)] if lod<1 else [(5.4,-.4),(4,2),(0,2.5)] if lod<2 else [(5.4,-.4),(0,2.4)],Fr((x,y,81.2),(1,0,0),(0,1,0)),(12,16,20,40)[lod])
KS=1.1;HZ=416.
def hs(x,y,z):return A(x*KS,Y0+4+(y-59)*KS,HZ+z*KS)
def handset():
 E=[(0,1),(22,0),(28,0),(30.4,1.6),(31,5),(30.8,12),(29,20),(25.4,27.5),(19.8,34),(12.6,38.4),(0,40.4)] if lod<1 else [(0,1),(28,0),(31,5),(29,20),(20.5,33.5),(0,40.4)] if lod<2 else [(28,0),(31,6),(22,32),(0,40)] if lod<3 else [(30,0),(24,32),(0,38)]
 for name,z in(('ear',196),('mouth',34)):
  with part(name,share='cap'):lathe('c','handset',[(r*KS,c*KS) for r,c in E],Fr(hs(0,44,z),(1,0,0),(0,0,1)),(44,28,28,40)[lod],dens=1.3)
 Q=np.array([(30,229.5),(17,228.6),(6.6,224),(.6,215),(-2.6,200),(-5,172),(-6.4,143),(-7,114),(-6.4,85),(-5,56),(-2.6,30),(.6,15),(6.6,6),(17,1.4),(30,.5)],float)
 if lod>0:Q=Q[[0,2,4,7,10,12,14]] if lod<2 else Q[[1,4,10,13]]
 w,h=20.,11.5;sec=[(-w,-6),(-w+3,-h),(w-3,-h),(w,-6),(w,3),(w-2.4,6.6),(12,h-.6),(9.6,h),(-9.6,h),(-12,h-.6),(-w+2.4,6.6),(-w,3)] if lod<1 else [(-w,-9),(w,-9),(w,4),(11,h),(-11,h),(-w,4)] if lod<2 else [(-w,-9),(w,-9),(12,h),(-12,h)];sec=[(a*KS,b*KS) for a,b in sec];sec.append(sec[0])
 with part('grip'):along('g','handset',np.array(sec),[tuple(hs(0,y,z)) for y,z in Q],(1,0,0),tol=.01,least=(2,4),dens=1.1)
 with part('sleeve',3):lathe('s','sleeve',[(8.2,2),(8.2,-9),(6.8,-11),(6.2,-44),(4.6,-45),(0,-45)] if lod<1 else [(8.2,2),(8.2,-10),(6.2,-45),(0,-45)] if lod<2 else [(8.2,2),(6.2,-45)],Fr(hs(0,12,2.5),(1,0,0),(0,1,0)),(12,16,20,40)[lod],dens=1.3)
def cradle():
 z=HZ+171*KS
 for i,s in enumerate((-1,1)):
  p=[(54,58.6),(53.8,44),(52.4,34.5),(49.4,27),(44.8,21.4),(39,18.2),(33.4,17.6)] if lod<1 else [(54,58.6),(52,32),(43,19),(34,18.4)] if lod<2 else [(54,58.6),(48,24),(34,18.4)];h=17.;S=np.array([(-h,-1.7),(h,-1.7),(h,1.7),(-h,1.7),(-h,-1.7)])
  with part(f'hook{i}',3):along('h','chrome',S,[(s*x,y,z) for x,y in p],(0,0,1),tol=.01,least=(2,4),dens=1.5)
 block('hook plate','chrome',30,56,3,2.4,up(50,59.2-(pz()+4),z),.8,3,dens=1.5,n=(1,1,0,0))
def cord():
 P=np.array([(-76,60,512),(-77,40,506),(-84,8,478),(-108,-50,378),(-134,-104,236),(-145,-142,112),(-138,-166,38),(-112,-175,5.2),(-80,-164,36),(-46,-134,122),(-18,-74,262),(-3,-14,342),tuple(hs(0,12,2.5)-A(0,0,44))],float)
 t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1)**.7)];m=np.gradient(P,t,axis=0);n=(76,24,13,11)[lod];q=np.linspace(0,t[-1],600);i=np.clip(np.searchsorted(t,q)-1,0,len(t)-2);h=(t[i+1]-t[i])[:,None];u=(q-t[i])[:,None]/h;C_=P[i]*(1+2*u)*(1-u)**2+m[i]*h*u*(1-u)**2+P[i+1]*u*u*(3-2*u)+m[i+1]*h*u*u*(u-1)
 d=np.diff(C_,axis=0);l=np.linalg.norm(d,axis=1);d/=l[:,None];b=np.r_[0,np.arccos(np.clip((d[1:]*d[:-1]).sum(1),-1,1))];e=np.r_[0,np.cumsum(.55*l/l.sum()+.45*b/b.sum())];k=np.interp(np.linspace(0,1,n),e/e[-1],np.arange(600));C_=np.stack([np.interp(k,np.arange(600),C_[:,j]) for j in range(3)],1)
 r=(4.5,4.5,5.,5.4)[lod];s=(8,6,5,4)[lod];S=np.array([(r*cos(a),r*sin(a)) for a in np.linspace(0,2*pi,s+1)])
 with part('cord'):along('c','cord',S,[tuple(p) for p in C_],unit(A(.8,-.6,.1)),tol=.01,least=(2,3),dens=1.4)
def model():shell();canopy();step();board();body();fittings();handset();cradle();cord()
