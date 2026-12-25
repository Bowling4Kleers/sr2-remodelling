"""Long steel counter cabinet, 3748 x 664 x 1099 mm. Millimetres, x right, y away, z up, floor at 0; x and y as on the old model.
Folded steel body with a toe recess, open bays with two brown shelves at both ends behind two sliding frames each, two steel doors with bow pulls in the middle, brown laminate top with a dark grooved edge.
The panes are models of their own in the game (PI_CounterBottomGlsA01 to D01), so the frames hold an empty glazing slot."""
PIECE=4200
H=1060.;FRONT=-310.;BACK=310.;ENDS=(-1855.,1855.);BAYS=((-1816.,-779.),(779.,1816.));Z0,Z1=39.,1021.;DEEP=19.;KICK=34.
def tidy(L):
 "Closed outline without points in the middle of straight edges."
 L=np.array(L,float);L=L[:-1] if np.allclose(L[0],L[-1]) else L;p,q=L-np.roll(L,1,0),np.roll(L,-1,0)-L;L=L[np.abs(p[:,0]*q[:,1]-p[:,1]*q[:,0])>1e-6];return np.r_[L,L[:1]]
def quad(name,kind,p,q,r,s,**k):
 "Flat four sided face p q r s (around), laid out by its first side."
 p,q,r,s=(np.array(v,float) for v in(p,q,r,s));e=unit(q-p);f=unit(s-p-((s-p)@e)*e);L=np.array([p,q,r,s]);poly(name,kind,L,np.stack([(L-p)@e,(L-p)@f],1),**k)
def body():
 "Skin from the front left edge round the back to the front right edge; the joints of the back sheets are shallow grooves."
 r=2.5;c=lambda x,y,t0:[(x+r*cos(t),y+r*sin(t)) for t in np.linspace(t0,t0-pi/2,(3,2,2,2)[lod])]
 a_,b_=ENDS
 if lod>1:left=[(a_+r,FRONT),(a_,FRONT+r),(a_,BACK)];right=[(b_,BACK),(b_,FRONT+r),(b_-r,FRONT)]
 else:left=[(a_+r,FRONT)]+[(a_,FRONT+r)]+c(a_+r,BACK-r,pi);right=c(b_-r,BACK-r,pi/2)+[(b_,FRONT+r),(b_-r,FRONT)]
 mid=[]
 for x in(-927.5,0.,927.5) if lod<2 else ():mid+=[(x-2,BACK),(x,BACK-2.5),(x+2,BACK)]
 with part('body',orient=False):
  back=[left[-1]]+mid+[right[0]]
  for n,L in(('left',left),('back',back),('right',right)):
   L=np.array(L);P=np.array([[(x,y,z) for x,y in L] for z in(H+.3,KICK)]);d=np.r_[0,np.linalg.norm(np.diff(L,axis=0),axis=1).cumsum()];sheet('w'+n,'shell',P,flat=np.array([[(u,z) for u in d] for z in(H-KICK,0.)]),rows=[0,1],cols=list(range(len(L))))
  g=r;b=1.5 if lod<2 else 0.;o=np.array([(a_+g,KICK),(b_-g,KICK),(b_-g,H+.3),(a_+g,H+.3)]);h=[np.array([(x0-b,Z0-b),(x0-b,Z1+b),(x1+b,Z1+b),(x1+b,Z0-b)]) for x0,x1 in BAYS];f=lambda q:np.stack([q[:,0],0*q[:,0]+FRONT,q[:,1]],1)
  poly('front','shell',f(o),o,[(f(q),q) for q in h])
  k=FRONT+45;quad('sill','shell',(a_,k,KICK),(b_,k,KICK),(b_,FRONT,KICK),(a_,FRONT,KICK),dens=.35)
  quad('kick','kick',(a_,k,0),(b_,k,0),(b_,k,KICK),(a_,k,KICK));quad('kback','kick',(b_,BACK,0),(a_,BACK,0),(a_,BACK,KICK),(b_,BACK,KICK));quad('kl','kick',(a_,BACK,0),(a_,k,0),(a_,k,KICK),(a_,BACK,KICK));quad('kr','kick',(b_,k,0),(b_,BACK,0),(b_,BACK,KICK),(b_,k,KICK));quad('floor','kick',(a_,BACK,0),(b_,BACK,0),(b_,k,0),(a_,k,0),dens=.35)
