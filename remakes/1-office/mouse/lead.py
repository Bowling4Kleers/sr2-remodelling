"""PS/2 plug (real millimetres, built at the PC's 1.46 scale) and a loose lead for display. The plug points along -Y, up is +Z."""
BODY=[(0,6.35),(.35,6.7),(1.2,6.8),(9,6.85),(16,6.55),(23,5.75),(29,4.85),(34,4.2)]   # distance from the collar face, radius
RIBS=[(34.4,4.35),(35.2,4.35),(35.4,3.75),(36.2,3.75),(36.4,4.1),(37.2,4.1),(37.4,3.5),(38.2,3.5),(38.4,3.8),(39.2,3.8),(39.5,2.4),(40.5,1.55)]
PLUGEND=40.
PT=(44.,66.)  # texture of the plug: width and height in real millimetres
def plug():
 if lod==3:
  n=8;pr=[(0,6.8),(16,6.6),(33,4.6),(40,2.6)];rows=[np.array([(r*cos(-2*pi*i/n),y,r*sin(-2*pi*i/n)) for i in range(n)]) for y,r in pr];cap=lambda c:np.stack([(8+c[:,0])/PT[0],(PT[1]-8+c[:,2])/PT[1]],-1);tubes(rows,'Plug',.5,.5,43,(True,True),cap,PT,True);an=-2*pi*np.arange(6)/6;tubes([np.stack([4.8*np.cos(an),np.full(6,y),4.8*np.sin(an)],-1) for y in(-7.2,0)],'Metal',.5,.5,30,(True,False),lambda c:np.stack([(45+c[:,0])/BIT,(30+c[:,2])/BIT],-1))
  return
 n=[22,14,10][lod];an=-2*pi*np.arange(n)/n
 ys=np.array([p[0] for p in BODY]);rs=np.array([p[1] for p in BODY]);R_=q.spline(ys[2:],rs[2:])
 Y=[0,.35,1.2,5.8,6.9,8.6,11.5,14.5,17.5,20.4,22.1,23.2,28.5,34] if hi else [0,1.2,8,16,23,34] if lod<2 else [0,1.2,16,34]
 rad=lambda y:R_(np.array(max(y,1.2)))*1. if y>=1.2 else np.interp(y,ys[:3],rs[:3])
 def dent(y,a):
  # shallow oval finger recess above and below, as on the photographed plug
  s=np.sin(a);d=np.abs(np.arctan2(np.cos(a),np.abs(s)))*6.6;e=np.hypot((y-14.5)/8.2,d/4.3);return .5*np.clip((1.06-e)/.13,0,1)*(1 if hi else 0)
 rows=[]
 for y in Y:
  r=float(rad(y));rr=r-dent(y,an);rows.append(np.stack([rr*np.cos(an),np.full(n,y),rr*np.sin(an)],-1))
 for y,r in RIBS if hi else [(34.4,4.35),(35.4,3.75),(36.4,4.1),(37.4,3.5),(38.4,3.8),(39.5,2.4),(40.5,1.55)] if lod<2 else [(35,4.3),(39.3,3.6),(40.4,1.7)]:rows.append(np.stack([r*np.cos(an),np.full(n,y),r*np.sin(an)],-1))
 tubes(rows,'Plug',.5,.5,43,(False,True),lambda c:np.stack([(8+c[:,0])/PT[0],(PT[1]-8+c[:,2])/PT[1]],-1),PT,True)
 face_=lambda c:np.stack([(8+np.asarray(c)[:,0])/PT[0],(PT[1]-8+np.asarray(c)[:,2])/PT[1]],-1)
 # steel shell with three key grooves, open at the front; insert and pins inside
 m=[36,24,12][lod];L=7.2
 def ring(ro,y,k=1.):
  t=-2*pi*np.arange(m)/m;g=np.zeros(m)
  if mid:
   for c in(90,215,325):
    d=np.degrees(np.abs((t-radians(c)+pi)%(2*pi)-pi));g=np.maximum(g,np.clip((11.5-d)/4.5,0,1))
  r=ro-.72*g*k;return np.stack([r*np.cos(t),np.full(m,y),r*np.sin(t)],-1)
 # collar face
 a=rows[0][:,[0,2]];
 v,f=fill([a if signed(a)>0 else a[::-1]]+([circ(4.75,m,0)[:,:2]] if mid else []),0);P=np.c_[v[:,0],np.zeros(len(v)),v[:,1]];f=np.array([t if np.cross(P[t[1]]-P[t[0]],P[t[2]]-P[t[0]])[1]<0 else t[::-1] for t in f]);G.add(P,f,face_(P),'Plug',np.tile([0,-1.,0],(len(P),1)))
 if mid:
  pr=[(4.75,.4,0),(4.75,-.6,1),(4.75,-L+.15,1),(4.68,-L,1),(4.5,-L,1),(4.42,-L+.15,1),(4.42,-1.7,1)] if hi else [(4.75,.4,0),(4.75,-L,1),(4.42,-L,1),(4.42,-1.7,1)]
  tubes([ring(r,y,k) for r,y,k in pr][::-1],'Metal',.5,.5,30)
  # black insert, its key, and six pins
  c=ring(4.42,-1.7);p=c[:,[0,2]];v,f=fill([p if signed(p)>0 else p[::-1]],0);P=np.c_[v[:,0],np.full(len(v),-1.7),v[:,1]];f=np.array([t if np.cross(P[t[1]]-P[t[0]],P[t[2]]-P[t[0]])[1]<0 else t[::-1] for t in f]);G.add(P,f,np.zeros((len(P),2)),'Ink',np.tile([0,-1.,0],(len(P),1)))
  if hi:
   k=np.array([(x,y,z) for y in(-1.7,-6.2) for x,z in((-.55,.35),(.55,.35),(.55,2.15),(-.55,2.15))])
   for t in((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)):P=k[list(t)];P=P if np.cross(P[1]-P[0],P[2]-P[0])@(P.mean(0)-k.mean(0))>0 else P[::-1];G_face(P,np.zeros((4,2)),'Ink')
  for x,z in((-1.95,1.8),(1.95,1.8),(-2.5,-.25),(2.5,-.25),(-.97,-2.2),(.97,-2.2)):
   e=[6,4,3][lod];pr=[(.45,-1.6),(.45,-6.0),(.22,-6.35)] if hi else [(.42,-1.6),(.3,-6.3)];rw=[np.array([(x+r*cos(-2*pi*i/e),y,z+r*sin(-2*pi*i/e)) for i in range(e)]) for r,y in pr][::-1]
   tubes(rw,'Metal',34,1,2.8,(True,False),lambda c,x=x,z=z:np.stack([(36+c[:,0]-x)/BIT,(12+c[:,2]-z)/BIT],-1))
 else:
  tubes([ring(4.75,-L),ring(4.75,0.)],'Metal',.5,.5,30);c=ring(4.75,-L);G_face(c[::-1] if np.cross(c[1]-c[0],c[2]-c[0])[1]>0 else c,np.zeros((m,2)),'Ink')
