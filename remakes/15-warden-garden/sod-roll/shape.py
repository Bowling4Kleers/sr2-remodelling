"""Rolled piece of lawn on its side, axis along x. Millimetres, floor at z 0. Size and domed ends as in the old model.
New: the ends are one true spiral, soil outside and grass inside of every turn, and the last turn ends in a cut edge near the ground at the front."""
PIECE=2600
R,T,N,A0,BUL,FL=236.,44.,4,np.radians(205.),5.,-237. # radius of the end edge, layer, turns, where the cut edge is, belly, ground
C=52;WR=(0.,.14,.60,1.);WX=(-7.,0.,1.,-9.) # steps per turn; across a layer: place and how far it stands out
JIT=(0.,3.,-3.,4.)
def ramp(s):f=s-np.floor(s);t=np.clip((f-.3)/.7,0,1);return np.floor(s)+t*t*(3-2*t)
def rad(s):return R-T*ramp(np.asarray(s,float)+1e-9)
def yz(r,s):t=A0-2*pi*np.asarray(s,float);return r*np.cos(t),np.maximum(r*np.sin(t),FL)-FL
def out(r,w,s):k=np.minimum(np.floor(np.asarray(s,float)+1e-6).astype(int),N-1);g=np.clip((N-np.asarray(s,float))*.62,0,1);return 271.+17.*(1-r/R)-7.+g*(np.interp(w,WR,WX)+7.+A(*JIT)[k]*np.sin(pi*np.clip(w,0,1))) # the relief fades toward the heart
def at(s,w):r=rad(s)-T*w;return r,out(r,w,s)
def end(i,e):
 V=[];F=[];ix={}
 def v(s,w):
  if w==1. and s+1<N+1e-6:s,w=s+1,0. # the inside of a turn is the outside of the next
  k=(round(s*C),w)
  if k not in ix:r,x=at(s,w);y,z=yz(r,s);ix[k]=len(V);V.append((e*x,y,z))
  return ix[k]
 q=lambda *a:F.append(a if e<0 else a[::-1])
 if lod<1:
  for t in range(N):
   for j in range(len(WR)-1):
    a,b=WR[j],WR[j+1];wide=2 if t>0 else 1
    if t==1 and j==0:
     for c in range(0,C,2):s0,s1,s2=[t+(c+d)/C for d in(0,1,2)];q(v(s0,a),v(s1,a),v(s0,b));q(v(s1,a),v(s2,b),v(s0,b));q(v(s1,a),v(s2,a),v(s2,b))
    else:
     for c in range(0,C,wide):s0,s1=t+c/C,t+(c+wide)/C;q(v(s0,a),v(s1,a),v(s1,b),v(s0,b))
  # the heart: a fan from the innermost corner
  I=[v(N-1+c/C,1.) for c in range(0,C+1,2)];cut=[v(N,w) for w in WR];ap=I[-1] if I[-1]!=cut[-1] else cut[-1]
  L=[v(N,w) for w in WR[::-1]] # from the innermost corner out to the start
  p1=v(N-1+2/C,1.)
  for g,h in zip(L,L[1:]):q(p1,g,h)
  I=[v(N-1+c/C,1.) for c in range(2,C,2)]
  for g,h in zip(I,I[1:]):q(L[0],g,h)
 else:
  st=(1,2,2,4)[lod];S=[c/C for c in range(0,C+1,st)];o=[]
  for s in S:r,x=at(s,0.);y,z=yz(r,s);o.append(len(V));V.append((e*(x+(3. if lod<3 else 0.)),y,z))
  if lod<3: # a smaller ring in between, so no corner carries too many triangles
   K=[]
   for t in S[:-1:2]:y,z=yz(105.,t);K.append(len(V));V.append((e*284.,y,z))
   n=len(K);O=o[:-1]
   for j in range(n):a,b,c=O[2*j],O[2*j+1],(O[2*j+2] if 2*j+2<len(O) else o[-1]);q(a,b,K[j]);q(b,c,K[(j+1)%n]);q(b,K[(j+1)%n],K[j])
   q(o[-1],o[0],K[0]);L=list(range(n));lo,hi=0,n-1 # zigzag across the middle
   while hi-lo>1:
    q(K[lo],K[lo+1],K[hi]);lo+=1
    if hi-lo>1:q(K[lo],K[hi-1],K[hi]);hi-=1
  else:
   m=len(V);V.append((e*286.,0.,-FL))
   for g,h in zip(o,o[1:]):q(m,g,h)
   q(m,o[-1],o[0])
 V=np.array(V);uv=V[:,1:]-A(-R,0.)
 with part(f'end{i}',3,orient=False,share='end'):add(V,F,uv,island('e',2*R,2*R,'ends','u',1.15,M0))
def skin():
 s=np.arange(C+1)/C;r=rad(s);X=(264.,226.,86.,-70.,-226.,-264.);B=(0.,BUL,BUL+1,BUL,BUL,0.);y0,z0=yz(r,s);u=np.append(0,np.hypot(np.diff(y0),np.diff(z0))).cumsum();P=[]
 for x,b in zip(X,B):
  n=(1.6*np.sin(2*pi*2*s+x/60)+.6*np.sin(2*pi*3*s-x/41+1))*(b>0)*np.sin(pi*np.clip(s,0,1))**.5;y,z=yz(r+b+n,s);P.append(np.column_stack([0*y+(x if abs(x)<264 else np.sign(x)*(at(s,0.)[1]+(3. if lod in(1,2) else 0.))),y,z]))
 P=np.array(P);co=range(0,C+1,(1,2,2,4)[lod]);ro=(range(6),(0,1,4,5),(0,1,4,5),(0,5))[lod]
 with part('skin',3,orient=False):
  sheet('s','skin',P,tol=.001,rows=ro,cols=co,flat=np.stack(np.meshgrid(u,A(*X)*-1),-1),grain='u')
  # cut edge of the sheet, facing the ground
  Q=[]
  for x,b in zip(X[::-1],B[::-1]):r_,x_=at(np.zeros(4),A(*WR));y,z=yz(r_+b,np.zeros(4));Q.append(np.column_stack([np.where(abs(x)<264,x,np.sign(x)*(x_+(3. if lod in(1,2) else 0.))),y,z]))
  sheet('c','cut',np.array(Q),tol=.001,rows=(range(6),(0,1,4,5),(0,1,4,5),(0,5))[lod],cols=range(4) if lod<1 else (0,3),flat=np.stack(np.meshgrid(A(*WR)*T,A(*X)*-1),-1))
def model():end(0,-1);end(1,1);skin()
