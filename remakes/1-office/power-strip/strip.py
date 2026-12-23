"""Six-outlet surge strip, Wiremold PR610N housing at the 298 x 57 x 38 mm of its data sheet. X across, Y along (switch end is -Y), Z up. Real millimetres."""
Q='Strip';HW,HL=28.7,149.;DECK,HEAD=35.,38.;EDGE_IN=8.6
BLADES=[-32.5+28.5*i for i in range(6)] # same row as STRIP_BLADES in route.py
SW=-93.;ATLAS=300.
def smooth(t):t=max(0.,min(1.,t));return t*t*(3-2*t)
STEP=(-53.,-59.);BITE=10.;LAMP=(9.8,-72.6) # foot and top of the soft step to the switch end, how far it is scooped, the small lamp
CUTS=[y+19.1 for y in BLADES[:-1]]         # straight cuts over the deck, halfway between two outlets
def rise(y):return smooth((STEP[0]-y)/(STEP[0]-STEP[1]))
def ring_(z,k,w,cuts=()):
 """One horizontal outline: k in from the side, lifted towards the raised switch end. Points along the sides stand only where the
 step lifts them, and at the cuts of the deck. Each point carries a name, so rows with and without them can be joined."""
 n=[6,3,1,0][lod];a,b=HW-k,HL-k;r0,r1=max(1.,17-k),max(1.,10-k);N=[4,2,1,1][lod];side=[STEP[1]+(STEP[0]-STEP[1])*i/N for i in range(N+1)] if w else [];side=side+list(cuts)
 def arc_(cx,cy,r,t0):
  p=[(cx+r*cos(radians(t0+90*i/n)),cy+r*sin(radians(t0+90*i/n))) for i in range(n+1)] if n else [(cx+r*(1 if t0 in(0,270) else -1),cy+r*(1 if t0<180 else -1))]
  return [(*q,(t0,i)) for i,q in enumerate(p)]
 p=arc_(a-r0,-b+r0,r0,270)+[(a,y,(1,y)) for y in side]+arc_(a-r1,b-r1,r1,0)+arc_(-a+r1,b-r1,r1,90)+[(-a,y,(-1,y)) for y in side[::-1]]+arc_(-a+r0,-b+r0,r0,180)
 return [(x,y,z+(HEAD-DECK)*rise(y)*w,t) for x,y,t in p]
def skin_rows(rows):
 """Join the outlines. Points that only the upper row has become part of the face below them."""
 L=[[(point(q[:3]),q[3]) for q in r] for r in rows]
 for r,s in zip(L,L[1:]):
  R_={t:i for i,t in r};names=[t for _,t in s];at_=[j for j,t in enumerate(names) if t in R_];n=len(s)
  for j,j1 in zip(at_,at_[1:]+at_[:1]):
   up=[s[(j+i)%n][0] for i in range((j1-j)%n+1)];face([R_[names[j]],R_[names[j1]]]+up[::-1],Q)
 return L
def ground(y,r=2.5):
 n=[8,5][min(lod,1)];return [(r*cos(pi+pi*i/n),y+r*sin(pi+pi*i/n)) for i in range(n+1)]+[(r,y+r*.75),(-r,y+r*.75)]
def rocker():
 """Lighted rocker, pressed at the ON end."""
 pr=[(-9.4,-4),(9.4,-4),(9.4,-1.1),(8.8,-.55),(.6,.55),(-.6,.75),(-8.8,2.3),(-9.4,1.9)] if mid else [(-9.4,-4),(9.4,-4),(9.4,-.7),(0,.6),(-9.4,2.2)]
 c=lambda x,k:[(x,SW+y*(1-k/9.4),HEAD-1.8+z-(k if z>0 else 0)) for y,z in pr][::-1]
 rings([c(-4.4,.35),c(-4.05,0),c(4.05,0),c(4.4,.35)][::-1] if hi else [c(4.4,0),c(-4.4,0)],Q)
