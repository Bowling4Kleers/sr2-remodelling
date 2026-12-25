"""Broken wood pallet, the wrecked brother of props/wood-pallet: three deck boards left, the middle stringer torn loose and turned, one bottom board snapped short. Millimetres.
Every board lies on the corner points of the old model, crooked and twisted as there. New: worn edges, torn ends, nail heads, and bent nails standing where the lost board was."""
import zlib
# plan corners: start of the near edge, its end, end of the far edge, start of the far edge; height of the upper face at the same corners
TOP=[('A',[(-938,-1060),(937,-919),(937,-775),(-938,-775)],[222,230,222,213]),('B',[(-886,-599),(942,-532),(931,-247),(-897,-315)],[211,222,231,222]),('C',[(-878,216),(937,-197),(937,131),(-720,500)],[222,229,222,214])]
LOW=[('D',[(-940,-1042),(934,-1078),(940,-794),(-935,-757)],1880),('E',[(-933,-593),(941,-538),(933,-254),(-942,-308)],1880),('D',[(-941,24),(933,-70),(941,258),(-934,309)],1880),('F',[(-498,717),(941,758),(933,1042),(-506,991)],1440)]
BAR=[('L',[(-818,-1067),(-818,1078),(-894,1078),(-894,-1067)]),('M',[(431,-967),(-408,1007),(-479,978),(361,-997)]),('L',[(896,-1067),(896,1078),(820,1078),(820,-1067)])]
# lost wood: board, edge (0 near, 1 far), places along the board, depth there
CUT=dict(A=[(1,(0,110,240),(30,17,0)),(0,(1240,1330,1450),(0,14,0))],B=[(0,(700,790,900),(0,18,0)),(1,(1700,1790,1880),(0,12,34))],C=[(1,(0,32,66,104,140,200,270),(76,38,56,22,33,7,0)),(1,(1750,1800,1828,1858,1880),(0,24,15,48,40)),(0,(900,980,1090),(0,15,0))],
 D=[(0,(0,120,260),(26,15,0)),(1,(1330,1420,1530),(0,16,0))],E=[(1,(420,500,560,640),(0,19,9,0)),(0,(1790,1880),(0,20))],F=[(1,(0,30,62,95,130,165,205,300),(168,118,140,82,104,54,66,0)),(0,(0,28,60,105),(58,22,31,0))],
 L=[(0,(0,140,300),(18,10,0)),(1,(1330,1420,1530),(0,12,0))],M=[(1,(1950,2010,2045,2100,2145),(0,13,7,21,14)),(0,(2040,2095,2145),(0,7,13)),(0,(600,700,790),(0,7,0))])
def gone(b,e,s,length):
 g=np.random.default_rng(zlib.crc32(('b'+b+str(e)).encode()));d=np.interp(s,np.linspace(0,2150,16),g.uniform(0,7.,16))
 for k,at,h in CUT[b]:
  if k==e:d=d+np.interp(s,at,h,left=0,right=0)
 return d
