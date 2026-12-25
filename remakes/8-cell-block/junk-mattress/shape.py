"""Old spring mattress lying on the floor: cloth shell with rounded corners and a wave along its length. In one big patch, broad at the far end and running to a point, the padded top layer is worn away; the thin dirty cloth below sags there and shows the rings of the springs, and at a few places a rusty coil has come through. Millimetres, z up, point of the patch toward -y."""
PIECE=1800
QA,QB,QH,QW=.5,.4,.06,.0 # shares of the points: length, corners, bends of the patch, bends of the wave
NC=(96,54,42,28)
WY=np.array([-1016.,-900,-553,-250,5,240,460,905,1016]);WZ=np.array([193.,193,165,186,207,190,171,163,163]);SX=np.array([-20.,-18,-18.5,4,20,14,5,-16,-22])
def curve(x,xs,ys):
 "Smooth curve that never swings past its points."
 h=np.diff(xs);d=np.diff(ys)/h;m=np.r_[d[0],np.where(d[:-1]*d[1:]>0,2*d[:-1]*d[1:]/np.where(d[:-1]+d[1:]==0,1,d[:-1]+d[1:]),0),d[-1]];x=np.clip(x,xs[0],xs[-1]);i=np.clip(np.searchsorted(xs,x)-1,0,len(h)-1);t=(x-xs[i])/h[i]
 return ys[i]*(1+2*t)*(1-t)**2+m[i]*h[i]*t*(1-t)**2+ys[i+1]*t*t*(3-2*t)+m[i+1]*h[i]*t*t*(t-1)
def Wv(x,y,d):
 "Place on the waving mattress, d below its upper side."
 x,y,d=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float),np.asarray(d,float));return np.stack([x+curve(y,WY,SX),y,curve(y,WY,WZ)+1.6*(1+np.sin(x/170.+2.))-d],-1) # slightly uneven across, too
