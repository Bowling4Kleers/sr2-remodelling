"""Visitor chair of the ward (SR2 ChairBlackA02/A05, object 1483). Millimetres, floor at z 0, front toward -y. The game mesh looks along +x; it is turned so x game = -y here.
One square tube runs round from the middle of the rear floor bar and back to it: floor loop, leaning front legs, seat rails, posts, top bar - all corner places are the game's.
Pads: game outlines, metal edge band, thirteen and fourteen channels from left to right; upholstery and cantilever follow the photographed Royal Metal chairs, the square tube the photographed Chromcraft type."""
exec(compile((K/'steel_file.py').read_text(encoding='utf8'),'steel_file.py','exec'))
M0='Body';PIECE=1700
nn=lambda *v:v[min(lod,len(v)-1)]
def pol(name,kind,P,q,holes=(),dens=1.):poly(name,kind,P,q,holes,mat=M0,dens=dens)
def flat(name,kind,fr,L,z=0,holes=(),dens=1.):q=np.asarray(L,float);pol(name,kind,fr(q[:,0],q[:,1],z),q,[(fr(np.asarray(h)[:,0],np.asarray(h)[:,1],z),np.asarray(h)) for h in holes],dens)
G=lambda x,y,a,b:np.exp(-(x/a)**2-(y/b)**2)
SP=426/13.;BP=330/14. # channel pitch
def outline(p,r,n):return rounded(p,r,n)
def far(L):return L[thin(L[:,None],(.01,1.1,4.4,6.)[lod])] # the same outline at every level, only with fewer points
def seat_line():return far(rounded([(228,-212),(195,212),(-195,212),(-228,-212)],[62,44,44,62],8)) # the game's cut corners stand for the round ones of the real pads
def back_line():return far(rounded([(147,0),(161,330),(-161,330),(-147,0)],[26,52,52,26],7))
B=Fr((0,271,581),(1,0,0),(0,.0405,1)) # back pad: a across, b up, c toward the sitter
SF=Fr((0,0,0),(1,0,0),(0,1,0))
def arc(P,r,m):
 "Path through corner points with round bends."
 P=[np.asarray(p,float) for p in P];o=[P[0]]
 for i in range(1,len(P)-1):
  a,b=unit(P[i-1]-P[i]),unit(P[i+1]-P[i]);q=np.arccos(np.clip(a@b,-1,1));d=r[i]/np.tan(q/2);c=P[i]+unit(a+b)*r[i]/np.sin(q/2);s,e=P[i]+a*d-c,P[i]+b*d-c;w=pi-q;k=max(1,int(np.ceil(m*w/(pi/2))))
  if m<1:o.append(P[i]);continue
  o+=[c+(s*np.sin(w*(1-t))+e*np.sin(w*t))/np.sin(w) for t in np.linspace(0,1,k+1)]
 return np.array(o+[P[-1]])
def transport(P,r0):
 "First direction of the section on the stretch that arrives at every point, carried round the bends without twist."
 t=[unit(b-a) for a,b in zip(P,P[1:])];x=unit(np.asarray(r0,float));r=[x,x]
 for a,b in zip(t,t[1:]):
  v=np.cross(a,b);s=np.linalg.norm(v)
  if s>1e-9:v=v/s;h=np.arctan2(s,a@b);x=x*np.cos(h)+np.cross(v,x)*np.sin(h)+v*(v@x)*(1-np.cos(h))
  r.append(x)
 return np.array(r)
TW=16.
def tubesec(*a): # square tube section that starts on a corner, so no needless line runs down a flat side
 q=ring(*a);return np.vstack([q[1:-1],q[1:2]])
def frame():
 c=[(143,243,12),(170.5,-242,12),(170.5,-184,395.5),(126.5,205,395.5),(126.5,280,478),(104,297.5,865)];L_=[(0,243,12)]+c+[(-x,y,z) for x,y,z in c[::-1]]+[(0,243,12)]
 r=[0,34,46,30,34,34,24];r=r+r[1:][::-1]+[0];P=arc(L_,r,6);R=transport(P,(0,0,1))
 sec=tubesec(TW,TW,1.5,1) if lod<2 else box(TW,TW)
 with part('frame',orient=False):along('t','chrome',sec,P,R,caps=False,tol=(.12,2.4,1.4,.9)[lod],least=(2,len(sec)))
 if lod<3: # butt joint of the tube, closed with a weld and ground
  with part('weld',2):along('w','weld',ring(TW+.9,TW+.9,3,1),[(-2.6,243,12),(-1.2,243,12),(1.2,243,12),(2.6,243,12)],(0,0,1),caps=False,scale=lambda i,q:q*(1.045 if i in(1,2) else .985),tol=(.2,.6,.6,.6)[lod],least=(2,4))
