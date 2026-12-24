"""Street hockey stick standing on its knob: wooden shaft, white plastic blade with four slots, black taped grip. Millimetres, front toward -y.
Outline, widths, sideways curve and slots are the old model's. New: round edges, slots cut right through, a blade socket round the shaft with two screws, wound tape."""
PIECE=480
X0,Y0=139.,3.
#   inner edge x z, outer edge x z, middle y inner outer, thickness inner outer
ST=A((118,1386,160,1386,3,3,32,32),(118.5,1455,159.5,1455,3.2,3.2,25,25),(118,1522,160,1522,2.5,3.2,19,18),(106,1560,163,1571,-2,3,17.5,15.5),(74,1598,139,1631,-8.5,-5.5,17,15),(30,1641,80,1694,-14,-12,16,14),(-31,1692,19,1749,-16.5,-15.5,15,13),(-97,1738,-48,1798,-10.5,-10.5,13,13),(-150,1772,-104,1833,-1.5,-1.5,12,12),(-172,1786,-126,1848,3.,3.,12,12))
MID=(ST[:,:2]+ST[:,2:4])/2;SS=np.concatenate([[0],np.linalg.norm(np.diff(MID,axis=0),axis=1).cumsum()])
def spline(x,Y,q):
 "Natural cubic through the stations."
 n=len(x);h=np.diff(x);M=np.eye(n);R=np.zeros_like(Y)
 for i in range(1,n-1):M[i,i-1:i+2]=h[i-1],2*(h[i-1]+h[i]),h[i];R[i]=6*((Y[i+1]-Y[i])/h[i]-(Y[i]-Y[i-1])/h[i-1])
 m=np.linalg.solve(M,R);q=np.asarray(q,float);i=np.clip(np.searchsorted(x,q)-1,0,n-2);a=((x[i+1]-q)/h[i])[...,None];b=1-a;return a*Y[i]+b*Y[i+1]+((a**3-a)*m[i]+(b**3-b)*m[i+1])*(h[i]**2)[...,None]/6
def at(s,w,d):
 "Point of the blade: s along, w mm from the inner edge, d mm behind the front face (d<0: that far in front of the back face)."
 s,w,d=np.broadcast_arrays(np.asarray(s,float),w,d);q=spline(SS,ST,s);I,O=q[...,:2],q[...,2:4];f=w/np.linalg.norm(O-I,axis=-1);p=I+(O-I)*f[...,None];y=q[...,4]+(q[...,5]-q[...,4])*f;t=q[...,6]+(q[...,7]-q[...,6])*f
 return np.stack([p[...,0],np.where(d<0,y+t/2+d+1e-9,y-t/2+d),p[...,1]],-1)
def width(s):q=spline(SS,ST,s);return np.linalg.norm(q[...,2:4]-q[...,:2],axis=-1)
E1=unit(A(-.77,.64));E2=A(.64,.77)
def flat(P):return np.stack([P[...,[0,2]]@E1,P[...,[0,2]]@E2],-1)
def near(x,z,w):
 "The place along the blade whose point w mm from the inner edge lies closest to x, z."
 q=np.linspace(150,SS[-1],900);p=at(q,w,0.);return q[np.hypot(p[:,0]-x,p[:,2]-z).argmin()]
HW=16.5;HOLES=[near(x,z,HW) for x,z in((84,1604),(33,1655),(-30,1705),(-104,1752))];RT=26.;SE=near(-166,1801,30.)
def columns():
 c=[0.,45.,90.,136.,148.,157.,165.,173.,181.,190.];h=HOLES
 for k in h:c+=[k-26,k,k+26]
 c+=[h[0]-34,h[0]-13] # the outside of the heel bends most here
 c=sorted(c);c=[v for i,v in enumerate(c) if i<1 or v-c[i-1]>5 or min(abs(v-k) for k in h)<27];c=[v for v in c if v<=h[0]-26-6 or v>=h[0]-26.01]
 e=[SE-RT+RT*sin(t) for t in np.radians((0,23,45,67))];return np.array([v for v in c if v<e[0]-6]+e+[SE])