def bay(i,x0,x1):
 with part(f'bay{i}',orient=False,share='bay'):
  C=[(x0,Z0),(x1,Z0),(x1,Z1),(x0,Z1)];O=[(x0-1.5,Z0-1.5),(x1+1.5,Z0-1.5),(x1+1.5,Z1+1.5),(x0-1.5,Z1+1.5)]
  for s,n in enumerate(('low','right','high','left')):
   p,q=C[s],C[(s+1)%4];u,v=O[s],O[(s+1)%4];w=np.hypot(q[0]-p[0],q[1]-p[1])
   P=[[(*u[:1],FRONT,u[1]),(v[0],FRONT,v[1])],[(p[0],FRONT+1.5,p[1]),(q[0],FRONT+1.5,q[1])],[(p[0],DEEP,p[1]),(q[0],DEEP,q[1])]] if lod<2 else [[(p[0],FRONT,p[1]),(q[0],FRONT,q[1])],[(p[0],DEEP,p[1]),(q[0],DEEP,q[1])]]
   T=[[(-1.5,0),(w+1.5,0)],[(0,2.1),(w,2.1)],[(0,330),(w,330)]] if lod<2 else [[(0,0),(w,0)],[(0,330),(w,330)]];P=np.array(P);T=np.array(T,float);sheet(n,'inner',P,flat=T,rows=list(range(len(P))),cols=[0,1],dens=.8)
  quad('rear','inner',(x0,DEEP,Z0),(x1,DEEP,Z0),(x1,DEEP,Z1),(x0,DEEP,Z1),dens=.8)
def box(name,kind,x,y,z,skip='',**k):
 "Plain box from x[0] to x[1] and so on; skip leaves out hidden faces: l r f b d u."
 a_,b_=x;c,d=y;e,f=z
 for n,Q in(('f',((a_,c,e),(b_,c,e),(b_,c,f),(a_,c,f))),('b',((b_,d,e),(a_,d,e),(a_,d,f),(b_,d,f))),('l',((a_,d,e),(a_,c,e),(a_,c,f),(a_,d,f))),('r',((b_,c,e),(b_,d,e),(b_,d,f),(b_,c,f))),('u',((a_,c,f),(b_,c,f),(b_,d,f),(a_,d,f))),('d',((a_,d,e),(b_,d,e),(b_,c,e),(a_,c,e)))):
  if n not in skip:quad(name+n,kind,*Q,**k)
def fittings(i,x0,x1):
 "Slotted posts, shelves with a dark front edge on clips."
 for s,x in enumerate((x0,x1)):
  for m,y in enumerate((-226.,-26.)):
   e=1 if s==0 else -1;X=(x-.3,x+2.) if s==0 else (x-2.,x+.3)
   with part(f'post{i}{s}{m}',2,share=f'post{s}',orient=lod<2):
    if lod<2:box('p','post',X,(y,y+18),(Z0-.3,Z1+.3),'du'+('l' if s==0 else 'r'))
    else:quad('p'+('r' if s==0 else 'l'),'post',*(((x+.6,y,Z0),(x+.6,y+18,Z0),(x+.6,y+18,Z1),(x+.6,y,Z1)) if s==0 else ((x-.6,y+18,Z0),(x-.6,y,Z0),(x-.6,y,Z1),(x-.6,y+18,Z1))))
 for j,z in enumerate((225.,504.3)):
  a_,b_=(x0+1.7,x1-1.7) if lod<2 else (x0-.3,x1+.3)
  with part(f'shelf{i}{j}',share='shelf'):
   b=1.2 if lod<1 else 0;f=np.array([(-255+b,z),(-255,z+b),(-255,z+14.6-b),(-255+b,z+14.6)]) if b else np.array([(-255,z),(-255,z+14.6)])
   P=np.array([[(x,y,q) for x in(a_,b_)] for y,q in f]);v=np.r_[0,np.linalg.norm(np.diff(f,axis=0),axis=1).cumsum()];sheet('edge','edge',P,flat=np.array([[(x-a_,q) for x in(a_,b_)] for q in v]),rows=list(range(len(f))),cols=[0,1])
   quad('t','top',(a_,f[-1][0],z+14.6),(b_,f[-1][0],z+14.6),(b_,18.,z+14.6),(a_,18.,z+14.6));quad('u','inner',(a_,18.,z),(b_,18.,z),(b_,f[0][0],z),(a_,f[0][0],z),dens=.5)
   if lod<3:quad('l','top',(a_,18.,z),(a_,-255+b,z),(a_,-255+b,z+14.6),(a_,18.,z+14.6),dens=.4);quad('r','top',(b_,-255+b,z),(b_,18.,z),(b_,18.,z+14.6),(b_,-255+b,z+14.6),dens=.4);quad('back','top',(b_,18.,z),(a_,18.,z),(a_,18.,z+14.6),(b_,18.,z+14.6),dens=.4)
   if lod<1:
    for s,x in enumerate((x0,x1)):
     for m,y in enumerate((-223.,-23.)):X=(x+1.7,x+17) if s==0 else (x-17,x-1.7);box(f'c{s}{m}','steel',X,(y,y+12),(z-9,z+.3),'u'+('l' if s==0 else 'r'))
