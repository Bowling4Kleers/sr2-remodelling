"""Steel wall panel with one large and three small arc window meters. Millimetres, wall at y 75, front toward -y, foot at z 0. Case, big meter, sloped housing and dial layout are measured on the old model and its picture."""
PIECE=900
Y0=3. # front of the case
FR=lambda x,z,o=0.:Fr((x,Y0-o,z),(1,0,0),(0,0,1))
CUT=lambda n:tuple(k*(n+1)+e for k in range(4) for e in((0,n) if n else (0,)) if k*(n+1)+e)
CN=(3,1,1,1)
def rect(w,h,zc,r,y,n=None):
 n=CN[lod] if n is None else n;q=ring(w,h,r if n else 0,max(n,1));return np.stack([q[:,0],q[:,0]*0+y,zc+q[:,1]],1)
def shell(name,kind,R,back=False,dens=1.,fd=1.,n=None):
 "Rounded box from rows of outlines, closed in front."
 P=np.array(R);_,c=sheet(name,kind,P,tol=.01,rows=range(len(P)),grain='u',split=CUT(n or CN[lod]) if CN[lod] else (),dens=dens);q=P[-1][c[:-1]];poly(name+'f',kind,q,q[:,[0,2]],dens=fd)
 if back:q=P[0][c[:-1]][::-1];poly(name+'b',kind,q,np.stack([-q[:,0],q[:,2]],1),dens=.5)
def case():
 w=lambda y:422+18*(y-Y0)/72;B=lambda y,i=0.,r=5.:rect(w(y)-2*i,652-2*i,326.,max(r-i,.5),y)
 with part('case'):shell('c','enamel',[B(75),B(23.),B(22.4,1.6),B(20.6,1.6),B(20.),B(6.),B(4.,.9),B(Y0,3.)] if lod<1 else [B(75),B(23.),B(21.5,1.6),B(20.),B(6.),B(Y0,2.5)] if lod<2 else [B(75),B(6.),B(Y0,2.5)],True)
 for i,(z,h) in enumerate(((478.,312.),(166.,290.))):
  with part(f'field{i}'):plate('p','enamel',ring(396,h,5,2) if lod<1 else ring(396,h,5,1) if lod<2 else ring(396,h,0),3.2,FR(0,z,-.8),.8,dens=1.)
  for k,(x,s) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))):
   with part(f'scr{i}{k}',2,share='scr'):dome(FR(x*188,z+s*(h/2-10),2.2),'steel',1.)
def dome(f,kind,k):turn('d',kind,[(a*k,b*k) for a,b in([(4.4,-.5),(4.2,.9),(2.7,2.),(0,2.4)] if lod<1 else [(4.4,-.5),(2.9,1.9),(0,2.3)] if lod<2 else [(4.4,-.5),(0,2.3)])],f,n=14 if lod<1 else 8 if lod<2 else 4,tol=.01,least=(3,2))
def housing():
 def B(t,i=0.,r=3.):h=228+(144-228)*t;return rect(400-8*t-2*i,h-2*i,176+28*t,max(r-i,.5),Y0-2-60*t,min(CN[lod],1))
 with part('housing'):shell('h','enamel',[B(0.),B(.95),B(.99,.8),B(1.,1.9)] if lod<1 else [B(0.),B(.96),B(1.,2.8)] if lod<2 else [B(0.),B(1.)],n=min(CN[lod],1))
def window(s):
 "Arc window about the middle of the face; s is its outer radius."
 a=np.radians(np.linspace(18,162,(25,13,6,6)[lod]));b=np.radians(np.linspace(160.4,19.6,(13,7,3,3)[lod]));q=s/92;L=np.vstack([np.stack([s*np.cos(a),s*np.sin(a)],1),np.stack([43*q*np.cos(b),q*(43*np.sin(b)-12)],1)]);return np.vstack([L,L[:1]])
def meter(tag,x,z,o,prof,face,n,deep,sh,ang):
 f=FR(x,z,o);C=lambda r,c:f(*circle(r,n=n).T,c);P=np.array([C(r,c) for r,c in prof]);rf,cf=prof[-1]
 with part('body'+tag,share='body'+sh):
  turn('s','cast',list(prof),f,n=n*(1,2,4,8)[lod],tol=.001,shape=lambda t,r:1.);q=circle(rf,n=n)[:-1];w=window(face)
  _,m=sheet('w','cast',np.array([f(w[:,0],w[:,1],cf),f(w[:,0],w[:,1],cf-deep)]),tol=.01,grain='u');v=w[m[:-1]]
  poly('face','cast',P[-1][:-1],q,[(f(v[:,0],v[:,1],cf),v)],dens=1.4);poly('dial','dial',f(v[:,0],v[:,1],cf-deep),v,dens=2.2 if sh=='S' else 1.6)
 u=face/92
 with part('needle'+tag,2,share='needle'+sh):
  t=radians(ang);d=A(cos(t),sin(t));e=A(-sin(t),cos(t));L=np.array([d*24*u+e*2.6*u,d*24*u-e*2.6*u,d*80*u-e*.7*u,d*80*u+e*.7*u]);g=Fr(f(0,0,cf-deep*.62),f.x*d[0]+f.y*d[1],f.x*e[0]+f.y*e[1]);L=np.array([(24*u,2.6*u),(24*u,-2.6*u),(80*u,-.8*u),(80*u,.8*u),(24*u,2.6*u)])[::-1]
  if lod<2:plate('n','needle',L,1.1*u**.5,g,.2,dens=2.)
  else:poly('n_top','needle',g(L[:-1,0],L[:-1,1],1.1*u**.5),L[:-1],dens=2.)
 for i,(a,b) in enumerate(((-70,-28),(70,-28),(0,-80))):
  with part(f'stud{tag}{i}',2,share='stud'+sh):dome(f.at(a*u,b*u,cf-.1),'steel',(1.75 if i<2 else 1.75)*u)
 with part('plate'+tag,3 if sh=='B' else 2,share='plate'+sh):plate('p','plate',ring(78*u,30*u,2.5*u,2) if lod<1 else ring(78*u,30*u,0),1.8*u,f.at(0,-38*u,cf-.4*u),.4,dens=1.8)
def model():
 case();housing()
 big=[(126,1.),(126,5.6),(124.6,7.),(116,7.4),(114,9.6),(111.6,66),(109.4,71.6),(105.4,75.),(101,76.2),(97.5,76.2),(96,71.6)] if lod<1 else [(126,1.),(125,7),(115,8),(111.4,67),(104,76),(97,76),(96,71.6)] if lod<2 else [(125,1.),(111.,68),(98,76.)]
 sm=[(56,-.6),(56,2.6),(55.2,3.4),(51.4,3.6),(50.4,5),(49.4,11.8),(48.2,14.4),(46,15.7),(44,15.8),(43.2,13.8)] if lod<1 else [(56,-.6),(55.4,3.2),(50.8,4),(49,13),(45,15.8),(43.2,13.8)] if lod<2 else [(56,-.6),(45,15.8)]
 meter('B',6.,469.,0.,big,83.,(56,28,14,14)[lod],5.,'B',52.)
 for i,(x,a) in enumerate(((-130.,118.),(0.,84.),(130.,47.))):meter(f'S{i}',x,204.,62.,sm,37.4,(48,24,12,8)[lod],2.8,'S',a)