PATH=[(0,52.4,10.4),(0,60,10.0),(1,76,5.0),(4,96,2.2),(18,140,2.2),(58,172,2.2),(106,158,2.2),(122,112,2.2),(104,72,3.4),(92,52,7.6),(90,40,9.6),(90,28,9.9)]
def route(step):
 p=np.array(PATH,float);p=np.r_[[2*p[0]-p[1]],p,[2*p[-1]-p[-2]]];o=[]
 for i in range(1,len(p)-2):
  a,b,c,d=p[i-1:i+3];t0=0;kn=lambda u,w:np.linalg.norm(w-u)**.5+1e-6;t1=kn(a,b);t2=t1+kn(b,c);t3=t2+kn(c,d);t=np.linspace(t1,t2,40)[:-1,None]
  A1=(t1-t)/t1*a+t/t1*b;A2=(t2-t)/(t2-t1)*b+(t-t1)/(t2-t1)*c;A3=(t3-t)/(t3-t2)*c+(t-t2)/(t3-t2)*d;B1=(t2-t)/t2*A1+t/t2*A2;B2=(t3-t)/(t3-t1)*A2+(t-t1)/(t3-t1)*A3;o.append((t2-t)/(t2-t1)*B1+(t-t1)/(t2-t1)*B2)
 o=np.concatenate(o+[p[-2][None]]);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(o,axis=0),axis=1))];n=max(6,int(s[-1]/step));g=np.linspace(0,s[-1],n+1);P=np.stack([np.interp(g,s,o[:,i]) for i in range(3)],-1);P[:,2]=np.maximum(P[:,2],2.22);return P,g
def lead():
 P,s=route([7,12,20,40][lod]);n=[10,7,5,4][lod];r=CORD/2;T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];rows=[];U=[];N=[]
 for p,t,d in zip(P,T,s):
  a=np.cross([0,0,1.],t);a/=np.linalg.norm(a);b=np.cross(t,a);an=2*pi*np.arange(n+1)/n;rows.append(p+r*(np.cos(an)[:,None]*a+np.sin(an)[:,None]*b));N.append(np.cos(an)[:,None]*a+np.sin(an)[:,None]*b);U.append(np.stack([np.arange(n+1)/n,np.full(n+1,d/(CORD*pi*8))],-1))
 k=n+1;G.add(np.concatenate(rows),[(j*k+i,j*k+i+1,(j+1)*k+i+1,(j+1)*k+i) for j in range(len(P)-1) for i in range(n)],np.concatenate(U),'Cord',np.concatenate(N))
 if hi:
  e=P[-1]/1000;yaw=math.atan2(-T[-1][0],T[-1][1])+pi if T[-1][1]<0 else 0;(D/'game').mkdir(exist_ok=True)
  # the plug's lead end (y = PLUGEND real mm) meets the end of the lead
  w=yaw;back=np.array([-sin(w),cos(w),0]);(D/'game/lead.json').write_text(json.dumps(dict(p=(e-back*PLUGEND*.00146).tolist(),yaw=w,lead_diameter=CORD/1000,length=float(s[-1]/1000))))
