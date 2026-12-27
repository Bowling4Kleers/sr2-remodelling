"""Ward: stainless kidney dish of 26 oz, drawn from one sheet, edge rolled outward and down, floor pressed up inside a foot ring. Millimetres, origin on the table under the middle, bay toward -y.
Outer size 9 7/8 x 4 1/2 x 2 1/8 in of the Polar Ware dish; form from the seller's photo of it and from the steel dish on Wikimedia's plate of three."""
exec(compile((K/"steel_file.py").read_text(encoding="utf8"),"steel_file.py","exec"))
IN=25.4;LX,LY,H=9.875*IN,4.5*IN,2.125*IN
def bean(n=720):
 "Smooth closed outline of the rolled edge: a few points off the photo, then only the slow waves of them, stretched to the published length and width."
 h=[(0,57),(34,54),(66,44.5),(94,28),(113,8),(123,-14),(122,-34),(110,-50),(90,-57),(68,-54.5),(46,-44),(24,-34.5)];q=np.array(h+[(0,-31.5)]+[(-x,y) for x,y in h[:0:-1]]);q=np.vstack([q,q[:1]])
 def even(q,m):s=np.r_[0,np.hypot(*np.diff(q,axis=0).T).cumsum()];t=np.linspace(0,s[-1],m+1)[:-1];return np.stack([np.interp(t,s,q[:,i]) for i in(0,1)],1)
 q=even(q,n);F=np.fft.fft(q[:,0]+1j*q[:,1]);k=np.abs(np.fft.fftfreq(n,1/n));w=np.fft.ifft(F*np.exp(-(k/7.5)**4));q=np.stack([w.real,w.imag],1);q=even(np.vstack([q,q[:1]]),n);lo,hi=q.min(0),q.max(0);q=(q-(lo+hi)/2)*np.array([LX,LY])/(hi-lo);return np.vstack([q,q[:1]])
B=bean();_t=np.gradient(np.vstack([B[-2],B,B[1]]),axis=0)[1:-1];NB=np.stack([_t[:,1],-_t[:,0]],1)/np.hypot(*_t.T)[:,None]
if (NB*(B-B.mean(0))).sum()<0:NB=-NB
INSET={}
def ring(d,z):
 "Parallel outline, d inward: drawn in by small steps and eased after each, so that the sharp turns at the two tips become round instead of crossing."
 if d not in INSET:
  q=B[:-1].copy();k=np.arange(-18,19);G=[(lambda a:a/a.sum())(np.exp(-(k/v)**2)) for v in(3.2,6.5)];m=max(1,int(np.ceil(d/.25)))
  for _ in range(m if d else 0):
   g=G[_*d/m>21]
   t=np.roll(q,-2,0)-np.roll(q,2,0);t/=np.hypot(*t.T)[:,None];w=np.stack([t[:,1],-t[:,0]],1);q=q-w*np.sign((w*NB[:-1]).sum())*d/m
   if d>9:q=sum(a*np.roll(q,int(i),0) for i,a in zip(k,g));e=np.vstack([q,q[:1]]);l=np.r_[0,np.hypot(*np.diff(e,axis=0).T).cumsum()];u=np.linspace(0,1,len(q)+1)[:-1]*l[-1];b=np.stack([np.interp(u,l,e[:,a]) for a in(0,1)],1);q=.985*q+.015*b
  INSET[d]=np.vstack([q,q[:1]])
 q=INSET[d];return np.c_[q,np.full(len(q),z)]
# (inward from the outer edge, height, last level that keeps this ring)
WALL=[(28,0,3),(23.6,1.3,1),(19.4,6.6,2),(6.9,50.2,3)]
RIM=[(6.9,50.2,3),(2.4,50.0,1),(.5,49.0,0),(0,50.8,1),(1.0,52.8,0),(3.3,H,2),(6.0,53.3,1),(7.8,50.6,3)]
INN=[(7.8,50.6,3),(20.2,12.2,1),(22.4,5.5,2),(25.2,2.3,0),(28.6,1.25,1),(32.4,2.0,3)]
UND=[(32.4,1.3,3),(28,0,3)]
def half(P):
 "Texture places: even columns, taken between the longest and the shorter rows so that neither the wall nor the foot is pulled long."
 x=np.concatenate([np.zeros((len(P),1)),np.linalg.norm(np.diff(P,axis=1),axis=2).cumsum(1)],1);x=x-x[:,-1:]/2;w=np.linalg.norm(np.diff(P,axis=0),axis=2).mean(1);w=(np.r_[w,0]+np.r_[0,w])**.5;x=np.repeat((x*w[:,None]).sum(0)[None]/w.sum(),len(P),0);y=np.r_[0,np.linalg.norm(np.diff(P,axis=0),axis=2).mean(1).cumsum()];return np.stack([x,np.repeat(y[:,None],P.shape[1],1)],2)
def model():
 if lod>2:INN[-1]=(36.,2.0,3);UND[0]=(36.,1.3,3) # the few sides of the last level cut corners: more room between the two walls
 c=thin(np.array([ring(0,0),ring(20,0)]).transpose(1,0,2),(.62,1.3,2.45,6.)[lod])
 with part('dish'):
  for n,q in(('out',WALL),('rim',RIM),('in',INN),('ring',UND)):P=np.array([ring(d,z) for d,z,_ in q]);sheet(n,'steel',P,flat=half(P),rows=[i for i,k in enumerate(q) if k[2]>=lod],cols=c,dens=1.4)
  for n,(d,z,_) in(('floor',INN[-1]),('under',UND[0])):
   q=ring(d,z)[c][:-1];q=q if n=='floor' else q[::-1];poly(n,'steel',q,q[:,:2]*([1,1] if n=='floor' else [-1,1]),dens=1.4)