# worn patch seen from above
HOLE=np.array([(-566,905),(-300,928),(0,934),(250,930),(520,936),(588,800),(560,560),(600,330),(520,170),(430,-60),(330,-230),(300,-420),(180,-590),(30,-742),(-120,-640),(-230,-440),(-300,-250),(-420,-60),(-500,180),(-545,420),(-560,700)],float);CE=A(0,200)
HOLE=np.vstack([np.linspace(a,b,12,endpoint=False) for a,b in zip(HOLE,np.roll(HOLE,-1,0))]) # straight between the points
_a=np.unwrap(np.arctan2(*(HOLE-CE).T[::-1]));_r=np.hypot(*(HOLE-CE).T);_o=np.argsort(_a%(2*pi));_a,_r=(_a%(2*pi))[_o],_r[_o]
def rad0(t):return np.interp(t%(2*pi),np.r_[_a[-1]-2*pi,_a,_a[0]+2*pi],np.r_[_r[-1],_r,_r[0]])
def rad(t):return sum(w*rad0(t+a) for a,w in((-.09,.15),(-.045,.2),(0,.3),(.045,.2),(.09,.15)))
def wob(t,s,*n):return sum(np.sin(k*t+s*(i+1.7)*k)/(i+1)**.5 for i,k in enumerate(n))
def loops():
 "Matching points on the outline and on the edge of the hole."
 n=96;w,h,r=1376,2032,90;L=ring(w,h,r,24)[:-1];L=np.vstack([L,L[:1]]);D=np.vstack([np.linspace(a,b,max(2,int(np.hypot(*(b-a))/6)),endpoint=False) for a,b in zip(L,L[1:])]);D=np.vstack([D,D[:1]])
 d=np.diff(D,axis=0);l=np.hypot(*d.T);b=np.abs(np.angle(np.exp(1j*np.diff(np.unwrap(np.arctan2(d[:,1],d[:,0])),append=0))));b[-1]=0;ang=np.abs(np.diff(np.unwrap(np.arctan2(*(D-CE).T[::-1]))));tq=np.unwrap(np.arctan2(*(D-CE).T[::-1]));q=CE+rad(tq)[:,None]*np.stack([np.cos(tq),np.sin(tq)],1);v=np.diff(np.vstack([q,q[1:2]]),axis=0);bh=np.convolve(np.abs(np.angle(np.exp(1j*np.diff(np.unwrap(np.arctan2(v[:,1],v[:,0])))))),np.ones(9)/9,'same')
 bw=sum(np.abs(np.gradient(np.gradient(curve(D[:,1],WY,U),D0_),D0_)) for U,D0_ in((WZ,np.arange(len(D))*6.),(SX,np.arange(len(D))*6.)))[:-1];bw=np.convolve(bw,np.ones(15)/15,'same')
 e=np.r_[0,np.cumsum(QA*l/l.sum()+QB*b/b.sum()+.04*ang/ang.sum()+QH*bh/bh.sum()+QW*bw/bw.sum())];k=np.linspace(0,1,n+1)*e[-1]
 O=np.stack([np.interp(k,e,D[:,i]) for i in(0,1)],1);O[-1]=O[0];t=np.arctan2(*(O-CE).T[::-1]);H=CE+(rad(t)+7*wob(t,1.3,5,9))[:,None]*np.stack([np.cos(t),np.sin(t)],1);H[-1]=H[0];loops.s=np.interp(k,e,np.r_[0,np.cumsum(l)])
 # far levels keep the points that matter: the one whose loss moves the outline, the hole or the foam's edge least goes first
 K=list(range(n+1));S=[O*.8,H];Z={0,n//4,n//2,3*n//4,n} # the side strip is cut at these
 def cost(j):
  a,m,b=K[j-1],K[j],K[j+1];return max(abs(float(np.cross(np.r_[q[b]-q[a],0],np.r_[q[i]-q[a],0])[2]))/max(1.,float(np.hypot(*(q[b]-q[a])))) for q in S for i in range(a+1,b))
 while len(K)>NC[lod]+1:K.pop(1+int(np.argmin([1e9 if K[j] in Z else cost(j) for j in range(1,len(K)-1)])))
 loops.cut=[K.index(z) for z in sorted(Z)]
 loops.s=loops.s[K];return O[K],H[K],t[K]
def edge(t):
 "Direction away from the hole at each point of its edge."
 q=lambda v:CE+rad(v)[:,None]*np.stack([np.cos(v),np.sin(v)],1);d=q(t+.07)-q(t-.07);n=np.stack([d[:,1],-d[:,0]],1);n/=np.hypot(*n.T)[:,None];n[-1]=n[0];return n
def skin():
 O,H,t=loops();v=O-H;L=np.hypot(*v.T)[:,None];u=v/L;n=np.gradient(np.vstack([O[-2],O,O[1]]),axis=0)[1:-1];n=np.stack([n[:,1],-n[:,0]],1);n/=np.hypot(*n.T)[:,None];n[-1]=n[0]
 nh=edge(t);g=lambda a,k:np.minimum(a,k*L);w0=nh*-25
 lip=1.2+1.1*wob(t,.6,5,11)
 puff=lambda P:-7*np.sin(P[:,0]/118+.6)*np.sin(P[:,1]/131)
 at=lambda P,d,e=0:(P+e,Wv(P[:,0],P[:,1],d));m=lambda s:H+v*s
 if lod<1:R=[at(H+w0,9.6),at(H+nh*3,2.-lip),at(H+nh*g(42,.27),-1.),at(m(.45),puff(m(.45))),at(m(.70)-n*g(20,.05),puff(m(.72))),at(O-n*g(42,.25),-.9),*[at(O-n*(2+18*(1-np.sin(a))),.8+18*(1-np.cos(a)),n*18*(a-np.sin(a))) for a in np.radians([0,22.5,45,67.5,90])]]
 elif lod<2:R=[at(H+w0,9.6),at(H+nh*5,.6-lip),at(H+nh*g(40,.3),0.),at(m(.6),puff(m(.6))),at(O-n*g(34,.3),2.),at(O-n*2,18.8,n*10.3)]
 elif lod<3:R=[at(H+w0,9.6),at(H+nh*5,.6-lip),at(H+nh*g(40,.3),0.),at(O-n*g(34,.3),2.),at(O-n*2,18.8,n*10.3)]
 else:R=[at(H+w0,12.5),at(H,-1.),at(O-n*g(26,.3),2.),at(O-n*2,18.8,n*10.3)]
 with part('cloth',face=(0,0,1)):sheet('top','cloth',np.array([p for _,p in R]),tol=.01,rows=range(len(R)),flat=np.array([q for q,_ in R]),grain='u')
 S=[(-2,18.8),(1.5,23.),(3,29),(5.5,82.),(3,134.),(1.5,140),(-2,144.)] if lod<1 else [(-2,18.8),(5,82.),(-2,144.)] if lod<2 else [(-2,18.8),(5,82.),(-2,144.)] if lod<3 else [(-2,18.8),(-2,144.)]
 e=np.array([Wv(*(O+n*a).T,d) for a,d in S]);q=np.r_[0,np.hypot(*np.diff(O,axis=0).T).cumsum()];Y=np.r_[0,np.abs(np.diff([d for _,d in S])).cumsum()]
 with part('side'):
  for k,(a,b) in enumerate(zip(loops.cut,loops.cut[1:])):
   sheet(f's{k}','cloth',e[:,a:b+1],tol=.01,rows=range(len(S)),flat=np.array([np.column_stack([loops.s,0*loops.s+d]) for _,d in S])[:,a:b+1],grain='u')
   if lod<1:isl[f'side/s{k}'].update(root='side/s',at=(float(loops.s[a]),0.),span=(float(loops.s[-1]),126.))
  B=[(-2,144.),(-2.4,150.),(-4.6,155.8),(-9,160.4),(-15,162.6),(-22,163.2),(-80,156.2)] if lod<1 else [(-2,144.),(-14,158.),(-60,163.)] if lod<2 else [(-2,144.),(-60,163.)]
  b_=[np.column_stack([O+n*a]) for a,_ in B];Q=np.array([Wv(*(O+n*a).T,d) for a,d in B]);h=(3,1,0,0)[lod]
  if h:sheet('u','cloth',Q[:h+1],tol=.01,rows=range(h+1),even=True,grain='u',dens=.4)
  sheet('v','cloth',Q[h:],tol=.01,rows=range(len(B)-h),grain='u',dens=.4,flat=np.array(b_[h:])*A(1,-1))
 y=np.array([-964.,-900,-553,-250,5,240,460,905,964]);w=np.interp(np.abs(y),[0,926,964],[640,640,602])
 with part('under',face=(0,0,-1)):
  if lod>0:q=(O+n*-60)[:-1];poly('b','cloth',Wv(*q.T,163.),q)
  else:sheet('b','cloth',np.stack([Wv(-w,y,157.),Wv(w,y,157.)],1),tol=.01,rows=range(len(y)),dens=.37)
def sides(y):
 "Left and right edge of the worn patch at a height y."
 t=np.linspace(0,2*pi,1441);P=CE+rad(t)[:,None]*np.stack([np.cos(t),np.sin(t)],1);a=t<=pi/2;b=t>=3*pi/2;R=np.vstack([P[b],P[a]]);L=P[~a&~b][::-1];return np.interp(y,L[:,1],L[:,0]),np.interp(y,R[:,1],R[:,0])
def across(y):l,r=sides(np.clip(y,-738,872));return l-34,r+34
def sag(k,y):return 6.8+np.sin(pi*np.clip(k,0,1))*(5.5+3.5*np.sin(y/230.+1.)) # how far the worn cloth lies below the padded top
def pad():
 "The thin cloth that is left where the padding is gone. Its edge runs under the padded layer."
 y=np.linspace(-776,972,(16,12,10,9)[lod]);l,r=across(y);k=np.linspace(0,1,(5,5,4,3)[lod]);x=l[:,None]*(1-k)+r[:,None]*k;Y=np.repeat(y[:,None],len(k),1)
 with part('pad',face=(0,0,1)):sheet('p','pad',Wv(x,Y,sag(k[None],Y)),tol=.01,rows=range(len(y)),cols=range(len(k)),flat=np.stack([x,Y],-1),grain='u',dens=1.25)
# springs below the cloth, on the grid of the old picture; the same list stands in paint.py
def spots():
 g=np.random.default_rng(12);R=[]
 for j in range(15):
  for i in range(8):
   x,y=-493+153*i+g.normal(0,6),847-107*j+g.normal(0,5);R.append((j,i,x,y,g.uniform(45,49),g.uniform(0,2*pi),g.uniform(.4,1.)))
 return [q for q in R if max(sides(q[3]+40)[0],sides(q[3]-40)[0],sides(q[3])[0])+58<q[2]<min(sides(q[3]+40)[1],sides(q[3]-40)[1],sides(q[3])[1])-58]
# where a coil has come through: row, column -> middle of the bare arc and its length in degrees
OPEN={(0,2):(200,330),(0,5):(60,170),(2,1):(300,150),(3,5):(110,320),(5,2):(20,190),(6,4):(250,140),(7,6):(160,200),(8,3):(320,330),(10,4):(80,180),(11,2):(210,150),(13,3):(30,300)}
def springs():
 for j,i,x,y,R,s,a in spots():
  if (j,i) not in OPEN:continue
  m,L=np.radians(OPEN[j,i]);n=max(3,int(np.ceil(np.degrees(L)/(15,30,60,60)[lod])));t=np.linspace(m-L/2,m+L/2,n+1);u=np.abs(t-m)/(L/2)
  up=1.6+3.4*np.cos((t-m)/2)**2;up=np.where(u>.999,-5.,up);X,Y=x+R*np.cos(t),y+R*np.sin(t);l,r=across(Y);P=Wv(X,Y,sag((X-l)/(r-l),Y)-up);T=2.7;q=np.linspace(0,2*pi,(6,4,3,3)[lod]+1)
  with part(f'spring{j}_{i}',2):along('w','wire',np.stack([T*np.cos(q),T*np.sin(q)],1),[tuple(p) for p in P],[(np.cos(v),np.sin(v),0) for v in t],tol=.01,least=(2,4 if lod<2 else 3),caps=False,dens=1.2)
def model():
 skin();pad();springs()
