"""Wooden power pole, version C of the game: round trunk in a concrete collar, two crossarms on one side with four pins each, half round cable guard on three blocks, two transformer hangers. Millimetres, floor of the buried collar at z 0 (the ground is at 875), arms toward -y.
Places, heights and outline are the old model's; the power lines of the game end at the pin tops. New: slim taper, round forms, insulators, braces, bolts, bands, ground wire, open hangers."""
PIECE=2900
Z0,Z1,YC=880.,17875.,80.
SEC=np.linspace(Z0,Z1,7)
def trunk(z):
 "Offset to the side and radius of the trunk at a height."
 t=(z-Z0)/(Z1-Z0);return 9.*np.sin(pi*t),250.-60.*t
def pole():
 N=48;f=-pi/2+np.linspace(0,2*pi,N+1);c=list(range(0,N+1,(1,2,4,8)[lod]));G=[]
 for z in SEC:o,r=trunk(z);G.append(np.stack([o+r*np.cos(f),YC+r*np.sin(f),np.full(N+1,z)],1))
 G=np.array(G);G[-1][:,2]=Z1-.12*(G[-1][:,0]-G[-1][:,0].min()) # sloped saw cut
 with part('pole'):
  for k in range(6):sheet(f'p{k}','pole',G[k:k+2],tol=.001,rows=(0,1),cols=c,even=True,dens=1.25 if k<1 else .9)
  q=G[-1][c[:-1]];poly('top','end',q,q[:,:2],dens=.9);q=G[0][c[:-1]][::-1];poly('foot','end',q,q[:,:2]*A(-1,1),dens=.4)
def collar():
 k=(1,2,4,6)[lod];O=ring(1000,1125,450,12)+A(0,17.5);I=ring(750,875,330,12)+A(0,17.5);sh=lambda L,d:np.stack([L[:,0]*(1+d/500),17.5+(L[:,1]-17.5)*(1+d/560)],1);n=len(O)
 cl=sorted({0,n-1}|{q*13+j for q in range(4) for j in range(0,13,k)});cl=[j for j in cl if j<n]
 R=[(O,0.),(O,986.),(sh(O,-13),1000.),(sh(I,13),1000.),(I,987.),(I,925.)] if lod<2 else [(O,0.),(O,1000.),(I,1000.),(I,925.)]
 G=np.array([np.column_stack([L,np.full(n,z)]) for L,z in R])
 with part('collar'):
  sheet('w','concrete',G[:2],tol=.001,rows=(0,1),cols=cl,even=True,dens=.6);sheet('r','concrete',G[1:],tol=.001,rows=range(len(R)-1),cols=cl,even=True)
  q=G[0][cl[:-1]][::-1];poly('b','concrete',q,q[:,:2]*A(-1,1),dens=.4)
  g=np.column_stack([I,np.full(n,938.)])[cl[:-1]];poly('g','gravel',g,g[:,:2])
