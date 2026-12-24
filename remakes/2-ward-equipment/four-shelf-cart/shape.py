"""Ward cart with drawers and open shelves. Millimetres, origin on the floor under the middle, drawer side looks to -y, x along the cart, z up.
Outline measured on SR2's Hos_KartB02 (1342 x 687 x 1062, cabinet on the right seen from the drawers); parts follow the photographed Haeberle trolley and Pedigo cabinet."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
B_='Body';ST='steel';DK='dark_en';WH='white';BD='band'
def octa(w,h,cx,cy,r,left=True,right=True,n=3):
 "Outline with its corners cut off; every corner bend is rounded."
 a,b=w/2,h/2;p=[];R=[]
 for s,t,on in((1,-1,right),(1,1,right),(-1,1,left),(-1,-1,left)):
  if on:q=[(s*(a-cx),t*b),(s*a,t*(b-cy))];q=q if s*t<0 else q[::-1];p+=q;R+=[r,r]
  else:p.append((s*a,t*b));R.append(3.)
 return rounded(p,R,n)
def flat(name,kind,L,c,z,fr=W,mat=B_,dens=1.,down=False):
 q=L[c[:-1]];poly(name,kind,fr(q[:,0],q[:,1],z),q,mat=mat,dens=dens)
face_=lambda x,z,y=-329:Fr((x,y,z),(1,0,0),(0,0,1)) # looks to -y
def top():
 L=octa(1214,674,50,46,9)
 with part('top',face=None):
  q=[(14,945),(14,956.8),(11.8,959),(2.4,959),(0,956.6),(0,917.4),(2.4,915),(14,915),(14,941)]
  c=loops('band',BD,[(inset(L,d) if d else L,z) for d,z in q],W,B_,tol=1.,least=(3,6),corners=False,keep=(None,(0,2,3,4,5,6,7,8),(0,2,3,4,5,6,7,8),(0,2,3,5,7,8))[lod],dens=1.1)
  I=inset(L,14);flat('plate',ST,I,c,945.);flat('plate_low','plain',I,c,941.,dens=.5)
 for i,y in enumerate((-190,190)): # hat sections that stiffen the plate over the open half
  with part(f'hat{i}',1):bar('h','plain',[(-34,0),(-34,-1.4),(-19,-1.4),(-15,-15),(15,-15),(19,-1.4),(34,-1.4),(34,0),(-34,0)],[(-578,y,940.8),(-8,y,940.8)],(0,1,0),dens=.6)
 for i,(x,y,nx,ny) in enumerate(((-420,-323,0,1),(-140,-323,0,1),(-420,323,0,-1),(-140,323,0,-1),(-593,-150,1,0),(-593,150,1,0))):rivet(f'band_rivet{i}',Fr((x,y,928),(ny,-nx,0),(0,0,1)),4,1.6,'zinc')
bar=lambda name,kind,sec,p,right,mat=B_,**k:along(name,kind,sec,p,right,mat=mat,**k)
X0,X1,Y0,Y1,Z0,Z1=-5.,557.,-309.,319.,170.,916.
def cabinet():
 w,d=X1-X0,Y1-Y0;cx,cy=(X0+X1)/2,(Y0+Y1)/2;h=(Z0+Z1)/2
 with part('box'): # folded dark sheet between the pale corner strips
  def side(n,o,x,l,kind=DK):
   f=Fr(o,x,(0,0,1));L=box(l,Z1-Z0);poly(n,kind,f(L[:-1,0],L[:-1,1],0),L[:-1],mat=B_)
  side('left',(X0+1.5,cy,h),(0,-1,0),d-16);side('right',(X1-1.5,cy,h),(0,1,0),d-16);side('back',(cx,Y1-1.5,h),(-1,0,0),w-16);side('front',(cx,Y0+9,h),(1,0,0),w-16,'inside')
 for i,(x,y,a,b) in enumerate(((X0,Y0,1,1),(X1,Y0,-1,1),(X1,Y1,-1,-1),(X0,Y1,1,-1))): # corner strip, 13 wide, rounded outside
  q=ring(13,13,4,3)
  with part(f'corner{i}'):bar('c',WH,q,[(x+a*6.5,y+b*6.5,Z0-.5),(x+a*6.5,y+b*6.5,Z1)],(1,0,0),caps=False,tol=.6,dens=1.2,least=(2,5))
 with part('back_plate',1):plate('b',DK,rr(w-60,Z1-Z0-50,6,2),1.4,Fr((cx,Y1-1.6,h),(-1,0,0),(0,0,1)),.5,mat=B_,tol=1.)
 for i,(x,z) in enumerate([(x,z) for x in(-232,0,232) for z in(-336,336)]+[(-232,0),(232,0)]):screw(f'back_screw{i}',Fr((cx+x,Y1-.2,h+z),(-1,0,0),(0,0,1)),4.2,2.1)
FRONTS=((793,0,'a'),(544,9,'b'),(294,0,'c'))
def drawers():
 for j,(z,o,n) in enumerate(FRONTS):
  cx=276.;t=np.linspace(-1,1,13);bow=lambda u:13*(1-np.clip((np.abs(u)-.12)/.88,0,1)**1.9)
  F=[(272*u,-bow(u)) for u in t];L=np.array([(-272-3,17.5),(-275,2.5)]+[(-274.1,.7)]+F+[(274.1,.7),(275,2.5),(275,17.5),(-275,17.5)])
  f=Fr((cx,-314.-o,z-118),(1,0,0),(0,1,0))
  with part(f'front{j}'):plate('f',DK,L,236,f,1.4,tol=(.7,.7,.5,.2)[lod],mat=B_)
  if j==1: # box and slides seen past the front that stands ajar
   for s in(-1,1):
    with part(f'box_side{s}',0):plate('s','plain',box(24,190),1.2,Fr((cx+s*262,-306.,z-8),(0,1,0),(0,0,1)),0,dens=.5,mat=B_)
    with part(f'slide{s}',0):bar('s','zinc',ring(5,34,1.4,1),[(cx+s*266,-309,z+20),(cx+s*266,-300,z+20)],(1,0,0),mat='Parts')
  y=-314.-o-12.9;g=face_(cx+3,z+60,y)
  with part(f'pull{j}',2 if lod<3 else 0,share='pull0' if j else None): # bow handle, thumb-worn in the middle
   P=[(-50,0,-3),(-50,0,6),(-49,0,10.6),(-46.4,0,14.6),(-42.6,0,17.8),(-37,0,20.3),(-30,0,21.9),(-20,0,22.9),(0,0,23.4),(20,0,22.9),(30,0,21.9),(37,0,20.3),(42.6,0,17.8),(46.4,0,14.6),(49,0,10.6),(50,0,6),(50,0,-3)]
   along('p','black',ring(21,7,3.2,2),np.array([g(*q) for q in P]),g.y,caps=lod>2,tol=(.5,.8,.9,1.)[lod],least=(4,4),dens=1.3)
  for s in(-1,1):
   with part(f'pull_foot{j}{s}',0,share='pull_foot0-1' if (j,s)!=(0,-1) else None):plate('f','black',rr(26,17,8.4,2),3,g.at(s*50,0,-.3,90),1.,tol=.7)
  if j<2:
   k=face_(cx-148,z+66,-314.-o-bow(-148/272)-.1);a=np.arctan((bow(-140/272)-bow(-156/272))/16);k=Fr(k.o,(cos(a),-sin(a),0),(0,0,1))
   with part(f'frame{j}',3):plate('f','zinc',rr(64,24,3,2),1.4,k,.4,holes=[box(54,14)[::-1]],tol=(1.,1.,.1,.04)[lod],dens=1.2)
   with part(f'card{j}',3,face=k.z):q=box(54.4,14.4)[:-1];poly('c',f'card{j+1}',k(q[:,0],q[:,1],.45 if lod<2 else 1.75),q,dens=2.4)
   for s in(-1,1):rivet(f'frame_rivet{j}{s}',k.at(s*29.3,0,1.3),1.6,.9,'zinc')
def shelves():
 for j,z in enumerate((676,419)):
  L=octa(574,648,36,46,7,right=False)+[-294,0]
  with part(f'shelf{j}',face=None):
   q=[(12,z),(12,z+7),(10.6,z+8),(1.8,z+8),(0,z+6.2),(0,z-12.2),(1.8,z-14),(16,z-14),(16,z-1.4)]
   c=loops('rim',BD,[(inset(L,d) if d else L,h) for d,h in q],W,B_,tol=1.,least=(3,6),corners=False,keep=(None,(0,2,3,4,5,6,7,8),(0,2,3,4,5,6,8),(0,2,3,5,8))[lod],dens=1.1)
   flat('plate',ST,inset(L,12),c,z);flat('plate_low','plain',inset(L,16),c,z-1.4,dens=.5)
  for i,(x,y) in enumerate(((-546,289),(-540,-290))):
   with part(f'collar{j}{i}',1):turn('c',WH_,[(14,z-.2),(19.5,z-.2),(19.5,z+8.6),(18,z+10),(14,z+10)],W.at(x,y),20,tol=1.)
   f=Fr((x,y,z+5),(0,-1,0),(0,0,1)) if i==1 else Fr((x,y,z+5),(0,1,0),(0,0,1));f=Fr((x-19.4*.7071,y+(19.4 if y>0 else -19.4)*.7071,z+5),(1 if y<0 else -1,-1 if True else 1,0),(0,0,1))
   screw(f'collar_screw{j}{i}',f,3.,1.6)
  for i,y in enumerate((-220,220)):screw(f'shelf_screw{j}{i}',Fr((X0+.6,y,z-8),(0,-1,0),(0,0,1)),4.,2.)
WH_='post'
def posts():
 for i,(x,y) in enumerate(((-546,289),(-540,-290))):
  with part(f'post{i}'):turn('p','post',[(13.2,171),(13.2,941)],W.at(x,y),24,grain='v',tol=.8,least=7)
  with part(f'post_foot{i}',1):turn('f','post',[(13.2,179.6),(20,178.6),(23,175.4),(23.6,171)],W.at(x,y),24,tol=1.)
  with part(f'post_head{i}',0):turn('h','post',[(23.6,941),(23,936.6),(20,933.4),(13.2,932.4)],W.at(x,y),24,tol=1.)
def deck():
 L=rr(1156,674,7,3)
 with part('deck',face=None):
  if 1:
   q=[(6,171),(3,171),(.9,170.1),(0,168),(0,129.4),(.9,127),(3,126),(6,126),(6,169)]
   c=loops('rim',DK,[(inset(L,d) if d else L,z) for d,z in q],W,B_,tol=1.,least=(3,5),corners=False,keep=(None,(0,2,3,4,5,7,8),(0,2,3,4,5,7,8),(0,3,4,7,8))[lod])
   flat('top',DK,inset(L,6),c,171.);flat('low','plain',inset(L,6),c,169.,dens=.5)
 for i,x in enumerate((-507,506)):
  with part(f'deck_hat{i}',3):bar('h','plain',[(-62,0),(-62,-1.6),(-47,-1.6),(-41,-27),(41,-27),(47,-1.6),(62,-1.6),(62,0),(-62,0)],[(x,319,168.8),(x,-319,168.8)],(1,0,0),dens=.6)
def handles():
 for n,s in(('right',1),('left',-1)):
  C=[(545,-289,943),(545,-289,960),(583,-289,1012),(657,-289,1052),(657,289,1052),(583,289,1012),(545,289,960),(545,289,943)] # corner points of the bent tube
  R=[0,34,60,46,46,60,34,0];Q=[np.array(C[0],float)]
  for a,b,c_,r in zip(C[:-2],C[1:-1],C[2:],R[1:-1]):
   a,b,c_=(np.array(q,float) for q in(a,b,c_));u,v=unit(a-b),unit(c_-b);g=np.arccos(np.clip(u@v,-1,1));d=min(r/np.tan(g/2),.47*min(np.linalg.norm(a-b),np.linalg.norm(c_-b)));r=d*np.tan(g/2);w=unit(u+v);o=b+w*r/np.sin(g/2);m=max(2,int(np.ceil((pi-g)/np.radians(9))));p0,p1=b+u*d-o,b+v*d-o;T=pi-g
   Q+=[o+(np.sin((1-t)*T)*p0+np.sin(t*T)*p1)/np.sin(T) for t in np.linspace(0,1,m+1)]
  Q=np.vstack([Q,[C[-1]]])*[s,1,1];X=[np.array([s,0,0.])]
  for i in range(1,len(Q)):t=unit(Q[min(i+1,len(Q)-1)]-Q[i-1]);X.append(unit(X[-1]-t*(X[-1]@t))) # carried along without twist
  with part(f'handle_{n}'):bar('h','grip',ring(25.6,25.6,12.7,4),Q,np.array(X),caps=False,tol=(.5,1.2,1.4,.8)[lod],least=(6,(12,7,6,6)[lod]),dens=1.2)
  for m in(-1,1):
   with part(f'flange_{n}{m}',1):turn('f','zinc',[(12.6,949.4),(18.6,949.2),(20.6,947.8),(21,945)],W.at(s*545,m*289),24,tol=1.)
   bolt(f'cap_nut_{n}{m}',Fr((s*545,m*289,941),(1,0,0),(0,-1,0)),13,8,True,'zinc',0)
def caster(n,x,y,turned,brake):
 "Twin wheel, 121 mm, under a half-round hood, trailing behind its stem."
 r_,a_=2.42,1.36;f=W.at(x,y,0,turned);T=33.
 m=lambda L:[(a*r_,b*a_) for a,b in L];X=Fr(f(-T,0,60.5),-f.x,(0,0,1))
 with part(f'plate{n}',3):plate('p','zinc',rr(96,60,8,3),3.4,W.at(x,y,138.2),.6,tol=1.)
 for i,(u,v) in enumerate(((-37,-21),(37,-21),(37,21),(-37,21))):bolt(f'cbolt{n}{i}',Fr((x+u,y+v,138.4),(1,0,0),(0,-1,0)),13,5,False,'zinc',0)
 with part(f'neck{n}',3):turn('k','zinc',[(17,112),(17,126),(25,127.4),(30,130),(30,136),(26,138.4)],f,26,tol=(.5,1.6,1.6,1.6)[lod])
 for s in(-1,1):
  g=X if s>0 else Fr(X.o,X.x,-X.y)
  with part(f'wheel{n}{s}'):turn('w','black',m([(0,3.4),(22.6,3.4),(23.9,4.1),(24.7,5.6),(25,8),(25,17),(24.7,18.8),(23.8,20.3),(22.4,21.3),(20.7,21.6),(19.3,21.2),(18.4,20.2),(9,19.4),(7.6,21.4),(5.4,22.4),(0,22.6)]),g,(24,24,24,84)[lod],tol=(.95,1.7,1.3,.8)[lod],shape=None if lod<3 else (lambda t,r:1.),dens=1.1)
 t=np.radians(np.linspace(4,172,25))
 with part(f'hood{n}',3):
  P=np.array([X(27.3*r_*cos(a),27.3*r_*sin(a),0) for a in t]);along('h','black',[(-3,-30),(2.4,-30),(4.4,-27.6),(4.4,27.6),(2.4,30),(-3,30),(-3,-30)],P,np.array([unit(q-X.o) for q in P]),tol=(.7,1.2,1.2,1.2)[lod],least=(5,5),dens=1.1)
 with part(f'web{n}',3):L=np.array([(r*cos(a),r*sin(a)) for r,a in [(27*r_,b) for b in t]]+[(-20,-15),(20,-15)]);L=np.vstack([L,L[:1]]);plate('w','black',L,7,X.at(0,0,-3.5),0,tol=1.6 if lod<3 else .8)
 if brake:
  with part(f'brake{n}',1):along('b','red',ring(34,5,1.6,1),[X(36,56,0),X(60,46,0),X(82,34,0),X(97,31,0)],f.y,tol=1.,least=(3,5))
def signs():
 with part('name',3):plate('n','foil',rr(50,14,1.4,2),.3,face_(470,937,-336.9),.08,tol=(1.,.1,.04,.015)[lod],dens=2.4)
def model():
 top();cabinet();drawers();shelves();posts();deck();handles();signs()
 for i,(x,y,t,b) in enumerate(((507,-291,-14,1),(502,304,196,0),(-511,294,52,0),(-503,-302,8,1))):caster(i,x,y,t,b)
