"""Clear zip bag with dried herb, lying flat. Outline 190 x 234 mm and the highest place (43 mm from the closed end, 44.5 mm high) are the game's. Zip at +y.
The film is one closed skin; the contents are a lumpy heap inside, pressed flat where the film touches it. The bag lies on its flat lower face."""
ip=np.interp
LX,LY=95.,117.
def soft(y,X_,V_,d):return sum(ip(y+e,X_,V_) for e in(-d,-d/2,0,d/2,d))/5
def rise(y):return np.maximum(soft(y,[-117,-113,-106,-95,-74,-50,-20,10,40,60,74,86,117],[0,.36,.68,.93,1.01,.955,.80,.58,.31,.15,.055,0,0],3.)-.075*np.clip((-112-y)/5,0,1),0)
def seamz(x,y): # height of the welded edge over the table
 a=np.clip((y-60)/45,0,1);return 6.2+(1.1*np.sin(x/21.)+.9*np.sin(x/11.+1.)-2.2)*a+1.*np.sin(y/17.+x/40.)*(1-a)
def wide(y):return LX-3.4*rise(y)**1.5-.7*(1+np.sin(y/9.))*.5*rise(y) # a full bag pulls its sides in
def deep(x,s):return LY-(2.6*(1-(x/LX)**2)*(s<0)+.5*(1+np.sin(x/13.))*.8*(s>0))
def film(u,v):
 "Upper film at u, v from -1 to 1."
 x0=u*LX;y=v*np.where(v<0,deep(x0,-1),deep(x0,1));w=wide(y)/LX;c=np.clip((np.abs(v)-.93)/.07,0,1);x=x0*(w*(1-c)+c);U=np.abs(u)
 f=np.clip(1-U**2.5,0,1)**.72;r=rise(y);b=f*r;s=seamz(x,y);edge=np.exp(-(1-U)*LX/17.)*(1-U**14)
 z=s+(44.5-6.6)*b+1.5*edge*r*np.sin(y/6.1+1.2*np.sign(u))+.9*(1-U**8)*np.clip((y-60)/25,0,1)*np.clip((LY-np.abs(y))/3,0,1)
 z=z+(.8*np.sin(x/13.+y/31.)*np.sin(y/15.-x/47.))*np.clip(b*1.6,0,1)
 return np.stack([x,y,z],-1)
def nugs(): # clumps, not closer than they are wide
 R=np.random.default_rng(7);N=[]
 for _ in range(4000):
  a,b,r=R.uniform(-78,78),R.uniform(-101,52),R.uniform(9,15.5)
  if all(np.hypot(a-q[0],b-q[1])>.70*(r+q[2]) for q in N):N.append((a,b,r,R.uniform(0,pi),R.uniform(.72,1.)))
 return N
NUG=nugs()
def heap(x,y):
 "Top of the contents: domes standing on a mound."
 h=np.full(np.shape(x),-2.6)
 for a,b,r,t,e in NUG:
  dx,dy=x-a,y-b;p,q=dx*cos(t)+dy*sin(t),(-dx*sin(t)+dy*cos(t))/e;d=(p*p+q*q)/(r*r*1.25);h=np.maximum(h,np.where(d<1,r*.50*(1-d)**.8-2.6,-2.6))
 return h
def ragged(t):return 1.6*np.sin(3*t+.6)+1.9*np.sin(7*t+2.)+1.3*np.sin(12*t+.3)
def mass(u,v,l):
 x,y=u*80.,np.where(v<0,-27+v*77.,-27+v*80.);t=np.arctan2(v,u);m=np.maximum(np.abs(u),np.abs(v));q=(np.abs(u)**7+np.abs(v)**7)**(1/7.);k=m/np.maximum(q,1e-9);k=1-(1-k)*m**2;g=1+(ragged(t)+np.where(v>0,1.5*ragged(2*t),0))/80.*m**4-.03*m**4;x=x*k*g;y=-27+(y+27)*k*g
 U=x/wide(y);top=film(np.clip(U,-1,1),np.clip(y/LY,-1,1))[...,2];body=(top-5.5)*.93+1.;h=body+heap(x,y);lim=np.minimum(top,cover(x,y,l))-(1.3,1.6,1.8,2.)[l];h=lim-np.log1p(np.exp((lim-h)/1.6))*1.6 if l<9 else h
 e=np.clip((1-m)/.33,0,1);z=2.9+np.maximum(h-2.9,1.5)*np.sqrt(np.clip(1-(1-e)**2,0,1));return np.stack([x,y,np.minimum(z,np.maximum(lim,2.9))],-1)
