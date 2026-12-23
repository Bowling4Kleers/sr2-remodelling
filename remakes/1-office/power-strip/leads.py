"""The three cords of one desk, seated in the monitor, the PC and the cubicle outlet. Units are real millimetres of the parts."""
import cords as K_
J='Cord';Z='Plate';I='Indigo'
def place(p,yaw,build,*a):
 """Model a fitting at the origin, so its surface grain is its own, then set it in the room."""
 n=len(v);nf=len(f);nu=len(uv);build(*a)
 if build is outlet:
  # both plates of a pair have their own half of the atlas, laid flat over the front
  i=nu
  for k_,(ids,name) in enumerate(zip(f[nf:],m[nf:])):
   if name==Z:
    c_=[v[e] for e in ids];n_=(c_[1]-c_[0]).cross(c_[2]-c_[0]);side=abs(n_.y)<.5*n_.length
    for j,e in enumerate(ids):
     x,y,z=v[e];d=abs(y) if side else 0
     if side and abs(n_.x)>abs(n_.z):x-=(d if x>0 else -d)
     elif side:z-=(d if z>0 else -d)
     uv[i+j]=((37.5+75*a[0]+x)/150,.5+z/125)
    e_=[v[q] for q in ids]
    if side and max(q.y for q in e_)>-4.9 and all(abs(q.x)<9.5 and abs(q.z)<29 for q in e_):m[nf+k_]=X # inside the contact slots
   i+=len(ids)
 T_=M.Translation(V(p)/.00146)@M.Rotation(radians(yaw),4,'Z')
 for i in range(n,len(v)):v[i]=T_@v[i]
def seat(p,turn_,build,*a):
 """Like place, with a full rotation."""
 n=len(v);build(*a);T_=M.Translation(V(p)/.00146)@turn_
 for i in range(n,len(v)):v[i]=T_@v[i]
def loft(mat,rows,n=None,caps=True):
 """rows: y, width, height, corner radius, z offset."""
 rings([[(x,y,z+o) for x,z in loop(w,h,r,n or max(1,arc))] for y,w,h,r,o in [(*r,0)[:5] for r in rows]],mat,caps)
import numpy as np
def collar():
 """Segmented sleeve where the strip's own cord leaves the housing."""
 k=[14,8,6][min(lod,2)];r=4.15;prof=[(-3,r+.05),(-2.4,r+.9)] if mid else [(-2,r+.6)]
 if mid:
  for i in range(4):a=i*4.;g=r+1.1+.35*i;prof+=[(a-1.2,g),(a+1.1,g),(a+1.35,g-1.),(a+2.5,g-1.),(a+2.75,g)]
 lathe(P,(0,0,0),prof+([(15,r+2.5)] if mid else [])+[(13 if not mid else 16,r+2.6)],k,'F')
MOLD=np.load(D/'art/plugs_low.npz')
def molded(name):
 """A plug sculpted in plugs.py, at this level of detail, on its own texture sheet."""
 k=f'{name}{lod}_';ids=[point(q) for q in MOLD[k+'v'].tolist()]
 for t,c in zip(MOLD[k+'t'].tolist(),MOLD[k+'uv'].tolist()):face([ids[i] for i in t],'Plug',[tuple(q) for q in c])
def blade(s):
 """NEMA 5-15 blade: 6.35 x 1.52 mm, 16.5 mm long, bevelled tip, 3.2 mm hole."""
 x0,z0,y0,y1,h=s*6.35,4,-41.4,-58.5,3.175
 if 1:front('Nickel',(x0,(y0+y1)/2,z0),(1.52,y0-y1,2*h));return # its hole and bevel are always inside an outlet
 ho=-53.7;k=12;r=1.6;ring=lambda x,tip,g:[(x0+x,y,z) for y,z in (edge(2*pi*i/k,tip,g) for i in range(k))]
 def edge(a,tip,g):
  c,q=cos(a),sin(a);t=min(((y0-ho)/c if c>0 else (y1+tip-ho)/c) if abs(c)>1e-6 else 1e9,(h-g)/abs(q) if abs(q)>1e-6 else 1e9);return ho+c*t,z0+q*t
 hole=lambda x:[(x0+x,ho+r*cos(2*pi*i/k),z0+r*sin(2*pi*i/k)) for i in range(k)]
 nf,nu=len(f),len(uv);rings([q[::-1] for q in (ring(-.76,1.3,.15),hole(-.76),hole(.76),ring(.76,1.3,.15),ring(.42,0,0),ring(-.42,0,0))],'Nickel',False,True)
 for i,e in enumerate(e for q in f[nf:] for e in q):x,y,z=v[e];uv[nu+i]=((y+x)/30.,(z+x)/30.)
def mains(name):
 """NEMA 5-15 plug: molded body, two flat blades and the longer round earth pin."""
 molded(name)
 if mid:
  for s in (-1,1):blade(s)
  lathe('Nickel',(0,-41.2,-7.9),[(0,2.37),(18.6,2.37),(20.2,2.05),(21.3,1.35),(21.8,.5)] if hi else [(0,2.37),(18.8,2.37),(21.6,.9)],[12,6][lod],'F')