def blade():
 C=columns();W_=width(C);cut=np.where(C>SE-RT,RT-np.sqrt(np.maximum(RT**2-(C-SE+RT)**2,0)),0.);r=2.;n=len(C);sq=lod>1;a_=np.arcsin(np.clip((C-SE+RT)/RT,0,1))
 def edge(side):
  "Six rows round one long edge, front to back, set in square to the outline, also round the toe."
  w=[r,.45,0,0,.45,r];d=[0,.3,r,-r,-.3,-1e-9]
  if sq:w=[0]*6;d=[0]*3+[-1e-9]*3
  o=[]
  for a,b in zip(w,d):x=cut+a*np.cos(a_);o.append(at(C-a*np.sin(a_),W_-x if side else x,b))
  return np.array(o)
 I,O=edge(0),edge(1);keep=np.arange(n) if lod<1 else thin(np.stack([I[0],I[5],O[0],O[5]],1),(0,.9,2.4,5.)[lod]);R=[tuple(range(6)),(0,2,3,5),(0,5),(0,5)][lod];lo=None
 with part('blade'):
  for nm,E in(('in',I),('out',O)):
   u=np.concatenate([[0],np.linalg.norm(np.diff(E[2],axis=0),axis=1).cumsum()]);th=spline(SS,ST,C)[:,6 if nm=='in' else 7]/2-r;v=np.array([16.1-th-q for q in A(2,1,0)*1.53]+[16.1+th+q for q in A(0,1,2)*1.53]);G=E[list(R)][:,keep];m=len(keep);T=np.stack(np.broadcast_arrays(u[keep][None],v[list(R)][:,keep]),-1).reshape(-1,2)
   add(G.reshape(-1,3),[(i*m+j,i*m+j+1,i*m+m+j+1,i*m+m+j) for i in range(len(R)-1) for j in range(m-1)],T,island(nm,u[-1],32.2,'white','u',1.,M0))
  for nm,row in(('front',0),('back',5)):
   L=[I[row],O[row]];G=np.array(L)[:,keep];m=len(keep);F0=flat(np.concatenate([I[row],O[row]]));lo,hi=F0.min(0)-1,F0.max(0)+1;V=list(G.reshape(-1,3));T=[]
   skip={}
   if lod<1:
    for h in HOLES:
     a,b=[int(np.abs(C-q).argmin()) for q in(h-26,h+26)]
     for j in range(a,b):skip[j]=1
     t=np.linspace(0,2*pi,17)[:-1];s_=h+20*np.cos(t);w_=HW+6.2*np.sin(t);H=at(s_,w_,0. if row<1 else -1e-9);g=len(V);V+=list(H)
     # ring between the oval and the cell round it, by angle
     bd=[(j,C[j],2.) for j in range(a,b+1)]+[(m+j,C[j],W_[j]-2) for j in range(b,a-1,-1)];ba=[np.arctan2((w-HW)/6.2,(s-h)/20)%(2*pi) for _,s,w in bd];o=np.argsort(ba);bd=[bd[i][0] for i in o];ba=np.array(ba)[o];i=j=0;nb,nh=len(bd),16
     off=int(np.argmin(np.abs((ba-0+pi)%(2*pi)-pi)));bd=bd[off:]+bd[:off];ba=np.concatenate([ba[off:],ba[:off]+2*pi]);ba=ba-2*pi*(ba[0]>pi)
     while i<nb or j<nh:
      e0,e1=(ba[i] if i<nb else 9.),(ba[i+1] if i+1<nb else ba[0]+2*pi);na=(e0+e1)/2;na=round(na/pi)*pi if e1-e0>1.7 else na;nt=t[j+1] if j+1<nh else 2*pi
      if j>=nh or(i<nb and na<=(t[j]+nt)/2):T.append((bd[i%nb],bd[(i+1)%nb],g+j%nh));i+=1
      else:T.append((g+(j+1)%nh,g+j%nh,bd[i%nb]));j+=1
   for i in range(len(L)-1):
    for j in range(m-1):
     if j not in skip:T.append((i*m+j,i*m+j+1,i*m+m+j+1,i*m+m+j))
   V=np.array(V);key=island(nm,*(hi-lo),'white','u',1.,M0);add(V,T,flat(V)-lo,key)
   if lod<1:
    t=np.linspace(0,2*pi,25)[:-1];isl[key]['holes']=[(flat(at(h+20*np.cos(t),HW+6.2*np.sin(t),0.))-lo).round(3).tolist() for h in HOLES]
  if lod<1:
   for q,h in enumerate(HOLES):t=np.linspace(0,2*pi,17);sheet(f'slot{q}','white',np.array([at(h+20*np.cos(t),HW+6.2*np.sin(t),d) for d in(0.,-1e-9)]),tol=.001,cols=range(17),grain='u',even=True)
  Q=np.array([I[i][0] for i in R]+[O[i][0] for i in R[::-1]]);poly('sock','white',Q,np.stack([Q[:,0],Q[:,1]],-1),dens=.8)
  G=np.array([[I[i][-1],O[i][-1]] for i in R]);l=np.linalg.norm(O[2][-1]-I[2][-1]);add(G.reshape(-1,3),[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(R)-1)],[(x,v[i][-1]) for i in R for x in(0.,l)],island('toe',l,32.2,'white','u',1.,M0))
 for i,s in enumerate((28.,72.)):
  a,b,c=at(s,20.5,0.),at(s,30.,0.),at(s+20,20.5,0.);screw(f'screw{i}',Fr(a,b-a,np.cross(np.cross(b-a,c-a),b-a)*1.),4.6,1.9)
CO=(tuple(range(12))+(13,),(0,2,3,5,6,8,9,11,13),(0,2,3,5,6,8,9,11,13),(0,2,3,5,6,8,9,11,13))
def tube(n,kind,rows,caps=(1,1),keep=None):
 "Rows of (z, width, depth, corner) as a closed skin."
 L=[ring(w,h,r,2) for _,w,h,r in rows];P_=np.array([W(l[:,0]+X0,l[:,1]+Y0,z) for l,(z,*_) in zip(L,rows)]);r,c=sheet(n,kind,P_,tol=.3,rows=keep,cols=CO[lod],grain='v',even=True)
 for i,m in((0,'a'),(-1,'b')):
  if caps[i]:q=list(c[:-1]);l=L[i][q];poly(n+'_'+m,kind,P_[i][q],l*A(1 if i else -1,1),dens=.8)
def model():
 with part('shaft'):tube('w','wood',[(165.,40,30,4.),(1400.,40,30,4.)])
 with part('grip'):tube('t','cloth',[(0.,48,35,6.),(1.6,52,39,7.),(5.,54,41,7.5),(33.,54,41,7.5),(38.,52.6,39.6,7.4),(46.,44.5,34.5,5.2),(50.,42.8,32.8,4.8),(173.,42.8,32.8,4.8)],keep=(None,None,(0,2,3,6,7),(0,2,3,6,7))[lod] if lod else range(8))
 blade()