def loop(P):return np.concatenate([P[0,:-1],P[:-1,-1],P[-1,:0:-1],P[:0:-1,0],P[0,:1]])
def lix(n,m,r,c): # places in loop() that a level keeps
 return sorted({*c,*(m-1+i for i in r),*(m-1+n-1+(m-1-j) for j in c),*(2*(m-1)+n-1+(n-1-i) for i in r)})
GV=np.array([-1,-.985,-.955,-.915,-.86,-.78,-.69,-.59,-.48,-.36,-.24,-.12,0,.12,.24,.36,.48,.59,.69,.79,.89,1.]);GU=np.array([-1,-.965,-.90,-.80,-.67,-.51,-.34,-.17,0,.17,.34,.51,.67,.80,.90,.965,1.])
FR=(list(range(22)),[0,2,4,6,8,10,12,14,16,18,19,21],[0,2,5,9,13,17,21],[0,3,6,12,21]);FC=(list(range(17)),[0,2,3,5,8,11,13,14,16],[0,2,5,8,11,14,16],[0,3,8,13,16])
BN=17;BR=(list(range(BN)),[0,1,2,3,4,6,7,8,9,10,12,13,14,15,16],[0,2,4,6,8,10,12,14,16],[0,2,5,11,16]);BC=(BR[0],BR[1],BR[2],[0,3,13,16])
def cover(x,y,l):
 "Height of the film as coarse as level l builds it, over the point x, y."
 r,c=FR[l],FC[l];v,u=np.meshgrid(GV[r],GU[c],indexing='ij');Z=film(u,v)[...,2];U,V_=np.clip(x/wide(y),-1,1),np.clip(y/LY,-1,1);i=np.clip(np.searchsorted(GV[r],V_)-1,0,len(r)-2);j=np.clip(np.searchsorted(GU[c],U)-1,0,len(c)-2)
 a=(V_-GV[r][i])/(GV[r][i+1]-GV[r][i]);b=(U-GU[c][j])/(GU[c][j+1]-GU[c][j]);return np.minimum((Z[i,j]*(1-b)+Z[i,j+1]*b)*(1-a)+(Z[i+1,j]*(1-b)+Z[i+1,j+1]*b)*a,np.where(a+b<1,Z[i,j]+a*(Z[i+1,j]-Z[i,j])+b*(Z[i,j+1]-Z[i,j]),Z[i+1,j+1]+(1-a)*(Z[i,j+1]-Z[i+1,j+1])+(1-b)*(Z[i+1,j]-Z[i+1,j+1])))
def bag():
 v,u=np.meshgrid(GV,GU,indexing='ij');P=film(u,v);R,C=FR[lod],FC[lod]
 with part('film'):
  sheet('up','film',P,'Film',.01,rows=R,cols=C)
  L=loop(P);ix=lix(len(GV),len(GU),R,C);a=np.maximum(np.abs(L[:,:1])/LX,0);Q=L.copy();Q[:,0]*=1-13./LX;Q[:,1]*=1-13./LY;Q[:,2]=0
  sheet('low','under',np.array([L,Q]),'Film',.01,rows=[0,1],cols=ix,even=True);q=Q[ix][:-1];poly('floor','under',q,q[:,:2]*[1,-1],mat='Film')
def herb():
 t=np.linspace(-1,1,BN);t=np.sign(t)*(1-(1-np.abs(t))**1.25);v,u=np.meshgrid(t,t,indexing='ij');P=mass(u,v,lod)
 with part('herb'):
  F0=mass(u,v,0);sheet('top','herb',P,'Herb',.01,rows=BR[lod],cols=BC[lod],flat=lay(F0))
  L=loop(P);ix=lix(BN,BN,BR[lod],BC[lod]);q=L[ix][:-1];poly('low','herb',q,q[:,:2]*[1,-1],mat='Herb')
def lay(P):
 "Lengths along the heap, so the picture is not pulled on the steep sides."
 a=np.linalg.norm(np.diff(P,axis=1),axis=2);b=np.linalg.norm(np.diff(P,axis=0),axis=2);X=np.r_[0,(.5*a.mean(0)+.5*a.max(0)).cumsum()];Y=np.r_[0,(.5*b.mean(1)+.5*b.max(1)).cumsum()]
 return np.stack(np.meshgrid(X,Y),-1)
def model():bag();herb()