def housing():
 n0=len(f);u0=len(uv);inner=set()
 if not near:
  L=skin_rows([ring_(0,0,0),ring_(DECK-6,0,0),ring_(DECK,EDGE_IN,0)]);face([i for i,_ in L[0]][::-1],Q);face([i for i,_ in L[-1]],Q);skin=len(f)
 else:
  prof=[(0,2.2,0),(.5,1.,0),(1.6,.25,0),(3,0,0)]+([(13.7,0,0),(14.05,.55,0),(14.75,.55,0),(15.1,0,0)] if hi else [])+[(24,.35,.15),(28.6,1.7,.55),(31.9,3.9,.82),(34.1,6.3,.96)] if mid else [(0,1.5,0),(3,0,0),(25,.4,.2),(31,3,.8)]
  top=ring_(DECK,EDGE_IN,1,CUTS if mid else ());rows=[ring_(*q) for q in prof]+[top];skin_rows(rows);skin=len(f);ax=HW-EDGE_IN
  # the switch end stands higher. Its edge is a wide soft scoop bitten out of it, photo strip-pr610n
  N=[12,6,2][lod];ys=[p[1] for p in top if p[3][0]==1 and p[1]<STEP[0]+.01][::-1];xs=[ax*cos(pi*i/N) for i in range(N+1)];bite=lambda x:-BITE*sqrt(max(0,1-(x/ax)**2))
  band=[[(x,y+bite(x),DECK+(HEAD-DECK)*rise(y)) for x in xs] for y in ys];ids=[[point(p) for p in row] for row in band]
  for a,b in zip(ids,ids[1:]):
   for i in range(N):face((a[i],a[i+1],b[i+1],b[i]),Q)
  end_=[p[:3] for p in top if p[3][0] in(0,90)];foot_=[p[:3] for p in top if p[3][0]==180]+[p[:3] for p in top if p[3][0]==270];cuts=list(CUTS) if mid else []
  # the deck, cut straight across between every two outlets, so no triangle runs along the whole strip
  cells=[];low=[(-ax,STEP[0],DECK)]+[band[0][i] for i in range(N-1,0,-1)]+[(ax,STEP[0],DECK)]
  for y in cuts:cells.append(low+[(ax,y,DECK),(-ax,y,DECK)]);low=[(-ax,y,DECK),(ax,y,DECK)]
  cells.append(low+end_);head=[(-ax,STEP[1],HEAD)]+foot_+[(ax,STEP[1],HEAD)]+[band[-1][i] for i in range(1,N)]
  with at(tilt=-90):
   def lid(z,loop_,holes,floors,lip):cut(Q,-z,[(x,y) for x,y,_ in loop_],[point((x,-z,y)) for x,y,_ in loop_],holes,14,lip,floors)
   for i,cell in enumerate(cells):
    y=BLADES[i];holes=[('P',rect_(-6.35,y,2.2,8.3),.62),('P',rect_(6.35,y,2.,6.8),.62),('P',ground(y+11.9),.62)] if mid else []
    lid(DECK,cell,holes,{j:(16,[],X,1) for j in range(len(holes))},.62)
   lid(HEAD,head,([('P',loop_at(0,SW,14.6,26.5,2.2),.9)]+([(*LAMP,3.,3.,1.5)] if hi else [])) if mid else [],{0:(1.8,[('P',rect_(0,SW,9.2,19.3),.2)],Q,1),1:(1.5,[],X,1)},.8)
  if mid:box(X,(0,SW,HEAD-7),(10.4,20.4,1.),0,0) # dark behind the rocker
  if hi:
   for y in BLADES:
    for s in(-1,1):box('Brass',(s*1.55,y+11.9,DECK-8),(.45,3.6,7))
    for s in(-6.35,6.35):
     for q in(-1,1):box('Brass',(s+q*.85,y,DECK-9),(.35,5.4,6))
  # underside with two keyholes, four sunk screws and the seam of the base plate
  low=[(x,-y) for x,y,*_ in rows[0]][::-1]
  key=lambda y:[(3.9*cos(radians(a)),y+3.9*sin(radians(a))) for a in range(-60,241,30)]+[(-1.95,y-10),(-1.2,y-11.4),(1.2,y-11.4),(1.95,y-10)]
  with at(tilt=90):
   hs=[('P',key(s*88.),.3) for s in(-1,1)]+[(sx*21.,sy*136.,7,7,3.5) for sx in(-1,1) for sy in(-1,1)] if hi else []
   cut(Q,0,low,[point((x,0,y)) for x,y in low],hs,6,.3,{i:(6 if i<2 else 5,[],X if i<2 else Q,1) for i in range(len(hs))})
   if hi:
    for sx in(-1,1):
     for sy in(-1,1):screw(sx*21.,5,sy*136.,2.7)
 n1=len(f)
 if mid:
  rocker();n2=len(f);
  if hi:lathe(Q,(*LAMP,HEAD-1.5),[(0,1.25),(.5,1.15),(.85,.7),(1.,.2)],12)
 else:n2=n1
 i=u0
 for j in range(n0,len(f)):
  ids=f[j]
  if m[j]==Q:
   p=[v[e] for e in ids];c=sum(p,V())/len(p);n_=(p[1]-p[0]).cross(p[2]-p[0])
   for a in range(2,len(p)-1):n_+=(p[a]-p[0]).cross(p[a+1]-p[0])
   n_=n_.normalized() if n_.length>1e-12 else V((0,0,1));deep=j>=skin and abs(c.x)<HW-9 and abs(c.y)<HL-9 and (abs(n_.z)<.6 or c.z<HEAD-6)
   if j<n1 and deep and abs(n_.z)<.3 and c.y>-52 and DECK-4>c.z>DECK-15 and abs(c.x)<9.5:m[j]=X # the contacts sit in the dark
   for k,q in enumerate(p):
    if j>=n2:t=(62+(q.x-LAMP[0])*1.5,14+(q.y-LAMP[1])*1.5)
    elif j>=n1:t=(22+(q.y-SW),14+q.x) if abs(n_.x)<.7 else (22+(q.y-SW),20+q.z-HEAD)
    elif deep and abs(n_.z)<.3:t=(92+(q.y+149)*.64+(q.x*.7 if abs(n_.y)>abs(n_.x) else 0),4+(HEAD-q.z if c.z>18 else q.z)) # walls of the slots, recess and keyholes
    elif (n_.z>.62 or deep) and c.z>18:t=(q.y+150,265-q.x)
    elif (n_.z<-.62 or deep) and c.z<=18:t=(q.y+150,66+q.x)
    elif abs(n_.x)>=abs(n_.y):t=(q.y+150,(190 if n_.x>0 else 146)+q.z)
    else:t=((40 if n_.y<0 else 120)+q.x,102+q.z)
    uv[i+k]=(t[0]/ATLAS,t[1]/ATLAS) if m[j]==Q else ((q.x+q.y)/GRAIN[X],q.z/GRAIN[X])
  i+=len(ids)
def loop_at(x,y,w,h,r):return [(x+a,y+b) for a,b in loop(w,h,r,[4,2][min(lod,1)])]