def leaf(name,x0,x1,y,grip,out):
 "Sliding frame: painted steel with a black gasket round an open slot, 4 mm wide, where the pane of the game stands."
 K=[((0,0),(12,0)),((12,0),(16,1.4),(16,3.6),(12.4,3.6),(12.4,7.6),(16,7.6),(16,9.8),(12,11.4)),((12,11.4),(0,11.4)),((0,11.4),(0,0))]
 GAS=sum(np.hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(K[1],K[1][1:]))
 if lod==1:K[1]=((12,0),(16,1.4),(16,9.8),(12,11.4))
 if lod==2:K[1]=((12,0),(16,1.4),(16,9.8),(12,11.4))
 if lod>2:K[1]=((12,0),(12,11.4))
 z0,z1=Z0-.3,Z1+.3;C=[(x0,z0,1,1),(x1,z0,-1,1),(x1,z1,-1,-1),(x0,z1,1,-1)]
 with part(name,share='leaf',orient=lod<2):
  for s in range(4):
   p,q=C[s],C[(s+1)%4];w=np.hypot(q[0]-p[0],q[1]-p[1])
   for m,L in enumerate(K):
    if m==3 and lod>1 and (s in(0,2) or s==out):continue
    P=[];T=[];d=0.;last=None
    for u,v in L:
     d+=0 if last is None else np.hypot(u-last[0],v-last[1]);last=(u,v);P.append([(p[0]+p[2]*u,y+v,p[1]+p[3]*u),(q[0]+q[2]*u,y+v,q[1]+q[3]*u)]);T.append([(u,d),(w-u,d)])
    T=np.array(T,float)
    if m==1:T[...,1]*=GAS/T[...,1].max()
    sheet(f's{s}{m}','gasket' if m==1 else 'frame',np.array(P),flat=T,rows=list(range(len(L))),cols=[0,1])
 f=Fr((grip,y,560),(1,0,0),(0,0,1))
 with part('grip'+name,2,share='grip',face=(0,-1,0) if lod>1 else None):
  if lod>1:quad('g_top','steel',f(-4,-40,.5),f(4,-40,.5),f(4,40,.5),f(-4,40,.5))
  else:plate('g','steel',tidy(ring(9,84,(4.4,2.5)[lod],(4,1)[lod])),3.2,Fr((grip,y+.2,560),(1,0,0),(0,0,1)),b=.9)