def kettle(name):molded(name)
POST=12.495 # half of the 24.99 mm between the lock posts of every DE-15 socket
def vga():
 """Molded DE-15 plug with thumb screws beside its waist. The steel shell slides over the socket."""
 molded('vga')
 if mid:
  w,h=17.6,8.8;tr=lambda k,y:[(a*(1+.16*c/h),y,c) for a,c in loop(w-k,h-k,2,2)]
  rings([tr(0,-46),tr(0,-49.6),tr(.8,-49.6),tr(.8,-46)],'Nickel',False)
  if hi:
   front(X,(0,-47.1,0),(15.6,1.4,7.4),2,.2)
  for s in (-1,1):lathe('Nickel',(s*POST,-46.2,0),[(0,1.5),(1.8,1.5),(2.4,1.1)],[12,7][lod],'F')
def outlet(which):
 """Single gang wall plate with a rectangular duplex receptacle, two slotted oval screws. Sized from the original painted plate."""
 w,h=68.2,112
 fr=[('R',0,0,34.2,68,2.2)];ins=loop(33.4,67.2,2,min(3,arc))
 if lod==1:ins=[q for p,o in zip(ins,ins[1:]+ins[:1]) for q in ([p]+([(p[0],0)] if abs(p[1]-o[1])>30 else []))] # one corner halfway down each long side, so no corner carries the whole cut-out
 pl=loop(w,h,2.6,min(4,max(1,arc)));b=2.2 if mid else 0
 rows=[(0,0),(-2.4,0),(-4.4,b)] if mid else [(0,0),(-4.4,1)]
 rr=[[(x*(1-2*k/w),y,z*(1-2*k/h)) for x,z in pl] for y,k in rows]
 rings(rr,Z,False);face([point(p) for p in rr[0]][::-1],Z) # its back lies on the wall
 out=[(x*(1-2*rows[-1][1]/w),z*(1-2*rows[-1][1]/h)) for x,z in pl]
 socks=[(0,19.05),(0,-19.05)]
 if mid:
  slots=[]
  for x,c in socks:slots+=[('P',rect_(-6.35,c+4,2.2,8.3),.25),('P',rect_(6.35,c+4,2.,6.8),.25),('P',dee(0,c-7.9,2.5),.25)]
  sheet(Z,-4.4,('P',out,0),[('P',loop(34.2,68,2.4,min(3,arc)),.3)],1.6,.3,{0:(1.4,[],X,1)})
  sheet(Z,-5.4,('P',ins,.5),slots,2.6,.5,{i:(7,[],X,1) for i in range(6)})
  for z in (-1,1):
   # oval head painted with the plate and nearly flush with it, one clean slot down to bare steel (photo ward-socket0)
   n=[16,8][lod];a=radians((82,-64,97,71)[which*2+(z>0)]);c_,s_=cos(a),sin(a);turn_=lambda P_:[(x*c_-y*s_,z*48.4+x*s_+y*c_) for x,y in P_]
   lathe(Z,(0,0,z*48.4),[(4.3,3.5),(4.62,3.4),(4.85,2.9)],n,'F',caps=False)
   top=[(2.9*cos(2*pi*i/n),2.9*sin(2*pi*i/n)) for i in range(n)]
   sheet(Z,-4.85,('P',turn_(top),0),[('P',turn_([(-2.6,-.4),(2.6,-.4),(2.6,.4),(-2.6,.4)]),0)] if hi else [],.1,0,{0:(.8,[],T,1)} if hi else {})
 else:
  face([point((x,-4.4,z)) for x,z in out],Z);front(Z,(0,-4.6,0),(33.4,1.4,67.2))
def rect_(x,z,w,h):return [(x-w/2,z-h/2),(x+w/2,z-h/2),(x+w/2,z+h/2),(x-w/2,z+h/2)]
def dee(x,z,r):
 n=[12,6][min(lod,1)];return [(x-r,z-r*.75),(x+r,z-r*.75)]+[(x+r*cos(pi*i/n),z+.2+r*sin(pi*i/n)) for i in range(n+1)]
def cord(b,k,row):
 """Tube along the settled route. Its texture follows the length, one strip after another."""
 r=K_.R[b][k]['r'];thin=K_.tall(k)<1;n=([5,4,3,3] if thin else [next(q for q in(6,7,8,9,10) if r*(1-cos(pi/q))<.00046),5,4,3])[lod];p,s,t,A,B,keep,marks=K_.thin(K_.R[b][k]['points'],([.0013,.0038,.0094,.030] if thin else [.0010,.003,.0077,.022])[lod],([28,46,75,130] if thin else [18,44,70,120])[lod])
 if hi:keep=sorted({*keep,2,6,len(p)-7,len(p)-3}) # true to the route where the jacket leaves its plugs
 if thin:p=p.copy();p[-1]+=t[-1]*.0032 # the thin cords run on inside the neck of their PS/2 plug
 ring=[[point((p[i]+r*(A[i]*cos(2*pi*j/n)+B[i]*sin(2*pi*j/n)))/.00146) for j in range(n)] for i in keep]
 for a,c,i0,i1 in zip(ring,ring[1:],keep,keep[1:]):
  q_=sum(1 for m_ in marks if m_<=i0);s0=s[marks[q_-1]] if q_ else 0
  U=[(s[i]-s0)/K_.RUN for i in (i0,i1)];U=[(8+u*(K_.TW-48))/K_.TW for u in U];top=(row+q_*K_.tall(k))*K_.PITCH+4
  W=lambda j:1-(top+K_.use(k)*j/n)/K_.TH
  for j in range(n):face((a[j],a[(j+1)%n],c[(j+1)%n],c[j]),J+b,[(U[0],W(j)),(U[0],W(j+1)),(U[1],W(j+1)),(U[1],W(j))])
