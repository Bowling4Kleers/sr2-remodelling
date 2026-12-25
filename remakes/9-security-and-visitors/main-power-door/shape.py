"""Power unit of the prison's main door: long sheet steel hood, rounded at the upper front edge, with a raised frame at both ends, a louver grille on the front and small ones on the ends, four 8 inch pipe bends down to bolted floor flanges, a notice plate and a meter on the flat top.
Millimetres, front toward -y, wall at y 486, floor at z 0. Outline of the hood, pipe places, bend, flange size and the places of grille, plates and sign are the old model's. New: one smooth fold, louvers with depth, round pipes, two part flanges with bolts, weld collars."""
PIECE=1500
XL,XR=-756.,672.
FOLD=297.;IN=5. # radius of the fold; the hood lies this deep inside the end frames
DS=A(0,98.,723.)/np.hypot(98.,723.) # up the front
def outline(d):
 "The outline moved in by d: sides shift, corners keep a small radius, so nothing folds over."
 q=np.array([(-486.5,0.),(486,0.),(486,896.),(-365.,896.)]);n=len(q);e=np.roll(q,-1,0)-q;e/=np.linalg.norm(e,axis=1)[:,None];m=np.stack([-e[:,1],e[:,0]],1);p=q+m*d;out=[]
 for k in range(n):
  a,b=p[k-1],e[k-1];c,g=p[k],e[k];t=((c-a)[0]*g[1]-(c-a)[1]*g[0])/(b[0]*g[1]-b[1]*g[0]);out.append(tuple(a+b*t))
 return rounded(out,[max(v-d,1.5) for v in(4.,4.,12.,FOLD)],16)
def shell(name,kind,rows,last=None,tol=1.,cols=None):
 tol=tol*(1,1,1.5,2)[lod]
 "Rows are (inset, x) round the outline of the hood; last closes the final row."
 P=np.array([np.stack([q[:,0]*0+x,q[:,0],q[:,1]],1) for i,x in rows for q in[outline(i)]]);r,c=sheet(name+'_s',kind,P,grain='u',tol=tol,even=True,cols=cols)
 if last:q=P[-1][c[:-1]];poly(name+'_e',kind,q,q[:,1:]*A(last,1))
 return list(map(int,c))
def body():
 with part('hood'):shell('h','hood',[(IN,XL+48),(IN,XR-48)])
 for nm,x,s in(('l',XL,1.),('r',XR,-1.)):
  a,b=([(IN+4,x+s*50),(1.5,x+s*50),(0,x+s*48.5),(0,x+s*2.5),(2.5,x)],[(44,x),(46,x+s*2),(46,x+s*9)]) if lod<1 else ([(IN+4,x+s*50),(0,x+s*50),(0,x)],[(46,x),(46,x+s*9)])
  with part('end'+nm):
   c=shell('e','hood',a);shell('i','hood',b,-s,cols=c);faces(a[-1][0],b[0][0],x,-s,c)
def faces(o,i,x,s,c):
 "Flat front of an end frame: four strips with true lengths, mitred at the corners."
 O,I=outline(o),outline(i);n=len(O)-1;c=[v for v in c if v<n];K=[min(c,key=lambda v:np.hypot(*(O[v]-q))) for q in((486,0),(486,896),(-486,0))];K=sorted(K)
 for k in range(3):
  a,b=K[k],K[(k+1)%3];m=[v for v in c if a<=v<=b] if a<b else [v for v in c if v>=a]+[v for v in c if v<=b]
  L=np.concatenate([O[m],I[m[::-1]]]);t=O[m[-1]]-O[m[0]];t/=np.hypot(*t);uv=np.stack([L@t,L@np.array([-t[1],t[0]])],1)
  if s<0:uv[:,0]*=-1
  poly(f'f{k}','hood',np.stack([L[:,0]*0+x,L[:,0],L[:,1]],1),uv)
def frame(name,fr,w,h,rows,R=6.,floor='dark',kind='hood',dens=1.):
 "Rectangular rim: rows are (inset, height); floor closes the last row."
 P=np.array([fr(q[:,0],q[:,1],z) for i,z in rows for q in[ring(w-2*i,h-2*i,max(R-i*.5,1.),2 if lod<3 else 1)]]);r,c=sheet(name+'_s',kind,P,grain='u',tol=.8,even=True);q=ring(w-2*rows[-1][0],h-2*rows[-1][0],max(R-rows[-1][0]*.5,1.),2 if lod<3 else 1)[c[:-1]]
 poly(name+'_f',floor,P[-1][c[:-1]],q,dens=dens)
def grille(name,fr,w,h,b,t,n):
 "Raised rim with n slanted blades in front of a dark plate; the outer edge of each blade is the low one, so water runs off."
 with part(name):frame('g',fr,w,h,[(0,-1),(0,t-7),(7,t),(b-6,t),(b,t-5),(b,1.5)])
 p=(h-2*b)/n;x=(w-2*b)/2+2;e=t-4.
 for i in range(n):
  o=-h/2+b+p*(i+.5);S=[(-.52*p,e-3),(-.46*p,e),(.60*p,5.),(.56*p,2.5)] if lod<2 else [(-.5*p,e),(.60*p,5.),(.5*p,2.5)]
  with part(f'{name}_blade{i}',3,share=name+'_blade'):along('b','hood',S,np.array([fr(-x,o,0),fr(x,o,0)]),fr.y,caps=False,least=(2,len(S)+1),tol=.01)
