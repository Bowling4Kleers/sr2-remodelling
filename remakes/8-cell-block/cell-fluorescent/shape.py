"""Security light on a cell ceiling: sloped sheet steel body with a raised back channel, hinged door frame with a bellied prism lens, tamper-proof screws along the front. Millimetres, lying as it hangs: lens down at z 0, ceiling at z 140, front toward -y."""
PIECE=2100
LX,LY=2000.,438.
def rect(w,h,r):
 "Outline with rounded corners; the same number of points whatever the size."
 return ring(w,h,max(r,.6),(3,1,1,1)[lod]) if lod<2 else ring(w,h,0)
def lathe(name,kind,prof,fr,n,**k):turn(name,kind,prof,fr,n=n,tol=.001,shape=lambda t,r:1.,**k)
def wall(name,kind,S,**k):
 "Bands round the lamp: (width, depth, corner radius, height)."
 P=[]
 for w,h,r,z in S:q=rect(w,h,r);P.append(np.column_stack([q,np.full(len(q),float(z))]))
 sheet(name,kind,np.array(P),tol=.01,rows=range(len(P)),grain='u',even=True,**k);return P
def slopes(name,kind,s0,s1,**k):
 "One sloped band round the lamp: every side its true shape on the sheet, the round corners as narrow strips between them."
 G=[np.column_stack([rect(*s0[:3]),np.full(len(rect(*s0[:3])),float(s0[3]))]),np.column_stack([rect(*s1[:3]),np.full(len(rect(*s1[:3])),float(s1[3]))])];G=np.delete(np.array(G),-2,axis=1);m=G.shape[1]-1;L=[j for j in range(m) if np.linalg.norm(G[0,j+1]-G[0,j])>50]
 for i,j in enumerate(L):
  p=np.array([G[0,j],G[0,j+1],G[1,j+1],G[1,j]]);x=(p[1]-p[0])/np.linalg.norm(p[1]-p[0]);y=p[3]-p[0];y=y-x*(y@x);y=y/np.linalg.norm(y);poly(f'{name}{i}',kind,p,np.stack([(p-p[0])@x,(p-p[0])@y],1),**k)
  e=L[(i+1)%4];c=[(j+1+q)%m for q in range((e-j-1)%m+1)]
  if len(c)>1:sheet(f'{name}c{i}',kind,G[:,c],tol=.01,rows=range(2),grain='u',even=True)
def frame():
 I=[(5.,29.4),(0,29.4),(0,3.),(.9,.9),(3.,0),(39.4,0),(40.8,.6),(41.4,2.),(41.4,9.)] if lod<1 else [(5.,29.4),(0,29.4),(0,2.),(2.,0),(40.4,0),(41.4,1.),(41.4,9.)] if lod<2 else [(5.,30.),(0,30.),(0,0),(41.4,0),(41.4,8.)]
 with part('frame',orient=False):
  f=lambda q:[(LX-2*i,LY-2*i,6-i,z) for i,z in q][::-1];k=next(j for j,(i,z) in enumerate(I) if z==0);e=I.index([q for q in I if q[1]==0][-1]);wall('side','enamel',f(I[:k+1]));wall('face','enamel',f(I[k:e+1]));wall('lip','enamel',f(I[e:]),dens=.8)
 with part('gasket',orient=False):wall('g','gasket',[(LX-5,LY-5,4,28.6),(LX-5,LY-5,4,32.)] if lod<2 else [(LX-3,LY-3,0,29.),(LX-3,LY-3,0,32.)],dens=.6)
def lens():
 a,b=LX/2-41.,LY/2-41.;nx,ny=((9,5),(7,4),(3,3),(2,2))[lod];x=np.sin(np.linspace(-1,1,nx)*pi/2*.86)/np.sin(pi/2*.86)*a;y=np.sin(np.linspace(-1,1,ny)*pi/2*.8)/np.sin(pi/2*.8)*b;X,Y=np.meshgrid(x,y);Z=0*X+7.4-(3.6*(1-(X/a)**4)*(1-(Y/b)**2) if lod<3 else 0)
 with part('lens',face=(0,0,-1)):sheet('l','lens',np.stack([X,Y,Z],-1),tol=.01,rows=range(ny),flat=np.stack([X,Y],-1),grain='u',dens=1.5)
def housing():
 w=lambda t:(LX-62*t,LY-250*t);H=lambda t,r,i=0:(w(t)[0]-2*i,w(t)[1]-2*i,r,31+94*t)
 S=[(LX-3,LY-3,5,31.2),(LX,LY,6,32.4),H(.95,5),(1940.6,197.,4.,122.6),(1934.,186.,3.,125.)] if lod<1 else [(LX,LY,5,31.2),H(.96,4),(1934.,186.,3.,125.)] if lod<2 else [(LX,LY,0,31.2),(1938.,188.,0,125.)]
 with part('housing',orient=False):j=1 if lod<1 else 0;wall('h0','enamel',S[:j+1]) if j else 0;slopes('s','enamel',S[j],S[j+1]);[slopes(f'v{i_}_','enamel',S[i_],S[i_+1]) for i_ in range(j+1,len(S)-1)] if lod<2 else 0;P=[np.column_stack([rect(*q_[:3]),np.full(len(rect(*q_[:3])),float(q_[3]))]) for q_ in S[-1:]] if lod<2 else [np.column_stack([rect(*S[1][:3]),np.full(len(rect(*S[1][:3])),125.)])];q=P[-1][:-1];poly('t','back',q,q[:,:2])
 S=[(1875,125,4,124.4),(1875,125,4,138.2),(1871.6,121.6,2.4,140)] if lod<1 else [(1875,125,3,124.4),(1875,125,3,140)] if lod<2 else [(1875,125,0,124.4),(1875,125,0,140)]
 with part('spine',orient=False):P=wall('h','back',S);q=P[-1][:-1];poly('t','back',q,q[:,:2])
def screws():
 S=[(7.4,-.4),(7.4,.5),(6.4,1.5),(4.4,2.1),(3.3,2.2),(2.9,1.),(1.,1.),(.9,1.9),(0,1.9)] if lod<1 else [(7.4,-.4),(5.8,1.8),(0,2.1)] if lod<2 else [(7.4,-.4),(0,2.)]
 for i,(x,y) in enumerate([(x,-198.4) for x in(-920,-657,-394,-131,131,394,657,920)]+[(-979.4,0),(979.4,0)]):
  with part(f'screw{i}',2,share='screw'):lathe('s','screw',S,Fr((x,y,0),(cos(i*1.3),sin(i*1.3),0),(sin(i*1.3),-cos(i*1.3),0)),(12,16,20,40)[lod])
def model():housing();frame();lens();screws()
