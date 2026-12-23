"""Whole wood pallet: eight deck boards nailed across three stringers. Millimetres. Every board lies on the corner points of the old model,
crooked and twisted as there; worn edges, splits and nails follow the photos."""
import zlib
# plan corners: start of the near edge, its end, end of the far edge, start of the far edge; height of the upper face at the same corners
TOP=[('A',[(-938,-1060),(938,-1060),(938,-776),(-938,-776)],[222,230,222,213]),('B',[(-932,-599),(942,-532),(932,-248),(-942,-315)],[211,222,231,222]),
 ('C',[(-938,-2),(938,-44),(938,283),(-938,283)],[222,229,222,214]),('D',[(-943,808),(930,690),(943,974),(-930,1058)],[222,222,222,222])]
LOW=[('C',[(-940,-1042),(935,-1078),(940,-794),(-935,-758)]),('D',[(-933,-593),(941,-538),(933,-254),(-941,-309)]),('A',[(-941,24),(933,-70),(941,257),(-933,308)]),('B',[(-933,706),(941,757),(933,1042),(-941,991)])]
BAR=[('L',[(-894,-1068),(-894,1078),(-818,1078),(-818,-1068)]),('M',[(-24,-1068),(-99,1076),(-23,1078),(52,-1066)]),('L',[(896,1078),(896,-1068),(820,-1068),(820,1078)])]
# lost wood: board, edge (0 near, 1 far), places along the board, depth there
CUT=dict(A=[(1,(1560,1700,1800,1880),(0,16,44,58)),(0,(300,360,430),(0,9,0))],B=[(1,(820,930,1090,1180),(0,56,47,0)),(0,(0,120,260),(26,15,0))],C=[(0,(1240,1330,1420),(0,22,0)),(1,(0,90,190),(38,21,0))],D=[(0,(1720,1810,1880),(0,12,34)),(1,(560,650,730),(0,14,0))],
 L=[(0,(0,140,300),(24,13,0)),(1,(1330,1420,1530),(0,12,0))],M=[(1,(1840,1990,2145),(0,11,23)),(0,(600,700,790),(0,10,0))])
BASE=(0,560,1060,1880)
def gone(b,e,s):
 g=np.random.default_rng(zlib.crc32((b+str(e)).encode()));d=np.interp(s,np.linspace(0,2150,16),g.uniform(0,8.5,16))
 for k,at,h in CUT[b]:
  if k==e:d=d+np.interp(s,at,h,left=0,right=0)
 return d
