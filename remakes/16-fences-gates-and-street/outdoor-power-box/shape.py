"""Outdoor conduit run on a wall, version B of the game: tall steel cabinet, one pipe that climbs three metres, a stub with a round box, a pull box and a narrow end box joined by two short pipes. Millimetres, front toward +y, wall behind at -y, floor at z 0.
Outline and places are the old model's. New: round pipes with smooth bends, hubs, coupling, tee, wall straps, a hinged door with latches, screwed covers."""
PIECE=800
RP=21. # 1 1/4 inch conduit
PX,ZL,ZU,XT=-72.,162.,3420.5,120. # upright pipe, its lower and upper level, end of the branch
ZT=1792. # branch
FX=lambda x,y,z:Fr((x,y,z),(-1,0,0),(0,0,1)) # looks to the front (+y)
RT=lambda x,y,z:Fr((x,y,z),(0,1,0),(0,0,1)) # looks to +x
LT=lambda x,y,z:Fr((x,y,z),(0,0,1),(0,1,0)) # looks to -x
def shell(name,kind,cx,cz,w,h,R,rows,front=1.,back=1.,n=2):
 "Upright pan from rounded outlines: rows are (inset, y) from front to rear."
 L=[ring(w-2*i,h-2*i,max(R-i,.6),n)*A(-1,1) for i,y in rows];P=np.array([np.stack([cx+q[:,0],q[:,0]*0+y,cz+q[:,1]],1) for q,(i,y) in zip(L,rows)])
 r,c=sheet(name+'_s',kind,P,grain='u',tol=.8,even=True)
 if front:q=P[0][c[:-1]];poly(name+'_f',kind,q,np.stack([cx-q[:,0],q[:,2]-cz],1),dens=front)
 if back:q=P[-1][c[:-1]][::-1];poly(name+'_b',kind,q,np.stack([q[:,0]-cx,q[:,2]-cz],1),dens=back)
