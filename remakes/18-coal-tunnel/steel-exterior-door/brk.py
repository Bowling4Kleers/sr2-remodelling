"Where the concrete of the frame is broken: read by cast_frame.py and paint.py (kit folder of the tool on PYTHONPATH)."
from breaks import *
X0,X1,YF_,YK,ZT=670.,808.,-59.5,59.5,2376.;Z_IN=2238.
# side of the frame, which edge (o outer, i inner; f front, b back), height, half length, reach
E=[(1,'of',660,185,64),(1,'if',1420,120,34),(1,'of',1990,95,36),(1,'ob',1250,130,40),(1,'if',60,55,38),(1,'of',90,80,44),(1,'ib',820,120,36),
 (-1,'of',1610,150,46),(-1,'if',640,105,33),(-1,'of',300,110,40),(-1,'if',1790,110,38),(-1,'ob',1900,120,34),(-1,'of',2290,70,52),(-1,'if',40,45,30),(-1,'ib',1500,110,32)]
H=[('if',-260,140,36),('of',330,150,44),('ob',-380,120,36),('if',480,75,26),('ib',120,130,34),('of',-560,70,30)]
B=[];g=np.random.default_rng(4)
def leg(s,e,z,h,r,sd):return Break((s*(X1 if e[0]=='o' else X0),YF_ if e[1]=='f' else YK,z),(0,0,1),(-s if e[0]=='o' else s,0,0),(0,1 if e[1]=='f' else -1,0),half=h,reach=r,seed=sd)
def head(e,x,h,r,sd):return Break((x,YF_ if e[1]=='f' else YK,ZT if e[0]=='o' else Z_IN),(1,0,0),(0,0,-1 if e[0]=='o' else 1),(0,1 if e[1]=='f' else -1,0),half=h,reach=r,seed=sd)
for i,(s,e,z,h,r) in enumerate(E):B.append(leg(s,e,z,h,r,10*i+3))
for i,(e,x,h,r) in enumerate(H):B.append(head(e,x,h,r,10*i+403))
for i in range(34): # small nicks all along the edges
 s=g.choice((-1,1));e=g.choice(('of','if','of','ob','ib'));z=g.uniform(40,2200);r=g.uniform(7,15)
 if min(abs(z-q[2])-q[3]-20 for q in E if q[0]==s and q[1]==e) if any(q[0]==s and q[1]==e for q in E) else 9:
  if all(abs(z-q[2])>q[3]+22 for q in E if q[0]==s and q[1]==e):B.append(leg(s,e,z,g.uniform(1.1,2.6)*r,r,900+i))
for i in range(12):
 x=g.uniform(-740,740);e=g.choice(('of','if','ob'));x=np.clip(x,-600,600) if e[0]=='i' else x;r=g.uniform(7,14)
 if all(abs(x-q[1])>q[2]+22 for q in H if q[0]==e):B.append(head(e,x,g.uniform(1.1,2.6)*r,r,960+i))
for i,(x,z,h,r) in enumerate(((735,1700,38,24),(-742,980,46,27),(-738,2080,30,20),(140,2312,48,26))):B.append(Break((x,YF_,z),(0,0,1) if abs(x)>670 else (1,0,0),(0,1,0),half=h,reach=r,seed=600+i,deep=9)) # flakes out of the flat face
def member(s,z,wide,a,b,sd,**k):return Crack((s*739,0,z),(0,0,1),(s,0,0),(0,1,0),wide=wide,start=a,end=b,seed=sd,**k)
CR=[member(1,850,1.8,75,-70,1,lean=.25),member(1,1545,1.5,-75,72,2),member(1,1880,1.2,75,-20,3,lean=-.3),member(1,455,2.,75,-75,4,lean=-.2),member(1,255,1.1,-75,30,5),
 member(-1,1440,1.7,75,-72,6,lean=.3),member(-1,760,1.4,-75,60,7),member(-1,430,1.5,75,-40,8,lean=-.25),member(-1,1930,1.2,-75,70,9),member(-1,1120,1.,75,-10,10),
 *[Crack((x,0,2307),(1,0,0),(0,0,1),(0,1,0),wide=w,start=a,end=b,seed=sd,lean=l) for x,w,a,b,sd,l in((-90,1.7,-75,72,21,.2),(505,1.3,75,-60,22,-.3),(-430,1.2,75,-30,23,.1),(-655,2.1,-80,78,24,.7),(655,1.9,-80,78,25,-.7))]]