def tube(name,kind,C,T,X,r,N=12,dens=1.,caps=True):
 f=np.linspace(0,2*pi,N+1);G=np.array([o+r*(np.outer(np.cos(f),X)+np.outer(np.sin(f),np.cross(t,X))) for o,t in zip(C,T)]);c=list(range(0,N+1,N//(N,6,4,4)[lod] if N%4==0 else 1));sheet(name,kind,G,tol=.001,rows=range(len(C)),cols=c,even=True,dens=dens)
 if caps:
  for e,k in((0,0),(1,-1)):poly(f'{name}_e{e}',kind,G[k][c[:-1]],r*np.stack([np.cos(f),np.sin(f)],1)[c[:-1]],dens=.6)
INS=[(10,0),(58,0),(58,9),(36,18),(36,62),(50,68),(28,84),(28,122),(40,126),(40,165),(0,168)] # petticoat, neck, second skirt, tie groove, head
def arm(i,O,ang,z,half):
 "Crossarm in its own frame: u along it, c out of its front face, z up."
 xd=A(cos(ang),sin(ang),0);nf=A(sin(ang),-cos(ang),0);at=lambda u,c,h:A(O[0],O[1],0)+u*xd+c*nf+A(0,0,h);zc=z+187.5;L=ring(187,375,9,(3,1,1,1)[lod]) if lod<2 else square([(-93.5,-187.5),(93.5,-187.5),(93.5,187.5),(-93.5,187.5)]);J=inset(L,5.) if lod<1 else L
 S=[(-half,J),(-half+5,L),(0,L),(half-5,L),(half,J)] if lod<1 else [(-half,L),(0,L),(half,L)];G=np.array([[at(u,-c,zc+h) for c,h in Q] for u,Q in S]);m=len(S)//2
 with part(f'arm{i}'):
  for n_,r in(('l',slice(0,m+1)),('r',slice(m,None))):sheet(n_,'arm',G[r],tol=.001,rows=range(len(G[r])),cols=range(len(L)),even=True,dens=1.1)
  for n_,k in(('e0',0),('e1',-1)):poly(n_,'end',G[k,:-1],J[:-1],dens=1.1)
 for j,s in enumerate((-1,1)): # flat braces behind the arm, down to the front of the trunk
  a,b=at(s*600.,-97.,z+62),at(0,-88.+8.5*j,z-330.);d=b-a;l=np.linalg.norm(d);d/=l
  with part(f'brace{i}{j}'):plate('b','steel',ring(l+44,44,19,(4,2,1,1)[lod]) if lod<2 else ring(l+44,44,.001,1),7.,Fr((a+b)/2-3.5*unit(nf-d*(nf@d)),d,np.cross(unit(nf-d*(nf@d)),d)),.6,dens=1.1)
  with part(f'bracebolt{i}{j}',2,share='lag'):plate('n','steel',square([(-12,-12),(12,-12),(12,12),(-12,12)]),14.,Fr(at(s*600.,-101.,z+62),-xd,(0,0,1)),0)
 with part(f'braceend{i}',2,share='lag'):plate('n','steel',square([(-12,-12),(12,-12),(12,12),(-12,12)]),14.,Fr(at(0,-77.,z-330.),xd,(0,0,1)),0)
 h=zc+20;o,r=trunk(h)
 for nm,fr in(('f',Fr(at(0,92.5,h),xd,(0,0,1))),('b',Fr((o,YC+r-4.5,h),(-1,0,0),(0,0,1)))):
  with part(f'washer{i}{nm}',2,share='washer'):plate('w','steel',ring(82,82,3,1) if lod<1 else ring(82,82,.001,1),8.,fr,.8)
  with part(f'nut{i}{nm}',2,share='nut'):plate('n','steel',ring(34,34,1.5,1) if lod<1 else ring(34,34,.001,1),18.,fr.at(0,0,7.),1.5)
 for j,u in enumerate((-1750.,-1000.,1000.,1750.)):
  with part(f'pinfoot{i}{j}',2,share='pinfoot'):plate('p','steel',ring(62,236,8,1) if lod<1 else ring(62,236,.001,1),9.,Fr(at(u,92.8,z+245.),xd,(0,0,1)),1.)
  for q,h in enumerate((186.,)):
   with part(f'pinbolt{i}{j}{q}',2,share='lag'):plate('n','steel',square([(-12,-12),(12,-12),(12,12),(-12,12)]),14.,Fr(at(u,100.,z+h),xd,(0,0,1)),0)
  cf=164.
  with part(f'ledge{i}{j}',2,share='ledge'):plate('l','steel',ring(62,78,.001,1),10.,Fr(at(u,95.+38.,z+300.),xd,nf),.8) # forged foot, then the upright pin
  with part(f'pin{i}{j}',share='pin'):tube('t','steel',[at(u,cf if lod<3 else 135.,z+(294. if lod<3 else 200.)),at(u,cf if lod<3 else 135.,z+(457.2 if lod<3 else 625.))],[A(0,0,1.)]*2,xd,14. if lod<3 else 42.)
  with part(f'ins{i}{j}',2,share='ins'):turn('i','porcelain',INS,Fr(at(u,cf,z+457.),xd,(-xd[1],xd[0],0)),24,tol=(1.3,1.3,2.6,3.)[lod],dens=1.5)
def arc(r,cy,ry,n,s=1):t=np.linspace(0,pi,n+1);return [(-s*r*cos(a),cy-ry*sin(a)) for a in t]
def guard():
 E=np.linspace(Z0,14815.,6);n=14
 for k in range(5):
  g=0. if k%2==0 else 3.5 # every second length sits over its neighbours
  o=[(-72,-186),(-72,-190),(-58-g,-190)]+arc(58+g,-248,56+g,n)+[(58+g,-190),(72,-190),(72,-186)];i=[(72,-186),(54+g,-186)]+arc(54+g,-248,52+g,n,-1)+[(-54-g,-186),(-72,-186)]
  a,b=E[k]-(35. if g else 0),E[k+1]+(35. if g and k<4 else 0);m=len(o)-1;co=list(range(m+1)) if lod<1 else [0,1,2]+list(range(3,n+4,2))+[m-2,m-1,m] if lod<2 else [0,3+n//4+1,3+3*n//4,m]
  ci=list(range(len(i))) if lod<1 else [0,1]+list(range(2,n+3,2))+[len(i)-2,len(i)-1] if lod<2 else [0,len(i)-1]
  P=lambda L,z:np.array([(x,y,z) for x,y in L],float)
  with part(f'guard{k}'):
   sheet('o','steel',np.array([P(o,a),P(o,b)]),tol=.001,rows=(0,1),cols=co,even=True);sheet('i','steel',np.array([P(i,a),P(i,b)]),tol=.001,rows=(0,1),cols=ci,even=True,dens=.4)
   lp=[o[j] for j in co]+[i[j] for j in ci][1:-1]
   for nm,z,s in(('u',b,1),('d',a,-1)):q=np.array(lp[::s],float);poly('e'+nm,'steel',P(q,z),q*A(s,1),dens=.5)
 with part('hood'):
  q=np.array([(-66,-184)]+arc(66,-246,64,n)[::(1,2,7,7)[lod]]+[(66,-184)],float);q=np.vstack([q,q[:1]]);plate('h','steel',q,62.,Fr((0,0,14773.)),4. if lod<1 else .5)
 for j,z in enumerate((5875.,9875.,13875.)):
  with part(f'block{j}'):
   q=np.array([(-94,-110)]+arc(94,-248,81,16)[::(1,2,4,8)[lod]]+[(94,-110)],float);q=np.vstack([q,q[:1]]);plate('b','concrete',q,125.,Fr((0,0,z)),5. if lod<1 else .5,dens=1.2)
  o,r=trunk(z+62)
  with part(f'band{j}'):turn('b','steel',[(r-6,-22),(r+5,-22),(r+5,22),(r-6,22)],Fr((o,YC,z+62)),48,**(dict(shape=lambda t,r:1) if lod<3 else {}))
def hangers():
 for i,s in enumerate((-1,1)):
  o,r=trunk(14440.);x0=o+s*(r-7);xe=s*328.;w=abs(xe-x0);yc=84.5
  with part(f'web{i}',share='web'):plate('w','steel',ring(312,375,6,1) if lod<1 else ring(312,375,.001,1),10.,Fr((x0,yc,14442.5),(0,s,0),(0,0,1)),1.)
  C=[(0,0),(46,0),(w,95),(w,375),(w-26,375),(w-26,292),(w-62,292),(w-62,375),(0,375)] if lod<2 else [(0,0),(46,0),(w,95),(w,375),(0,375)]
  for j,t in enumerate((-1,1)):
   with part(f'cheek{i}{j}'):plate('c','steel',square(C),10.,Fr((x0,yc+t*151+5*s*1.,14255.),(s,0,0),(0,0,1)),1.)
  for q,h in enumerate((90.,285.)):
   with part(f'hbolt{i}{q}',2,share='nut'):plate('n','steel',ring(34,34,1.5,1) if lod<1 else ring(34,34,.001,1),18.,Fr((x0+s*9.,yc,14255.+h),(0,s,0),(0,0,1)),1.5)
def wire():
 a=radians(28);d=A(cos(a),sin(a),0);Zw=[925.]+list(SEC[1:-1])+[16960.];C=[];T=[]
 for z in Zw:o,r=trunk(z);C.append(A(o,YC,z)+d*(r+5));T.append(A(0,0,1.))
 with part('wire',2):tube('w','copper',C,T,d,6.,12,dens=1.)
 o,r=trunk(2200.);L=np.array([(-24,0),(24,0),(24,20),(-24,20)],float);e=np.cross(A(0,0,1),d);G=np.array([[A(trunk(z)[0],YC,z)+d*(trunk(z)[1]-3+h)+e*u for u,h in np.vstack([L,L[:1]])] for z in(925.,3400.)])
 with part('molding'):
  sheet('m','arm',G,tol=.001,rows=(0,1),cols=range(len(L)+1),even=True)
  for nm,k in(('a',0),('b',1)):poly(nm,'arm',G[k][:-1],L)
def model():pole();collar();arm(0,(0.,-201.),0.,17125.,2500.);arm(1,(23.5,-200.),radians(4.804),16125.,2000.);guard();hangers();wire()
