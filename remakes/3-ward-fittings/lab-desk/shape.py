"""Infirmary laboratory island (SR2 object 130 of sr2_intsrmisprison, 6000 x 1500 x 875). Millimetres, floor at z 0, centred, long sides look to -y and +y.
Steel drawer blocks after Kewaunee casework on a set-back base with leveling feet, louvre plate on each end, a resin top with a drop edge on a folded steel apron, dark set-back middle of screwed panels; the second long side is the first one turned round, with its own drawers."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'));exec(compile((Path.cwd().parents[1]/'casework.py').read_text(encoding='utf8'),'casework.py','exec'))
CS='Body';TP='Top';M0=FT;PIECE=2400.;BR='satin';XE,XI,YF,YM,ZB,ZS=2837.5,2106.5,-688.,-251.,101.6,786.;ZT=117.5
T=lambda s,P:np.asarray(P,float)*[s,s,1]
def fr(s,x,y,z,turn=0.):f=Fr((s*x,s*y,z),(s,0,0),(0,0,1));return f.at(turn=turn) if turn else f
def arcpath(p,R,n):
 "Path with bends of radius R."
 q=[np.array(p[0],float)]
 for a,c,b in zip(p,p[1:],p[2:]):
  a,c,b=(np.array(v,float) for v in(a,c,b));u,v=unit(a-c),unit(b-c)
  if n<1:q.append(c);continue
  m=c+(u+v)*R;q+=[m-v*R*cos(t)-u*R*sin(t) if 0 else m-(v*R)*cos(t)-(u*R)*sin(t) for t in np.linspace(0,pi/2,n+1)]
 return np.array(q+[np.array(p[-1],float)])
def end(e,y,z):return Fr((e*(XE+.1),y,z),(0,e,0),(0,0,1)) # a place on an end face, seen from outside
TOE=7. # how far the slanted lower edge of the base strip comes out
def blocks():
 for s in(1,-1):
  for e in(-1,1):
   p=[(-XE,0.),(-XE,YF),(-XI,YF),(-XI,YM+3)] if e<0 else [(XI,YM+3),(XI,YF),(XE,YF),(XE,0.)]
   q=arcpath(p,1.6,nn(2,0,0,0));d=np.concatenate([[0],np.hypot(*np.diff(q,axis=0).T).cumsum()]);z=(ZB,ZS) if lod<3 else (ZB,800)
   with part(f'block{s}{e}',share=f'block1{e}',face=(0,-s,0)):sheet('b','white',T(s,np.array([[(x,y,h) for x,y in q] for h in z])),CS,.12 if lod<1 else 1.,least=(2,4),flat=np.array([[(u,h) for u in d] for h in z]))
   g=12.;p=[(-XE+g,0.),(-XE+g,YF+g),(-XI-g,YF+g),(-XI-g,YM+14)] if e<0 else [(XI+g,YM+14),(XI+g,YF+g),(XE-g,YF+g),(XE-g,0.)];q=np.array(p);d=np.concatenate([[0],np.hypot(*np.diff(q,axis=0).T).cumsum()]);o=TOE*np.array([(0,0),(-1,-1),(1,-1),(1,0)] if e<0 else [(-1,0),(-1,-1),(1,-1),(0,0)]);o[0 if e<0 else 3]=(-TOE if e<0 else TOE,0);z=((9,o),(27,0*o),(ZB+1,0*o)) if lod<3 else ((9 if lod<3 else 0,0*o),(ZB+1,0*o))
   with part(f'base{s}{e}',share=f'base1{e}',face=(0,-s,0)):sheet('b','base',T(s,np.array([[(x,y,h) for x,y in q+o_] for h,o_ in z])),CS,.1,least=(len(z),4),flat=np.array([[(u,h) for u in d] for h,o_ in z]))
   if 1: # folded lower edge of the case, closes the step over the set-back strip
    bp_=[(-XE,0.),(-XE,YF),(-XI,YF),(-XI,YM+3)] if e<0 else [(XI,YM+3),(XI,YF),(XE,YF),(XE,0.)];w_=arcpath(bp_,1.6,nn(2,0,0,0));m_=(len(w_)-2)//2;i_=np.array([q[0]]+[q[1]]*m_+[q[2]]*m_+[q[3]]);dl=np.concatenate([[0],np.hypot(*np.diff(w_,axis=0).T).cumsum()])
    with part(f'block{s}{e}',share=f'block1{e}',face=(0,0,-1)):sheet('lip','white',T(s,np.array([[(x,y,ZB) for x,y in j_] for j_ in(w_,i_)])),CS,.01,least=(2,len(w_)),flat=np.array([[(u,v_) for u in dl] for v_ in(0.,12.)]))
   for k,x in enumerate((XE-40,XI+40)):
    g=Fr((s*e*x,s*(YF+34),0),(1,0,0),(0,1,0)) # black ring of the leveler, its hollow filled: the steel dish in it cannot be seen under the case
    if lod<2:
     with part(f'foot{s}{e}{k}',2,share='foot'):turn('f','rubber',[(0,5.2),(15.6,5.2),(15.875,0)] if lod<1 else [(4.7,9.6),(15.875,0)],g,14 if lod<1 else 12,tol=1.5,shape=(lambda t,r:0*t+1) if lod<1 else None)
    elif lod<3:
     with part(f'foot{s}{e}{k}',2,share='foot'):turn('f','rubber',[(4.7,9.6),(15.875,0)],g,20,tol=1.5,shape=lambda t,r:0*t+1)
 for e in(-1,1): # one louver plate for each of the two cases that stand back to back, after the Hoffman kit AVK86: 208 x 241, six pressed louvers of 203, six screws
  for s in(-1,1):louver(e,s)
VY,VZ,VP=344.,300.,30.
from math import radians
def louver(e,s):
 "Plate of 1.9 steel laid over a cutout; every louver is a hood pressed out 6 mm, open below."
 f=end(e,0,VZ).at(e*s*VY,0);n_=f'{e}{s}'
 with part(f'vent{n_}',3,share='vent'):
  plate('v','vent',box(241.3,208.),1.9,f,.5,dens=1.3)
  if lod<2: # drawn on the sheet: straight lip below, rounded upper corners
   for k in range(6):
    z=f.at(0,-85.+VP*k,1.9);q=(90,55,25,0) if lod<1 else (90,30,0)
    def row(x0,h,rx,c,c0): # half outline from the lower corner over the round corner to the straight top, then mirrored
     L=[(-x0+rx*(1-sin(radians(a))),h*cos(radians(a)),c0+(c-c0)*sin(radians(90-a))**.8) for a in q];return np.array(L+[(-x,y,d) for x,y,d in L[::-1]],float)
    lip=np.array([(-87.35-15.5*sin(radians(a)),.6,6.-15.5*(1-cos(radians(a)))) for a in ((52,32,14,0) if lod<1 else (52,27,0))]);lip=np.vstack([lip,lip[::-1]*[-1,1,1]]) # the lip rises in an arch of radius 15.5, ends of the hood are drawn round with 20.7
    R=[lip,row(100.4,10.,19.6,5.4,.2),row(101.5,20.,20.7,0.,0.)] if lod<1 else [lip,row(101.5,20.,20.7,0.,0.)]
    sheet(f'l{k}','vent',np.array([z(r[:,0],r[:,1],r[:,2]) for r in R]),CS,.05,least=(len(R),len(R[0])),flat=np.array([r[:,:2] for r in R]),dens=1.3)
 with part(f'mouth{n_}',0,share='mouth',face=(0,0,-1)): # black opening under every hood
  for k in range(6):
   z=f.at(0,-85.+VP*k,1.9);o=np.array([(-98.9,.4,-.4),(-94.6,.4,3.6),(-87.,.4,5.75),(87.,.4,5.75),(94.6,.4,3.6),(98.9,.4,-.4)]);poly(f'o{k}','dark',z(o[:,0],o[:,1],o[:,2]),o[:,[0,2]],mat=CS)
 for k,(x,z) in enumerate(((-1,-1),(1,-1),(1,0),(1,1),(-1,1),(-1,0))):small(f'vent_screw{n_}{k}',f.at(x*111.1,z*94.5,1.8,31*k+20*s),4.75,2.7,'zinc',9,'slot')
def board(name,kind,w,h,r,b,t,fr,mat):
 "steel_file's slab() with a soft edge of two steps and plain corners: 1 mm on a panel of 1.4 m."
 R=[(box(w-2*b*(1-sin(q)),h-2*b*(1-sin(q))),-b*(1-cos(q))) for q in (0,pi/4,pi/2)]+[(box(w,h),-t)];c=loops('edge',kind,R,fr,mat,'u',1.,1.);l=R[0][0][c[:-1]];poly('face',kind,fr(l[:,0],l[:,1],0),l,[],mat,'u',1.)
def small(name,g,r,h,kind,n=8,drive=True):
 "Small pan head: eight even sides near by, ten for a No. 10."
 if lod:return screw(name,g,r,h,kind,drive)
 stamp_(name,g,r,kind,drive)
 with part(name,2):
  t=np.linspace(0,2*pi,n+1);sheet('head',kind,np.array([g(a*np.cos(t),a*np.sin(t),z) for a,z in((r,-.3),(r*.8,h))]),grain='u',tol=.001,least=(2,n+1),even=True)
  o=np.stack([r*.8*np.cos(t[:-1]),r*.8*np.sin(t[:-1])],1);poly('top',kind,g(o[:,0],o[:,1],h),o,dens=1.5)
def camlock(name,fr,r=11.):
 "Round face cam lock, 22 mm: domed ring 4.1 proud and full width up to 1.7, plug a hair lower with a dark slit round it, S-shaped keyway low in the plug. All read off the shop photo, 12.5 px a mm, camera solved from the plug's ellipse and the level ends of the keyway."
 with part(name+'_ring',2):turn('r','chrome',[(r,-.3),(r,1.7),(10.3,3.1),(9.3,3.95),(8.6,4.1),(8.35,3.75)]+([(8.3,2.6)] if lod<1 else [(0,3.75)] if lod>2 else []),fr,16 if lod<1 else 24,tol=.12 if lod<1 else .5,shape=(lambda t,r:0*t+1) if lod<1 else None)
 with part(name+'_plug',1,face=fr.z):
  c=circle(8.15 if lod<1 else 8.6,n=16 if lod<1 else 12)[:-1];k=np.array([(-1.95,-6.3),(.4,-6.3),(.45,-3.3),(.75,-2.1),(1.75,-.65),(1.8,.5),(1.05,1.4),(.35,2.35),(-1.75,2.35),(-1.25,.85),(-1.3,-1.1),(-1.9,-3.1)]);z=3.7 if lod<1 else 3.55
  if lod<1:q=np.vstack([k,k[:1]]);loops('way','dark',[(q,z),(q*.92,z-6)],fr);poly('end','dark',fr(k[:,0]*.92,k[:,1]*.92,z-6),k*.92);poly('face','chrome',fr(c[:,0],c[:,1],z),c,[(fr(k[:,0],k[:,1],z),k)],grain='round',dens=1.6)
  else:poly('face','chrome',fr(c[:,0],c[:,1],z),c,grain='round',dens=1.6)
_rivet=rivet
def rivet(name,g,r,h,kind):
 "Small domed rivet: eight even sides near by."
 if lod:return _rivet(name,g,r,h,kind)
 with part(name,2):
  t=np.linspace(0,2*pi,9);sheet('head',kind,np.array([g(a*np.cos(t),a*np.sin(t),z) for a,z in((r,0),(r*.72,h*.85))]),grain='u',tol=.001,least=(2,9),even=True);o=np.stack([r*.72*np.cos(t[:-1]),r*.72*np.sin(t[:-1])],1);poly('top',kind,g(o[:,0],o[:,1],h*.85),o,dens=1.5)
def middle():
 w=2*XI/3
 for s in(1,-1):
  for i in range(3):
   f=fr(s,-XI+w*(i+.5),YM,(ZT+ZS)/2)
   with part(f'panel{s}{i}',share=f'panel1{i}'):board('p','darkpaint',w if lod>2 else w-3 if i==1 else w-1.5,ZS-ZT,1.,1.,3.6,f.at((i-1)*.75 if lod<3 else 0,0),CS) # the outer two run up to the case
   for k,(x,z) in enumerate(((-1,ZS-52.),(1,ZS-52.),(-1,430.),(1,430.),(-1,ZT+24.),(1,ZT+24.),(-1,ZT-15.),(1,ZT-15.),(-1,14.),(1,14.))):small(f'panel_screw{s}{i}{k}',f.at(x*(w/2-11.),z-(ZT+ZS)/2,-.1,17*k+40*i),3.55,2.1,'darkzinc') # two upright rows into the angles, Hamilton figure N: No. 6 pan head
  for i in range(3 if lod<3 else 1): # one long board far away, wearing the same paint
   with part(f'plinth{s}{i}',3,share=f'plinth1{i}' if lod<3 else 'plinth11',face=(0,-s,0)): # toe panel, 4 1/2 in high and 1/8 in off the floor, in one plane with the panel over it, both on the same angle (figure N)
    k_=1 if lod<3 else 3;f=fr(s,-XI+w*(i+.5) if lod<3 else 0.,YM,3.2);X_=np.array([-w/2+1.5 if i else -w/2-12,w/2-1.5 if i<2 else w/2+12]) if lod<3 else np.array([-1.,1.])*(XI+12);r_=((0,0),(ZT-4.2,0),(ZT-3.2,-1.),(ZT-3.2,-3.6)) if lod<2 else ((0,0),(ZT-2.8,0),(ZT-2.8,-3.6));sheet('k','base',np.array([f(X_,np.full(2,y_),np.full(2,o_)) for y_,o_ in r_]),CS,.1,least=(len(r_),2),flat=np.array([[(x_/k_,y_+1.41*(o_<-.5 and lod<2)+(ZT-.2-r_[-2][0]-1.41*(lod<2))*(o_<-3)) for x_ in X_] for y_,o_ in r_]))
  with part(f'joint{s}',2,share='joint1',face=(0,-s,0)):
   for i in(0,1):flat(f'j{i}','dark',fr(s,-XI+w*(i+1),YM+3.4,(3.2+ZS)/2),box(15,ZS-3.2)[:-1],0,CS) # wide enough to close the joint at a slant too
def pull(name,f):
 "The wire pull of casework.py (3/8 in rod, 4 in between its screws, 1-1/4 in out) with ten sides instead of twelve."
 R=12.;e=50.8;q=4.76;H=31.75-q;a=np.linspace(0,pi/2,nn(4,3,2,2));o=[(-e,.1)]+[(-e+R-R*cos(t),H-R+R*sin(t)) for t in a]+[(e-R+R*sin(t),H-R+R*cos(t)) for t in a]+[(e,.1)];P=np.array([f(np.array([0.]),np.array([x]),np.array([c]))[0] for x,c in o]);n=nn(10,6,4,3);t=np.linspace(0,2*pi,n+1)+pi/n
 with part(name):along('rod',BR,np.stack([q*np.cos(t),q*np.sin(t)],1),P,f.x,caps=False,mat=FT,tol=.35 if lod<1 else .5 if lod<2 else .8,least=(nn(10,6,4,4),nn(9,7,5,4)))
def drawers():
 for s in(1,-1):
  for e in(-1,1):
   for h in(0,1):
    i=(0 if s>0 else 4)+(0 if e<0 else 2)+h;o=7. if i==1 else 0.;z=(435.5,621.5)[h];f=fr(s,e*2480,YF-19.55-o,z-(1.5 if i in(0,6) else 0),{0:-.16,3:.1,6:.15}.get(i,0))
    with part(f'gap{i}',3,share='gap',face=(0,-s,0)):flat('g','dark',fr(s,e*2480,YF-.5,z),box(541,158)[:-1],0,FT) # the dark opening shows as a fine line round the front
    with part(f'drawer{i}'):slab('d','taupe',534,151,2.4,3.2,19.05,f,FT)
    pull(f'pull{i}',f.at(0,1.5,turn=90))
    if o:
     with part('drawer_box',2):loops('b','plain',[(rr(500,120,2,nn(1,0)),0.),(rr(500,120,2,nn(1,0)),8.)],fr(s,e*2480,YF-.3,z),FT,corners=False)
    g=f.at(-196,25)
    if h:
     a,b=rr(76.2,50.8,3.4,nn(2,1)) if lod<2 else box(76.2,50.8),rr(54.,31.75,1.5,1) if lod<1 else box(54.,31.75) # card frame 3 x 2 in with an opening of 2 1/8 x 1 1/4: sides rolled back to the drawer
     with part(f'holder{i}',2,share='holder',**(dict(face=(0,-s,0)) if lod else {})):
      if lod<1:loops('r','satin',[(rr(w_,h_,q_,2),z_) for w_,h_,q_,z_ in((76.2,50.8,3.4,-.1),(75.4,50.,3.1,.85),(70.6,45.6,2.4,1.42),(60.4,37.2,1.9,1.5),(54.,31.75,1.5,1.05),(54.,31.75,1.5,.45))],g,FT,corners=False,tol=.1,keep=tuple(range(6)),dens=1.5) # folded out of one sheet: every bar is bowed, highest along its middle
      elif lod<2:plate('r','satin',a,1.5,g,.5,holes=(b,),dens=1.5)
      else:loops('r','satin',[(a,-.1),(a,1.5),(b,1.5),(b,.5)],g,FT,corners=False,tol=.1,keep=(1,2))
     if lod<2:
      with part(f'holder_tab{i}',1,share='holder_tab',face=(0,-s,0)):
       for m_ in(-1,1):t_=np.array([(m_*36.6,25.3),(m_*30.6,25.3),(m_*30.6,25.95),(m_*36.,25.95)])[::m_];poly(f't{m_}','satin',g(t_[:,0],t_[:,1],np.full(4,.5)),t_,mat=FT,dens=1.5)
     elif lod<3:
      with part(f'holder_tab{i}',2,share='holder_tab',face=(0,-s,0)):t_=np.array([(-36.6,25.3),(36.6,25.3),(36.6,26.3),(-36.6,26.3)]);poly('t','satin',g(t_[:,0],t_[:,1],np.full(4,.6)),t_,mat=FT,dens=1.5)
     with part(f'card{i}',3,face=(0,-s,0)):flat('card_top','card' if i!=7 else 'dark',g,b[:-1],.5 if lod<3 else 1.7,FT,1.3)
     for k in(-1,1):rivet(f'holder_rivet{i}{k}',g.at(k*32.6,0,1.4),2.4,1.1,'satin')
     camlock(f'lock{i}',f.at(225,36),11.)
def counter():
 X,Y=3000.,750.;R=22.;n=nn(4,2,1,0)
 def edge(d,cut=True,n=n):
  e=max(R-d,.6);R_=d+e;c=lambda cx,cy,a:[(cx+e*np.cos(t),cy+e*np.sin(t)) for t in np.linspace(a,a+pi/2,n+1)] if n else [(cx+e*np.sign(np.cos(a+pi/4)),cy-e)]
  return np.array([(-X+d,Y-(R_ if n else d))]+c(-X+R_,-Y+R_,pi)+([(q,-Y+d) for q in(-1000,1000)] if cut else [])+c(X-R_,-Y+R_,-pi/2)) # one whole end and one long side; the other half is the same piece turned round
 cutat=lambda n:(lambda i:(i,i+1,i+2,i+3)[:4 if n else 3])(n+1 if n else 1)
 def band(s,name,kind,rows,mat,tol,up=3,dens=1.,share=None,n=n):
  P=np.array([[(x,y,z) for x,y in edge(d,n=n)] for d,z in rows]);dn=(0,-s,0)
  with part(name,up,share=share,face=dn):sheet('b',kind,T(s,P[::-1]),mat,tol,least=(2,4),dens=dens,split=cutat(n),rows=tuple(range(len(rows))))
 # resin top 25 mm thick with a glued drop edge 90 deep, rounded 9 above and 4 below; folded steel apron set back under it
 top=[(6.35,875.),(1.86,873.14),(0.,868.65),(0,788.5),(3.5,785.),(28.,785.)] if lod<1 else [(6.35,875),(1.86,873.14),(0,868.65),(0,785),(28,785)] if lod<2 else [(6.35,875),(0,868.65),(0,785),(28,785)] if lod<3 else [(4,875),(0,750)]
 for s in(1,-1):
  band(s,f'edge{s}','resin',top,TP,.01,3,1.,'edge1')
  if lod<3:band(s,f'apron{s}','apron',[(24,838.9),(24,752.),(26,750.),(49.4,750.),(49.4,751.4),(25.4,751.4),(25.4,786.)] if lod<1 else [(24,838.9),(24,750),(49.4,750),(25,751.4),(25,786.)],FT,.01,2,1.,'apron1',min(n,1))
  with part(f'under{s}',3,share='under1',face=(0,0,-1)):b=25.2 if lod<3 else 0.;z=(786.,786.,786.,751.)[lod];L=np.array([(-X+b,-Y+b),(X-b,-Y+b),(X-b,0),(-X+b,0)],float);poly('u','under',T(s,np.column_stack([L,np.full(4,z)])),L if lod<3 else L*((X-52)/X,(Y-52)/Y),mat=CS,dens=.4)
  for k in range(6): # cross channels that carry the top over the knee space
   with part(f'channel{s}{k}',2,share='channel',face=(0,0,-1)):x=-1750+700*k;c=[(-30,786),(-30,758),(30,758),(30,786)];sheet('c','under',T(s,np.array([[(x+a,y,z) for y in(-Y+52,YM)] for a,z in c])),CS,.1,least=(4,2),dens=.5)
 E=edge(top[0][0],False);m=n+2;A_=E[:m];B=E[m:];y=B[0][1]
 L0=np.vstack([A_,[(-1000,y),(-1000,-y)],T2(B)]);L1=np.array([(-1000,y),(1000,y),(1000,-y),(-1000,-y)],float)
 for k,L in enumerate((L0,L1,L0)): # the right piece is the left one turned half round and shares its picture
  keep=[j for j in range(len(L)) if np.hypot(*(L[j]-L[j-1]))>.01];L=L[keep];Q=-L if k>1 else L
  with part(f'top{k}',share='top0' if k>1 else None,face=(0,0,1)):poly('t','resin',np.column_stack([Q,np.full(len(L),875.)]),L,mat=TP)
T2=lambda Q:-Q
def papers():
 f=end(-1,430,660)
 P=[(-38.1,-9.1),(28.9,-9.1),(38.1,9.1),(-28.9,9.1)];L=[] # slanted plate 3 x 3/4 in with two rivets, after the Hamilton plate: corners small, large, small, large
 for k in range(4):
  o,q_,c=(np.array(P[m%4],float) for m in(k-1,k+1,k));r=(1.1,3.4,1.1,3.4)[k];a,b=unit(o-c),unit(q_-c);h=np.arccos(np.clip(a@b,-1,1))/2;t=r/np.tan(h);C=c+unit(a+b)*r/np.sin(h);s0,s1=c+a*t-C,c+b*t-C;n=nn(4,2,1,0) if r>2 else nn(2,1,0,0)
  if n<1:L.append(tuple(c));continue
  g0=np.arctan2(s0[1],s0[0]);dg=(np.arctan2(s1[1],s1[0])-g0+pi)%(2*pi)-pi;L+=[tuple(C+r*np.array([np.cos(g0+dg*m/n),np.sin(g0+dg*m/n)])) for m in range(n+1)]
 with part('maker',3):plate('m','maker',np.array(L+L[:1]),.8,f,0,dens=2.8)
 for k,x in enumerate((-32.4,32.8)):rivet(f'maker_rivet{k}',f.at(x,.1,.8),1.6,.9,'satin')
 for i,(e,s,x,y,t) in {0:(-1,1,-168,42,1.6),6:(1,-1,-160,38,-1.4)}.items():
  with part(f'tape{i}',3,face=(0,-s,0)):flat('t_top','tape',fr(s,e*2480,YF-19.67,435.5-1.5,{0:-.16,6:.15}[i]).at(x,y,turn=t),box(94,18)[:-1],0,FT,1.3)
def model():blocks();middle();drawers();counter();papers()