def door(i,x0,x1):
 z0,z1=36.,1024.;b=[(4,-309.7),(4,-313.),(0,-313.),(0,-324.),(.7,-325.4),(2.2,-326.)] if lod<1 else [(3,-309.7),(0,-313.),(0,-324.5),(1.5,-326.)] if lod<2 else [(0,-309.7),(0,-326.)]
 C=lambda q:[(x0+q,z0+q),(x1-q,z0+q),(x1-q,z1-q),(x0+q,z1-q)];n=len(b);d=np.r_[0,[np.hypot(b[k+1][0]-b[k][0],b[k+1][1]-b[k][1]) for k in range(n-1)]].cumsum()
 with part(f'door{i}',share='door'):
  for s in range(4):
   w=(x1-x0,z1-z0)[s%2];P=np.array([[(*C(q)[m][:1],y,C(q)[m][1]) for m in(s,(s+1)%4)] for q,y in b]);sheet(f's{s}','door',P,flat=np.array([[(q,t),(w-q,t)] for (q,_),t in zip(b,d)]),rows=list(range(n)),cols=[0,1])
  q=np.array(C(b[-1][0]));poly('face','door',np.stack([q[:,0],0*q[:,0]-326,q[:,1]],1),q)
 for m,z in enumerate((z0+165,z1-165)):hinge(f'hinge{i}{m}',x1,z)
 x=x0+17.;R=11.;y1=-349.;z=(545.,647.);P=[(x,-325.7,z[0])]
 e=(5,3,1,1)[lod]
 if e>1:P+=[(x,y1+R-R*sin(t),z[0]+R-R*cos(t)) for t in np.linspace(0,pi/2,e+1)]+[(x,y1+R-R*cos(t),z[1]-R+R*sin(t)) for t in np.linspace(0,pi/2,e+1)]
 else:P+=[(x,y1,z[0]),(x,y1,z[1])]
 P+=[(x,-325.7,z[1])];P=np.array(P,float);n=(12,6,6,3)[lod]
 with part(f'pull{i}',share='pull'):
  along('r','steel',circle(5.,n=n),P,(1,0,0),caps=False,tol=.001,least=(2,4))
  if lod<1:
   for m,q in enumerate(z):turn(f'foot{m}','steel',[(8.,-.3),(8.,1.2),(7.2,2.),(4.6,2.)],Fr((x,-326,q),(1,0,0),(0,0,1)),n=12,shape=lambda t,r:1.)
def hinge(name,x,z):
 "Knuckle beside the door and its leaf on the body."
 with part(name,2,share='hinge',face=(0,-1,0)):
  if lod<2:
   box('leaf','steel',(x+5,x+24),(-311.6,-309.7),(z-32,z+32),'b')
   f=Fr((x+4.6,-315.2,z-32));turn('k','steel',[(0,0),(4.4,0),(4.4,64),(0,64)],f,n=(12,6)[lod],shape=lambda t,r:1.,tol=.001)
  else:quad('leaff','steel',(x+5,-315,z-32),(x+24,-315,z-32),(x+24,-315,z+32),(x+5,-315,z+32))
def top():
 X0,X1,Y0,Y1=-1855.,1893.,-349.,310.;t=1098.9
 b=[(0,H),(0,H+27.5),(1.6,H+29.),(1.6,H+30.5),(0,H+32.),(0,t-1.8),(.6,t-.6),(1.8,t)] if lod<1 else [(0,H),(0,t-1.5),(1.5,t)] if lod<2 else [(0,H),(0,t)]
 C=lambda q:[(X0+q,Y0+q),(X1-q,Y0+q),(X1-q,Y1-q),(X0+q,Y1-q)];d=np.r_[0,[np.hypot(b[k+1][0]-b[k][0],b[k+1][1]-b[k][1]) for k in range(len(b)-1)]].cumsum()
 with part('top'):
  for s in range(4):
   w=(X1-X0,Y1-Y0)[s%2];sheet(f's{s}','edge',np.array([[(*C(q)[m],z) for m in(s,(s+1)%4)] for q,z in b]),flat=np.array([[(q,v),(w-q,v)] for (q,_),v in zip(b,d)]),rows=list(range(len(b))),cols=[0,1])
  q=np.array(C(b[-1][0]));poly('face','top',np.c_[q,[t]*4],q);quad('lowf','edge',(X0,-308.,H),(X1,-308.,H),(X1,Y0,H),(X0,Y0,H));quad('lowr','edge',(1853.,Y1,H),(X1,Y1,H),(X1,-308.,H),(1853.,-308.,H))
def model():
 body();top()
 for i,(x0,x1) in enumerate(BAYS):
  bay(i,x0,x1);fittings(i,x0,x1);m=(x0+x1)/2;leaf(f'leaf{i}a',x0-.3,m+1.6,-294.6,x0+8,3);leaf(f'leaf{i}b',m-1.6,x1+.3,-306.,x1-8,1)
 door(0,-505.,-11.);door(1,40.,534.)
