"""Coffee mug (game object CupCoffeeA07): straight heavy stoneware mug, thrown and glazed, with a pulled strap handle at the back. Millimetres, z up, floor 0. Middle of the mug, height, inner bottom and the handle's bends are measured on the old model, a six-sided tube."""
PIECE=2000
CY=-16.;RAD=44.5
# lip 6 mm thick with a nearly flat top; far away the same points lie on two plain corners, so the lip stays as wide and flat as the old model's
RIM=lambda far:[(43.92,91.9),(43.91,93.),(43.9,93.7),(43.,93.7),(40.2,93.7),(39.3,93.7),(39.29,93.),(39.27,91.9)] if far else [(44.6,91.9),(44.45,93.),(43.9,93.7),(43.,94.),(40.2,94.),(39.3,93.7),(38.6,91.9)]
PROF=lambda:[(0,3.2),(33.8,3.2),(35.6,.5),(36.8,0),(40.2,0),(42.2,1.1),(43.8,4.4),(44.5,9.)]+RIM(lod>1)+[(38.5,21.),(37.3,16.2),(33.8,13.),(28.5,12.),(0,12.)]
def mug():
 with part('mug'):turn('m','glaze',PROF(),W.at(0,CY,0),(32,32,64,64)[lod],tol=(.45,.5,.6,.45)[lod],shape=lambda t,r:1.) # 32, 16, 16, 8 sides; the outline stays finer than the wall is thick, so the rim keeps its width at every level
BEND=np.array([(22.,81.),(35.,80.6),(47.,76.4),(54.6,66.5),(56.4,54.),(52.6,41.5),(44.,31.4),(33.,25.6),(22.,22.)]) # y, z of the middle line
WIDE=np.array([9.6,7.7,7.0,6.8,6.7,6.7,6.8,7.6,9.4]);THICK=np.array([7.,5.,4.5,4.3,4.2,4.2,4.3,4.8,6.6])
def smooth(t,y,x):
 "Natural cubic curve."
 y=y.reshape(len(t),-1);n_=len(t);h=np.diff(t);M=np.eye(n_);R=np.zeros(y.shape);d=np.diff(y,axis=0)/h[:,None]
 for i in range(1,n_-1):M[i,i-1:i+2]=h[i-1],2*(h[i-1]+h[i]),h[i];R[i]=6*(d[i]-d[i-1])
 m=np.linalg.solve(M,R);i=np.clip(np.searchsorted(t,x)-1,0,n_-2);k=h[i][:,None];a=(t[i+1]-x)[:,None];b=(x-t[i])[:,None]
 return m[i]*a**3/(6*k)+m[i+1]*b**3/(6*k)+(y[i]/k-m[i]*k/6)*a+(y[i+1]/k-m[i+1]*k/6)*b
def handle():
 t=np.r_[0,np.hypot(*np.diff(BEND,axis=0).T).cumsum()];N,M=48,24;x=np.linspace(0,t[-1],N+1);C=smooth(t,BEND,x);w,h=smooth(t,WIDE,x)[:,0],smooth(t,THICK,x)[:,0]
 T=np.gradient(C,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];O=np.stack([-T[:,1],T[:,0]],1);a=np.linspace(0,2*pi,M+1)-pi/2 # the seam of the strip lies on the inner side
 sg=lambda v,p:np.sign(v)*np.abs(v)**p;X=w[:,None]*sg(np.cos(a),.8);H=h[:,None]*sg(np.sin(a),.9);P=np.stack([X,C[:,:1]+O[:,:1]*H,C[:,1:]+O[:,1:]*H],-1)
 deep=RAD-1.3
 def on(i,j): # where the outline meets the wall, 1.3 mm inside it
  y=CY+np.sqrt(deep**2-X[i]**2);k=T[i];s=(y-P[i,:,1])/k[0];q=P[i].copy();q[:,1]+=s*k[0];q[:,2]+=s*k[1];return q
 inside=lambda i:(np.hypot(P[i,:,0],P[i,:,1]-CY)<deep+.3).any()
 i0=next(i for i in range(N) if not inside(i));i1=next(i for i in range(N,0,-1) if not inside(i));P=np.concatenate([on(i0,0)[None],P[i0:i1+1],on(i1,0)[None]]);n_=len(P)-1
 r=np.unique(np.rint(np.linspace(0,n_,(14,9,5,4)[lod]+1)).astype(int));c=np.arange(0,M+1,(2,3,4,6)[lod])
 with part('handle'):sheet('h','glaze',P,tol=.01,rows=r,cols=c,grain='v',even=True)
def model():
 mug();handle()