def pad(name,L,fr,z0,rise,roll,shape,pitch,cnt,y0):
 "Channelled cushion: rows stand on the seams and on the crowns of the channels."
 if lod>1: # far: rings that start on the band itself
  a=np.linspace(0,1,60);ln=np.hypot(np.diff(a)*roll,rise*np.diff(np.sqrt(1-(1-a)**2))).sum();ds=(0,roll*.8,78) if lod<3 else (0,roll)
  mid=(L.min(0)+L.max(0))/2;hf=np.ptp(L,0)/2;by=lambda d:mid+(L-mid)*(1-d/hf) # plain shrinking keeps the round corners from folding over
  Q=[inset(L,.9)]+[by(d) for d in ds[1:]]+[np.repeat(mid[None],len(L),0)];U_=[by(2.4-(ln-roll))]+Q[1:]
  H_=[z0]+[z0+rise+shape(q[:,0],q[:,1],0*q[:,0]+50) for q in Q[1:]]
  with part(name):sheet('skin','vinyl',np.array([fr(q[:,0],q[:,1],h) for q,h in zip(Q,H_)]),tol=.02,least=(len(Q),len(L)),flat=np.array(U_))
  return
 Li=inset(L,2.4);lo,hi=Li[:,1].min(),Li[:,1].max();q=nn(4,3);e=np.unique(np.round(np.clip(Li[:,1],lo+1e-3,hi-1e-3),3));e=e[np.concatenate([[True],np.diff(e)>.5])]
 y=y0+pitch*np.arange(0,cnt*q+1)/q;y=y[(np.abs(y[:,None]-e).min(1)>nn(1.8,5))&(y>lo)&(y<hi)];y=np.unique(np.concatenate([e,y])) # a row at every point of the round corners, the rest on seams and crowns
 ch=chords(Li,y);m=nn(14 if cnt==13 else 12,8 if cnt==13 else 6);u=.86*(.5-.5*np.cos(np.linspace(0,pi,m+1)))+.14*np.linspace(0,1,m+1);x=ch[:,:1]+(ch[:,1:]-ch[:,:1])*u;p=np.stack([x,np.repeat(y[:,None],m+1,1)],-1)
 g,out=edge_gap(Li,p,True);k=np.clip(g/roll,0,1);z=z0+rise*np.sqrt(1-(1-k)**2)+shape(x,p[...,1],g)*np.clip((g+.1*roll)/(roll*1.2),0,1)
 a=np.linspace(0,1,60);zz=np.hypot(np.diff(a)*roll,rise*np.diff(np.sqrt(1-(1-a)**2)));more=np.concatenate([(zz-np.diff(a)*roll)[::-1].cumsum()[::-1],[0]]);uv=p+out*np.interp(k,a,more)[...,None]
 with part(name):sheet('skin','vinyl',fr(x,p[...,1],z),tol=.02,least=p.shape[:2],flat=uv)
rib=lambda y,p,y0,d:d*(np.abs(np.sin(pi*(y-y0)/p))**.62-1)
def crease(x,y,F_):
 z=0.*x
 for x0,y0,a,l,w,d in F_:t=(x-x0)*cos(a)+(y-y0)*sin(a);k=-(x-x0)*sin(a)+(y-y0)*cos(a);e=np.clip(1-np.abs(t)/l,0,1)**.8;z=z-d*e*np.exp(-(k/w)**2)
 return z
def seat_top(x,y,g):
 c=np.clip(1-(x/236)**2,0,1)*np.clip(1-(y/225)**2,0,1);z=17*c**.8-9.5*(G(x-86,y-28,66,118)+G(x+84,y-34,68,120))-6*G(x,y-64,120,64)
 return z+(rib(y,SP,-213,4.8) if lod<2 else -1.8)*(1-.35*G(x,y-40,150,130))
def back_top(x,y,g):
 c=np.clip(1-(x/160)**2,0,1)*np.clip(1-((y-165)/172)**2,0,1);z=13*c**.8-6.5*G(x,y-150,86,96)-2.2*G(x-14,y-52,110,20)
 return z+(rib(y,BP,0,3.9) if lod<2 else -1.3)*(1-.3*G(x,y-150,90,90))
