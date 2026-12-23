"""Moulded milk crate. Millimetres, standing on z 0. A 300 cube with the rib pattern of the old picture; ribs, collar and floor grid follow the photos."""
FACE,IN=142.,139. # outside of the thin wall, inside of it
G=86.;X5=(-150,-86,-43,0,43,86,150);Z6=(0,30,67,135,212,266)
def ribs():
 "(name, from, to, width, height, last level): the pattern of one side, x from its middle, z from the floor."
 q=[('v0',(-G,0),(-G,292),4.6,6.9,2),('v1',(G,0),(G,292),4.6,6.9,2)]
 q+=[(f'h{z}',(-144,z),(144,z),4.2,6.6,2) for z in Z6[1:]]
 q+=[('x0',(-G,67),(G,212),4.,6.2,2),('x1',(-G,212),(G,67),4.,5.9,2)]
 for i,s in enumerate((-1,1)):q+=[(f's{i}a',(s*146,67),(s*G,212),3.6,6.2,2),(f's{i}b',(s*146,212),(s*G,67),3.6,5.9,2)]
 q+=[(f'f{x}',(x,0),(x,67),3.6,6.4,1) for x in(-43,0,43)]
 for i in range(6):
  a,b=(X5[i],X5[i+1])[::1 if i%2 else -1];a,b=[max(-146,min(146,t)) for t in(a,b)]
  q+=[(f'm{i}',(a,67),(b,30),3.2,5.7,1),(f'n{i}',(b,30),(a,1),3.2,5.5,1)]
 return q
def bar(name,f,a,b,w,h,z0,soft):
 "Straight rib with drafted sides standing on a face; its ends sink into other ribs."
 a,b=A(*a),A(*b);t=unit(b-a);n=A(-t[1],t[0]);w/=2;L=float(np.linalg.norm(b-a))
 s=[(-w-.5,-.5),(-w,h-.9),(-w+.9,h),(w-.9,h),(w,h-.9),(w+.5,-.5)] if soft else [(-w-.5,-.5),(-w,h),(w,h),(w+.5,-.5)];F6=[(-w-.5,-.5),(-w,h-.9),(-w+.9,h),(w-.9,h),(w,h-.9),(w+.5,-.5)]
 e=lambda q:np.concatenate([[0],np.hypot(*np.diff(np.array(q),axis=0).T).cumsum()]);full=e(F6);v=full if soft else np.array([0,(full[1]+full[2])/2,(full[3]+full[4])/2,full[5]])
 pts=[];uv=[]
 for k,p in((0,a),(L,b)):
  for (o,z),y in zip(s,v):c=p+n*o;pts.append(f(c[0],c[1],z0+z));uv.append((k,y))
 m=len(s);key=island(name,L,full[-1],'plastic','u',1.,M0);add(pts,[(i,i+1,m+i+1,m+i) for i in range(m-1)],uv,key)
HOLE=[(-82,217),(82,217),(82,232),(50,260),(-50,260),(-82,232)]
def side(k):
 f=Fr((0,0,0),*(((1,0,0),(0,0,1)),((0,1,0),(0,0,1)),((-1,0,0),(0,0,1)),((0,-1,0),(0,0,1)))[k]);far=lod==3;fc=147.5 if far else FACE
 H=[A(*p) for p in HOLE] if lod>1 else list(rounded(HOLE,[5,5,8,8,8,8],3 if lod==0 else 1)[:-1]);H=np.array(H);nx=np.roll(H,-1,0);pv=np.roll(H,1,0);e=lambda q:q/np.linalg.norm(q,axis=1,keepdims=True);t1,t2=e(H-pv),e(nx-H);no=lambda t:np.stack([t[:,1],-t[:,0]],1);m=no(t1)+no(t2);m/=(m*m).sum(1,keepdims=True)/2;grow=lambda d:H+m*d
 rect=lambda x,z0,z1:np.array([(-x,z0),(x,z0),(x,z1),(-x,z1)],float)
 for nm,x,z0,z1,c,fa in(('out',148. if far else 143.,1.,293.,fc,f.z),('in',IN,3.,293.,IN,-f.z)):
  with part(f'wall{k}{nm}',3,share='wall'+nm,face=fa):
   R=rect(x,z0,z1);g=grow(.8 if far and nm=='out' else 0 if nm=='in' else 2.);full=rect(143. if nm=='out' else IN,z0,z1)
   poly('p','plastic',f(R[:,0],R[:,1],c),full,[(f(g[:,0],g[:,1],c),g)])
 with part(f'wall{k}hole',3,share='hole',face=f.z):
  if far:prof=[(0,IN),(.8,fc)]
  elif lod==2:prof=[(0,IN),(0,148.4),(3.6,148.4),(3.8,141.5)]
  else:prof=[(0,IN),(0,147.5),(.9,148.4),(3.,148.4),(3.6,147.8),(3.8,141.5)] if lod==0 else [(0,IN),(.2,148.2),(3.4,148.2),(3.8,141.5)]
  P=[];uv=[];n=len(H);d=np.concatenate([[0],np.linalg.norm(nx-H,axis=1).cumsum()]);d=d/d[-1]*470;v=np.concatenate([[0],np.hypot(*np.diff(np.array(prof),axis=0).T).cumsum()]);v=v/v[-1]*(21. if not far else 9.)
  for (o,c),y in zip(prof,v):
   g=grow(o);P+=list(f(np.append(g[:,0],g[0,0]),np.append(g[:,1],g[0,1]),c));uv+=[(a,y) for a in d]
  w=n+1;key=island('lining',470.,21.,'plastic','u',1.,M0);add(P,[(i*w+j,i*w+j+1,i*w+w+j+1,i*w+w+j) for i in range(len(prof)-1) for j in range(n)],uv,key)
 for nm,a,b,w,h,up in ribs():
  with part(f'wall{k}{nm}',up,share='rib'+nm,face=f.z):bar('b',f,a,b,w,h,FACE,lod==0)