def lumber(name,b,q,z0,z1,length):
 "One sawn piece: q plan corners, z0 and z1 heights of the lower and upper face at them."
 q=np.array(q,float);z0=np.broadcast_to(np.array(z0,float),4);z1=np.array(np.broadcast_to(z1,4),float);W=np.linalg.norm(q[3]-q[0]);H=float((z1-z0).mean())
 if lod==0:st={0,length}|{a for _,at,_ in CUT[b] for a in at}
 elif lod==1:st={0,length}|{a for _,at,d in CUT[b] for a,h in zip(at,d) if h>13 or max(d)>28 and a in(at[0],at[-1])}
 elif lod==2:st={0,length}|{a for _,at,d in CUT[b] for a,h in zip(at,d) if max(d)>60 and (h>50 or a==at[-1])}
 else:st={0,length}|({205,300} if b=='F' else set())
 if b=='M' and lod>1:st|={1950} # the torn end must not pull the whole bar off its line
 s=np.array(sorted(a for a in st if a<=length),float);n=len(s);c=(5.,0,0,0)[lod];o=[gone(b,0,s,length),gone(b,1,s,length)]
 if lod<2:j=np.where(np.arange(n)%2,1.7,0.);j[-1]=0;o=[o[0]+j,o[1]+1.7-j] # worn edges are never straight
 sec=[(o[0]+c,0*s),(o[0],0*s+c),(o[0],0*s+H-c),(o[0]+c,0*s+H),(W-o[1]-c,0*s+H),(W-o[1],0*s+H-c),(W-o[1],0*s+c),(W-o[1]-c,0*s)]
 if lod:sec=[sec[i] for i in(0,2,4,6)]
 def at(t,h):
  a=s/length;t=t/W;h=h/H;w=[(1-a)*(1-t),a*(1-t),a*t,(1-a)*t];xy=sum(k[:,None]*p for k,p in zip(w,q));lo=sum(k*z for k,z in zip(w,z0));hi=sum(k*z for k,z in zip(w,z1));return np.column_stack([xy,lo+(hi-lo)*h])
 G=np.array([at(t,h) for t,h in sec])
 with part(name,share='w'+b):
  up,flat=(list(range(1,7)),(3,4)) if not lod else ([0,1,2,3],(1,2))
  V=[H+sec[i][0] if i in flat else o[0]+sec[i][1] if i<flat[0] else H+W-o[1]+H-sec[i][1] for i in up];w=n
  key=island('up',length,W+2*H,'wood','u',1,M0);UV=[(a,k) for r in V for a,k in zip(s,np.broadcast_to(r,(n,)))];side=(0,len(up)-2) if b in 'CF' else ();fa=lambda R:[(a*w+j,a*w+j+1,a*w+w+j+1,a*w+w+j) for a in R for j in range(n-1)]
  add(G[up].reshape(-1,3),fa([a for a in range(len(up)-1) if a not in side]),UV,key)
  for e,a in enumerate(side): # torn boards: the long sides follow the break, so they get their own strips by true length
   S0=np.array(sorted({0,length}|{t for k,at_,_ in CUT[b] if k==e for t in at_ if t<=length}),float);arc=np.concatenate([[0],np.hypot(np.diff(S0),np.diff(gone(b,e,S0,length))).cumsum()]);u=np.interp(s,S0,arc);z=[np.broadcast_to(sec[up[a+k]][1],(n,)) for k in(0,1)];z=[H-q for q in z] if e else z
   key=island(f'side{e}',float(arc[-1]),H,'wood','u',1,M0);add(G[[up[a],up[a+1]]].reshape(-1,3),fa([0]),[(x,k) for q in z for x,k in zip(u,q)],key)
  dn=[6,7,0,1] if not lod else [3,0];key=island('low',length,W,'wood','u',.8,M0);UV=[(a,k) for i in dn for a,k in zip(s,np.clip(np.broadcast_to(sec[i][0],(n,)),0,W))];add(G[dn].reshape(-1,3),[(a*w+j,a*w+j+1,a*w+w+j+1,a*w+w+j) for a in range(len(dn)-1) for j in range(n-1)],UV,key)
  for e,j in((0,0),(1,n-1)):key=island(f'end{e}',W,H,'end','u',1,M0);k=[(float(np.broadcast_to(t,(n,))[j]),float(np.broadcast_to(h,(n,))[j])) for t,h in sec];f=[(0,1,6,7),(1,2,5,6),(2,3,4,5)] if not lod else [(0,1,2,3)];add(G[:,j],f,k,key)
# nail heads: board, mm along it, share of its width
NAIL=[(b,a+da,t) for b,A_ in(('A',(82,935,1796)),('B',(36,930,1797)),('C',(980,1795))) for a in A_ for t,da in((.18,5),(.5,-7),(.8,3))]+[('C',28,.08),('C',21,.2)]
# standing nails: place on the bar, lean direction in degrees, lean
PIN=[(-862,884,20,8),(-846,948,205,30),(-861,1016,120,14),(866,872,250,24),(851,941,80,6),(862,1012,10,38),(-394,872,300,20),(-356,792,150,10)]
def nails():
 for i,(b,a,t) in enumerate(NAIL):
  _,q,z=TOP['ABC'.index(b)];q=np.array(q,float);z=np.array(z,float);a=a/1880;w=np.array([(1-a)*(1-t),a*(1-t),a*t,(1-a)*t]);x,y=w@q;h=float(w@z);f=Fr((x,y,h),(1,0,(z[1]-z[0])/1880),(0,1,(z[3]-z[0])/284))
  with part(f'nail{i}',2,share='nail'):turn('n','nail',[(6.4,-1.5),(5.8,1.4),(0,2.6)] if lod<1 else [(6.4,-1.5),(0,2.6)],f,(8,6,4)[min(lod,2)])
 for i,(x,y,d,l) in enumerate(PIN):
  d,l=radians(d),radians(l);z=A(sin(l)*cos(d),sin(l)*sin(d),cos(l));f=Fr((x,y,178.),np.cross((-sin(d),cos(d),0),z),(-sin(d),cos(d),0))
  with part(f'pin{i}',2,share='pin'):
   m=(6,4,3)[min(lod,2)];an=np.linspace(0,2*pi,m+1);R=3.4 if lod<2 else 4.;c=[(0,0,-6),(0,0,26),(5,0,40),(15,0,52)] if lod<1 else [(0,0,-6),(0,0,28),(15,0,52)] if lod<2 else [(0,0,-6),(9,0,52)]
   along('s','nail',np.column_stack([R*np.cos(an),R*np.sin(an)]),np.array([f(*map(float,q)) for q in c]),f.y,tol=.001,least=(len(c),m+1));e=unit(f(10,0,12)-f.o)
   if lod<2:turn('h','nail',[(0,-1.),(6.6,-1.),(6.6,1.4),(0,1.8)] if lod<1 else [(0,-1.),(6.6,0.),(0,1.8)],Fr(f(15.,0.,52.),np.cross(f.y,e),f.y),(8,5)[lod])
def model():
 for i,(b,q,z) in enumerate(TOP):lumber(f'top{i}',b,q,177.5,z,1880)
 for i,(b,q) in enumerate(BAR):lumber(f'bar{i}',b,q,37,178,2145)
 for i,(b,q,l) in enumerate(LOW):lumber(f'low{i}',b,q,0,42,l)
 nails()
