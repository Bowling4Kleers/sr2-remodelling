"""IV stand with the small teal monitor. Millimetres, origin on the floor under the pole; hooks along x, monitor at +y, clamp knob at -y, z up.
Outline measured on SR2's IVrackA04 (bars 562, height 1925, block 44 x 74 x 119, plate 64 x 150 x 28, monitor leaning back 22.6 degrees); parts follow the photographed BCI Capnocheck II (1999) in its rubber boot with pole bracket 8409, on a Clinton stand."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
Q='Monitor';CH='chrome';LEAN=22.6;Hm=197.7;S0,C0=sin(radians(22.6)),cos(radians(22.6))
@contextmanager
def onto(m):
 "Turned parts go on this texture sheet."
 global M0
 a,M0=M0,m;yield;M0=a
def smooth(P,n=6):
 P=np.array(P,float);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
 for i in range(1,len(Q)-2):
  a,b,c,d=Q[i-1:i+3]
  for t in np.linspace(0,1,n,endpoint=False):o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
 return np.array(o+[P[-1]])
def strip(name,down,X,Y):
 "Flat bar with rounded corners; the lower one dips under the other in the middle."
 L=281.;h=[(0,75.),(28,75.),(36,81.)] if down else [(0,81.)];h+=[(L-6,81.)]+[(L-6+6*sin(a),81.) for a in np.linspace(0,pi/2,4)[1:]];h=np.array(h,float);P=np.vstack([h[:0:-1]*[-1,1],h]);e=np.maximum(0,np.abs(P[:,0])-L+6);k=1-(6-np.sqrt(np.maximum(0,36-e*e)))/25
 with part(name):along('s',CH,ring(50,6,.9,1) if lod<2 else ring(50,6,.01,0),P[:,:1]*A(*X)+P[:,1:]*A(0,0,1),Y,scale=lambda i,q:np.array(q)*[k[i],1],tol=.8 if lod<2 else .6,least=(2,4),dens=1.05)
def caster(n,x,y,turned):
 "Twin wheel, 61 mm, under a half-round hood, trailing 21 mm behind its stem."
 s_=1.215;f=W.at(x,y,0,turned)
 if lod>2:
  with part(f'far{n}'):along('f','caster',[(-29,0),(12,0),(24,27),(12,78),(-17,78),(-51,36),(-29,0)],[f(0,26,0),f(0,-26,0)],f.x,tol=.1,least=(2,7))
  return
 m=lambda L:[(a*s_,b*s_) for a,b in L];X=Fr(f(-21,0,30.4),-f.x,(0,0,1))
 with part(f'stem{n}',1):turn('s','zinc',m([(5,48),(5,59.6),(11,60),(11,62.4),(9,64.3)]),f,16,tol=1.4)
 with part(f'neck{n}',2): # its foot follows the hood, so it stays clear of the wheels
  a=np.linspace(0,2*pi,(19,13,9)[lod]);c,q=np.cos(a),np.sin(a);r=11.54;foot_=np.maximum(30.4+np.sqrt(np.maximum((35.2,37.5,37.5)[lod]**2-(21+r*c)**2,0)),(48.6,51,51)[lod])
  R=np.array([f(r*c,r*q,foot_),f(12.76*c,12.76*q,68.),f(10.45*c,10.45*q,70.96)]);sheet('k','caster',R,M0,.05,'u',1.,(3,len(a)),even=True)
  for i_,z in((0,r),(2,10.45)):poly('ke'+str(i_),'caster',R[i_][:-1],np.stack([z*c,z*q],1)[:-1])
 for s in(-1,1):
  g=X if s>0 else Fr(X.o,X.x,-X.y)
  with part(f'wheel{n}{s}'):turn('w','caster',m([(5,3.4),(22.6,3.4),(24.6,5),(25,8),(25,17),(23.6,20.4),(20.6,21.6),(18.4,20.2),(9,19.4),(7.6,21.4),(5.4,22.4),(0,22.6)] if lod<1 else [(0,3.4),(25,3.4),(25,19),(21,21.6),(0,21.6)]),g,28,least=8,tol=.45 if lod<1 else 1.7,dens=1.2)
 t=np.radians(np.linspace(8,168,17))
 with part(f'hood{n}',2):
  P=np.array([X((28.7*cos(a)+(3.*sin(a)**3))*s_,28.7*sin(a)*s_,0) for a in t])
  along('h','caster',m([(-1.4,-23),(1.2,-23),(2.2,-21),(2.2,21),(1.2,23),(-1.4,23),(-1.4,-23)]),P,np.array([unit(q-X.o) for q in P]),tol=.45 if lod<1 else 1.,least=((11,8,4)[lod],5),dens=1.2)
 with part(f'web{n}',1):
  L=np.array([(r*cos(a),r*sin(a)) for r,a in [(28,b) for b in t]]+[(-9,-7),(9,-7)])*s_;L=np.vstack([L,L[:1]]);plate('w','caster',L,6,X.at(0,0,-3),0,tol=.6 if lod<1 else 1.4)
 if n==2:
  with part('thread',0):turn('t','thread',[(5,-3.6),(9.6,-3.4),(11.2,-1.2),(10.4,1.4),(11.4,2.6),(8.8,3.5),(5,3.6)],X,16,shape=lambda t,r:1+.13*sin(3*t)+.08*sin(5*t+r),tol=.6)
def base():
 strip('bar_low',1,(0,1,0),(-1,0,0));strip('bar_top',0,(1,0,0),(0,1,0))
 for i,(x,y,t) in enumerate(((250,0,10),(0,250,-22),(-250,0,4),(0,-250,31))):
  caster(i,x,y,t);bolt(f'acorn{i}',W.at(x,y,84,17*i),13,6.2,True,'zinc')
  with part(f'dome{i}',1):turn('d','zinc',[(5.7,7.4)]+[(5.4*cos(a),7.9+5.*sin(a)) for a in np.linspace(0,pi/2,6)],W.at(x,y,84),16,tol=.3)
 with part('washer',1):turn('w','zinc',[(5,72.1),(20.6,71.8),(22.4,71.3),(22.4,69.9),(20,70.6),(5,70.6)],W,28)
 bolt('middle',Fr((0,0,70.8),(1,0,0),(0,-1,0)),17,7,False,'zinc')
def pole():
 with part('sleeve'):turn('t',CH,[(23,84),(23,196),(20.2,199),(16,199)],W,32,grain='v',tol=.8,least=8,dens=1.1)
 with part('sleeve_weld',1):turn('w',CH,[(22.8,90),(24.2,89.4),(27,85.8),(27.6,83.8)],W,32,tol=1.)
 f=Fr((22.9,0,166),(0,1,0),(0,0,1))
 with part('set_screw',0,face=f.z):
  with onto('Stand'):turn('r','zinc',[(4.6,-.2),(4.6,.5),(3.4,.6),(3.,.1)],f,16,tol=.4,dens=2.)
  t=np.linspace(0,2*pi,7);h=np.stack([1.6*np.cos(t),1.6*np.sin(t)],1);c=circle(3.05,n=16);poly('f','zinc',f(c[:-1,0],c[:-1,1],.12),c[:-1],[(f(h[:-1,0],h[:-1,1],.12),h[:-1])],dens=2.);sheet('hex','dark',np.array([f(h[:,0],h[:,1],.12),f(h[:,0],h[:,1],-2.4)]),tol=.01);poly('pit','dark',f(h[:-1,0],h[:-1,1],-2.4),h[:-1])
 with part('pole'):turn('t',CH,[(16,197),(16,1921)],W,32,grain='v',tol=.9,least=8)
 with part('cap'):turn('c','black',[(16,1920),(17.2,1920.2),(17.4,1921.6),(16.6,1924.4),(14,1925.4),(0,1925.6)] if lod<2 else [(16,1921),(16,1925),(0,1925)],W,32,tol=.9,least=8,dens=1.4)
def hooks():
 "One rod through the pole; both ends curl forward and turn up."
 L=[(-18,0,1888),(-160,0,1888),(-181,4,1886),(-196,17,1879),(-201,32,1871),(-194,48,1864.5),(-180,58,1863),(-168,60,1867),(-162,60,1876),(-161,60,1888),(-161,60,1919)]
 R=[(18,0,1888),(150,0,1888),(168,4,1885),(180,17,1877),(182,33,1868.5),(173,47,1862),(159,56,1860),(145,59,1864),(138,58.5,1873),(136,57.5,1886),(134,56,1919)]
 for n,p in(('left',L),('right',R)):
  P=np.vstack([A(*p[0])[None],smooth(np.array(p[1:],float),3 if lod<2 else 1)]);r=np.array([unit(np.cross(P[min(i+1,len(P)-1)]-P[max(i-1,0)],(.31,.2,.93) if i<len(P)-4 else (0,1,.01))) for i in range(len(P))])
  # carry the first direction along so the rod does not twist
  t0=unit(P[1]-P[0]);x=A(0,1,0);r=[]
  for i in range(len(P)):t=unit(P[min(i+1,len(P)-1)]-P[max(i-1,0)]);x=unit(x-t*(x@t));r.append(x)
  with part('hook_'+n):along('r',CH,ring(10,10,4.9,(3,1,1,1)[lod]),P,np.array(r),caps=lod>2,tol=.8,least=((10,7,6,4)[lod],(8,6,5,4)[lod]),dens=1.5)
  e=unit(P[-1]-P[-2])
  with part('tip_'+n,2):along('t','rubber',ring(13,13,6.4,3 if lod<1 else 1),[P[-1]-e*13,P[-1],P[-1]+e*3.6,P[-1]+e*5.8,P[-1]+e*6.6],r[-1],scale=lambda i,q:np.array(q)*(1,1,.92,.66,.3)[i],tol=.7,least=(3,6 if lod<1 else 5),dens=1.5)
  s=-1 if n=='left' else 1
  with part('hook_weld_'+n,0):turn('w',CH,[(4.8,20.6),(6.2,19.6),(8.4,16.8),(9.6,14.2),(9.8,11)],Fr((0,0,1888),(0,1,0),(0,0,s)),16,tol=1.)
MF=Fr((0,94,1134.6),(-1,0,0),(0,-S0,C0)) # u to the viewer's right, v up along the monitor, w out of its front
def shell(name,kind,rows,fr,cut=(),mat=Q,tol=.7,dens=1.,mid=None):
 "Skin through loops at heights; each cut is (corner index, between which rows, holes(frame) ) and gives a flat side with openings. Returns kept corners."
 P=np.array([fr(l[:,0],l[:,1],c) for l,c in rows]);c=thin(P.transpose(1,0,2),TOL[lod]*tol);n=len(rows)
 if lod>0 or not cut:_,c=sheet(name,kind,P,mat,tol,'u',dens,(n,4),even=True);return P,c
 c=np.unique(np.concatenate([c]+[[i,i+1] for i,*_ in cut]));at=sorted(i for i,*_ in cut);m=P.shape[1]
 go=[(0,at[0])]+[(a+1,b) for a,b in zip(at,at[1:])]+[(at[-1]+1,m-1)]
 for k,(i,j) in enumerate(go):
  if j>i:q=c[(c>=i)&(c<=j)];sheet(f'{name}{k}',kind,P[:,q],mat,.001,'u',dens,(n,len(q)),rows=range(n),even=True)
 for i,r0,r1,f in cut:
  for k,rs in (('a',range(0,r0+1)),('b',range(r1,n))):
   if len(rs)>1:sheet(f'{name}_{i}{k}',kind,np.array([[P[r][i],P[r][i+1]] for r in rs]),mat,.01,'u',dens,(len(rs),2),rows=range(len(rs)))
  a,b,d=P[r0][i],P[r0][i+1],P[r1][i];x=unit(b-a);nn=np.cross(x,d-a);T=Fr((a+b)/2,x,d-a);h=float((d-a)@T.y);l=np.linalg.norm(b-a)/2;q=np.array([(-l,0),(l,0),(l,h),(-l,h)]);H=f(T,h);poly(f'{name}_{i}m',kind,T(q[:,0],q[:,1],0),q,[(T(g[:-1,0],g[:-1,1],0),g[:-1]) for g in H],mat=mat,dens=dens)
 return P,c
def hole(name,fr,l,z0,z1,kind='boot',floor=None,mat=Q,dens=1.,tol=.5,top=1.):
 "Wall of an opening from z0 down to z1, with a floor when one is named."
 m=np.array([l.mean(0)]);sheet(name,kind,np.array([fr(l[:,0],l[:,1],z0),fr(l[:,0],l[:,1],z1)]),mat,.01,'u',dens,(2,len(l)))
 if floor:poly(name+'_floor',floor,fr(l[:-1,0],l[:-1,1],z1),l[:-1],mat=mat,dens=dens)
flip=lambda T:1. # sides are turned outward when the part closes
def face_outline(d=0.,low=12.8):
 L=[(-71.6,186.9),(0,197.7),(71.6,186.9),(54.5,low),(-54.5,low)];return inset(rounded(L,[12,205,12,4,4],(5,3,2,1)[lod]),d) if d else rounded(L,[12,205,12,4,4],(5,3,2,1)[lod])
def clamp():
 "Milled C block hooked round the pole, folded sheet channel on top with the pierced tab for the monitor, spindle and lobed knob."
 z0,z1=1053.,1172.;ztop=1200.
 a_=[pi/2+pi*k/(12 if lod<1 else 6) for k in range((12 if lod<1 else 6)+1)];r_=16.7
 e=lambda cx,cy,r,b0,b1,n=(4 if lod<1 else 1):[(cx+r*cos(b),cy+r*sin(b)) for b in np.linspace(b0,b1,n+1)]
 O=np.array(e(-19,-34,3,pi,1.5*pi)+e(19,-34,3,1.5*pi,2*pi)+e(16,-r_-6,6,0,pi/2)+[(r_*cos(b),r_*sin(b)) for b in a_[::-1]]+e(16,r_+6,6,-pi/2,0)+e(19,34,3,0,pi/2)+e(-19,34,3,pi/2,pi)) if lod<2 else rr(44,74,0,1)[:-1]
 O=np.vstack([O,O[:1]])
 with part('block'):plate('b','olive',O,(z1 if lod>1 else ztop-3)-z0,W.at(0,0,z0),1.2,tol=.5)
 wb=-13.2 # back of the tab, measured from the monitor
 fy=lambda z:94+(wb-(z-1134.6)*S0)/C0
 def loop(z,d=0.):
  x=32-d;yb=-75+d;yf=fy(z)-d;r=max(.6,4-d);n=(3,1,1,1)[lod];s=r_+1.+d
  L=[(-x+r*(1-cos(b)),yb+r*(1-sin(b))) for b in np.linspace(0,pi/2,n+1)]+[(x-r*(1-sin(b)),yb+r*(1-cos(b))) for b in np.linspace(0,pi/2,n+1)]
  if lod<2:L+=[(x,-s)]+[(s*cos(b),s*sin(b)) for b in a_[::-1]]+[(x,s)]
  L+=[(x,yf),(-x,yf)];return np.array(L+L[:1])
 with part('plate'):
  rows=[(loop(1197,3),1197),(loop(1172,3),1172),(loop(1172),1172),(loop(1197.6),1197.6),(loop(1199.3,.7),1199.3),(loop(1200,2.4),1200)] if lod<2 else [(loop(1172),1172),(loop(1200),1200)]
  P=np.array([W(l[:,0],l[:,1],z) for l,z in rows]);_,c=sheet('e','olive',P,M0,.6,'u',1.,(len(rows),5),rows=range(len(rows)),even=True);H=[]
  if lod<1:h=circle(8,0,-54,20);H=[h];sheet('bore','olive',np.array([W(h[:,0],h[:,1],1200),W(h[:,0],h[:,1],1197)]),tol=.5)
  for n,(l,z) in(('low',rows[0]),('top',rows[-1])):q=l[c[:-1]];poly(n,'olive',W(q[:,0],q[:,1],z),q,[(W(h[:-1,0],h[:-1,1],z),h[:-1]) for h in H])
 for i,y in enumerate((-29,29)):
  with part(f'plate_screw{i}',0,face=(0,0,1)):
   f=W.at(0,y,1200.02);turn('r','zinc',[(4.2,-.1),(4.2,4.4),(3.8,4.9),(3.3,5)],f,20,tol=.35,dens=1.6);u=np.linspace(0,2*pi,7);h=np.stack([2.3*np.cos(u),2.3*np.sin(u)],1);c=circle(3.3,n=20);poly('f','zinc',f(c[:-1,0],c[:-1,1],5),c[:-1],[(f(h[:-1,0],h[:-1,1],5),h[:-1])],dens=1.6);sheet('hex','dark',np.array([f(h[:,0],h[:,1],5),f(h[:,0],h[:,1],2.4)]),tol=.01);poly('pit','dark',f(h[:-1,0],h[:-1,1],2.4),h[:-1])
 # pierced tab: lies on the back of the monitor, its round window leaves the loudspeaker free
 T=rounded([(-32,44),(32,44),(32,82),(25,131),(-25,131),(-32,82)],[4,4,8,5,5,8],3 if lod<1 else 1)
 with part('tab',2):plate('t','olive',T,3,MF.at(0,0,wb),.6,holes=[circle(22.4,0,103,28)] if lod<2 else [],tol=.6)
 with part('tab_screw',0):f=Fr(MF(0,57,wb),-MF.x,MF.y);turn('h','zinc',[(8.4,0),(9,.6),(9,6.4),(8.2,7.2),(5.4,7.6),(0,7.7)],f,24,tol=.5,dens=1.6)
 S_=Fr((0,-37,1095.5),(1,0,0),(0,0,1)) # x sideways, y up, z away from the block
 with part('bush',1):turn('b','zinc',[(11,-.3),(11,1.6),(9.8,2.4),(5,2.4)],S_,20,tol=.8,dens=1.4)
 with part('spindle',2):turn('s','thread_zinc',[(5,0),(5,28)],S_,16,tol=.8,dens=2.2,least=6)
 with part('knob'):
  lobe=lambda t,r:1-.15*np.minimum(r/24,1)**4*(.5+.5*np.cos(6*t))**2
  turn('k','black',[(5,26),(12,26.4),(13.4,31.4),(19,35.4),(23,37.6),(24,40),(24,51.6),(23,54),(20.6,55),(18.8,55),(18.2,54.1),(0,54.1)] if lod<1 else [(5,26),(13.4,31.4),(24,39),(24,52),(20.6,55),(0,55)],S_,48,shape=lobe,tol=.35 if lod<1 else .7,least=8,dens=1.4)
def slab():
 "Front half of the boot: domed, tapered, open to the plate, lens window on its right side."
 if lod>1:
  rows=[(face_outline(4),6.4),(face_outline(),10),(face_outline(),22),(face_outline(3.4),26.6)] if lod<3 else [(face_outline(),6.4),(face_outline(),26.6)]
  with part('slab'):
   P,c=shell('side','boot',rows,MF);k=c[:-1];b=rows[0][0][k];poly('back','boot',MF(b[:,0],b[:,1],6.4),b,mat=Q);f=rows[-1][0][k];B=box(47,55,0,143)[:-1];poly('front','plate',MF(f[:,0],f[:,1],26.6),f,[(MF(B[:,0],B[:,1],26.6),B)],mat=Q,dens=1.5)
  with part('screen',3,face=MF.z):poly('s','screen',MF(B[:,0],B[:,1],26.6),B,mat=Q,dens=2.2)
  return
 rows=[(face_outline(6),6.4),(face_outline(2),7.6),(face_outline(),10),(face_outline(),22.4),(face_outline(1.2),25),(face_outline(3.2),26.4),(face_outline(5.6),27)];o=rows[2][0]
 e=[i for i in range(len(o)-1) if np.linalg.norm(o[i+1]-o[i])>100];right=[i for i in e if o[i,0]>0]
 U=rounded([(-62.2,177.4),(0,189.8),(62.2,177.4),(51.4,58),(-51.4,58)],[9,145,9,7,7],(5,2)[lod>0])
 def lens(T,h):s=T.x@MF.y;a=np.linspace(0,pi,9);return [np.vstack([np.stack([(9+(19*np.cos(a)))*(1 if s>0 else -1) ,h/2-4.6+9.2*np.sin(a)],1),[[(9+19)*(1 if s>0 else -1),h/2-4.6]]])]
 with part('slab'):
  P,c=shell('side','boot',rows,MF,[(right[0],2,3,lens)]);b=rows[0][0][c[:-1]];poly('back','boot',MF(b[:,0],b[:,1],6.4),b,mat=Q)
  t=thin(np.array([MF(U[:,0],U[:,1],0)]).transpose(1,0,2),TOL[lod]*.5);U=U[t];f=rows[-1][0][c[:-1]];poly('lip','boot',MF(f[:,0],f[:,1],27),f,[(MF(U[:-1,0],U[:-1,1],27),U[:-1])],mat=Q)
  sheet('wall','boot',np.array([MF(U[:,0],U[:,1],27),MF(U[:,0],U[:,1],25.2)]),Q,.01,'u',1.,(2,len(U)))
  B=rr(67,18,8.8,5 if lod<1 else 2);B[:,1]+=85;K=rr(48,56,1,1);K[:,1]+=143
  u_=U[:-1];poly('plate','plate',MF(u_[:,0],u_[:,1],25.2),u_,[(MF(B[:-1,0],B[:-1,1],25.2),B[:-1]),(MF(K[:-1,0],K[:-1,1],25.2),K[:-1])],mat=Q,dens=1.7)
  if lod<1: # the round keys stand in real holes with .4 of air
   hole('bar',MF,B,25.2,24.4,'plate',dens=1.7);W3=[circle(6.8,x,85,24) for x in(-22,0,22)];poly('bar_floor','bar_floor',MF(B[:-1,0],B[:-1,1],24.4),B[:-1],[(MF(q[:-1,0],q[:-1,1],24.4),q[:-1]) for q in W3],mat=Q,dens=1.7)
   for i_,q in enumerate(W3):hole(f'keyhole{i_}',MF,q,24.4,22.7,'plate','case_dark',dens=1.)
  else:hole('bar',MF,B,25.2,24.4,'plate','bar_floor',dens=1.7)
  sheet('well','lilac',np.array([MF(K[:,0],K[:,1],25.2),MF(K[:,0],K[:,1],24.9)]),Q,.01,'u',1.7,(2,len(K)));poly('glass_edge','lilac',MF(K[:-1,0],K[:-1,1],24.9),K[:-1],mat=Q,dens=.5)
  if lod<1:
   # the dark lens behind the half-moon opening
   i=right[0];a,b,d=P[2][i],P[2][i+1],P[3][i];T=Fr((a+b)/2,unit(b-a),d-a);h=float((d-a)@T.y);g=lens(T,h)[0];s=1 if (T.z@MF.x)>0 else -1;sheet('lens_wall','boot',np.array([T(g[:,0],g[:,1],0),T(g[:,0],g[:,1],-1.8*s)]),Q,.01,'u',1.,(2,len(g)));poly('lens','lens',T(g[:-1,0],g[:-1,1],-1.8*s),g[:-1],mat=Q,dens=1.4)
 with part('screen',3,face=MF.z):S=box(47,55,0,143)[:-1];poly('s','screen',MF(S[:,0],S[:,1],26.2),S,mat=Q,dens=2.6)
 with part('frame',1): # raised grey-lilac window frame
  n=4 if lod<1 else 1;q=lambda w,h,r:rr(w,h,r,n)+[0,143];R=[(q(60,70,3.2),24.8),(q(60,70,3.2),27.6),(q(58.6,68.6,2.6),28.4),(q(52,60,1.6),28.4),(q(47,55,.8),26.1),(q(47,55,.8),24.8)];sheet('f','lilac',np.array([MF(l[:,0],l[:,1],w) for l,w in R]),Q,.5,'u',1.7,(6,8),rows=range(6),even=True)
def foot():
 "Foot of the boot, level on its underside: the lip lies over the face, the twist door of the battery sits below."
 z_=lambda w:-3.7+.4136*(w+4);S=[(54,28.6),(66,22),(82,5),(44,-9.9),(z_(-9.9),-9.9),(z_(43),43)] # the first side is split in two, so it must not be the underside
 L=rounded(S,[14,16,9,14,5,5],(4,2,1,1)[lod]) if lod<3 else np.array([S[i] for i in(0,2,4,5,0)])
 F_=Fr(MF.o,MF.y,MF.z) # loops lie in the side view, height runs across the monitor
 rows=[(inset(L,4.6),-77.),(inset(L,1.8),-75.8),(inset(L,.5),-73.6),(L,-71),(L,71),(inset(L,.5),73.6),(inset(L,1.8),75.8),(inset(L,4.6),77.)] if lod<1 else [(inset(L,4),-77.),(L,-73),(L,73),(inset(L,4),77.)] if lod<3 else [(L,-77.),(L,77.)]
 i=int(np.argmax(np.linalg.norm(np.diff(L,axis=0),axis=1)*(np.abs(np.diff(L,axis=0)[:,1])>30)*((L[:-1,0]+L[1:,0])<40)))
 with part('foot'):
  pits=lambda T,h:[circle(4,(MF(0,20,-9.9)-T.o)@T.x,h/2+x,16) for x in(-31,31)] # screw pits in the back, below the bracket
  jb=int(np.argmax(np.abs(np.diff(L[:,0]))*(np.abs(L[:-1,1]+9.9)+np.abs(L[1:,1]+9.9)<.2)))
  P,c=shell('f','boot',rows,F_,[(i,3,4,lambda T,h:[circle(20.6,0,h/2,28)]),(jb,3,4,pits)] if lod<1 else [(i,3,4,lambda T,h:[circle(20.6,0,h/2,28)])])
  for n,r in(('l',0),('r',-1)):q=rows[r][0][c[:-1]];poly('end_'+n,'boot',F_(q[:,0],q[:,1],rows[r][1]),q,mat=Q)
  if lod<1:
   a,b,d=P[3][i],P[3][i+1],P[4][i];T=Fr((a+b)/2,unit(b-a),d-a);h=142.;s=1 if T.z[2]<0 else -1;g=circle(20.6,0,h/2,28);hole('door',T,g,0,-3*s,'boot','dark',dens=1.);Td=T,h,s
   a,b,d=P[3][jb],P[3][jb+1],P[4][jb];T=Fr((a+b)/2,unit(b-a),d-a);h=float((d-a)@T.y);s=1 if T.z@MF.z<0 else -1
   for n,g in enumerate(pits(T,h)):hole(f'pit{n}',T,g,0,-4.4*s,'boot','case')
   T,h,s=Td
 if lod<1:
  D=Fr(T(0,h/2,-2.6*s),T.x,T.y*s) # looks down
  with part('door',0):
   with onto(Q):turn('d','case',[(20,-.2),(20,2.2),(19.2,3),(17,3),(15.6,2.4),(13,.6),(0,.4)],D,32,tol=.5,dens=1.3)
  with part('door_bar',0):plate('b','case',rr(35,6.4,3,3),2.7,D.at(0,0,.2,64),.7,mat=Q,dens=1.4)
def hump():
 "Back half of the boot with the openings for grip fields, loudspeaker, charger jack and screws."
 L=rr(88,127,7,4 if lod<1 else 1);L[:,1]+=66.5;Bk=Fr(MF.o,-MF.x,MF.y) # looks out of the back; a runs to world +x
 rows=[(L,-7.),(L,5.8),(inset(L,1.),8.2),(inset(L,3.4),9.6)] if lod<1 else [(L,-7.),(L,7.5),(inset(L,2.6),9.6)] if lod<2 else [(L,-7.),(L,9.6)]
 e=[i for i in range(len(L)-1) if np.linalg.norm(L[i+1]-L[i])>100]
 win=lambda T,h:[rr(62,9,4,5 if lod<1 else 3)+[(18 if T.x@MF.y>0 else -18),h/2+1.2]]
 g=circle(20.4,0,103,28);j=circle(6,32,117,24)
 with part('hump',2 if lod<3 else 3):
  P,c=shell('h','boot',rows,Bk,[(i,0,1,win) for i in e]);q=rows[0][0][c[:-1]];poly('in','boot',Bk(q[:,0],q[:,1],-7),q,mat=Q,dens=.3)
  H=[g,j]+[circle(4.3,x,20,16) for x in(-31,31)] if lod<1 else [];q=rows[-1][0][c[:-1]];poly('back','boot',Bk(q[:,0],q[:,1],9.6),q,[(Bk(k[:-1,0],k[:-1,1],9.6),k[:-1]) for k in H],mat=Q)
  if lod<1:
   hole('grille_wall',Bk,g,9.6,7.4,'boot','case_dark');hole('jack_wall',Bk,j,9.6,3.,'boot','jack',dens=1.5)
   for n,i in enumerate(e):
    a,b,d=P[0][i],P[0][i+1],P[1][i];T=Fr((a+b)/2,unit(b-a),d-a);h=float((d-a)@T.y);k=win(T,h)[0];s=1 if (T.z@((a+b)/2-MF(0,66,0)))>0 else -1;hole(f'win{n}',T,k,0,-2*s,'boot','grip',dens=1.3)
 with part('grille',0,face=Bk.z):
  H=[]
  for k in range(-4,5):
   y=k*4.1;l=np.sqrt(20.2**2-(abs(y)+1.2)**2)-1.6;H.append(np.array([(-l,103+y-.9),(l,103+y-.9),(l+.8,103+y),(l,103+y+.9),(-l,103+y+.9),(-l-.8,103+y)]))
  q=circle(20.4,0,103,28)[:-1];poly('g','case',Bk(q[:,0],q[:,1],8.4),q,[(Bk(k[:,0],k[:,1],8.4),k) for k in H],mat=Q,dens=1.5)
 with part('jack_pin',0):along('p','zinc',ring(2,2,.98,2),[Bk(32,117,2.8),Bk(32,117,7.6)],Bk.x,mat=Q,tol=.4,dens=1.5)
 for n,x in enumerate((-31,31)):screw(f'case_screw{n}',Bk.at(x,20,5.6),2.8,1.6)
def keys():
 f=lambda x,y,w:MF.at(x,y,w)
 for n,x in(('power',-22),('wave',0),('bell',22)):
  with part('key_'+n,1):
   with onto(Q):turn('k','key_'+n,[(6.25,-1.25),(6.25,1.7),(5.7,2.2),(4.6,2.25),(0,1.9)] if lod<1 else [(6.25,.34),(6.25,2.2),(0,2.)],f(x,85,24.4),24 if lod<1 else 12,tol=.5,dens=2.,shape=lambda t,r:1.)
 a=np.linspace(0,2*pi,21 if lod<1 else 11);o=np.stack([6.*np.cos(a),2.9*np.sin(a)],1)
 for n,x,y,t in(('menu',-15,181.3,18),('up',1,182.6,14),('down',17,180.9,10)):
  with part('key_'+n,1):plate('k','key_'+n,o,.7,f(x,y,25.1).at(0,0,0,t),.25,mat=Q,dens=2.2,tol=.5)
 for n,x,y in(('red0',-37,163),('red1',-37,156.5),('green',37.4,139),('amber',31,95.4)):
  with part('lamp_'+n,0):
   with onto(Q):turn('l','lamp_'+n.rstrip('01'),[(1.7,-.1),(1.7,.35),(1.1,.85),(0,1.)],f(x,y,25.2),12,tol=.3,dens=2.4)
def signs():
 q=np.array([r for r in rounded([(-71.6,186.9),(0,197.7),(71.6,186.9),(54.5,12.8),(-54.5,12.8)],[12,205,12,4,4],40)[:-1] if r[1]>170]);q=q[np.argsort(q[:,0])];top=lambda u:np.interp(u,q[:,0],q[:,1])
 def lay(name,kind,w,h,x,b,n):
  "Sticker that follows the dome; x runs to the viewer's right."
  u=np.linspace(x-w/2,x+w/2,n);rows=np.array([MF(u,top(u)+.12,b+v) for v in(-h/2,h/2)])
  with part(name,0,face=MF.y):sheet('s',kind,rows,Q,.004,'v',2.2,(2,n))
 lay('badge','badge',36,6.4,-4,18.9,7);lay('warning','warning',96,5.4,0,12.8,17);lay('serial','serial',18,6.4,34,18.9,5)
 # quick guide on the viewer's left flank
 o=face_outline();i=[k for k in range(len(o)-1) if np.linalg.norm(o[k+1]-o[k])>100 and o[k,0]<0][0];a,b=MF(o[i,0],o[i,1],16.4),MF(o[i+1,0],o[i+1,1],16.4);up=unit(b-a) if (b-a)[2]>0 else unit(a-b);n=np.cross(up,MF.z);n=n if n@MF.x<0 else -n;m=(a+b)/2+up*30
 with part('guide',0):f=Fr(m-n*.02,up,np.cross(n,up));plate('g','guide',rr(94,10.4,.8,2),.22,f,.05,mat=Q,dens=2.2)
def ports():
 "Socket well with its plug, and the water filter, one on each side of the pole."
 T=Fr(MF(0,130,0),-MF.x,MF.z);TX=-27.
 with part('well',1):plate('w','black',rr(28,13,3,3),1.2,T.at(TX,-1.4,-.3),.4,mat=Q,dens=1.4)
 with part('plug',2):along('p','cable_grey',ring(23.4,11,2.6,2 if lod<1 else 1),[T(TX,-1.4,.4),T(TX,-1.4,13),T(TX,-1.4,15.6),T(TX,-1.4,16.8)],T.x,scale=lambda i,q:np.array(q)*[(1,1),(1,1),(.92,.92),(.7,.8)][i],mat=Q,tol=.8,least=(3,5),dens=1.3)
 k=[0]+[v for i in range(8) for v in(1+i*2.6,2.2+i*2.6)]+[24] if lod<1 else [0,24]
 with part('relief',1):along('r','cable_grey',ring(8,8,3.9,2),[T(TX,-1.4,16.4+v) for v in k],T.y,scale=lambda i,q:np.array(q)*((1. if lod>0 or i%2==0 else .84)*(1-.32*k[i]/24)),mat=Q,tol=.2,least=(len(k),6),dens=1.3)
 F_=T.at(27,-4.2,0)
 with part('filter',1):
  with onto('Clear'):turn('f','filter',[(4.4,-.4),(4.4,2.6),(9.2,3.2),(9.9,3.8),(9.9,6.6),(9.2,7.2),(3.6,8.2),(3.2,8.8),(3.2,14),(0,14)] if lod<1 else [(4.4,0),(9.9,3.4),(9.9,7),(3.4,8.4),(3.2,14),(0,14)],F_,28,tol=.5,dens=1.8)
 with part('luer',1):along('l','filter',ring(7.4,7.4,3.6,2),[F_(0,0,11.4),F_(0,0,12),F_(0,0,19),F_(0,0,20.4)],F_.x,scale=lambda i,q:np.array(q)*(.92,1,1,.7)[i],mat='Clear',tol=.5,dens=1.8)
 with part('luer_wing',0):plate('w','filter',rr(13,1.6,.6,1),5.,F_.at(0,0,12.6,24),.3,mat='Clear',dens=1.8)
 return T(TX,-1.4,39.),T.z,F_(0,0,20.),F_.z
def frames(P,x):
 r=[]
 for i in range(len(P)):t=unit(P[min(i+1,len(P)-1)]-P[max(i-1,0)]);x=unit(x-t*(x@t));r.append(x)
 return np.array(r)
def cable(a,az,b,bz):
 P=[a,a+az*12+A(-2,0,0),(-41,30,1324),(-60,30,1318),(-76,36,1296),(-86,42,1250),(-88,38,1190),(-78,8,1130),(-55,-30,1112),(-20,-46,1105),(-6,-46.6,1103.4),(6,-46.8,1103.2),(22,-47,1094),(46,-47.5,1052),(52,-48,990),(34,-48.6,945),(0,-49,930),(-36,-49.6,948),(-52,-50,995),(-44,-50.6,1055),(-20,-51.2,1096),(-6,-51.6,1103.3),(6,-51.8,1103.3),(24,-52,1092),(56,-52.5,1040),(64,-53,970),(40,-53.5,912),(0,-54,894),(-42,-54.6,914),(-62,-55,972),(-52,-55.6,1044),(-22,-56.2,1094),(-6,-56.6,1103.4),(5,-56.9,1102.9),(15,-57.6,1092),(21,-59,1062),(22,-60,1000),(20,-60.5,900),(17,-60.5,830),(19,-60.5,806),(16,-60.5,786)]
 P=smooth(np.array([A(*q) for q in P]),(5,2,1,1)[lod]);x=MF.x
 with part('cable',2):along('c','cable',ring(4.4,4.4,2.15,1),P,frames(P,x),mat=Q,caps=False,tol=(.3,.9,.5,.5)[lod],least=(12,(8,5,4,4)[lod]),dens=.9)
 # finger clip: two shells round a spring
 o=A(15.6,-60.5,787);d=unit(A(-.10,.04,-1));x=unit(A(-.55,-.83,0)-d*(A(-.55,-.83,0)@d));y=np.cross(d,x)
 for s in(-1,1):
  R=[(0,7,6),(3,13,8),(12,19,10),(30,22,11),(48,22,10.4),(55,20,7.4),(58,16,4)]
  if lod<1:t=np.array(R,float);e=np.linspace(0,pi/2,6);t=np.vstack([[(0,7,5)],[(1.5+12*(1-cos(a)),8+13*np.sin(a),6+4.4*np.sin(a)) for a in e],[(30,22,11),(46,22,10.5)],[(46+13*np.sin(a),22*cos(a)**.55 if a<1.5 else 6,10.5*max(cos(a),.12)**.7) for a in e[1:]]]);R=[tuple(q) for q in t]
  else:R=R if lod<2 else [(0,12,8),(30,22,11),(58,18,7)]
  with part(f'clip{s}',2):along('c','cable_grey',ring(1,1,.32,3 if lod<1 else 1),[o+d*a_+y*s*(h/2+.7+.012*a_) for a_,_,h in R],x,scale=lambda i,q:np.array(q)*[R[i][1],R[i][2]],mat=Q,tol=.8 if lod else .2,least=(4,6),dens=1.3)
 with part('clip_pin',0):along('p','zinc',ring(3.4,3.4,1.68,1),[o+d*27-x*11.6,o+d*27+x*11.6],d,mat=Q)
 with part('clip_neck',1):along('n','cable_grey',ring(7.4,7.4,3.6,2),[o-d*9,o-d*2,o+d*4],x,scale=lambda i,q:np.array(q)*(.78,1,1.1)[i],mat=Q,least=(3,6),dens=1.4)
 m=P[int(np.argmin(np.linalg.norm(P-A(20,-60.5,900),axis=1)))]
 with part('flag',1):plate('f','tape',rr(24,13,.8,2),.7,Fr(m+A(9,-2.6,0),(1,0,0),(0,0,1)).at(0,0,-.2),.2,mat=Q,dens=2.)
 # sampling tube: one loose coil over the plate, free end with its cap hanging behind the knob
 G=[b,b+bz*14,(33,28,1316),(46,22,1330),(63,8,1318),(70,-10,1274),(60,-30,1228),(38,-44,1204),(12,-58,1202),(-14,-68,1202),(-31,-79,1192),(-37,-86,1160),(-37,-88,1100),(-34,-84,1030),(-29,-76,960),(-30,-72,905),(-34,-70,868)]
 G=smooth(np.array([A(*q) for q in G]),(6,2,1,1)[lod]);r=frames(G,MF.x)
 with part('tube',2):along('t','tube',ring(3.2,3.2,1.58,1),G,r,mat='Clear',caps=False,tol=(.3,.8,.5,.5)[lod],least=(10,(8,5,4,4)[lod]),dens=1.)
 e=unit(G[-1]-G[-2])
 with part('tube_cap',1):along('c','filter',ring(6.6,6.6,3.2,2),[G[-1]-e*3,G[-1]-e*2,G[-1]+e*7,G[-1]+e*9],r[-1],scale=lambda i,q:np.array(q)*(.7,1,1,.7)[i],mat='Clear',tol=.5,dens=1.6)
def model():
 base();pole();hooks();clamp();slab();foot();hump()
 if lod<2:keys();signs()
 if lod<3:cable(*ports())