def band(name,L,fr,z,h):
 "Metal edge strip, rolled in at both lips; its reeds are too fine for the mesh and sit in the relief."
 with part(name,orient=False):
  r=[(inset(L,3.4),z+.6),(inset(L,.9),z),(inset(L,.1),z+.9),(inset(L,.1),z+h-.9),(inset(L,.9),z+h),(inset(L,3.4),z+h-.5)]
  loops('b','band',r,fr,tol=(.5,1.,1.,1.)[lod],least=(2,len(L)),corners=False,keep=None if lod<2 else (1,4))
def cord(name,L,fr,z,r,upto=2):
 q=inset(L,1.1);P=fr(q[:,0],q[:,1],z);w=circle(r*1.08,n=6) if lod<1 else box(2*r,2*r)@np.array([[.75,.75],[-.75,.75]])[:]
 with part(name,upto,orient=False):along('c','welt',w,P[:],fr.z,caps=False,tol=.3,least=(len(q),len(w)))
def model():
 frame();SL,BL=seat_line(),back_line()
 # seat
 band('seat_band',SL,SF,407.,44.);cord('seat_welt',SL,SF,452.8,2.7);pad('seat_cushion',SL,SF,451.5 if lod<2 else 451.,17.,24,seat_top,SP,13,-213)
 D=Fr((0,0,406.6 if lod<1 else 407.),(1,0,0),(0,-1,0));q=inset(SL,(3.2,3.,0,0)[lod]) if lod<2 else inset(SL,.9);q=q*[1,-1]
 with part('seat_under',face=(0,0,-1)):flat('u','cloth',D,q[:-1][::-1],0)
 # back pad: band, front channels, plain covered rear
 band('back_band',BL,B,3.-7*(lod>2),40.+7*(lod>2));cord('back_welt',BL,B,44.6,2.4);pad('back_cushion',BL,B,43.4 if lod<2 else 43.,10.,18,back_top,BP,14,0.)
 R=Fr(B(0,0,0),-B.x,B.y)
 with part('back_rear',orient=False):
  l=inset(BL,2.6)*[-1,1];l=l[::-1]
  if lod<2:loops('r','vinyl_rear',[(l,-2.6),(inset(l,2.2),-.4),(inset(l,9),1.2)],R,tol=.4,least=(3,len(l)),corners=False);flat('f','vinyl_rear',R,inset(l,9)[:-1],1.2)
  else:flat('f','vinyl_rear',R,(inset(BL,.9)*[-1,1])[::-1][:-1],-3.+7*(lod>2)) # far away the pad reaches back to the posts: the washers between them are gone
 cord('rear_welt',BL,B,2.6,2.2)
 if lod<3:
  for s in(-1,1):
   for i,(y,sx) in enumerate(((-120,166.),(120,137.))): # seat screws come up through the rails
    x=s*(170.5+(126.5-170.5)*(y+184)/(205+184));screw(f'seat_screw{s}{i}',Fr((x,y,387.6),(1,0,0),(0,-1,0)).at(0,0,0,37*i+20*s),4.9,3.1,'zinc')
   for i,b in enumerate((62,250)): # back screws go in through the posts, fibre washers fill the gap
    z=581+b;t=(z-478)/(865-478);x=s*(126.5+(104-126.5)*t);y=280+17.5*t;screw(f'back_screw{s}{i}',Fr((x,y+7.7,z),(-1,0,0),(0,.045,1)).at(0,0,0,61*i-25*s),4.6,2.7,'zinc')
    with part(f'spacer{s}{i}',1):turn('w','fibre',[(6.6,-1.),(6.6,9.)],Fr((x,y-7.4,z),(1,0,0),(0,.045,1)),12,tol=1.)
 for s in(-1,1):
  for i,(y,x) in enumerate(((-168,166.3),(196,145.7))): # nylon saddles clipped under the floor loop
   with part(f'glide{s}{i}',3,orient=False):
    h=[(23,0),(24,.9),(24,12.4),(23.2,13)] if lod<1 else [(23.6,0),(24,12.6)]
    F=Fr((s*x,y,0),(1,-s*.057,0),(s*.057,1,0));l=lambda w:rr(w,34,2.2,nn(2,1)) if lod<2 else box(w,34)
    loops('g','glide',[(l(w),z) for w,z in h],F,tol=.4,least=(2,5));flat('t','glide',F,l(h[-1][0])[:-1],h[-1][1]);flat('sole','glide',Fr(F.o,F.x,-F.y),l(h[0][0])[:-1],0)
 with part('tag',3,face=(0,0,-1)):l=rr(70,45,.6,1);flat('t_top','tag',Fr((-18,34,406.1),(-1,0,0),(0,1,0)).at(0,0,0,4),l[:-1],0,dens=1.4)