PS2=np.load(D/'art/ps2.npz')
def ps2(which):
 """The mouse's own PS/2 plug (Mouse/R1), one detail level lower because it sits behind the PC. Green for the mouse, violet for the keyboard."""
 k=f'{lod}_';ids=[point(q) for q in PS2[k+'v'].tolist()]
 for t,c,g in zip(PS2[k+'t'].tolist(),PS2[k+'uv'].tolist(),PS2[k+'m'].tolist()):
  if g==0:face([ids[i] for i in t],'Ps2',[(x/2+.5*which,y) for x,y in c])
  else:
   p=[v[ids[i]] for i in t];n=(p[1]-p[0]).cross(p[2]-p[0]);j=max(range(3),key=lambda e:abs(n[e]));e=[(1,2),(0,2),(0,1)][j] # laid on from the side each face looks at, so the metal grain is not pulled
   face([ids[i] for i in t],'Nickel' if g==1 else X,[(q[e[0]]/30.,q[e[1]]/30.) for q in p])
def Leads(b):
 global J_
 J_=P;q=K_.R[b];fr=q['frames'];rows,_=K_.strips(b)
 for k in K_.kinds(b):part(k);cord(b,k,rows[k])
 end=lambda k,i:np_(q[k]['points'][i]);o=fr['outlet'];mo=fr['monitor'];pc=fr['pc']
 if 'strip' in fr:part('Wall plates');place(np_(o['p']),o['yaw'],outlet,0) # the cubicle desk set (System/R1) has its own sockets, only the guard desk brings its plate
 part('Ferrite')
 if mid:
  # moulded suppressor core close behind the monitor: barrel with rolled ends, two grooves round the neck at each end (photo crt-m780-17)
  _,_,c,d=K_.core(b);n=len(v);u0=len(uv)
  half=[(0,8.1),(14.4,8.1),(15.9,7.2),(16.3,5.3),(18.6,5.2),(18.6,4.),(19.8,4.),(19.8,5.),(21.8,4.9),(21.8,3.9),(23.,3.9),(23.,4.7),(25.4,4.5),(25.6,3.2)] if hi else [(0,8.1),(14.4,8.1),(16.3,5.4),(25.4,4.5),(25.6,3.2)]
  lathe(P,(0,0,0),[(-a,r) for a,r in half[:0:-1]]+half[1:],[12,8][lod],caps=False)
  uv[u0:]=[(x*2.1,y*2.1) for x,y in uv[u0:]] # the same fine grain as the jacket it is moulded on
  T_=M.Translation(V(c.tolist())/.00146)@V(d.tolist()).to_track_quat('Z','Y').to_matrix().to_4x4()
  for i in range(n,len(v)):v[i]=T_@v[i]
 part('Mains plugs')
 if True:
  if 'strip' in fr:
   down=M.Rotation(radians(fr['strip']['yaw']),4,'Z')@M.Rotation(radians(90),4,'X')
   seat(end('monitor_power',-1),down,mains,'taper');seat(end('pc_power',-1),down,mains,'dome');place(end('strip',-1),o['yaw']+180,mains,'taper')
  else:place(end('monitor_power',-1),o['yaw']+180,mains,'taper');place(end('pc_power',-1),o['yaw']+180,mains,'dome')
  part('PC connectors');place(end('pc_power',0),pc['yaw'],kettle,'c13b');place(end('video',-1),pc['yaw'],vga)
  if 'mouse' in q:
   from math import sin as s_,cos as c_;a=radians(pc['yaw']);at_=lambda x:V((pc['p'][0]+x*c_(a)-.27*s_(a),pc['p'][1]+x*s_(a)+.27*c_(a),.463))
   part('PS/2 plugs');place(at_(.085),pc['yaw'],ps2,1);place(at_(.057),pc['yaw'],ps2,0)
  part('Monitor connector');n=len(v);kettle('c13w');T_=M.Translation(end('monitor_power',0)/.00146)@M.Rotation(radians(mo['yaw']),4,'Z')@M.Rotation(radians(-5),4,'X')
  for i in range(n,len(v)):v[i]=T_@v[i]
 if 'strip' in fr:
  st=fr['strip'];part('Power strip');place(np_(st['p']),st['yaw'],housing)
  if near:place(end('strip',0),st['yaw']+180,collar)
def np_(p):return V([float(x) for x in p])
