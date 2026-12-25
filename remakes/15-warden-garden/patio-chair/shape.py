"""Garden armchair: round topped back frame with three slats, front legs bent over into the arms, tufted cushion. Millimetres, front towards -y.
Outline, slats, L shaped front legs and cushion place are the old model's. New: one smooth bent back frame, arms in one curve, seat of rails and seven slats with corner blocks, cushion with piping and four buttons."""
PIECE=2500
def smooth(P,n):
 "Even points on a soft curve through P (natural cubic over length)."
 P=np.array(P,float);x=np.r_[0,np.linalg.norm(np.diff(P[:,:3],axis=0),axis=1).cumsum()];m_=len(x);h=np.diff(x);M=np.eye(m_);R=np.zeros_like(P)
 for i in range(1,m_-1):M[i,i-1:i+2]=h[i-1],2*(h[i-1]+h[i]),h[i];R[i]=6*((P[i+1]-P[i])/h[i]-(P[i]-P[i-1])/h[i-1])
 m=np.linalg.solve(M,R);q=np.linspace(0,x[-1],n);i=np.clip(np.searchsorted(x,q)-1,0,m_-2);a=((x[i+1]-q)/h[i])[:,None];b=1-a;return a*P[i]+b*P[i+1]+((a**3-a)*m[i]+(b**3-b)*m[i+1])*(h[i]**2)[:,None]/6
def box(w,d,c=3.):
 "Board with eased edges. The bevel is steeper on the broad side: 24 and 66 degrees."
 w,d=w/2,d/2;a,b=(c*1.2,c*.53) if w>=d else (c*.53,c*1.2);return np.array([(w-a,-d),(w,-d+b),(w,d-b),(w-a,d),(-w+a,d),(-w,d-b),(-w,-d+b),(-w+a,-d),(w-a,-d)])
def hoop():
 H=[(248.5,238,0,57),(248.5,211,175,57),(248.5,189,343,57),(248.5,186,514,57),(265,198,700,55),(281,215,860,52),(283,226,935,49),(243,250,1020,43),(127,272,1055,41),(0,281,1067.5,41)];H=np.array(H,float);h=smooth(np.vstack([H,(H[:-1]*[-1,1,1,1])[::-1]]),81);t=np.gradient(h[:,:3],axis=0);t/=np.linalg.norm(t,axis=1)[:,None];r=np.cross(t,(0,1,0))
 with part('hoop'):along('h','wood',box(57,40,1.2),h[:,:3],r,scale=lambda i,s:box(h[i,3],40.,1.2),tol=(1.,1.,0.5,1.5)[lod])
def slat(n,L):
 v=unit(A(0,85.5,625));f=Fr((0,191.5,423),(1,0,0),v)
 with part(n):plate('s','wood',np.array(L,float),13.,f,2.5,tol=1.)
def cushion():
 R=[(0,-298),(98,-291),(190,-284),(246,-275),(271,-261),(279,-234),(278,-165),(272,-94),(263,0),(251,80),(236,128),(212,160),(170,176),(90,181),(0,182)];R=np.array(R,float);W=np.vstack([R,(R[1:-1]*[-1,1])[::-1]]);k=len(W);S=np.vstack([W[-3:],W,W[:4]]);s=smooth(np.c_[S,np.zeros(len(S))],1400)[:,:2]
 a,b=[np.linalg.norm(s-q,axis=1) for q in(W[0],W[0])];i0=a[:700].argmin();i1=700+b[700:].argmin();s=s[i0:i1+1] # one full turn from the front middle
 c=[np.linalg.norm(s-W[j],axis=1).argmin() for j in(4,11,k-11,k-4)];n,m=17,13
 def cut(i,j,n):
  q=s[i:j+1] if j>i else np.vstack([s[i:-1],s[:j+1]]);d_=np.diff(q,axis=0);l_=np.linalg.norm(d_,axis=1);an=np.unwrap(np.arctan2(d_[:,1],d_[:,0]));k_=np.abs(np.gradient(an))/np.maximum(l_,1e-6);L=np.r_[0,(l_*(1+200*np.sqrt(cv_(k_)))).cumsum()];e=np.linspace(0,L[-1],n);return np.stack([np.interp(e,L,q[:,d]) for d in(0,1)],1)
 fr_,rt,bk,lf=cut(c[3],c[0],n),cut(c[0],c[1],m),cut(c[1],c[2],n)[::-1],cut(c[2],c[3],m)[::-1]
 B=np.vstack([fr_[:-1],rt[:-1],bk[::-1][:-1],lf[::-1][:-1]]);T=np.roll(B,-1,0)-np.roll(B,1,0);T/=np.linalg.norm(T,axis=1)[:,None];N=np.stack([T[:,1],-T[:,0]],1)
 sec=[(-10,479),(-1,480.5),(1.6,485),(-.4,489.5),(1.6,500.5),(-.4,511.5),(1.6,516),(-.5,520),(-6,522)]
 ringp=np.array([[(*(B[j]+N[j]*(o+2)),z) for j in list(range(len(B)))+[0]] for o,z in sec])
 top=ringp[-1][:-1];nn=n-1;mm=m-1;f_=top[:n];r_=top[nn:nn+m];b_=top[nn+mm:nn+mm+n][::-1];l_=np.vstack([top[2*nn+mm:],top[:1]])[::-1];U=np.linspace(0,1,n)[None,:,None];V=np.linspace(0,1,m)[:,None,None]
 G=(1-V)*f_[None]+V*b_[None]+(1-U)*l_[:,None]+U*r_[:,None]-((1-U)*(1-V)*f_[0]+U*(1-V)*f_[-1]+(1-U)*V*b_[0]+U*V*b_[-1])
 e=(4*U[...,0]*(1-U[...,0]))**.8*(4*V[...,0]*(1-V[...,0]))**.8;G[...,2]+=13*e
 for x,y in BUT if lod<1 else ():G[...,2]-=14*np.exp(-((G[...,0]-x)**2+(G[...,1]-y)**2)/50**2)
 with part('cushion'):
  st=(1,2,4,6)[lod];cu=list(range(0,n,(1,2,4,8)[lod]));cv=list(range(0,m,st));co=cu+[nn+v for v in cv[1:]]+[2*nn+mm-u for u in cu[::-1][1:]]+[2*(nn+mm)-v for v in cv[::-1][1:]];sheet('side','cloth',ringp,grain='u',tol=.9,even=True,cols=co);sheet('top','cloth',G,flat=G[...,:2],rows=cv,cols=cu)
  q=ringp[0][co[:-1]][::-1];poly('low','cloth',q,q[:,:2]*[-1,1],dens=.5)
