"""Ward scrub station (SR2 object 78 of sr2_intsrmisprison02, 1794 x 626 x 1510). Millimetres, floor at z 0, wall at y 313, front toward -y.
Panels, bands, doors, plates, dispenser and taps stand where the game has them. Tub after Continental Metal ACB-1548 (2006), edge bands Pawling CG-10 and CG-20, taps T&S B-0212, drains Elkay LK8, soap dispenser Bobrick B-2111, slide bolts Ives 40, plates after Sloan's sensor covers."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
from math import hypot
BD='Body';TR='Trough';FI='Fittings';LA='Lamp';M0=FI;PIECE=1800.;ST='steel';CH='chrome';XI=873.8;XO=897.;YB=285.
nn=lambda *v:v[min(lod,len(v)-1)]
def flat(name,kind,fr,L,z=0,mat=FI,dens=1.,holes=()):q=np.asarray(L,float);poly(name,kind,fr(q[:,0],q[:,1],z),q,[(fr(np.asarray(h)[:,0],np.asarray(h)[:,1],z),np.asarray(h)) for h in holes],mat=mat,dens=dens)
wall=lambda x,z,y=YB:Fr((x,y,z),(1,0,0),(0,0,1)) # looks to the room
def prof(p,rad,n):
 "Open profile with rounded bends."
 out=[np.array(p[0],float)]
 for i in range(1,len(p)-1):
  a,c,b=(np.array(q,float) for q in p[i-1:i+2]);r=rad[i-1]
  if n<1 or r<=0:out.append(c);continue
  u,v=unit(a-c),unit(b-c);h=np.arccos(np.clip(u@v,-1,1))/2;d=r/np.tan(h);m=c+unit(u+v)*r/sin(h);s,e=c+u*d-m,c+v*d-m;w=np.arccos(np.clip(s@e/r**2,-1,1));out+=[m+(s*sin((1-t)*w)+e*sin(t*w))/sin(w) for t in np.linspace(0,1,n+1)]
 return np.array(out+[np.array(p[-1],float)])
def set_off(p,d):
 "An open profile moved d to its left."
 t=np.diff(p,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];a=np.vstack([t[:1],t]);b=np.vstack([t,t[-1:]]);m=a+b;m/=np.linalg.norm(m,axis=1)[:,None];k=1/np.maximum(.5,(m*b).sum(1));return p+np.stack([-m[:,1],m[:,0]],1)*(d*k)[:,None]
def extrude(name,kind,p,x0,x1,mat,tol=.3,dens=1.,**k):sheet(name,kind,np.array([[(x,y,z) for x in(x0,x1)] for y,z in p]),mat,tol,least=(2,2),dens=dens,**k)
def sides():
 for s,n in((-1,'L'),(1,'R')):
  L=np.array([(-313,0),(313,0),(313,1012),(-313,1012)],float);T=XO-XI;f=Fr((s*XI,0,0),(0,s,0),(0,0,1)) # c runs outward
  l=L*[s,1];l=l if s>0 else l[::-1];b=1.2;cor=rounded(l,[2.]*4,nn(2,1)) if lod<2 else square(l)
  with part(f'side{n}',orient=False):
   rows=[(cor,0.),(cor,T-b),(inset(cor,b),T)] if lod<2 else [(cor,0.),(cor,T)]
   c=loops('edge','laminate',rows,f,BD,corners=False,least=(2,5));q=rows[-1][0][c[:-1]];flat('outer','laminate',f,q,T,BD)
   g=Fr((s*XI,0,0),(0,-s,0),(0,0,1));q=(cor[c[:-1]]*[-1,1])[::-1];flat('inner','laminate',g,q,0,BD)
def back():
 with part('back',orient=False):
  flat('face','laminate',wall(0,0),np.array([(-XI,548),(XI,548),(XI,1012),(XO,1012),(XO,1500),(-XO,1500),(-XO,1012),(-XI,1012)],float),0,BD)
  for s in(-1,1):f=Fr((s*XO,299,0),(0,s,0),(0,0,1));flat(f'end{s}','laminate',f,np.array([(-14,1012),(14,1012),(14,1500),(-14,1500)],float),0,BD)
def clear(p,wy,wz):
 "Keeps a guard's section out of the edge it is snapped on: corner at wy, wz."
 p=np.array(p,float);a,b=p[:,0]-wy,wz-p[:,1];k=(a>0)&(b>0);u=k&(a<=b);p[u,0]=wy;p[k&~u,1]=wz;p[0,0]=wy
 if abs(p[-1,1]-wz)<4:p[-1,1]=wz
 else:p[-1,0]=313.
 return p
def guard(n,p,x,far,inner,edge,capp):
 "Snap-on vinyl cover over an edge and its two moulded end caps, 8 mm long."
 with part(n,orient=False):extrude('c','blue',p,-x+8,x-8,TR,.3)
 for s in(-1,1):
  with part(f'{n}_cap{s}',far,orient=False):
   p=capp
   a=x-8;R=[(a,0.),(a,.45),(x-3.4,.45),(x-1.1,-.2),(x,-1.7)] if lod<1 else [(a,.45),(x,.45)] if lod<3 else [(a,0),(x,0)]
   G=np.stack([np.array([(s*u,*q) for q in clear(set_off(p,d),*edge)]) for u,d in R],1);G=G if s>0 else G[::-1];sheet('e','blue',G,TR,.1 if lod<1 else .3,least=(2,2))
   q=np.vstack([clear(set_off(p,R[-1][1]),*edge),inner]);f=Fr((s*x,0,0),(0,s,0),(0,0,1));q=q*[s,1];q=q[::-1] if s>0 else q;flat('f','blue',f,q,0,TR)
def bands():
 n=nn(4,2,1,0)
 guard('rim_guard',prof([(-303,872),(-303,868.8),(-310,868.8),(-312.5,919.5),(-262,917),(-262,910),(-266,910)],[1.2,2.4,6.35,2.4,1.2],n) if lod<3 else np.array([(-303,868.8),(-312.5,868.8),(-312.5,919.5),(-262,919.5),(-262,910)],float),XI-.4,2,[(-303,910)],(-303,910),prof([(-303,868.8),(-310,868.8),(-312.5,919.5),(-262,917),(-262,910)],[2.4,6.35,2.4],n) if lod<3 else np.array([(-303,868.8),(-312.5,868.8),(-312.5,919.5),(-262,919.5),(-262,910)],float))
 guard('top_guard',prof([(285,1437),(285,1434),(277.6,1434),(275,1510.4),(313,1508.8)],[1.2,2.4,6.35],n) if lod<3 else np.array([(285,1434),(275,1434),(275,1510),(313,1510)],float),XO+.3,2,[(313,1500),(285,1500)],(285,1500),prof([(285,1434),(277.6,1434),(275,1510.4),(313,1508.8)],[2.4,6.35],n) if lod<3 else np.array([(285,1434),(275,1434),(275,1510),(313,1510)],float))
SLOPE=((-252,909.6),(-136,535))
def trough():
 p=prof([(-300,909.6),SLOPE[0],SLOPE[1],(284.2,535),(284.2,560)],[5,4,4],nn(2,2,1,0)) # tight folds as in section A, no wide coves
 low=[k for k in range(len(p)) if abs(p[k,1]-535)<.02 and p[k,0]>-200];i,j=low[0],low[-1]
 if lod>2:i=j=None
 with part('trough',face=(0,-.2,1)):
  if lod>2:extrude('front',ST,p[:3],-XI,XI,TR);extrude('rear',ST,p[3:],-XI,XI,TR,.1);y0,y1=-136,284.2
  else:extrude('front',ST,p[:i+1],-XI,XI,TR);extrude('rear',ST,p[j:],-XI,XI,TR,.1);y0,y1=p[i][0],p[j][0]
  for k,(a,b,xd) in enumerate(((-XI,0,-437),(0,XI,437))):
   H=[circle(26.,xd,69,nn(24,12))[:-1][::-1]] if lod<2 else [];flat(f'floor{k}',ST,Fr((0,0,535),(1,0,0),(0,1,0)),[(a,y0),(b,y0),(b,y1),(a,y1)],0,TR,holes=H)
 if lod<3:
  for s in(-1,1): # the ends of the tub turn up in the same cove
   q=prof([(840,535),(XI-.3,535),(XI-.3,560)],[14],nn(4,2,1))[1:]
   with part(f'tub_end{s}',2,face=(-s*.6,0,.8)):sheet('e',ST,np.array([[(s*x,y,z+.05) for y in(-143,284.2)] for x,z in q]),TR,.3,least=(2,2))
 with part('skirt',orient=False): # outer front: slopes back under the band, lower edge folded in over the doors
  q=[(-302.6,900),(-302.6,866),(-176,533),(-141,533)];sheet('s',ST,np.array([[(x,y,z) for x in(XI,-XI)] for y,z in prof(q,[8,2.5],nn(3,1,1,0))]),TR,.3,least=(2,2))
 with part('frame',face=(0,-1,0)):
  g=Fr((0,-141.9,0),(1,0,0),(0,0,1))
  for k,(a,b,c,d) in enumerate(((-XI,XI,512,533),(-XI,XI,0,22),(-24,24,22,512),(-XI,-852,22,512),(852,XI,22,512))):flat(f'f{k}',ST,g,[(a,c),(b,c),(b,d),(a,d)],0,TR)
 with part('bead',2,face=(0,-.7,.7)):extrude('b','sealant',[(281.6,560.1),(282.6,562.4),(284.8,565.5)],-XI+2,XI-2,TR)
 for s in(-1,1): # sealant where the tub meets the side panels
  with part(f'bead{s}',2,face=(-s*.7,0,.7)):
   sheet('e','sealant',np.array([[(s*x,y,z) for y in(-143,283)] for x,z in((XI-2.6,560.1),(XI-1.6,562.2),(XI-.1,565.2))]),TR,.3,least=(2,2))
   a,b=(np.array(q,float) for q in SLOPE);b=a+(b-a)*(a[1]-560)/(a[1]-535);u=unit(b-a);w=np.array([-u[1],u[0]]);w=w if w[0]>0 else -w # into the tub
   sheet('s','sealant',np.array([[(s*x,*(q+w*d)) for q in(a,b)] for x,d in((XI-3.4,.1),(XI-2.,1.7),(XI-.1,4.4))]),TR,.3,least=(2,2))
def drains():
 for i,x in enumerate((-437.,437.)):
  f=Fr((x,69,535),(1,0,0),(0,1,0))
  with part(f'drain{i}',3,orient=False):turn('d','drain',[(36.5,-.1),(36.5,1.),(35.4,2.),(32.,2.3),(27.,1.8),(25.6,.6),(25.4,-2.6)],f,32,tol=.8)
  P=9.525;C=[(P*(a+b/2),P*b*.8660254) for a in range(-3,4) for b in range(-3,4)];C=[(b,a) for a,b in C];I=[c for c in C if hypot(*c)<21];O=sorted([c for c in C if 24<hypot(*c)<26],key=lambda c:np.arctan2(c[1],c[0]))
  with part(f'strainer{i}',3,orient=False):
   if lod<1: # punched out of perforated sheet: 19 whole holes, 12 cut open at the rim
    R,r=25.2,3.57;L=[]
    for k,c in enumerate(O):
     d=hypot(*c);a0=np.arctan2(c[1],c[0]);h=np.arccos((R*R+d*d-r*r)/(2*R*d));e=np.arctan2(O[(k+1)%12][1],O[(k+1)%12][0]);e+=2*pi if e<a0 else 0
     A0,A1=(R*np.array([cos(a0+q),sin(a0+q)]) for q in(-h,h));b0,b1=(np.arctan2(*(q-c)[::-1]) for q in(A0,A1));b1+=2*pi if b1>b0 else 0
     b1=b0-((b0-b1)%(2*pi));L+=[np.array(c)+r*np.array([cos(t),sin(t)]) for t in np.linspace(b0,b1,5)]
     m=(a0+h+e-h)/2;L.append(R*np.array([cos(m),sin(m)]))
    L=np.array(L);plate('s','drain',np.vstack([L,L[:1]]),1.2,f.at(0,0,-1.4),0,holes=[circle(r,*c,12)[::-1] for c in I])
   else:flat('s_top','drain',f,circle(25.2,0,0,nn(24,16,12,8))[:-1],-.2 if lod<2 else .9,holes=[circle(3.57,*c,6)[:-1][::-1] for c in I] if lod<2 else [])
  if lod<2:
   with part(f'cup{i}',1,orient=False):turn('c','pipe',[(26.,-1.6),(25.,-9.),(20.,-18.),(0,-18.)],f,24)
def hexa(name,kind,af,z0,z1,fr,b=1.6,i=.6,turn=pi/6,e=.9):
 "Hexagon nut, both ends chamfered."
 w=np.arange(7)*pi/3+turn;R=af/2/cos(pi/6);h=lambda k:np.stack([R*k*np.cos(w),R*k*np.sin(w)],1)
 S=[(h(i),z0),(h(e),z0),(h(1.),z0+b),(h(1.),z1-b),(h(e),z1),(h(i),z1)] if lod<1 else [(h(i),z0),(h(1.),z0),(h(1.),z1),(h(i),z1)]
 loops(name,kind,S,fr,FI,corners=False,least=(4,7),tol=.1)
def tube(name,kind,pts,r,n,up=(1,0,0),caps=True):t=np.linspace(0,2*pi,n+1);along(name,kind,np.stack([r*np.cos(t),r*np.sin(t)],1),pts,up,caps=caps,tol=.5,least=(3,4))
def flatten(C,Q,turns=80):
 "Texture places for a bent sheet C (rows x columns) with as little pull as possible: every triangle keeps its own shape, turned to fit its neighbours; Q is the first guess."
 a_,b_=C.shape[:2];id_=np.arange(a_*b_).reshape(a_,b_);W_=C.reshape(-1,3);q=Q.reshape(-1,2).astype(float)
 F_=np.concatenate([np.stack([id_[:-1,:-1],id_[:-1,1:],id_[1:,1:]],-1).reshape(-1,3),np.stack([id_[:-1,:-1],id_[1:,1:],id_[1:,:-1]],-1).reshape(-1,3)])
 e1,e2=W_[F_[:,1]]-W_[F_[:,0]],W_[F_[:,2]]-W_[F_[:,0]];l_=np.linalg.norm(e1,axis=1);ar=np.linalg.norm(np.cross(e1,e2),axis=1);g_=(ar>1e-2)&(l_>1e-3);F_,e1,e2,l_,ar=F_[g_],e1[g_],e2[g_],l_[g_],ar[g_];x_=(e1*e2).sum(1)/l_;y_=ar/l_
 L_=np.stack([np.zeros((len(F_),2)),np.stack([l_,0*l_],-1),np.stack([x_,y_],-1)],1);w_=[]
 for i in range(3):u,v=L_[:,(i+1)%3]-L_[:,i],L_[:,(i+2)%3]-L_[:,i];w_.append(np.maximum((u*v).sum(1)/np.maximum(np.abs(u[:,0]*v[:,1]-u[:,1]*v[:,0]),1e-9),.05)) # weight of the edge opposite corner i
 A_=np.eye(len(W_))*1e-6
 for i in range(3):j,k=F_[:,(i+1)%3],F_[:,(i+2)%3];np.add.at(A_,(j,j),w_[i]);np.add.at(A_,(k,k),w_[i]);np.add.at(A_,(j,k),-w_[i]);np.add.at(A_,(k,j),-w_[i])
 B_1=np.linalg.inv(A_)
 for _ in range(turns):
  c=s_=0.
  for i in range(3):d=L_[:,(i+2)%3]-L_[:,(i+1)%3];e=q[F_[:,(i+2)%3]]-q[F_[:,(i+1)%3]];c=c+w_[i]*(d*e).sum(1);s_=s_+w_[i]*(d[:,0]*e[:,1]-d[:,1]*e[:,0])
  h=np.maximum(np.hypot(c,s_),1e-9);c,s_=c/h,s_/h;b=q*1e-6
  for i in range(3):d=L_[:,(i+2)%3]-L_[:,(i+1)%3];r=np.stack([c*d[:,0]-s_*d[:,1],s_*d[:,0]+c*d[:,1]],-1)*w_[i][:,None];np.add.at(b,F_[:,(i+2)%3],r);np.add.at(b,F_[:,(i+1)%3],-r)
  q=B_1@b
 return q.reshape(a_,b_,2)
def elbow(name,o,X,Y,Z_):
 "Cast elbow in one piece, off the B-0212 drawing: ball 19.7 round the corner, riser 15.8 and side branch 16.1 thick, hollow curve of 10 mm between them. X across the panel (handle side), Z_ up, Y out of the plane of both."
 R,B,rf=15.9,19.7,10.;D=R+rf;n=(24,14,8,6)[lod];A_=np.linspace(0,2*pi,n+1);cr=np.array([D,D]);rows=[]
 def ring(c,ax_,ra):return [o+c+ra*cos(a)*ax_+ra*sin(a)*Y for a in A_] # round section, first corner on the hollow side
 for x,ra in(((30.,9.),(30.,14.6),(27.,16.)) if lod<2 else ((30.,9.),(30.,15.))):rows.append(ring(X*x,Z_,ra))
 for f in np.radians(((0,16,28,37,45,53,62,74,90),(0,24,38,52,66,90),(0,32,58,90),(0,45,90))[lod]): # planes through the middle of the hollow curve, from the side branch to the riser
  d=np.array([-sin(f),-cos(f)]);w=min(f,pi/2-f);rc=D/cos(w)-1.4*np.exp(-(pi/4-w)/.14);line=(D+R)/cos(min(w,np.arctan2(D,D+R)));b=-cr@d;q=B*B-(cr@cr-b*b);ball=b+np.sqrt(q) if q>0 else 0.
  out=(line+ball+np.sqrt((line-ball)**2+4.))/2;h=R+(B-R)*sin(2*f)**2;row=[] # tube wall and ball melt into one another
  for a in A_:c=cos(a);q=rc-(rc-rf if c>0 else out-rc)*c;row.append(o+X*(D+q*d[0])+Z_*(D+q*d[1])+h*sin(a)*Y)
  rows.append(row)
 for z,ra in(((28.,15.6),(31.4,13.6),(31.4,8.6)) if lod<2 else ((31.4,14.4),(31.4,8.6))):rows.append(ring(Z_*z,X,ra))
 P=np.array(rows,float);n2=n//2
 for k_,C in enumerate((P[:,:n2+1],P[:,n2:])): # front and back half apart, each laid out as the quarter ring a bent tube unrolls to: short in the hollow, long outside
  x_=np.concatenate([np.zeros((len(C),1)),np.linalg.norm(np.diff(C,axis=1),axis=2).cumsum(1)],1);y_=np.concatenate([np.zeros((1,n2+1)),np.linalg.norm(np.diff(C,axis=0),axis=2).cumsum(0)])
  g_=x_[:,-1:];x_=x_ if k_==0 else g_-x_;x_=x_+(g_.max()-g_)/2;w_=x_.mean(0);t_,o_=np.polyfit(w_,y_[-1],1);o_=o_/t_;f_=(y_-y_[-1:]/2)/(o_+w_);r_=o_+x_
  sheet(name+'fb'[k_],CH,C,FI,.01,rows=range(len(C)),cols=range(n2+1),flat=flatten(C,np.stack([(1,-1)[k_]*r_*np.cos(f_),r_*np.sin(f_)],-1)))
def star(q):
 "Four arm handle in one casting: hollow curves between the arms, hub ring in front, arms bowed down to their tips. Sizes off the maker's drawing."
 A=((34.6,2.6),(32.,3.3),(25.,3.5),(17.5,4.6)) if lod<1 else ((34.6,2.8),(24.,3.6)) if lod<2 else ((34.6,3.),);L=[]
 for k in range(4):
  c,s=cos(k*pi/2),sin(k*pi/2);m=[(r,-h) for r,h in A[::-1]]+[(r,h) for r,h in A];m+=[(9.3,9.3)] if lod<2 else [(8.4,8.4)];L+=[(x*c-y*s,x*s+y*c) for x,y in m]
 L=np.array(L+L[:1]);d=np.roll(L[:-1],-1,0)-L[:-1];d/=np.linalg.norm(d,axis=1)[:,None];g=np.roll(d,1,0)+d;g/=np.linalg.norm(g,axis=1)[:,None];g=np.stack([-g[:,1],g[:,0]],1);g=np.vstack([g,g[:1]]) # g looks into the star
 r=np.linalg.norm(L,axis=1);U=L/r[:,None];top=np.interp(r,(13,19,25.5,28,32.5,33.8,34.7),(79.4,78.6,77.,75.9,73.8,72.9,71.4));low=np.interp(r,(13.2,17.5,28,32.5,33.8,34.7),(72.4,70,67.4,64.5,64.7,65.3));P=lambda w,z:q(w[:,0],w[:,1],np.broadcast_to(z,len(w)))
 e=0. if lod else .9;R=[P(U*5.9,66.),P(L+g*.8,low),P(L,low+.8),P(L,top-1.),P(L+g*e,top)] if lod<1 else [P(U*5.9,66.),P(L,low),P(L,top)]
 sheet('u',CH,np.array(R[:2]),FI,.05,flat=np.array([U*5.9,L+g*.8 if lod<1 else L])*[-1,1],least=(2,len(L)));R=R[1:] # every level: underside flat on the texture, wall unrolled
 sheet('h',CH,np.array(R),FI,.05,least=(len(R),len(L)));T=R[-1];m=len(A);n=2*m+1;hub=[]
 for k in range(4): # the top of every arm, then the hub ring
  o=k*n;sheet(f'a{k}',CH,np.array([[T[o+m-1-i],T[o+m+i]] for i in range(m-1,-1,-1)]),FI,.05,least=(m,2));hub+=[o,o+2*m-1,o+2*m]
 hub=np.array(hub+[0]);V_=U[hub]
 FL=[L[hub]]+[V_*k for k in((12.6,11.7,8.4) if lod<1 else (11.8,8.4) if lod<2 else (7.2,) if lod<3 else (.01,))]
 sheet('r',CH,np.array([T[hub],P(V_*12.6,79.8),P(V_*11.7,80.8),P(V_*8.4,80.6)] if lod<1 else [T[hub],P(V_*11.8,80.8),P(V_*8.4,80.6)] if lod<2 else [T[hub],P(V_*7.2,80.6)] if lod<3 else [T[hub],P(V_*0,81.4)]),FI,.05,flat=np.array(FL),least=(2,13))
 if lod>2:turn('s',CH,[(9.,29.),(7.,66.)],q,8)
def faucets():
 for i,x in enumerate((-437.5,437.5)):
  g=wall(x,1167.5);o=np.array(g(0,0,66.),float).ravel();u=Fr(tuple(o),(1,0,0),(0,1,0));h=Fr(tuple(o),(0,1,0),(0,0,1)) # inlet, riser, handle side
  with part(f'flange{i}',3):turn('f',CH,[(25.6,-.2),(25.8,1.6),(25.2,3.1),(22.,4.),(18.6,5.2),(16.6,7.4),(16.3,9.8)],g,24,tol=.8,shape=lambda t,r:0*t+1)
  if lod<3:
   with part(f'inlet_nut{i}_hex',2):hexa('n',CH,32.8,9.6,23.4,g,.8,.52,0.,.95)
  with part(f'body{i}',3):
   turn('n',CH,[(14.5,22.8),(14.5,45.),(15.1,49.),(16.2,52.5),(17.3,57.),(16.8,62.)] if lod<2 else [(14.5,9.8 if lod>2 else 22.8),(14.5,58.)],g,24,tol=.4 if lod<2 else .8)
   elbow('b',o,*np.eye(3))
  if lod<3:
   with part(f'nozzle_nut{i}_hex',2):turn('l',CH,[(12.4,31.2),(12.4,34.4)],u,16);hexa('n',CH,31.4,33.7,46.9,u,3.,.5,e=.85);turn('t',CH,[(10.2,46.6),(10.2,55.),(8.3,55.9)],u,16)
   with part(f'bonnet{i}',2):hexa('n',CH,33.2,30.2,46.2,h,3.,.6,0.,.85);turn('c',CH,[(15.8,43.8),(15.8,46.),(12.6,50.4),(12.,54.6),(9.4,56.8),(6.5,56.8),(6.5,67.)],h,16)
  # nozzle 059X: up, over the tub in two bends, down
  th=np.radians(69.9);r1,r2=29.7,35.4;z1=82.95;B=[(0,-20.) if lod>2 else (0,53.4)];k1,k2=nn(5,3,2,1),nn(8,4,3,2)
  B+=[(r1*(1-cos(t)),z1+r1*sin(t)) for t in np.linspace(0,th,k1+1)];a,b=B[-1];c=(a+91.5*sin(th),b+91.5*cos(th));m=(c[0]+r2*cos(th),c[1]-r2*sin(th))
  B+=[(m[0]-r2*cos(t),m[1]+r2*sin(t)) for t in np.linspace(th,pi,k2+1)];B.append((B[-1][0],97.4 if lod<3 else 73.));Q=np.array([tuple(o+np.array([0,-p_,q_])) for p_,q_ in B])
  with part(f'spout{i}'):tube("t",CH,Q,8.5,nn(12,8,6,4),caps=lod>2)
  if lod<3:
   e=Fr((o[0],o[1]-B[-1][0],o[2]+98.),(1,0,0),(0,-1,0))
   with part(f'aerator{i}',2):turn('a',CH,[(8.4,0),(9.9,3.),(11.7,6.6),(11.4,23.4),(10.6,25.),(9.4,25.),(9.2,21.5),(0,21.5)],e,16)
  q=h.at(0,0,0,(14,-9)[i])
  with part(f'handle{i}',3):star(q)
  if lod<3:
   with part(f'index{i}',2):turn('i','index',[(9.3,80.3),(8.1,80.95),(4.8 if lod<2 else 2.5,80.95)],q,16,dens=1.4) # colored ring level with the hub, screw standing out of it, as on the photo of the B-0210
   screw(f'handle_screw{i}',q.at(0,0,80.9,37*i+11),5.4,3.,'zinc')
def plates():
 for i,(a,b) in enumerate(((-356.4,-162.6),(548.8,742.6))):
  g=wall((a+b)/2,1333.5);w,h=b-a,119.;W=(30.,-6.)
  with part(f'sensor{i}',orient=lod>1):
   if lod<2:
    B_=rr(46,25,2.4,nn(3,1))+W;rows=[(rr(w,h,3.,nn(3,1)),-.2),(rr(w,h,3.,nn(3,1)),1.2),(rr(w-9,h-9,2.,nn(3,1)),5.5),(rr(w-10.6,h-10.6,1.6,nn(3,1)),6.)];rows=rows if lod<1 else rows[:2]+rows[3:];c=loops('e','olive',rows,g,FI,corners=False,tol=.3);flat('f','olive',g,rows[-1][0][c[:-1]],6.,FI,holes=[B_[:-1][::-1]]);loops('w','dark',[(B_,6.),(B_,4.)],g,FI,corners=False,tol=.1)
   else:c=loops('e','olive',[(box(w,h),0),(box(w-9,h-9),6)],g,FI,corners=False);flat('f','olive',g,box(w-9,h-9)[:-1],6.,FI)
  with part(f'window{i}',3,face=(0,-1,0)):flat('window_top','redglass',g,(rr(45.4,24.4,2.2,2) if lod<1 else box(45,24))[:-1]+W,5.2 if lod<2 else 6.3,LA)
  if lod<3:
   for k,z in enumerate((44,-44)):screw(f'sensor_screw{i}{k}',g.at(0,z,5.9,31*k+50*i),4.,2.3,'zinc')
def dispenser():
 f=wall(2,1291.5);n=nn(4,3,2,0);SS='satin';q=lambda d,r=22.1:rr(120-2*d,205-2*d,max(r-d,2.),n) if n else box(120-2*d,205-2*d) # sizes off the maker's drawing
 with part('soap_body',orient=False):
  if lod<2:R=[(q(0),0.),(q(0),6.7),(q(.7),8.4),(q(2.4),9.1),(q(3.7),9.1),(q(3.7),64.)] if lod<1 else [(q(0),0.),(q(0),8.4),(q(3.7),9.1),(q(3.7),64.)]
  else:R=[(q(0),0.),(q(0),9.1),(q(3.7),9.1),(q(3.7),64.)] if lod<3 else [(q(0),0.),(q(2),68.)]
  R+=[(q(3.7+6.*(1-cos(t))),64.+6.*sin(t)) for t in np.linspace(0,pi/2,nn(4,3,2,2))[1:]] if lod<3 else [(q(6),70.)]
  c=loops('b',SS,R,f,FI,corners=False,tol=.5,least=(3,5));flat('front',SS,f,R[-1][0][c[:-1]],70.,FI)
 if lod<2:
  with part('soap_lid',1):plate('l',SS,rr(66,40,3,nn(2,1)),1.2,Fr((2,YB-36,1291.5+98.7),(1,0,0),(0,1,0)),.4)
 if lod<3:
  w=f.at(0,-46.,69.9)
  with part('soap_window',2):turn('g','soap',[(9.9,-.1),(9.9,1.2),(9.2,1.9),(7.5,1.9),(6.7,2.9),(5.6,3.4),(0,3.4)] if lod<2 else [(9.9,-.1),(9.,1.9),(6.,3.4),(0,3.4)],w,24,dens=1.4) # one clear cap: flat rim, middle standing out
 with part('soap_button',3,orient=False):
  p=f.at(0,-79.65);o=79.5 if lod<3 else 69.;S=[(rr(35.5,26.5,2.,nn(3,1,1)),o),(rr(35.5,26.5,2.,nn(3,1,1)),88.8),(rr(33.1,24.1,1.4,nn(3,1,1)),90.)] if lod<2 else [(box(35.5,26.5),o),(box(35.5,26.5),90.)]
  c=loops('p','black',S,p,FI,corners=False,tol=.3);flat('t','black',p,S[-1][0][c[:-1]],90.,FI,holes=[circle(8.1,0,0,16)[:-1][::-1]] if lod<2 else [])
  if lod<2:turn('d','black',[(8.1,90.),(6.3,89.1),(3.4,88.4),(0,88.2)],p,16,shape=lambda t,r:0*t+1) # round dish for the thumb
  if lod<3:q_=rr(35.5,26.5,2.,nn(3,1,1))[:-1] if lod<2 else box(35.5,26.5)[:-1];flat('u','black',Fr(p(0,0,o),-p.x,p.y),q_*[1,1],0,FI)
 if lod<3:
  with part('soap_neck',2):turn('n','black',[(9.85,69.6),(9.85,79.6)],f.at(0,-79.65),16)
 if lod<2:
  with part('soap_spout',1):turn('n','black',[(2.15,.0),(2.15,2.4),(1.6,3.),(0,3.)],Fr((2,YB-86,1291.5-92.9),(1,0,0),(0,-1,0)),12)
def doors():
 for i,(a,b,lx) in enumerate(((-862,-15,-438.5),(12,859,436.5))):
  g=Fr(((a+b)/2,-161,267.5),(1,0,0),(0,0,1))
  with part(f'door{i}'):slab('d','wood',b-a,511,1.,.8,19.05,g,TR)
  k=Fr((lx,-161,467.2),(1,0,0),(0,0,1));H=50.8 # slide bolt pushed up into its strike
  with part(f'bolt_track{i}',3,orient=lod>1):
   s=[(-8.75,0),(8.75,0),(8.75,7.4),(5.4,7.4),(5.4,2.6),(-5.4,2.6),(-5.4,7.4),(-8.75,7.4)] if lod<2 else [(-8.75,0),(8.75,0),(8.75,8.4),(-8.75,8.4)]
   T=k.at(0,-H);S=[np.array(k(x,-H,c),float).ravel() for x,c in s];along('t','black',np.array([(x,-c) for x,c in s+s[:1]])[::-1],[np.array(k(0,-H,0),float).ravel(),np.array(k(0,H if lod<3 else H+16,0),float).ravel()],(1,0,0),tol=.3)
  if lod<3:
   with part(f'bolt_rod{i}',2):along('r','black',box(10.4,5.6),[np.array(k(0,z,5.6),float).ravel() for z in(-H+13,H+16)],(1,0,0),tol=.3)
   with part(f'bolt_knob{i}',2):turn('k','black',[(2.8,8.),(2.8,10.8),(5.8,11.4),(7.94,14.),(7.6,16.6),(5.,18.6),(0,19.05)],k.at(0,-H+20),16)
  if lod<2:
   screw(f'bolt_screw{i}',k.at(0,-H+6.5,2.5,25+60*i),3.25,.5,'blackzinc')
   with part(f'strike{i}',1):plate('s','black',rr(35.5,10.8,.8,1),1.4,Fr((lx,-165.35,533.),(1,0,0),(0,-1,0)),.2,holes=[np.array([(6.3,4.15),(6.3,.6),(5.6,-1.),(4.1,-1.65),(-4.1,-1.65),(-5.6,-1.),(-6.3,.6),(-6.3,4.15)])]) # loose strike beside the bolt: 354 by 108 pixels, slot 126 by 58 lies 12 pixels from the front edge
def model():sides();back();bands();trough();drains();faucets();plates();dispenser();doors()
