"""Old canvas covered life ring with three cloth bands and a grab rope. Millimetres; the middle of the ring is 314 up.
Ring size, section and the uneven places of the bands are measured on the old model; the wrapped bands and rope follow the photos."""
S0=Fr((4,0,313.9),(1,0,0),(0,0,1)) # third direction = to the back
M=60;MID=(45,165,285);HALF=12.6;RC,WA,WB=222.,77.,41.
def lay(name,kind,P,uv,r,c,dens=1.):
 "Grid of points with given flat places; keeps rows r and columns c."
 r,c=list(r),list(c);uv=uv[r[0]:r[-1]+1,c[0]:c[-1]+1];P=P[r[0]:r[-1]+1,c[0]:c[-1]+1];r=[i-r[0] for i in r];c=[i-c[0] for i in c]
 uv=uv-uv.reshape(-1,2).min(0);w=len(c);key=island(name,*uv.reshape(-1,2).max(0),kind,'u',dens,M0);i=np.ix_(r,c)
 add(P[i].reshape(-1,3),[(a*w+b,a*w+b+1,a*w+w+b+1,a*w+w+b) for a in range(len(r)-1) for b in range(w-1)],uv[i].reshape(-1,2),key)
def flat(P):
 u=np.concatenate([[0],np.linalg.norm(np.diff(P,axis=1),axis=2).mean(0).cumsum()]);v=np.concatenate([[0],np.linalg.norm(np.diff(P,axis=0),axis=2).mean(1).cumsum()]);return np.stack(np.meshgrid(u,v),-1)
def section(d=0.,bump=0.,q=None):
 q=Q if q is None else q;c,s=np.cos(q),np.sin(q);a=(WA+d)*np.sign(c)*np.abs(c)**.85;b=(WB+d)*np.sign(s)*np.abs(s)**.85;return RC+a+bump*np.exp(-np.abs(b/19.)**3)*(c>0),b
def spaced():
 "Angles that put more points where the section bends, and a few at the rope."
 q=np.linspace(-pi,pi,8001);r,b=section(q=q);t=np.unwrap(np.arctan2(np.diff(b),np.diff(r)));l=np.hypot(np.diff(r),np.diff(b))
 k=np.convolve(np.abs(np.gradient(t)),np.ones(121)/121,'same')/np.maximum(l,1e-6);w=l*(np.sqrt(np.clip(k,1e-4,.05))+.10*((r[1:]>RC+50)&(np.abs(b[1:])<24)));w=(w+w[::-1])/2
 return np.interp(np.linspace(0,1,M+1),np.r_[0,w.cumsum()]/w.sum(),q)
Q=spaced();COL=(range(0,61,2),(0,7,15,22,27,30,33,38,45,53,60),(0,7,15,22,30,38,45,53,60),(0,10,20,30,40,50,60))
def sweep(name,kind,t,secs,rows,cols,edge=False):
 "Section carried round the ring; one (radius, depth) pair per angle."
 t=np.radians(t);P=np.array([S0(r*np.cos(a),r*np.sin(a),b) for a,(r,b) in zip(t,secs)]);uv=flat(P)
 if edge:d=np.linalg.norm(np.diff(P,axis=0),axis=2);uv[...,1]=np.concatenate([[0],np.maximum(d.mean(1),.6*d.max(1)).cumsum()])[:,None]
 lay(name,kind,P,uv,rows,cols)
def body():
 for i,m in enumerate(MID):
  g=0. if lod>1 else 1.2;a,b=m+HALF-g,m+120-HALF+g;t=np.linspace(a,b,31);rows=(range(0,31,2),range(0,31,3),range(0,31,5),(0,10,20,30))[lod];k=(1,1.015,1.05,1.07)[lod]
  with part(f'body{i}'):sweep('b','canvas',t,[(RC+(r-RC)*k,b*k) for r,b in [section()]*31],rows,COL[lod])
def bands():
 for i,m in enumerate(MID):
  if lod>2:
   k=1.09;s=section(0,0)
   with part(f'band{i}'):sweep('b','cloth',(m-HALF,m+HALF),[(RC+(s[0]-RC)*k,s[1]*k)]*2,(0,1),COL[lod])
   continue
  o,j=section(3.,14.),section(-2.,0.);t=np.r_[m-HALF,m-HALF,np.linspace(m-HALF+.25,m+HALF-.25,5),m+HALF,m+HALF];s=[j,section(2.,13.)]+[o]*5+[section(2.,13.),j]
  if lod==2:s=[(RC+(r-RC)*1.03,b*1.03) for r,b in s] # stays outside the ring, which is a little larger at this level
  with part(f'band{i}'):sweep('b','cloth',t,s,((0,1,3,4,5,7,8),(0,2,4,6,8),(0,2,4,6,8))[lod],COL[lod],True)
def rope():
 q=np.linspace(-2.35,2.35,9);rows=(range(0,33,2),(0,3,6,10,13,16,19,22,26,29,32),(0,6,13,19,26,32),(0,11,21,32))[lod];cols=((0,1,2,3,4,5,6,7,8),(0,2,4,6,8),(0,4,8),(0,4,8))[lod];k=(1,1.05,1.25,1.4)[lod]
 for i,m in enumerate(MID):
  t=np.linspace(m+HALF-2.5,m+120-HALF+2.5,33);d=np.minimum(t-t[0],t[-1]-t);R=296.5+6*np.exp(-(d/7.)**2)
  with part(f'rope{i}'):sweep('r','rope',t,[(r+10*k*np.cos(q),10*k*np.sin(q)) for r in R],rows,cols)
def model():body();bands();rope()