def fine(n):return dict(n=n,shape=lambda t,r:1) if lod==0 else {} # more sides close up than the kit gives small round parts
def soft_(b,y,s=-1):return [(b-b*sin(a),y+s*(b-b*cos(a))) for a in np.linspace(0,pi/2,4)] # rounded front edge
def tube(name,C,T,X,r,keep,dens=1.,ends=(1,1)):
 "Round pipe through the points C with directions T; X is the fixed side direction. keep: rows left at this level."
 N=24;f=np.linspace(0,2*pi,N+1);G=np.array([o+r*(np.outer(np.cos(f),X)+np.outer(np.sin(f),np.cross(t,X))) for o,t in zip(C,T)]);c=list(range(0,N+1,N//(24,12,6,4)[lod]))
 sheet(name,'pipe',G,tol=.001,rows=keep,cols=c,even=True,dens=dens)
 for e,k in((0,0),(1,-1)):
  if ends[e]:poly(f'{name}_e{e}','pipe',G[k][c[:-1]],r*np.stack([np.cos(f),np.sin(f)],1)[c[:-1]],dens=.45)
def straight_(name,a,b,X,r=RP):a,b=A(*a),A(*b);t=unit(b-a);tube(name,[a,b],[t,t],A(*X),r,[0,1])
def pipe():
 R1,R2,n=234.,180.,12;C=[A(262.,0,ZL)];T=[A(-1.,0,0)]
 for k in range(n+1):a=pi/2*k/n;C.append(A(PX+R1-R1*sin(a),0,ZL+R1-R1*cos(a)));T.append(A(-cos(a),0,sin(a)))
 for z in(ZT,2700.):C.append(A(PX,0,z));T.append(A(0,0,1.)) # the texture is cut here, hidden under the tee and the coupling
 for k in range(n+1):a=pi/2*k/n;C.append(A(PX-R2+R2*cos(a),0,ZU-R2+R2*sin(a)));T.append(A(-sin(a),0,cos(a)))
 C.append(A(-266.,0,ZU));T.append(A(-1.,0,0))
 far=[0,1,5,9,13,14,15,16,20,24,28,29]
 with part('pipe'):tube('t',C,T,A(0,1.,0),RP,[list(range(30)),[0,1,4,7,10,13,14,15,16,19,22,25,28,29],far,[0,1,7,13,14,15,16,22,28,29]][lod])
 hub=[(20,-2),(33,-2),(33,5),(30,7),(27.5,8),(27.5,20),(25,23),(20,23)]
 with part('hub0'):turn('h','pipe',hub,LT(257.,0,ZL))
 with part('hub1'):turn('h','pipe',hub,RT(-263.,0,ZU))
 with part('coup'):turn('c','pipe',[(20,-26),(25,-26),(26.6,-24.4),(26.6,24.4),(25,26),(20,26)],Fr((PX,0,2700.)))
def branch():
 with part('tee'):turn('t','pipe',[(20,-46),(27,-46),(29.5,-43.5),(29.5,-33),(28,-31),(28,31),(29.5,33),(29.5,43.5),(27,46),(20,46)],Fr((PX,0,ZT)))
 with part('teearm'):turn('a','pipe',[(10,20),(26.5,20),(26.5,42),(29,44),(29,53),(26.5,55),(20,55)],RT(PX,0,ZT))
 with part('arm'):straight_('t',(PX+30,0,ZT),(XT+12.,0,ZT),(0,1.,0))
 with part('roundbox'):turn('b','pipe',[(0,-51.5),(40,-51.5),(41.5,-50),(41.5,14.),(0,14.)],FX(164.5,0,ZT),**fine(48))
 with part('lid'):turn('l','pipe',[(0,13.8),(43.4,13.8),(43.4,20),(41.6,23),(37,24.8),(0,24.8)],FX(164.5,0,ZT),**fine(48))
 with part('boxhub'):turn('h','pipe',[(20,-14),(27,-14),(28,-12.5),(28,9),(20,9)],RT(XT-3.,0,ZT))
 for i,s in enumerate((-1,1)):screw(f'lidscrew{i}',FX(164.5+s*29.,24.6,ZT),4.4,2.,'steel')
def strap(i,z):
 "Two-hole strap: over the pipe, down its sides and flat on the wall."
 r=RP+1.5;y0=-37.3;a=[(43.,y0),(r+5,y0),(r+1.5,y0+1.5),(r,y0+5)];arc=[(r*cos(t),r*sin(t)) for t in np.linspace(0,pi,13)];L=np.array(a+arc+[(-x,y) for x,y in a[::-1]])
 with part(f'strap{i}',2,share='strap'):
  Q=np.array([(PX+x,y,z) for x,y in L]);d=np.gradient(Q,axis=0);d/=np.linalg.norm(d,axis=1)[:,None];nn=np.stack([d[:,1],-d[:,0],d[:,2]],1);sc=[(-1.5,-12),(1.5,-12),(1.5,12),(-1.5,12),(-1.5,-12)]
  P=np.array([[q+u*m+A(0,0,v) for u,v in sc] for q,m in zip(Q,nn)]);sheet('b','steel',P,tol=.001,rows=range(len(L)) if lod<1 else [0,1,3,6,8,10,12,14,17,19,20] if lod<2 else [0,1,4,8,12,16,19,20],cols=range(5),even=True)
  for nm,k in(('a',0),('z',-1)):poly('b_'+nm,'steel',P[k][:-1],np.array(sc[:-1]))
 for j,s in enumerate((-1,1)):screw(f'strapscrew{i}{j}',FX(PX+s*34.,y0+1.3,z),5.,2.4,'steel')
def slab(name,kind,cx,cz,w,h,top,rim):
 "Door with a wide sloped border: the border is four flat mitred pieces in true size. As one strip its inner loop is shorter than its outer one, which drags the texture into chevrons."
 loop=lambda i,y:np.array([(cx+x*(w/2-i),y,cz+z*(h/2-i)) for x,z in((1,-1),(-1,-1),(-1,1),(1,1))])
 for nm,rows in(('t',top),('r',rim)):
  P=np.array([loop(*q)[[0,1,2,3,0]] for q in rows]);sheet(f'{name}_{nm}',kind,P,grain='u',tol=.8,even=True)
 q=loop(*top[0]);poly(name+'_f',kind,q,np.stack([cx-q[:,0],q[:,2]-cz],1))
 o,i_=loop(*rim[0]),loop(*top[-1])
 for k in range(4):
  j=(k+1)%4;Q=np.array([o[k],o[j],i_[j],i_[k]]);u=unit(o[j]-o[k]);n_=unit(np.cross(u,i_[k]-o[k]));v=np.cross(n_,u);d=Q-Q.mean(0);poly(f'{name}_b{k}',kind,Q,np.stack([d@u,d@v],1))
def cabinet():
 cx,cz=478.5,680.
 with part('body'):shell('body','box',cx,cz,443.,1168.,4.,soft_(5.,27.)+[(0,-39.)],.25,.4)
 with part('door'):slab('door','box',cx,cz,433.,1158.,[(20.,52.),(18.2,51.6),(16.6,50.4)],[(1.2,33.),(0,31.),(0,26.5)])
 with part('seal',2):shell('s','dark',cx,cz,439.,1164.,4.,[(0,28.2),(0,26.6)],1.,0) # dark gap round the door
 for i,z in enumerate((330.,680.,1030.)):
  with part(f'hinge{i}',share='hinge'):turn('b','steel',[(0,-36),(4.4,-36),(5.2,-35),(5.2,35),(4.4,36),(0,36)],Fr((697.,32.,z)))
 for i,z in enumerate((390.,970.)):
  with part(f'latch{i}',share='latch'):turn('l','steel',[(0,-.6),(15,-.6),(15,2.),(13,4.),(0,4.)],FX(303.,52.,z),**fine(32))
  with part(f'wing{i}',share='wing'):plate('w','steel',ring(9.,24.,2.5,2),7.,FX(303.,55.6,z),b=1.2)
 with part('stub'):straight_('t',(573.,-9.,0.),(573.,-9.,100.),(1.,0,0),26.)
 with part('stubhub'):turn('h','pipe',[(25,-24),(32,-24),(33.5,-22.5),(33.5,-9),(37,-7),(37,1.5),(25,1.5)],Fr((573.,-9.,96.)))
def upper():
 for n,cx,w in(('pull',-358.5,191.),('end',-665.5,69.)):
  with part(n):shell('b','box',cx,3358.5,w,237.,3.,soft_(3.,19.4)+[(0,-39.)],.3,.5)
  with part(n+'lid'):shell('l','box',cx,3358.5,w-5.,232.,4.,[(1.,21.2),(0,20.4),(0,19.)],1.,0)
 for i,(x,z) in enumerate(((-440.,3255.),(-277.,3255.),(-440.,3462.),(-277.,3462.),(-665.5,3254.),(-665.5,3463.))):screw(f'coverscrew{i}',FX(x,21.1,z),5.,2.2,'steel')
 for i,z in enumerate((3294.,3420.)):
  with part(f'short{i}'):straight_('t',(-633.,0,z),(-452.,0,z),(0,1.,0))
  for j,(x,f) in enumerate(((-631.,RT),(-454.,LT))):
   with part(f'nut{i}{j}',share='nut'):turn('n','pipe',[(20,-1),(29,-1),(29,5.5),(26.5,7),(25,7.4),(25,13),(20,13)],f(x,0,z))
def model():
 pipe();branch();cabinet();upper()
 for i,z in enumerate((620.,1500.,2350.,3080.)):strap(i,z)