def cv_(k):return np.convolve(np.pad(k,10,'edge'),np.ones(21)/21,'valid')
BUT=((-107,-105),(107,-105),(-104,38),(104,38))
def model():
 hoop()
 e=smooth([(80,0,0),(80,0,300),(80,0,625)],2);o=smooth([(153,0,0),(166,240,0),(177,440,0),(191,540,0),(217,596,0)],16)[:,:2];tp=[(150,622),(80,634)]
 r=[(80,0)]+o.tolist()+tp;r=r+r[:1];l=[(-x,y) for x,y in r][::-1];slat('slat0',l);slat('slat2',r);slat('slat1',[(-51,0),(51,0),(51,638),(-51,638),(-51,0)])
 for s in(-1,1):
  q=smooth([(331.5,-224,0),(331.5,-245,290),(331.5,-263,540),(327,-251,618),(319,-214,668),(311,-160,692),(288,30,711),(266,206,728)],30)*[s,1,1]
  with part(f'arm{s}'):along('a','wood',box(55,19,2.5),q,(1,0,0),scale=lambda i,s_:box(55-13*np.clip((i-19)/9,0,1),19,2.5),tol=(1.,1.,1.,1.)[lod])
  L=[(-217,0),(-175,0),(-203,365),(-222,612),(-243,612),(-256,540),(-238,290),(-217,0)];f=Fr((304*s if s>0 else -322,0,0),(0,1,0),(0,0,1))
  with part(f'rib{s}'):plate('r','wood',np.array(L,float),18.,f,2.,tol=1.)
  with part(f'rail{s}'):along('r','wood',box(24,65,2.5),A((s*297,-222,446),(s*243,184,446)),(1,0,0))
  for n,T in(('f',[(292,-228),(292,-170),(215,-236)]),('b',[(236,170),(180,176),(243,112)])):
   T=np.array(T)*[s,1];T=T if (T[1,0]-T[0,0])*(T[2,1]-T[0,1])-(T[1,1]-T[0,1])*(T[2,0]-T[0,0])>0 else T[::-1]
   with part(f'block{n}{s}',2):plate('k','wood',np.vstack([T,T[:1]]),38.,Fr((0,0,426),(1,0,0),(0,1,0)),0,tol=1.)
 with part('front'):along('r','wood',box(24,68,2.5),smooth([(-303,-221,446),(-250,-240,446),(-125,-263,446),(0,-272.5,446),(125,-263,446),(250,-240,446),(303,-221,446)],25),(0,1,0),tol=(1.,1.,1.,1.7)[lod])
 with part('backrail'):along('r','wood',box(28,68,2.5),A((-226,189,446),(226,189,446)),(0,1,0))
 for i in range(7):
  y0=-247+i*58.;y1=y0+50;w=lambda y:297-(y+222)*54/406-9;L=np.array([(-w(y0),y0),(w(y0),y0),(w(y1),y1),(-w(y1),y1)]);L=np.vstack([L,L[:1]])
  with part(f'seat{i}',3 if i in(0,6) else 3):plate('s','wood',L,12.,Fr((0,0,467),(1,0,0),(0,1,0)),1.5,tol=1.)
 cushion()
 for i,(x,y) in enumerate(BUT):
  with part(f'button{i}',1,share='button'):turn('b','cloth',[(15,0),(15,7),(12,9.8),(6,11.4),(0,12)],Fr((x,y,513.5 if lod<1 else 525.),(1,0,0),(0,1,0)),16,tol=.8)