def lumber(name,b,q,z0,z1,length,flip=False,sink=0.):
 "One sawn piece: q plan corners, z0 and z1 heights of the lower and upper face at them. flip turns it over about its length."
 q=np.array(q,float);z0=np.broadcast_to(np.array(z0,float),4);z1=np.array(np.broadcast_to(z1,4),float);width=np.linalg.norm(q[3]-q[0]);thick=float((z1-z0).mean())
 st=sorted({*BASE}|{a for _,at,_ in CUT[b] for a in at}|({2145} if length>2000 else set()));st=[s for s in st if s<=length and not(length>2000 and s==1880)]
 if lod==1:st=[s for s in st if s in(0,length) or any(h>8 and s==a for _,at,d in CUT[b] for a,h in zip(at,d)) or any(max(d)>18 and s in(at[0],at[-1]) for _,at,d in CUT[b])]
 if lod==2:st=[0]+[s for s in st if b=='B' and s in(820,930,1090,1180)]+[length]
 if lod==3:st=[0,length]
 s=np.array(st,float);n=len(s);c=(5.,0,0,0)[lod];o=[gone(b,0,s),gone(b,1,s)] if lod<3 else [0*s,0*s];W=width;H=thick
 sec=[(o[0]+c,0*s),(o[0],0*s+c),(o[0],0*s+H-c),(o[0]+c,0*s+H),(W-o[1]-c,0*s+H),(W-o[1],0*s+H-c),(W-o[1],0*s+c),(W-o[1]-c,0*s)]
 if lod:sec=[sec[i] for i in(0,2,4,6)]
 def at(t,h):
  a=s/length;t=t/W;h=h/H
  if flip:t,h=1-t,1-h
  w=[(1-a)*(1-t),a*(1-t),a*t,(1-a)*t];xy=sum(k[:,None]*p for k,p in zip(w,q));lo=sum(k*z for k,z in zip(w,z0));hi=sum(k*z for k,z in zip(w,z1));return np.column_stack([xy,lo+(hi-lo)*h])
 G=np.array([at(t,h) for t,h in sec]);m=len(sec) # section points x stations
 with part(name,share='w'+b):
  up,flat=(list(range(1,7)),(3,4)) if not lod else ([0,1,2,3],(1,2))
  V=[H+sec[i][0] if i in flat else o[0]+sec[i][1] if i<m/2-.6 and i<flat[0] else H+W-o[1]+H-sec[i][1] for i in up]
  key=island('up',length,W+2*H,'wood','u',1,M0);w=n;UV=[(a,k) for r in V for a,k in zip(s,np.broadcast_to(r,(n,)))]
  add(G[up].reshape(-1,3),[(a*w+j,a*w+j+1,a*w+w+j+1,a*w+w+j) for a in range(len(up)-1) for j in range(n-1)],UV,key)
  dn=[6,7,0,1] if not lod else [3,0];key=island('low',length,W,'wood','u',.8,M0);UV=[(a,k) for i in dn for a,k in zip(s,np.clip(np.broadcast_to(sec[i][0],(n,)),0,W))]
  add(G[dn].reshape(-1,3),[(a*w+j,a*w+j+1,a*w+w+j+1,a*w+w+j) for a in range(len(dn)-1) for j in range(n-1)],UV,key)
  for e,j in((0,0),(1,n-1)):
   key=island(f'end{e}',W,H,'grain','u',1,M0);k=[(float(np.broadcast_to(t,(n,))[j]),float(np.broadcast_to(h,(n,))[j])) for t,h in sec];f=[(0,1,6,7),(1,2,5,6),(2,3,4,5)] if not lod else [(0,1,2,3)];add(G[:,j],f,k,key)
def nails():
 for b,q,z in TOP:
  q=np.array(q,float)
  for i,x in enumerate((-856,None,858)):
   for j,t in enumerate((.16,.52,.85)):
    X=x if x is not None else -61+75*(1077-(q[0,1]*(1-t)+q[3,1]*t))/2143;X=X+(14,-16,9)[(j+i)%3];a=(X-q[0,0])/(q[1,0]-q[0,0]);w=np.array([(1-a)*(1-t),a*(1-t),a*t,(1-a)*t]);y=float(w@q[:,1]);h=float(w@np.array(z,float))
    if b=='B' and i==1 and j==2:continue # the wedge took this one along
    if lod:
     f=Fr((X,y,h),(1,0,(z[1]-z[0])/1880),(0,1,(z[3]-z[0])/284));t=np.arange(6 if lod<2 else 4)*2*pi/(6 if lod<2 else 4);q6=np.stack([6.2*np.cos(t),6.2*np.sin(t)],1)
     with part(f'nail{b}{i}{j}',2,share='nail',face=(0,0,1)):add(f(q6[:,0],q6[:,1],2.5),[tuple(range(len(t)))],q6+6.2,island('n1',12.4,12.4,'nail','round',1,M0))
     continue
    with part(f'nail{b}{i}{j}',2,share='nail'):turn('n','nail',[(6.4,-1.5),(6.2,1.1),(0,2.9)],Fr((X,y,h),(1,0,(z[1]-z[0])/1880),(0,1,(z[3]-z[0])/284)),n=8)
def model():
 for i,(b,q,z) in enumerate(TOP):lumber(f'top{i}',b,q,177.5,z,1880)
 for i,(b,q) in enumerate(BAR):lumber(f'bar{i}',b,q,37,178,2145)
 for i,(b,q) in enumerate(LOW):lumber(f'low{i}',b,q,0,42,1880,True)
 nails()
