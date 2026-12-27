"""IV stand with the small teal monitor. Millimetres, origin on the floor under the pole; hooks along x, monitor at +y, clamp knob at -y, z up.
Outline measured on SR2's IVrackA04 (bars 562, height 1925, block 44 x 74 x 119, plate 64 x 150 x 28, monitor leaning back 22.6 degrees); parts follow the photographed BCI Capnocheck II (1999) in its rubber boot with pole bracket 8409, on a Clinton stand."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
exec(compile((Path.cwd().parents[1]/'castor.py').read_text(encoding='utf8'),'castor.py','exec'))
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
 L=281.;h=[(0,66.),(28,66.),(36,72.)] if down else [(0,72.)];h+=[(L-6,72.)]+[(L-6+6*sin(a),72.) for a in np.linspace(0,pi/2,4)[1:]];h=np.array(h,float);P=np.vstack([h[:0:-1]*[-1,1],h]);e=np.maximum(0,np.abs(P[:,0])-L+6);k=1-(6-np.sqrt(np.maximum(0,36-e*e)))/25
 with part(name):along('s','enamel',ring(50,6,.9,1),P[:,:1]*A(*X)+P[:,1:]*A(0,0,1),Y,scale=lambda i,q:np.array(q)*[k[i],1],tol=.8 if lod<2 else .6,least=(2,4),dens=1.05)
def base():
 strip('bar_low',1,(0,1,0),(-1,0,0));strip('bar_top',0,(1,0,0),(0,1,0))
 for i,(x,y,t) in enumerate(((250,0,10),(0,250,-22),(-250,0,184),(0,-250,31))):
  castor(i,W.at(x,y,0,t),zinc='bright');bolt(f'acorn{i}',W.at(x,y,75,17*i),13,6.2,True,'zinc')
  with part(f'dome{i}',1):turn('d','zinc',[(5.7,7.4)]+[(5.4*cos(a),7.9+5.*sin(a)) for a in np.linspace(0,pi/2,6)],W.at(x,y,75),16,tol=.3)
 with part('dished',1):turn('w','zinc',[(5,63.1),(20.6,62.8),(22.4,62.3),(22.4,60.9),(20,61.6),(5,61.6)],W,28)
 bolt('middle',Fr((0,0,61.8),(1,0,0),(0,-1,0)),15.875,7.1,False,'zinc')
def pole():
 "Short outer tube on the legs, long inner tube in it, both as in the game; cap as on the hook tops of the maker."
 with part('sleeve'):turn('t',CH,[(23.5,75),(23.5,194.6),(22.9,196),(21.5,196.6),(17.6,196.8)],W,32,grain='v',tol=.8,least=8,dens=1.1)
 with part('pole'):turn('t',CH,[(17.5,196),(17.5,1920.6)],W,32,grain='v',tol=.9,least=8)
 with part('cap'):turn('c','black',[(17.5,1919),(17.9,1919.2),(17.9,1923),(17.1,1925),(15.,1926),(0,1926.6)],W,32,tol=.9,least=8,dens=1.4)
def hooks():
 "One rod through the pole; both ends curl forward and turn up."
 L=[(-18,0,1888),(-160,0,1888),(-181,4,1886),(-196,17,1879),(-201,32,1871),(-194,48,1864.5),(-180,58,1863),(-168,60,1867),(-162,60,1876),(-161,60,1888),(-161,60,1913)]
 R=[(18,0,1888),(150,0,1888),(168,4,1885),(180,17,1877),(182,33,1868.5),(173,47,1862),(159,56,1860),(145,59,1864),(138,58.5,1873),(136,57.5,1886),(134,56,1913)]
 for n,p in(('left',L),('right',R)):
  P=np.vstack([A(*p[0])[None],smooth(np.array(p[1:],float),3)]);r=np.array([unit(np.cross(P[min(i+1,len(P)-1)]-P[max(i-1,0)],(.31,.2,.93) if i<len(P)-4 else (0,1,.01))) for i in range(len(P))])
  # carry the first direction along so the rod does not twist
  t0=unit(P[1]-P[0]);x=A(0,1,0);r=[]
  for i in range(len(P)):t=unit(P[min(i+1,len(P)-1)]-P[max(i-1,0)]);x=unit(x-t*(x@t));r.append(x)
  with part('hook_'+n):along('r',CH,ring(10,10,4.9,3),P,np.array(r),caps=False,tol=.8,least=((10,7,6,4)[lod],(8,6,5,4)[lod]),dens=1.5)
  with part('tip_'+n,2):
   with onto(M0):turn('t','rubber',[(4.95,0),(7.7,0),(8.,.7),(7.9,8.),(7.5,8.5),(7.4,20.6),(6.6,25.),(4.4,28.6),(2.,29.9),(0,30)],Fr(P[-1]+A(0,0,-24),(1,0,0),(0,1,0)),20,tol=.8,least=5,dens=1.5)
  s=-1 if n=='left' else 1
  with part('hook_weld_'+n,0):turn('w',CH,[(4.8,22.1),(5.2,20.3),(6.6,18.3),(7.8,16.1),(8.,13.9)],Fr((0,0,1888),(0,1,0),(0,0,s)),16,tol=1.)
MF=Fr((0,94,1134.6),(-1,0,0),(0,-S0,C0)) # u to the viewer's right, v up along the monitor, w out of its front
def shell(name,kind,rows,fr,cut=(),mat=Q,tol=.7,dens=1.,mid=None):
 "Skin through loops at heights; each cut is (corner index, between which rows, holes(frame) ) and gives a flat side with openings. Returns kept corners."
 P=np.array([fr(l[:,0],l[:,1],c) for l,c in rows]);c=thin(P.transpose(1,0,2),TOL[lod]*tol);n=len(rows)
 if not cut:_,c=sheet(name,kind,P,mat,tol,'u',dens,(n,4),even=True);return P,c
 c=np.unique(np.concatenate([c]+[[i,i+1] for i,*_ in cut]));at=sorted(i for i,*_ in cut);m=P.shape[1]
 go=[(0,at[0])]+[(a+1,b) for a,b in zip(at,at[1:])]+[(at[-1]+1,m-1)]
 for k,(i,j) in enumerate(go):
  if j>i:q=c[(c>=i)&(c<=j)];sheet(f'{name}{k}',kind,P[:,q],mat,.001,'u',dens,(n,len(q)),rows=range(n),even=True)
 for i,r0,r1,f in cut:
  for k,rs in (('a',range(0,r0+1)),('b',range(r1,n))):
   if len(rs)>1:sheet(f'{name}_{i}{k}',kind,np.array([[P[r][i],P[r][i+1]] for r in rs]),mat,.01,'u',dens,(len(rs),2),rows=range(len(rs)))
  a,b,d=P[r0][i],P[r0][i+1],P[r1][i];x=unit(b-a);nn=np.cross(x,d-a);T=Fr((a+b)/2,x,d-a);h=float((d-a)@T.y);l=np.linalg.norm(b-a)/2;q=np.array([(-l,0),(l,0),(l,h),(-l,h)]);H=f(T,h) if lod<3 else [];poly(f'{name}_{i}m',kind,T(q[:,0],q[:,1],0),q,[(T(g[:-1,0],g[:-1,1],0),g[:-1]) for g in H],mat=mat,dens=dens)
 return P,c
def hole(name,fr,l,z0,z1,kind='boot',floor=None,mat=Q,dens=1.,tol=.5,top=1.):
 "Wall of an opening from z0 down to z1, with a floor when one is named."
 m=np.array([l.mean(0)]);sheet(name,kind,np.array([fr(l[:,0],l[:,1],z0),fr(l[:,0],l[:,1],z1)]),mat,.01,'u',dens,(2,len(l)))
 if floor:poly(name+'_floor',floor,fr(l[:-1,0],l[:-1,1],z1),l[:-1],mat=mat,dens=dens)
flip=lambda T:1. # sides are turned outward when the part closes
def face_outline(d=0.,low=12.8):
 L=[(-71.6,186.9),(0,197.7),(71.6,186.9),(54.5,low),(-54.5,low)];return inset(rounded(L,[12,205,12,4,4],5),d) if d else rounded(L,[12,205,12,4,4],5)
def clamp():
 "Milled C block hooked round the pole, folded sheet channel on top with the pierced tab for the monitor, spindle and lobed knob."
 z0,z1=1053.,1172.;ztop=1200.
 a_=[pi/2+pi*k/(12) for k in range((12)+1)];r_=17.8
 e=lambda cx,cy,r,b0,b1,n=(4):[(cx+r*cos(b),cy+r*sin(b)) for b in np.linspace(b0,b1,n+1)]
 O=np.array(e(-19,-34,3,pi,1.5*pi)+e(19,-34,3,1.5*pi,2*pi)+e(16,-r_-6,6,0,pi/2)+[(r_*cos(b),r_*sin(b)) for b in a_[::-1]]+e(16,r_+6,6,-pi/2,0)+e(19,34,3,0,pi/2)+e(-19,34,3,pi/2,pi))
 O=O[::-1]*[-1,1];O=np.vstack([O,O[:1]]) # the pole goes in from the viewer's right, the side the shelf hole lies toward
 with part('block'):plate('b','olive',O,(ztop-3)-z0,W.at(0,0,z0),1.2,tol=.5)
 wb=-13.2 # back of the tab, measured from the monitor
 fy=lambda z:94+(wb-(z-1134.6)*S0)/C0
 def loop(z,d=0.):
  x=32-d;yb=-75+d;yf=fy(z)-d;r=max(.6,4-d);n=3;s=r_+1.+d
  L=[(-x+r*(1-cos(b)),yb+r*(1-sin(b))) for b in np.linspace(0,pi/2,n+1)]+[(x-r*(1-sin(b)),yb+r*(1-cos(b))) for b in np.linspace(0,pi/2,n+1)]
  L+=[(x,-s)]+[(s*cos(b),s*sin(b)) for b in a_[::-1]]+[(x,s)]
  L+=[(x,yf),(-x,yf)];L=(np.array(L)*[-1,1])[::-1];return np.vstack([L,L[:1]])
 with part('plate'):
  rows=[(loop(1197,2.4),1197),(loop(1172,2.4),1172),(loop(1172),1172),(loop(1197.6),1197.6),(loop(1199.3,.7),1199.3),(loop(1200,2.4),1200)]
  P=np.array([W(l[:,0],l[:,1],z) for l,z in rows]);_,c=sheet('e','olive',P,M0,.6,'u',1.,(len(rows),5),rows=range(len(rows)),even=True);H=[]
  if lod<3:h=rr(5.4,17,2.7,(5,2,2)[lod]);h[:,1]-=54;H=[h];sheet('bore','olive',np.array([W(h[:,0],h[:,1],1200),W(h[:,0],h[:,1],1197)]),tol=.5)
  for n,(l,z) in(('low',rows[0]),('top',rows[-1])):q=l[c[:-1]];poly(n,'olive',W(q[:,0],q[:,1],z),q,[(W(h[:-1,0],h[:-1,1],z),h[:-1]) for h in H])
 # bent sheet as on the maker's bracket 8409: back plate with a slot for the screw, shelf under the foot with a round hole that leaves the battery door free, the hole off the middle like the door
 ri,th,wi=2.,3.,-10.2;m_=np.array([-.382,.924]);d_=np.array([.924,.382]);q_=np.array([-9.9,-6.14])-m_*.3 # (w, v): the shelf lies .3 below the foot
 cw=wi+ri;ce=np.array([cw,q_[1]+(ri-(cw-q_[0])*m_[0])/m_[1]]);SP=lambda u,wv:MF(u,wv[...,1],wv[...,0])
 nb=(6,4,3,2)[lod];an=np.radians(np.linspace(180,292.5,nb));arc=lambda R:ce+R*np.stack([np.cos(an),np.sin(an)],1);B_=39.;vt=78.;nr=(4,3,2,1)[lod]
 ro=lambda b,t,r:np.array([(B_,b)]+[(B_-r+r*cos(a),t-r+r*sin(a)) for a in np.linspace(0,pi/2,nr+1)]+[(-B_+r-r*sin(a),t-r+r*cos(a)) for a in np.linspace(0,pi/2,nr+1)]+[(-B_,b)])
 with part('tab',3):
  LB=ro(ce[1],vt,5.);sl=rr(6,24,3.,(4,3,2,1)[lod]);sl[:,1]+=30
  LS=ro(0.,55.9,4.);s0=ce-m_*ri;door=np.array([13.,29.96+(q_-s0+m_*.3)@d_]);rd=circle(22.,*door,(28,14,10,8)[lod]) # u, way along the shelf
  for k,o_,sg in(('in',0.,1),('out',th,-1)):
   back=lambda L:MF(L[:,0],L[:,1],wi-o_);shelf=lambda L:SP(L[:,0],s0-m_*o_+L[:,1:2]*d_)
   H=[(back(sl[:-1]),sl[:-1])] if lod<3 else [];G=[(shelf(rd[:-1]),rd[:-1])] if lod<3 else []
   poly('back_'+k,'olive',back(LB),LB,H,dens=1.);poly('shelf_'+k,'olive',shelf(LS),LS,G,dens=1.)
   A_=arc(ri+o_);sheet('bend_'+k,'olive',np.array([[SP(u,a_[None])[0] for u in(-B_,B_)] for a_ in A_]),tol=.01,least=(nb,2))
  for k,L,f0,f1 in(('b',LB,lambda L:MF(L[:,0],L[:,1],wi),lambda L:MF(L[:,0],L[:,1],wi-th)),('s',LS,lambda L:SP(L[:,0],s0+L[:,1:2]*d_),lambda L:SP(L[:,0],s0-m_*th+L[:,1:2]*d_))):
   sheet('edge_'+k,'olive',np.array([f0(L),f1(L)]),tol=.01,least=(2,len(L)))
   if lod<3:h_=sl if k=='b' else rd;sheet('hole_'+k,'olive',np.array([f0(h_),f1(h_)]),tol=.01,least=(2,len(h_)))
  for u in(-B_,B_):sheet('side%d'%(u>0),'olive',np.array([[SP(u,a_[None])[0] for a_ in arc(ri)],[SP(u,a_[None])[0] for a_ in arc(ri+th)]]),tol=.01,least=(2,nb))
 screw('tab_screw',Fr(MF(0,31,wi-th),-MF.x,MF.y),8.,4.2)
 S_=Fr((0,-37,1095.5),(1,0,0),(0,0,1)) # x sideways, y up, z away from the block
 with part('spindle',3):turn('s','thread_zinc',[(5,0),(5,28)],S_,16,tol=.8,dens=2.2,least=6)
 with part('knob'):
  lobe=lambda t,r:1-.13*np.minimum(r/24,1)**4*(.5-.5*np.cos(8*t))**2
  turn('k','black',[(2,26),(12,26.4),(13.4,31.4),(19,35.4),(23,37.6),(24,40),(24,51.6),(23,54),(20.6,55),(18.8,55),(18.2,54.1),(0,54.1)],S_,(48,32,32,48)[lod],shape=lobe,tol=.35 if lod<1 else .7,least=8,dens=1.4)
def slab():
 "Front half of the boot: domed, tapered, open to the plate, lens window on its right side."
 pass # one outline for all levels
 rows=[(face_outline(6),6.4),(face_outline(2),7.6),(face_outline(),10),(face_outline(),22.4),(face_outline(1.2),25),(face_outline(3.2),26.4),(face_outline(5.6),27)];o=rows[2][0]
 e=[i for i in range(len(o)-1) if np.linalg.norm(o[i+1]-o[i])>100];right=[i for i in e if o[i,0]>0]
 U=rounded([(-62.2,177.4),(0,189.8),(62.2,177.4),(51.4,58),(-51.4,58)],[9,145,9,7,7],5)
 def lens(T,h):s=T.x@MF.y;a=np.linspace(0,pi,(9,5,4,4)[lod]);return [np.vstack([np.stack([(9+(19*np.cos(a)))*(1 if s>0 else -1) ,h/2-4.6+9.2*np.sin(a)],1),[[(9+19)*(1 if s>0 else -1),h/2-4.6]]])]
 with part('slab'):
  P,c=shell('side','boot',rows,MF,[(right[0],2,3,lens)]);b=rows[0][0][c[:-1]];poly('back','boot',MF(b[:,0],b[:,1],6.4),b,mat=Q)
  t=thin(np.array([MF(U[:,0],U[:,1],0)]).transpose(1,0,2),TOL[lod]*.5);U=U[t];f=rows[-1][0][c[:-1]];poly('lip','boot',MF(f[:,0],f[:,1],27),f,[(MF(U[:-1,0],U[:-1,1],27),U[:-1])],mat=Q)
  sheet('wall','boot',np.array([MF(U[:,0],U[:,1],27),MF(U[:,0],U[:,1],25.2)]),Q,.01,'u',1.,(2,len(U)))
  B=rr(67,18,8.8,(5,3,2,2)[lod]);B[:,1]+=85;K=rr(48,56,1,1);K[:,1]+=143
  u_=U[:-1];poly('plate','plate',MF(u_[:,0],u_[:,1],25.2),u_,[(MF(B[:-1,0],B[:-1,1],25.2),B[:-1]),(MF(K[:-1,0],K[:-1,1],25.2),K[:-1])],mat=Q,dens=1.7)
  if lod<3: # the round keys stand in real holes with .4 of air
   hole('bar',MF,B,25.2,24.4,'plate',dens=1.7);W3=[circle(6.8 if lod<1 else 7.05,x,85,(24,10,8,6)[lod]) for x in(-22,0,22)];poly('bar_floor','bar_floor',MF(B[:-1,0],B[:-1,1],24.4),B[:-1],[(MF(q[:-1,0],q[:-1,1],24.4),q[:-1]) for q in W3],mat=Q,dens=1.7)
   for i_,q in enumerate(W3):hole(f'keyhole{i_}',MF,q,24.4,22.7,'plate','case_dark',dens=1.)
  sheet('well','lilac',np.array([MF(K[:,0],K[:,1],25.2),MF(K[:,0],K[:,1],24.9)]),Q,.01,'u',1.7,(2,len(K)));poly('glass_edge','lilac',MF(K[:-1,0],K[:-1,1],24.9),K[:-1],mat=Q,dens=.5)
  if lod<3:
   # the dark lens behind the half-moon opening
   i=right[0];a,b,d=P[2][i],P[2][i+1],P[3][i];T=Fr((a+b)/2,unit(b-a),d-a);h=float((d-a)@T.y);g=lens(T,h)[0];s=1 if (T.z@MF.x)>0 else -1;sheet('lens_wall','boot',np.array([T(g[:,0],g[:,1],0),T(g[:,0],g[:,1],-1.8*s)]),Q,.01,'u',1.,(2,len(g)));poly('lens','lens',T(g[:-1,0],g[:-1,1],-1.8*s),g[:-1],mat=Q,dens=1.4)
 with part('screen',3,face=MF.z):S=box(47,55,0,143)[:-1];poly('s','screen',MF(S[:,0],S[:,1],26.2),S,mat=Q,dens=2.6)
 with part('frame',1): # raised grey-lilac window frame
  n=4;q=lambda w,h,r:rr(w,h,r,n)+[0,143];R=[(q(60,70,3.2),24.8),(q(60,70,3.2),27.6),(q(58.6,68.6,2.6),28.4),(q(52,60,1.6),28.4),(q(47,55,.8),26.1),(q(47,55,.8),24.8)];sheet('f','lilac',np.array([MF(l[:,0],l[:,1],w) for l,w in R]),Q,.5,'u',1.7,(6,8),rows=range(6),even=True)
def foot():
 "Foot of the boot, level on its underside: the lip lies over the face, the twist door of the battery sits below."
 z_=lambda w:-3.7+.4136*(w+4);S=[(54,28.6),(66,22),(82,5),(44,-9.9),(z_(-9.9),-9.9),(z_(43),43)] # the first side is split in two, so it must not be the underside
 L=rounded(S,[14,16,9,14,5,5],4)
 F_=Fr(MF.o,MF.y,MF.z) # loops lie in the side view, height runs across the monitor
 rows=[(inset(L,4.6),-77.),(inset(L,1.8),-75.8),(inset(L,.5),-73.6),(L,-71),(L,71),(inset(L,.5),73.6),(inset(L,1.8),75.8),(inset(L,4.6),77.)]
 i=int(np.argmax(np.linalg.norm(np.diff(L,axis=0),axis=1)*(np.abs(np.diff(L,axis=0)[:,1])>30)*((L[:-1,0]+L[1:,0])<40)))
 with part('foot'):
  P,c=shell('f','boot',rows,F_,[(i,3,4,lambda T,h:[circle(20.6,0,h/2+13*(1 if T.y@MF.x>0 else -1),(28,12,8,8)[lod])])])
  for n,r in(('l',0),('r',-1)):q=rows[r][0][c[:-1]];poly('end_'+n,'boot',F_(q[:,0],q[:,1],rows[r][1]),q,mat=Q)
  if lod<3:
   a,b,d=P[3][i],P[3][i+1],P[4][i];T=Fr((a+b)/2,unit(b-a),d-a);h=142.;s=1 if T.z[2]<0 else -1;oy=h/2+13*(1 if T.y@MF.x>0 else -1);g=circle(20.6,0,oy,(28,12,8,8)[lod]);hole('door',T,g,0,-3*s,'boot','dark',dens=1.);Td=T,h,s
   T,h,s=Td
 if lod<3:
  D=Fr(T(0,oy,-2.6*s),T.x,T.y*s) # looks down
  with part('door',0):
   with onto(Q):turn('d','case',[(20,-.2),(20,2.2),(19.2,3),(14.4,3),(13.8,2.6),(11.4,.5),(0,.2)],D,32,tol=(.5,1.,1.2,1.2)[lod],dens=1.3)
  with part('door_bar',0):plate('b','case',rr(27.2,3.4,1.2,2),2.8,D.at(0,0,.1,64),.6,mat=Q,dens=1.4)
def hump():
 "Back half of the boot with the openings for grip fields, loudspeaker, charger jack and screws."
 L=rr(88,127,7,4);L[:,1]+=66.5;Bk=Fr(MF.o,-MF.x,MF.y) # looks out of the back; a runs to world +x
 rows=[(L,-7.),(L,5.8),(inset(L,1.),8.2),(inset(L,3.4),9.6)]
 e=[i for i in range(len(L)-1) if np.linalg.norm(L[i+1]-L[i])>100]
 win=lambda T,h:[rr(62,9,4,5)+[(18 if T.x@MF.y>0 else -18),h/2+1.2]]
 g=circle(26.4,0,99,(28,14,10,8)[lod]);j=circle(5.8,33,119.6,(24,10,8,6)[lod])
 with part('hump',3):
  P,c=shell('h','boot',rows,Bk,[(i,0,1,win) for i in e])
  if lod in(0,3):q=rows[0][0][c[:-1]];poly('in','boot',Bk(q[:,0],q[:,1],-7),q,mat=Q,dens=.3)
  H=([g,j] if lod<3 else []);q=rows[-1][0][c[:-1]];poly('back','boot',Bk(q[:,0],q[:,1],9.6),q,[(Bk(k[:-1,0],k[:-1,1],9.6),k[:-1]) for k in H],mat=Q)
  if lod<3:
   hole('grille_wall',Bk,g,9.6,7.4,'boot','case_dark');hole('jack_wall',Bk,j,9.6,3.,'boot','jack',dens=1.5)
   for n,i in enumerate(e):
    a,b,d=P[0][i],P[0][i+1],P[1][i];T=Fr((a+b)/2,unit(b-a),d-a);h=float((d-a)@T.y);k=win(T,h)[0];s=1 if (T.z@((a+b)/2-MF(0,66,0)))>0 else -1;hole(f'win{n}',T,k,0,-2*s,'boot','grip',dens=1.3)
 with part('grille',0,face=Bk.z):
  H=[]
  for k in range(-4,5):
   y=k*6.1;l=np.sqrt(26.2**2-(abs(y)+1.)**2)-1.6;H.append(np.array([(-l,99+y-1.1),(l,99+y-1.1),(l+.9,99+y),(l,99+y+1.1),(-l,99+y+1.1),(-l-.9,99+y)]))
  q=circle(26.4,0,99,(28,14,10,8)[lod])[:-1];poly('g','case',Bk(q[:,0],q[:,1],8.4),q,[(Bk(k[:,0],k[:,1],8.4),k) for k in H],mat=Q,dens=1.5)
 with part('jack_pin',0):along('p','zinc',ring(2,2,.98,2),[Bk(33,119.6,2.8),Bk(33,119.6,7.6)],Bk.x,mat=Q,tol=.4,dens=1.5)
def keys():
 f=lambda x,y,w:MF.at(x,y,w)
 for n,x in(('power',-22),('wave',0),('bell',22)):
  with part('key_'+n,1):
   with onto(Q):turn('k','key_'+n,[(6.25,-1.25),(6.25,1.7),(5.7,2.2),(4.6,2.25),(0,1.9)],f(x,85,24.4),24,tol=.5,dens=2.,shape=lambda t,r:1.)
 a=np.linspace(0,2*pi,21);o=np.stack([6.*np.cos(a),2.9*np.sin(a)],1)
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
def luer(n,f):
 "Lock nut of a sampling line with its two wings, z runs toward the tube."
 with part(n,1):along('l','filter',ring(8.6,8.6,4.2,2),[f(0,0,0),f(0,0,.6),f(0,0,8),f(0,0,9.4)],f.x,scale=lambda i,q:np.array(q)*(.92,1,1,.6)[i],mat='Clear',tol=.5,dens=1.8)
 with part(n+'_wing',0):plate('w','filter',rr(13,1.6,.6,1),5.,f.at(0,0,1.6,24),.3,mat='Clear',dens=1.8)
def ports():
 "Socket well with its plug, and the water filter, one on each side of the pole."
 T=Fr(MF(0,130,0),-MF.x,MF.z);TX=-27.
 with part('well',1):plate('w','black',rr(28,13,3,3),1.2,T.at(TX,-1.4,-.3),.4,mat=Q,dens=1.4)
 with part('plug',2):along('p','cable',ring(23.4,11,2.6,2),[T(TX,-1.4,.4),T(TX,-1.4,13),T(TX,-1.4,15.6),T(TX,-1.4,16.8)],T.x,scale=lambda i,q:np.array(q)*[(1,1),(1,1),(.92,.92),(.7,.8)][i],mat=Q,tol=.8,least=(3,5),dens=1.3)
 # flat tapered strain relief, notched from one side and the other in turn
 ks=[(0.,0)]+[q for i in range(7) for q in((1.5+i*3.1,0),(1.6+i*3.1,1+i%2),(3.1+i*3.1,1+i%2),(3.2+i*3.1,0))]+[(24.,0)] if lod<1 else [(0.,0),(24.,0)]
 def cut_(i,q):
  z,n=ks[i];q=np.array(q)*(1-.36*z/24);e=1.7;return q if not n else np.stack([np.minimum(q[:,0],e) if n==1 else np.maximum(q[:,0],-e),q[:,1]*.86],1)
 with part('relief',1):along('r','cable',ring(9.4,6.6,1.5,1),[T(TX,-1.4,16.4+z) for z,_ in ks],T.x,scale=cut_,mat=Q,tol=.01,least=(len(ks),6),dens=1.3)
 F_=T.at(27,-4.2,0)
 with part('filter',1):
  with onto('Clear'):turn('f','filter',[(2.3,-.4),(2.1,2.8),(9.4,2.9),(9.9,3.4),(9.9,6.6),(9.4,7.1),(3.5,7.2),(2.9,8.),(2.9,14),(0,14)],F_,28,tol=.5,dens=1.8)
 luer('luer',F_.at(0,0,11.))
 return T(TX,-1.4,39.),T.z,F_(0,0,20.),F_.z
def frames(P,x):
 r=[]
 for i in range(len(P)):t=unit(P[min(i+1,len(P)-1)]-P[max(i-1,0)]);x=unit(x-t*(x@t));r.append(x)
 return np.array(r)
def cable(a,az,b,bz):
 P=[a,a+az*12+A(-2,0,0),(-41,30,1324),(-60,30,1318),(-76,36,1296),(-86,42,1250),(-88,38,1190),(-78,8,1130),(-55,-30,1112),(-20,-46,1105),(-6,-46.6,1103.4),(6,-46.8,1103.2),(22,-47,1094),(46,-47.5,1052),(52,-48,990),(34,-48.6,945),(0,-49,930),(-36,-49.6,948),(-52,-50,995),(-44,-50.6,1055),(-20,-51.2,1096),(-6,-51.6,1103.3),(6,-51.8,1103.3),(24,-52,1092),(56,-52.5,1040),(64,-53,970),(40,-53.5,912),(0,-54,894),(-42,-54.6,914),(-62,-55,972),(-52,-55.6,1044),(-22,-56.2,1094),(-6,-56.6,1103.4),(5,-56.9,1102.9),(15,-57.6,1092),(21,-59,1062),(22,-60,1000),(20,-60.5,900),(17,-60.5,830),(19,-60.5,806),(16,-60.5,786)]
 P=smooth(np.array([A(*q) for q in P]),5);x=MF.x
 with part('cable',3):along('c','cable',ring(4.4,4.4,2.15,1),P,frames(P,x),mat=Q,caps=False,tol=(.3,.9,.5,.9)[lod],least=(12,(8,5,4,4)[lod]),dens=.9)
 # finger clip: upper shell with a lip, lower shell with a tongue, pad between them, tapered sleeve on the cable
 o=A(15.6,-60.5,787);d=unit(A(-.10,.04,-1));x=unit(A(-.55,-.83,0)-d*(A(-.55,-.83,0)@d));C=Fr(o+d*11,x,np.cross(d,x)) # C.z runs along the finger
 k_=(5,4,3,2)[lod]
 def sec(w,t,b,rt,rb):
  a=np.linspace(0,pi/2,k_);w=w/2;L=[(w-rb+rb*cos(q),b+rb-rb*sin(q)) for q in a]+[(-w+rb-rb*sin(q),b+rb-rb*cos(q)) for q in a]+[(-w+rt-rt*cos(q),t-rt+rt*sin(q)) for q in a]+[(w-rt+rt*sin(q),t-rt+rt*cos(q)) for q in a]
  L=np.array(L[::-1]);return np.vstack([L,L[:1]])
 up=[(0,15,7.,.3,4,.1),(1.6,20,9.6,.3,5,.1),(5,23.4,11.6,.3,5,.1),(14,24,12.6,.3,5,.1),(28,24,11.6,-1.2,5,.1),(38,24,9.4,-4.6,4,.1),(45,24,7.6,-7.2,3,.1),(50.5,24,6.4,-7.4,2.4,.1)]
 dn=[(1.,17,-.2,-4.6,.1,3),(3.4,21,-.2,-6.8,.1,3.4),(10,23.4,-.2,-8.6,.1,3.4),(28,23.4,-1.7,-9.2,.1,3),(38,23.4,-5.1,-9.4,.1,2.4),(45,23.4,-7.7,-9.6,.1,1.2),(54,22.6,-8.4,-10.4,.8,.8),(60.4,19.4,-9.4,-11.4,.8,.8),(63,14.6,-9.9,-11.7,.7,.7)]
 for nm,R in(('clip_top',up),('clip_low',dn)):
  R=R if lod<1 else [R[q] for q in((0,2,3,4,5,7) if nm=='clip_top' else (0,2,3,4,5,7,8))] if lod<2 else [R[q] for q in((0,3,7) if nm=='clip_top' else (0,3,5,8))]
  with part(nm,3):
   Q_=[(sec(*q[1:]),q[0]) for q in R];loops('s','clip_shell',Q_,C,Q,'u',.001,1.4,corners=False);
   for e_,b_ in(('a',0),('b',-1)):
    L=Q_[b_][0][:-1];L=L if b_==-1 else L[::-1];poly('end_'+e_,'clip_shell',C(L[:,0],L[:,1],Q_[b_][1]),L,mat=Q,dens=1.4)
 with part('clip_lip',1):plate('l','clip_shell',rr(25,9.,1.6,2)*[1,-1],1.5,Fr(C(0,7.1,51.6),x,C.y*.23-C.z).at(0,0,-1.5) if 0 else Fr(C(0,5.2,51.4),x,-C.z-C.y*-.23),.3,mat=Q,dens=1.4)
 with part('clip_pad',1):plate('p','clip_shell',rr(20.4,10.6,.6,1),1.2,Fr(C(0,-1.6,49.9),x,C.y),.1,mat=Q,dens=1.2)
 with part('clip_button',0):plate('b','clip_shell',np.stack([3.*np.cos(np.linspace(0,2*pi,17)),4.4*np.sin(np.linspace(0,2*pi,17))],1),.8,Fr(C(0,12.35,16.5),x,-C.z),.35,mat=Q,dens=1.6)
 with part('clip_sleeve',3),onto(Q):turn('n','clip_blue',[(2.05,-4.4),(2.9,-4),(3.1,-1.5),(4.5,10),(4.9,13.6)],Fr(o,x,np.cross(d,x)),16,tol=.5,dens=1.4)
 m=P[int(np.argmin(np.linalg.norm(P-A(20,-60.5,900),axis=1)))]
 # sampling tube: one loose coil over the plate, free end with its cap hanging behind the knob
 G=[b,b+bz*14,(33,28,1316),(46,22,1330),(63,8,1318),(70,-10,1274),(60,-30,1228),(38,-44,1204),(12,-58,1202),(-14,-68,1202),(-31,-79,1192),(-37,-86,1160),(-37,-88,1100),(-34,-84,1030),(-29,-76,960),(-30,-72,905),(-34,-70,868)]
 G=smooth(np.array([A(*q) for q in G]),6);r=frames(G,MF.x)
 with part('tube',2):along('t','tube',ring(3.2,3.2,1.58,1),G,r,mat='Clear',caps=False,tol=(.3,.8,.5,.5)[lod],least=(10,(8,5,4,4)[lod]),dens=1.)
 e=unit(G[-2]-G[-1]);x=unit(np.cross(e,(0,1,0)));luer('tube_end',Fr(G[-1]-e*8.6,x,np.cross(e,x)))
def model():
 base();pole();hooks();clamp();slab();foot();hump()
 if lod<3:keys();signs()
 cable(*ports())
