"""Track bumper: two floor beams, leaning posts, long braces, two cross beams with a two-lipped rubber block, tie bar. Millimetres, origin on the floor under the middle, rubber toward +y as in the old model.
Places, sizes and the slight left-right difference are the old model's; new: real H sections with root fillets and thin webs, bolts with washers, foot plates, rounded rubber."""
PIECE=2600
FZ=182. # top of the floor beams
FB=((-777.5,-1),(777.5,1)) # floor beams: middle, outer side
POST=((-773.,-157.),(787.,171.)) # x at z 180.5 and at z 1248
BRACE=(((-776.5,-878.,174.),(-384.,545.,852.),-1),((790.,-878.,174.),(396.,545.,852.),1)) # foot, top, side
BOLTY=[-1088+172*i for i in range(13)]
def sec(w,h,tf,tw,r,b=2.5):
 "H section as (across, deep) with softened flange corners and root fillets; second value: columns each level keeps."
 q=[];f=[]
 def corner(x,y,dx,dy):f.append([len(q),len(q)+1]);q.extend([(x+dx[0]*b,y+dx[1]*b),(x+dy[0]*b,y+dy[1]*b)])
 def root(cx,cy,a0,a1):f.append(list(range(len(q),len(q)+4)));q.extend([(cx+r*cos(a),cy+r*sin(a)) for a in np.linspace(a0,a1,4)])
 W_,H_,T,t=w/2,h/2,h/2-tf,tw/2
 corner(-W_,-H_,(0,1),(1,0));corner(W_,-H_,(-1,0),(0,1));corner(W_,-T,(0,-1),(-1,0));root(t+r,-T+r,1.5*pi,pi);root(t+r,T-r,pi,pi/2);corner(W_,T,(-1,0),(0,-1))
 corner(W_,H_,(0,-1),(-1,0));corner(-W_,H_,(1,0),(0,-1));corner(-W_,T,(0,1),(1,0));root(-t-r,T-r,pi/2,0);root(-t-r,-T+r,0,-pi/2);corner(-W_,-T,(1,0),(0,1))
 if lod<1:c=list(range(len(q)))
 elif lod<2:c=[k for g in f for k in((g[0],g[-1]) if len(g)>2 else (g[0],))]
 else:c=[g[len(g)//2-(len(g)>2)] for g in f]
 return np.array(q+q[:1]),c+[len(q)]
def beam(name,S,a,b,X,Y,ca,cb,caps=(1,1),dens=1.):
 "H beam from a to b; X, Y are the directions across and deep; ca, cb: (point, normal) of the planes that cut its ends."
 q,c=S;a,b,X,Y=A(*a),A(*b),unit(A(*X)),unit(A(*Y));t=unit(b-a);G=[]
 for p0,n0 in(ca,cb):
  n0=A(*n0);L=a+np.outer(q[:,0],X)+np.outer(q[:,1],Y);G.append(L+np.outer(((A(*p0)-L)@n0)/(t@n0),t))
 G=np.array(G);per=np.r_[0,np.linalg.norm(np.diff(q,axis=0),axis=1).cumsum()];sheet(name,'yellow',G,tol=.001,rows=(0,1),cols=c,flat=np.stack([np.stack([per,g@t],-1) for g in G]),dens=dens)
 for k,n in((0,'a'),(1,'b')):
  if caps[k]:
   n0=A(*(ca,cb)[k][1]);u=unit(X-n0*(X@n0)/(n0@n0));v=np.cross(unit(n0),u);g=G[k][c[:-1]];poly(f'{name}_{n}','yellow',g,np.stack([g@u,g@v],-1),dens=dens)
def hexbolt(name,fr,af,h):
 "Hex head with washer, painted dark; flat far away."
 R=af/2/cos(pi/6);t=np.linspace(0,2*pi,7);stamp_(name,fr,af/2,'dark')
 if lod>2:return
 with part(name,2,orient=lod<2,face=None):
  o=np.stack([R*np.cos(t),R*np.sin(t)],1)
  if lod<1:
   w=np.linspace(0,2*pi,19);k=af*.63;sheet('w','iron',np.array([fr(k*np.cos(w),k*np.sin(w),z) for z in(-.4,4.)]),tol=.001,rows=(0,1),cols=range(19),even=True);poly('wt','iron',fr(k*np.cos(w[:-1]),k*np.sin(w[:-1]),4.),k*np.stack([np.cos(w[:-1]),np.sin(w[:-1])],1))
   sheet('side','iron',np.array([fr(o[:,0],o[:,1],z) for z in(3.6,h-2.)]),tol=.001,rows=(0,1),cols=range(7),even=True)
   key=island('crown',2*R,2*R*cos(pi/6),'iron','u',1.,M0);i=o*(1-3./R);uv=lambda a:a+A(R,R*cos(pi/6));add(np.vstack([fr(o[:,0],o[:,1],h-2.),fr(i[:,0],i[:,1],h)]),[(j,j+1,j+8,j+7) for j in range(6)]+[tuple(range(7,13))],np.vstack([uv(o),uv(i)]),key)
  else:
   if lod<2:sheet('side','iron',np.array([fr(o[:,0],o[:,1],z) for z in(-.4,h)]),tol=.001,rows=(0,1),cols=range(7),even=True)
   key=island('crown',2*R,2*R*cos(pi/6),'iron','u',1.,M0);add(fr(o[:-1,0],o[:-1,1],h if lod<2 else .5),[tuple(range(6))],o[:-1]+A(R,R*cos(pi/6)),key)
def flatplate(name,kind,L,t,F_,b):
 "Plate; from the third level on without the faces nobody can see, which lie on the part below."
 if lod<2:return plate(name,kind,L,t,F_,b=b)
 L=A(*L);_,c=sheet(name+'_edge',kind,np.array([F_(L[:,0],L[:,1],0),F_(L[:,0],L[:,1],t)]),M0,1.,'u',1.,(2,4),even=True);poly(name+'_top',kind,F_(L[c[:-1],0],L[c[:-1],1],t),L[c[:-1]])
def side(x,y,z,s):return Fr((x,y,z),(0,s,0),(0,0,1)) # looks to +x for s 1, to -x for s -1
def floor():
 for i,(x,s) in enumerate(FB):
  with part(f'floor{i}'):beam('b',sec(243,182,25,191,8),(x,-1173,91),(x,1064,91),(1,0,0),(0,0,1),((0,-1173,0),(0,1,0)),((0,1064,0),(0,1,0)))
  for j,y in enumerate(BOLTY):
   for k in(-1,1):hexbolt(f'webbolt{i}{"io"[k==s]}{j}',side(x+k*95.5,y,91.,k),46,21)
def posts():
 for i,(x0,x1) in enumerate(POST):
  t=unit(A(x1-x0,0,1067.5));X=A(t[2],0,-t[0])
  with part(f'post{i}'):beam('b',sec(139,200,20,18,12),(x0,640,180.5),(x1,640,1248),X,(0,1,0),((0,0,185),(0,0,1)),((0,0,1248),(0,0,1)),(0,1))
  xm=x0+(-4 if i else 0)
  with part(f'foot{i}'):flatplate('p','yellow',ring(226,300,6,2),14.,Fr((xm,640,180.)),2.)
  for j,(a,b) in enumerate(((-86,-127),(86,-127),(-86,127),(86,127))):hexbolt(f'footbolt{i}{j}',Fr((xm+a,640+b,194.)),29,14)
def braces():
 for i,(a,b,s) in enumerate(BRACE):
  a,b=A(*a),A(*b);t=unit(b-a);n0=unit(np.cross(t,A(115*s,0,63)));n0=n0*np.sign(n0[2]);f=np.cross(n0,t);f=f*np.sign(f[0]*s) # n0: depth, up; f: across, outward
  if not lod:print('BRACE',i,'t',t.round(5).tolist(),'up',n0.round(5).tolist(),'out',f.round(5).tolist(),'mid',((a+b)/2).round(1).tolist())
  with part(f'brace{i}'):beam('b',sec(135,203,20,18,12),a,b,f,n0,((0,0,181.6),(0,0,1)),((0,540.4,0),(0,1,0)),(0,0))
def head():
 for i,z in enumerate((820.,1142.)):
  with part(f'cross{i}'):beam('b',sec(200,206.5,20,20,12),(-581,842.75,z),(575,842.75,z),(0,0,1),(0,1,0),((-581,0,0),(1,0,0)),((575,0,0),(1,0,0)))
 P=[(943,1242),(943,720),(967,720),(967,850),(1173,892),(1098,959),(1098,1007),(1173,1084),(967,1116),(967,1242)];R=[4,4,5,14,15,22,22,15,14,5];L=rounded(P,R,5)
 with part('rubber'):
  I_=inset(L,2.5);rows=[(I_,-491.),(L,-488.5),(L,472.5),(I_,475.)];G=np.array([np.stack([q[:,0]*0+x,q[:,0],q[:,1]],1) for q,x in rows]);r,c=sheet('skin','rubber',G,even=True,rows=(0,1,2,3) if lod<2 else (0,3))
  for k,n in((0,'a'),(-1,'b')):g=G[k][c[:-1]];poly('end_'+n,'rubber',g,g[:,1:]*(1 if k else -1,1))
 for i,(x,z) in enumerate(((-411.,786.),(396.,786.),(-411.,1178.),(396.,1178.))):
  F_=Fr((x,966.5,z),(-1,0,0),(0,0,1))
  with part(f'pad{i}'):flatplate('p','iron',ring(92,92,5,2),11.,F_,1.8)
  hexbolt(f'padbolt{i}',F_.at(0,0,11.),38,18)
def tie():
 with part('tie'):plate('t','yellow',np.array([(-680,-55.5),(663,-55.5),(663,55.5),(-680,55.5),(-680,-55.5)]),40.,Fr((0,-807.5,138.)),b=2.)
def model():floor();posts();braces();head();tie()