def head(name,fr,w=19.,h=10.,share='head',upto=1):
 with part(name,upto,share=share):
  n=4;a=np.linspace(0,2*pi,n+1)+.4;R=w/2/cos(pi/n);plate('n','bolt',np.stack([R*np.cos(a),R*np.sin(a)],1),h,fr,0)
def front(x,z,u=0.):
 "Frame on the slanted front at height z."
 t=z/DS[2];n=A(0,-DS[2],DS[1]);return Fr(A(x,-486.5,0)+DS*t-n*(IN-u),(1,0,0),tuple(DS))
RP,RB=104.,180.;PZ=435.;N=36
def tube(name,C,T,X,r,keep):
 f=np.linspace(0,2*pi,N+1);G=[]
 for o,t in zip(C,T):y=np.cross(t,X);G.append(o+r*(np.outer(np.cos(f),X)+np.outer(np.sin(f),y)))
 sheet(name,'pipe',np.array(G),tol=.001,rows=keep,cols=list(range(0,N+1,N//(36,18,12,6)[lod])))
def foot(x,y):
 "Closed foot for level 1, triangles in a zigzag."
 if lod!=1:return
 a=np.linspace(0,2*pi,25)[:-1]-.2;q=133.5*np.stack([np.cos(a),np.sin(a)],1);poly('b','pipe',np.stack([x+q[:,0],y-q[:,1],q[:,0]*0],1),q,dens=.4)
def pipes():
 n=14
 for i,(s,y) in enumerate(((-1.,-227.),(-1.,262.),(1.,-235.),(1.,254.))):
  x0=XL+4 if s<0 else XR-4;xb=s*(1194-RB);C=[A(x0,y,PZ)];T=[A(s,0,0)]
  for k in range(n+1):a=pi/2*k/n;C.append(A(xb+s*RB*sin(a),y,PZ-RB+RB*cos(a)));T.append(A(s*cos(a),0,-sin(a)))
  C.append(A(s*1194,y,70.));T.append(A(0,0,-1.));m=len(C)
  with part(f'pipe{i}',share='pipe'+'lr'[i//2]):tube('t',C,T,A(0,1.,0),RP,[list(range(m)),[0]+list(range(1,n+2,2))+[m-1],[0,1,5,10,15,m-1],[0,1,8,15,m-1]][lod])
  with part(f'collar{i}',2,share='collar'):turn('c','pipe',[(126,-2),(126,11),(117,13),(103,23)] if lod<1 else [(126,-2),(126,12),(103,22)],Fr(((XL if s<0 else XR)-s*9.,y,PZ),(0,1,0),(0,0,s)),48,tol=2.)
  with part(f'flange{i}',share='flange'):turn('f','pipe',[(86,-97),(117,-71),(135,-70),(135,-40),(127,-38),(127,-34),(135,-32),(133.5,0)]+[(0,0)]*(lod!=1),Fr((s*1194.,y,0.),(cos(.2),sin(.2),0),(sin(.2),-cos(.2),0)),48,tol=(2.,2.,3.2,2.2)[lod]);foot(s*1194.,y) # upside down, so its foot closes
  for j in range(8):a=2*pi*(j+.5)/8;head(f'nut{i}{j}_sq',Fr((s*1194+123.5*cos(a),y+123.5*sin(a),70.5),(cos(a),sin(a),0),(-sin(a),cos(a),0)),17.,12.,'nut')
NX,NY,NW,NH=-318.,135.,486.,440. # notice plate
MX,MY,MW,MH=433.,3.,311.,167. # meter
def top():
 z=896.-IN
 with part('notice',3):plate('n','notice',rounded([(-NW/2,-NH/2),(NW/2,-NH/2),(NW/2,NH/2),(-NW/2,NH/2)],[9]*4,3) if lod<1 else square([(-NW/2,-NH/2),(NW/2,-NH/2),(NW/2,NH/2),(-NW/2,NH/2)]),2.4,Fr((NX,NY,z-.5)),0,dens=1.3)
 for i,(a,b) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))):rivet(f'nrivet{i}',Fr((NX+a*(NW/2-15),NY+b*(NH/2-15),z+1.9)),6.,3.5,'bolt')
 with part('meter',3):frame('m',Fr((MX,MY,z)),MW,MH,[(0,-1),(0,19),(4,23),(11,23),(14,20),(14,13)],9.,'dial','rim',1.6)
 for i,(a,b) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))):
  for k,(x) in enumerate((XL+25,XR-25)):
   if i<3:head(f'top{k}{i}_sq',Fr((x,-60.+240*i,895.5)),16.,8.,'frame')
   if i<3:f=front(x,110.+230*i,IN-.5);head(f'front{k}{i}_sq',f,16.,8.,'frame')
def model():
 body();grille('grille',front(-17.,332.),811.,462.,46.,30.,8)
 grille('ventl',Fr((XL+9,66.,661.),(0,-1,0),(0,0,1)),350.,214.,24.,13.,4);grille('ventr',Fr((XR-9,46.,661.),(0,1,0),(0,0,1)),350.,214.,24.,13.,4)
 pipes();top()
