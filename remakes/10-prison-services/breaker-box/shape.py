"""Small rusty load center: rear box, overlapping cover, pressed frame, pan door. Millimetres, front toward -y, wall at y 95. Outer sizes are the old model's."""
def rim(w,h,R,i,n=8):
 "Rounded outline moved inward by i; every one has the same number of points."
 return ring(w-2*i,h-2*i,max(R-i,.5),n)
def shell(name,kind,cx,cz,w,h,R,rows,front=1.,back=1.,face=None):
 "Upright box from rounded outlines: rows are (inset, y) from front to rear; caps get their own flat texture."
 P=np.array([np.stack([cx+q[:,0],q[:,0]*0+y,cz+q[:,1]],1) for i,y in rows for q in[rim(w,h,R,i)]])
 r,c=sheet(name+'_s',kind,P,grain='u',tol=.8,even=True)
 for nm,k,d in(('f',0,front),('b',-1,back)):
  if d:q=P[k][c[:-1]];uv=np.stack([q[:,0]-cx,q[:,2]-cz],1);poly(name+'_'+nm,kind,q,uv,dens=d)
def bend(r,y,n=5):
 "Quarter round from the front face into the side."
 return [(r-r*sin(a),y+r-r*cos(a)) for a in np.linspace(0,pi/2,n)]
def model():
 with part('body'):shell('body','rust',1.5,209.5,255,395,3.,[(4,2.)]+[(0,2.)]+[(0,93.5),(1.5,95)],0,.35)
 with part('cover'):shell('cover','rust',0,224.5,282,449,4.,bend(6,-79)+[(0,8)]+([(1.8,8),(1.8,2)] if lod<2 else []),1.,.4)
 DX,DZ,DW,DH=0.,308.,193.,190.
 with part('frame',3,face=(0,-1,0)):
  rows=[(-16,-78.8),(-13,-81.6),(-12,-82.),(-4,-82.),(-3,-81.6),(-1.5,-78.8)]
  P=np.array([np.stack([DX+q[:,0],q[:,0]*0+y,DZ+q[:,1]],1) for i,y in rows for q in[rim(DW,DH,7,i)]]);sheet('ring','rust',P,tol=.8,flat=P[...,[0,2]])
 with part('door'):
  rows=[(0,-78.6 if lod==0 else -78),(0,-92.)]+[(3-3*cos(a),-92-3*sin(a)) for a in np.linspace(pi/8,pi/2,4)]+[(12,-95),(12.9,-93.8)];rows=[(i,y) for i,y in rows]
  if lod>1:rows=rows[:2]+[(3,-95.)]
  P=np.array([np.stack([DX+q[:,0],q[:,0]*0+y,DZ+q[:,1]],1) for i,y in rows for q in[rim(DW,DH,7,i)]])
  k=5 if lod<2 else 2;r,c=sheet('edge','door',P[:k+1],grain='u',tol=.8,least=(2,5),even=True);f2=lambda q:np.stack([q[:,0]-DX,q[:,2]-DZ],1)
  # front: flat border, pressed step and field share one flat picture
  key=island('face',DW,DH,'door','u',1.3,M0);R=[P[j][c] for j in range(k,len(P))];m=len(c);H=A(DW/2,DH/2);FL=[rim(DW,DH,7,{12:11.4,12.9:13.3}.get(rows[j][0],rows[j][0]))[c] for j in range(k,len(P))] # the steep step gets more room than seen from the front
  if len(R)>1:add(np.concatenate(R),[(a*m+b,a*m+b+1,a*m+m+b+1,a*m+m+b) for a in range(len(R)-1) for b in range(m-1)],np.concatenate(FL)+H,key)
  q=R[-1][:-1];add(q,[tuple(range(len(q)))],FL[-1][:-1]+H,key)
 for i,z in enumerate((250.,366.)):
  with part(f'hinge{i}',1,share='hinge'):w=1. if lod<2 else 1.7;turn('pin','rust',[(0,0),(3.*w,0),(3.6*w,.7),(3.6*w,25.3),(3.*w,26),(0,26)],Fr((-98.5,-85.5,z-13)),n=12)
 with part('latch',3):
  rows=[(0,-92.),(0,-96.),(1,-97.)] if lod==0 else [(0,-92.),(0,-97.)];P=np.array([np.stack([72+q[:,0],q[:,0]*0+y,308+q[:,1]],1) for i,y in rows for q in[rim(28,42,4,i,4)]]);r,c=sheet('e','latch',P,grain='u',dens=1.5,tol=.6);q=P[-1][c[:-1]];poly('f','latch',q,np.stack([q[:,0],q[:,2]],1),dens=2.)
 with part('slide',3):
  rows=[(0,-96.8),(.6,-100.4),(1.6,-101.)] if lod==0 else [(0,-96.8),(1,-101.)];P=np.array([np.stack([72+q[:,0],q[:,0]*0+y,303+q[:,1]],1) for i,y in rows for q in[rim(15,13,2,i,3)]]);r,c=sheet('e','latch',P,grain='u',dens=1.5,tol=.6);q=P[-1][c[:-1]];poly('f','latch',q,np.stack([q[:,0],q[:,2]],1),dens=2.)
 for i,(x,z) in enumerate(((-122.,430.),(122.,430.),(-122.,19.))): # the fourth is lost
  with part(f'screw{i}',3,share='screw'):turn('s','screw',[(6.2,-1),(6.2,.8),(5.2,2.6),(3.,3.7),(0,4.)] if lod==0 else [(6.2,-1),(5.2,2.8),(0,3.6)],Fr((x,-79,z),(1,0,0),(0,0,1)),n=16,dens=1.6)
