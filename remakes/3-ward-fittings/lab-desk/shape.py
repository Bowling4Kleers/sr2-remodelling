"""Infirmary laboratory island (SR2 object 130 of sr2_intsrmisprison, 6000 x 1500 x 875). Millimetres, floor at z 0, centred, long sides look to -y and +y.
Steel drawer blocks after Kewaunee casework on a set-back base with leveling feet, louvre plate on each end, a resin top with a drop edge on a folded steel apron, dark set-back middle of screwed panels; the second long side is the first one turned round, with its own drawers."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'));exec(compile((Path.cwd().parents[1]/'casework.py').read_text(encoding='utf8'),'casework.py','exec'))
CS='Body';TP='Top';M0=FT;PIECE=2400.;BR='satin';XE,XI,YF,YM,ZB,ZS=2837.5,2106.5,-688.,-251.,80.,786.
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
def blocks():
 for s in(1,-1):
  for e in(-1,1):
   p=[(-XE,0.),(-XE,YF),(-XI,YF),(-XI,YM+3)] if e<0 else [(XI,YM+3),(XI,YF),(XE,YF),(XE,0.)]
   q=arcpath(p,1.6,nn(2,0,0,0));d=np.concatenate([[0],np.hypot(*np.diff(q,axis=0).T).cumsum()]);z=(ZB,ZS) if lod<3 else (ZB,800)
   with part(f'block{s}{e}',share=f'block1{e}',face=(0,-s,0)):sheet('b','white',T(s,np.array([[(x,y,h) for x,y in q] for h in z])),CS,.12 if lod<1 else 1.,least=(2,4),flat=np.array([[(u,h) for u in d] for h in z]))
   g=12.;p=[(-XE+g,0.),(-XE+g,YF+g),(-XI-g,YF+g),(-XI-g,YM+14)] if e<0 else [(XI+g,YM+14),(XI+g,YF+g),(XE-g,YF+g),(XE-g,0.)];q=np.array(p);d=np.concatenate([[0],np.hypot(*np.diff(q,axis=0).T).cumsum()]);z=(9 if lod<3 else 0,ZB+1)
   with part(f'base{s}{e}',share=f'base1{e}',face=(0,-s,0)):sheet('b','base',T(s,np.array([[(x,y,h) for x,y in q] for h in z])),CS,.1,least=(2,4),flat=np.array([[(u,h) for u in d] for h in z]))
   for k,x in enumerate((XE-40,XI+40)):
    with part(f'foot{s}{e}{k}',2,share='foot'):turn('f','rubber',[(15,10),(16,0)],Fr((s*e*x,s*(YF+34),0),(1,0,0),(0,1,0)),12,tol=1.5)
 for e in(-1,1): # screwed louvre plate: air for the closed case, five long slots
  f=end(e,0,292)
  with part(f'vent{e}',3,face=f.z):slab('v','vent',470,186,3,.8,1.6,f.at(0,0,1.5),CS,[(box(368,9,0,y)[::-1],1.45,'dark') for y in(-52,-26,0,26,52)],dens=1.5)
  for k,(x,z) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))):screw(f'vent_screw{e}{k}',f.at(x*217,z*76,1.4,31*k+20),4.4,2.2,'zinc')
def middle():
 w=2*XI/3
 for s in(1,-1):
  for i in range(3):
   f=fr(s,-XI+w*(i+.5),YM,(ZB+6+ZS)/2)
   with part(f'panel{s}{i}',share=f'panel1{i}'):slab('p','darkpaint',w-3,ZS-ZB-6,1.,1.,3.6,f,CS)
   for k,(x,z) in enumerate(((-1,1),(0,1),(1,1),(-1,-1),(0,-1),(1,-1))):screw(f'panel_screw{s}{i}{k}',f.at(x*(w/2-26),z*(ZS-ZB)/2-z*(124 if z>0 else 26),-.1,17*k+40*i),4.2,2.3,'darkzinc')
  for i in range(3 if lod<3 else 1): # one long board far away, wearing the same paint
   with part(f'plinth{s}{i}',3,share='plinth',face=(0,-s,0)):k_=1 if lod<3 else 3;f=fr(s,(i-1)*1397. if lod<3 else 0.,YM+12,45);L=box(1397.*k_,72);poly('k','base',f(L[:-1,0],L[:-1,1],0),L[:-1]/(k_,1),mat=CS)
  with part(f'joint{s}',2,share='joint1',face=(0,-s,0)):
   for i in(0,1):flat(f'j{i}','dark',fr(s,-XI+w*(i+1),YM+3.4,(86+ZS)/2),box(5,ZS-86)[:-1],0,CS)
def drawers():
 for s in(1,-1):
  for e in(-1,1):
   for h in(0,1):
    i=(0 if s>0 else 4)+(0 if e<0 else 2)+h;o=7. if i==1 else 0.;z=(435.5,621.5)[h];f=fr(s,e*2480,YF-16-o,z-(1.5 if i in(0,6) else 0),{0:-.16,3:.1,6:.15}.get(i,0))
    with part(f'gap{i}',3,share='gap',face=(0,-s,0)):flat('g','dark',fr(s,e*2480,YF-.5,z),box(541,158)[:-1],0,FT) # the dark opening shows as a fine line round the front
    with part(f'drawer{i}'):slab('d','taupe',534,151,2.4,3.2,15.2,f,FT)
    bow(f'pull{i}',f.at(0,1.5,turn=90),120.)
    if o:
     with part('drawer_box',2):loops('b','plain',[(rr(500,120,2,nn(1,0)),0.),(rr(500,120,2,nn(1,0)),8.)],fr(s,e*2480,YF-.3,z),FT,corners=False)
    g=f.at(-196,36)
    if h:
     a,b=box(72,27),box(64,19)
     with part(f'holder{i}',2,share='holder',**(dict(face=(0,-s,0)) if lod else {})):loops('r','satin',[(a,-.1),(a,1.4),(b,1.5),(b,.5)],g,FT,corners=False,tol=.1,keep=(None,(1,2),(1,2),(1,2))[lod])
     with part(f'card{i}',3,face=(0,-s,0)):flat('card_top','card' if i!=7 else 'dark',g,b[:-1],.5 if lod<3 else 1.7,FT,1.3)
     for k in(-1,1):rivet(f'holder_rivet{i}{k}',g.at(k*33.8,0,1.4),1.5,.7,'satin')
     lock(f'lock{i}',f.at(225,36),9.5,3.)
def counter():
 X,Y=3000.,750.;R=22.;n=nn(3,2,1,0)
 def edge(d,cut=True):
  e=max(R-d,.6);R_=d+e;c=lambda cx,cy,a:[(cx+e*np.cos(t),cy+e*np.sin(t)) for t in np.linspace(a,a+pi/2,n+1)] if n else [(cx+e*np.sign(np.cos(a+pi/4)),cy-e)]
  return np.array([(-X+d,Y-(R_ if n else d))]+c(-X+R_,-Y+R_,pi)+([(q,-Y+d) for q in(-1000,1000)] if cut else [])+c(X-R_,-Y+R_,-pi/2)) # one whole end and one long side; the other half is the same piece turned round
 i=n+1 if n else 1;cutat=(i,i+1,i+2,i+3)
 def band(s,name,kind,rows,mat,tol,up=3,dens=1.,share=None):
  P=np.array([[(x,y,z) for x,y in edge(d)] for d,z in rows]);dn=(0,-s,0)
  with part(name,up,share=share,face=dn):sheet('b',kind,T(s,P[::-1]),mat,tol,least=(2,4),dens=dens,split=cutat if n else cutat[:3],rows=tuple(range(len(rows))))
 # resin top 25 mm thick with a glued drop edge 90 deep, rounded 9 above and 4 below; folded steel apron set back under it
 top=[(9.,875.),(4.5,873.8),(1.2,870.5),(0.,866.),(0,789.),(1.2,786.2),(4.,785.),(28.,785.)] if lod<1 else [(9,875),(2.6,872.4),(0,866),(0,785),(28,785)] if lod<2 else [(8,875),(0,867),(0,785),(28,785)] if lod<3 else [(4,875),(0,750)]
 for s in(1,-1):
  band(s,f'edge{s}','resin',top,TP,.01,3,1.,'edge1')
  if lod<3:band(s,f'apron{s}','apron',[(24,786.),(24,752.),(26,750.),(52,750.)] if lod<1 else [(24,786),(24,750),(52,750)],FT,.01,2,1.,'apron1')
  with part(f'under{s}',3,share='under1',face=(0,0,-1)):b=52. if lod<3 else 0.;z=(786.,786.,786.,751.)[lod];L=np.array([(-X+b,-Y+b),(X-b,-Y+b),(X-b,0),(-X+b,0)],float);poly('u','under',T(s,np.column_stack([L,np.full(4,z)])),L if lod<3 else L*((X-52)/X,(Y-52)/Y),mat=CS,dens=.4)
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
 with part('maker',3):plate('m','maker',rr(170,62,2,nn(1,0)),1.2,f,0,dens=1.6) # riveted name plate on the end face
 for k,(x,z) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))):rivet(f'maker_rivet{k}',f.at(x*79,z*25,1.2),2.2,1.,'satin')
 for i,(e,s,x,y,t) in {0:(-1,1,-168,42,1.6),6:(1,-1,-160,38,-1.4)}.items():
  with part(f'tape{i}',3,face=(0,-s,0)):flat('t_top','tape',fr(s,e*2480,YF-16.12,435.5-1.5,{0:-.16,6:.15}[i]).at(x,y,turn=t),box(82,19)[:-1],0,FT,1.3)
def model():blocks();middle();drawers();counter();papers()