def post(k):
 "Corner post between foot and rim, its outer edge rounded."
 a=k*90;f=W.at(0,0,0,a);r=3.
 with part(f'post{k}',2,share='post',face=f.x-f.y):
  c=[(141.5,149.3),(149.3-r,149.3),(149.3-r+r*.707,149.3-r+r*.707),(149.3,149.3-r),(149.3,141.5)] if lod<2 else [(141.5,149.3),(149.3,149.3),(149.3,141.5)]
  v=[0,4.8,7.2,9.5,14.4] if lod<2 else [0,7.2,14.4];P=[];uv=[]
  for z in(3.,293.):
   for (x,y),q in zip(c,v):P.append(f(x,-y,z));uv.append((z-3,q))
  m=len(c);key=island('p',290,14.4,'plastic','u',1.,M0);add(P,[(i,i+1,m+i+1,m+i) for i in range(m-1)],uv,key)
def hoop(nm,k,z,h,o):
 "One side of the rim or foot frame, mitred into its neighbours, corners cut round."
 f=W.at(0,0,z,k*90);i=IN-.3;b=1.
 q=[(i,0,0),(i,h,0),(o-b,h,1),(o,h-b,1),(o,b,1),(o-b,0,1),(i,0,0)];full=np.concatenate([[0],np.hypot(*np.diff(np.array(q)[:,:2],axis=0).T).cumsum()])
 if lod==0:v=full
 else:q=[(i,0,0),(i,h,0),(o,h,1),(o,0,1),(i,0,0)];v=np.array([0,full[1],(full[2]+full[3])/2,(full[4]+full[5])/2,full[6]])
 if lod==3 and nm=='rim':q,v=q[:4],v[:4]
 with part(f'{nm}{k}',3,share=nm,face=-f.y+(0,0,3 if nm=='rim' else -3)):
  P=[];uv=[]
  for (d,c,e),y in zip(q,v):
   e*=3.2;X=[(-d+.3*e,-d+.3*e),(-d+e,-d),(d-e,-d),(d-.3*e,-d+.3*e)] if lod<2 else [(-d,-d),(d,-d)]
   P+=[f(a,g,c) for a,g in X];uv+=[(a+151,y) for a,_ in X]
  w=len(P)//len(q);key=island('s',302,full[-1],'plastic','u',1.,M0);add(P,[(a*w+j,a*w+j+1,a*w+w+j+1,a*w+w+j) for a in range(len(q)-1) for j in range(w-1)],uv,key)
def model():
 for nm,z,h,o in(('rim',291.,9.,150.),('foot',0.,5.,149.5)):
  for k in range(4):hoop(nm,k,z,h,o)
 for k in range(4):side(k);post(k)
 for i in range(1,8):
  c=-IN+i*2*IN/8
  for d,(f,h) in enumerate(((Fr((0,0,0)),8.6),(Fr((0,0,0),(0,1,0),(-1,0,0)),8.))):
   with part(f'grid{d}{i}',3,share=f'grid{d}',face=(0,0,1) if lod==3 else None):
    w=3.3;t=[(-w-.3,0),(-w,h-.8),(-w+.8,h),(w-.8,h),(w,h-.8),(w+.3,0),(-w-.3,0)] if lod==0 else [(-w-.3,0),(-w,h),(w,h),(w+.3,0),(-w-.3,0)] if lod<3 else [(-w,h),(w,h),(-w,h)]
    full=[0,7.8,8.9,14,15.1,23,30.2];v=full if lod==0 else [0,8.3,14.6,23,30.2] if lod<3 else [8.3,14.6,14.6];P=[];uv=[]
    for x in(-IN-1,IN+1):
     for (o,z),y in zip(t,v):P.append(f(x,c+o,4.2+.3*d+z));uv.append((x+IN+1,y))
    m=len(t);key=island('g',2*IN+2,30.2,'plastic','u',1.,M0)
    if lod<3:add(P,[(j,j+1,m+j+1,m+j) for j in range(m-1)],uv,key)
    else:add(P,[(0,1,m+1,m)],uv,key)
  if lod==3:
   with part(f'gridb{i}',3,share='grid0',face=(0,0,-1)):
    key=island('g',2*IN+2,30.2,'plastic','u',1.,M0);add([(-140,c-3.3,12.3),(140,c-3.3,12.3),(140,c+3.3,12.3),(-140,c+3.3,12.3)],[(0,1,2,3)],[(0,23),(280,23),(280,30),(0,30)],key)
   with part(f'gridc{i}',3,share='grid1',face=(0,0,-1)):
    key=island('g',2*IN+2,30.2,'plastic','u',1.,M0);add([(c-3.3,-140,12.),(c+3.3,-140,12.),(c+3.3,140,12.),(c-3.3,140,12.)],[(0,1,2,3)],[(0,30),(0,23),(280,23),(280,30)],key)
