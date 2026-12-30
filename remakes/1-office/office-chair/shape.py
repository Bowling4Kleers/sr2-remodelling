"""The office chair. Millimetres, origin on the floor under the column, x right, front is -y, z up.
Main sizes and outlines follow SR2 object 673; parts follow the photographed chairs in the plan."""
from math import sin,cos,pi,radians,tan,atan2,hypot
import numpy as np
G=lambda x,y,a,b:np.exp(-(x/a)**2-(y/b)**2)
SEAT=rounded([(263.6,-193),(211,195),(-211,195),(-263.6,-193)],[43.3,53.7,53.7,43.3],9)
BACK=rounded([(118,0),(163,213),(-163,213),(-118,0)],[35.2]*4,8)
_corners,_island=corners,island
def corners(L,least=40.):
 "Cuts at the real corners; a loop that already starts in a corner needs no second cut there."
 L=np.asarray(L,float);d=np.concatenate([[0],np.linalg.norm(np.diff(L,axis=0),axis=1).cumsum()])/np.linalg.norm(np.diff(L,axis=0),axis=1).sum();return [i for i in _corners(L,least) if .04<d[i]<.96]
def from_corner(L,k=0):
 "Same loop, but starting in the middle of a corner, so the texture never joins in the middle of a flat side."
 q=np.asarray(L)[:-1];i=_corners(L)[k];q=np.roll(q,-i,0);return np.vstack([q,q[:1]])
def whole(f,*a,**k):
 "Builds something without the usual cuts of long strips: those fall on other places at far levels, which then show paint of another spot."
 g=globals();o=g.get('PIECE',430);g['PIECE']=1e9
 try:return f(*a,**k)
 finally:g['PIECE']=o
def rimmed(name,L,fr,z0,z1,kind,floor,lip,r,holes=(),deep=None,cup='dark'):
 "Pressed tray like the kit's, its rim cut in the corners at every level."
 filled=deep is not None;deep=z0+max(1.5,r-np.sqrt(max(0,r*r-(r-lip)**2))+.8) if deep is None else deep;t=np.linspace(0,pi/2,7);q=[(lip,deep),(lip,z1-lip*.5)]+[(lip/2+lip/2*cos(a),z1-lip*.5+lip*.5*sin(a)) for a in np.linspace(0,pi,7)[1:]]+[(r-r*cos(a),z0+r-r*sin(a)) for a in t]
 K=[(inset(L,i) if abs(i)>1e-6 else L,z) for i,z in q]
 with part(name):
  _,c=whole(sheet,'wall',kind,np.array([fr(l[:,0],l[:,1],z) for l,z in K]),grain='u',tol=1.7,least=(3,5),rows=(None,None,(4,7,8,14),(4,8,14))[lod] if lod<2 or not filled else ((0,4,7,8,14) if lod<3 else (0,4,8,14)),split=corners(L));l=K[-1][0][c[:-1]];H=[]
  for i,h in enumerate(holes if lod<2 else ()):h=np.asarray(h);_,k=sheet(f'h{i}',kind,np.array([fr(h[:,0],h[:,1],z0),fr(h[:,0],h[:,1],z0+1.2)]),tol=1,least=(2,6));H.append((h,k));poly(f'h{i}_end',cup,fr(h[k[:-1],0],h[k[:-1],1],z0+1.2),h[k[:-1]])
  poly('floor',floor or kind,fr(l[:,0],l[:,1],z0),l,[(fr(h[k[:-1],0],h[k[:-1],1],z0),h[k[:-1]]) for h,k in H]);i=K[0][0][c[:-1]]
  if lod>1 and not filled:e=K[4][0][c[:-1]];poly('inside','dark',fr(e[:,0],e[:,1],K[4][1]),i)
  else:poly('inside','dark',fr(i[:,0],i[:,1],deep),i)
def ringc(w,h,r,n=8,c=1):
 "Rounded rectangle that starts in the middle of corner c (0 lower right, 1 upper right, 2 upper left, 3 lower left)."
 q=ring(w,h,r,n)[:-1];q=np.roll(q,-(1+c*(n+1)+n//2),0);return np.vstack([q,q[:1]])
def island(name,w,h,kind,grain,dens,mat):
 "Sharper texture on the enamel people look at, less on what only shows as darkness."
 key=cur['share']+'/'+name
 if kind=='dark':dens=min(dens,.95)
 if kind=='enamel' and key.startswith(('back_shell','shell_rib','dimple')):dens*=1.75
 elif kind=='enamel' and key.startswith('seat_pan'):dens*=1.3
 return _island(name,w,h,kind,grain,dens,mat)
straight=lambda L:L[thin(L[:,None]*1.,.01)] if lod>1 else L # no spare point in the middle of a side
SEAT_=lambda:straight(from_corner(rounded([(263.6,-193),(211,195),(-211,195),(-263.6,-193)],[66,44,44,66],(9,5,2,1)[lod]),1))
BACK_=lambda:straight(from_corner(rounded([(118,0),(163,213),(-163,213),(-118,0)],[24,30,30,24],(8,4,1,1)[lod]),1))
PAD_=lambda:straight(from_corner(rounded([(36,-180.5),(36,180.5),(-36,180.5),(-36,-180.5)],[15]*4,(8,4,2,1)[lod])))
FINE={};PLEAT=[]
def fine(name,P,uv):
 "Keeps the exact smooth surface of a flat-laid sheet, so paint.py can put its true direction into the normal map."
 if lod==0 and cur['share']==cur['name']:FINE[cur['share']+'/'+name]=(np.asarray(P,'f'),np.asarray(uv,'f'))
def folds(L,seed,corner,edge,extra=()):
 """List of creases in a stretched cover: (x, y, direction, length, half width, depth, bend). Gathers fan out of every corner,
 short puckers stand along the seam, extra ones are sitting creases."""
 g=np.random.default_rng(seed);q=np.asarray(L)[:-1];d=np.roll(q,-1,0)-q;l=np.linalg.norm(d,axis=1);at=np.concatenate([[0],l.cumsum()]);mid=q.mean(0)*[.6,1];o=[]
 def on(t):i=min(len(l)-1,np.searchsorted(at,t%at[-1],'right')-1);k=(t%at[-1]-at[i])/max(l[i],1e-6);e=d[i]/max(l[i],1e-6);n=np.array([-e[1],e[0]]);n=n if n@(mid-q[i])>0 else -n;return q[i]+d[i]*k,n
 for c in sorted(set([0]+list(corners(L)))):
  if seed==11: # sewn pleat in every corner of the seat cover
   v=mid-q[c];v/=np.linalg.norm(v);o.append((*(q[c]+v*7),np.arctan2(v[1],v[0]),52,1.3,2.3,0.));PLEAT.append((*q[c],*v))
  for k in range(corner[0]):
   p,n=on(at[c]+(k-(corner[0]-1)/2)*corner[1]*g.uniform(.8,1.2));v=mid-q[c];v/=np.linalg.norm(v);w=unit(.45*n+.75*v+g.normal(0,.10,2));o.append((*(p+n*g.uniform(3,6)),np.arctan2(w[1],w[0]),corner[2]*g.uniform(.55,1.25),g.uniform(1.8,3.0),corner[3]*g.uniform(.6,1.2),g.normal(0,.003)))
 t=0.
 while t<at[-1]:
  t+=g.uniform(*edge[0]);p,n=on(t);a=np.arctan2(n[1],n[0])+g.normal(0,.32);o.append((*(p+n*2.5),a,g.uniform(*edge[1]),g.uniform(1.3,2.4),edge[2]*g.uniform(.4,1.2),g.normal(0,.008)))
 return o+list(extra)
def creased(x,y,F_,deep=0.):
 "Height change by all folds deeper than `deep`: a soft valley with a small swell beside it, fading out along its length."
 z=np.zeros(np.shape(x))
 for x0,y0,a,l,w,d,b in F_:
  if d<deep:continue
  t=(x-x0)*cos(a)+(y-y0)*sin(a);n=-(x-x0)*sin(a)+(y-y0)*cos(a)-b*t*t;k=np.clip(t/l,0,1);e=np.clip(t/(.12*l)+.6,0,1)*(1-k)**.8*(t>-.1*l);z=z+e*d*(-np.exp(-(n/w)**2)+.38*np.exp(-((np.abs(n)-2.3*w)/(1.3*w))**2))
 return z
def cushion(name,L,fr,z0,rise,roll,shape,nu=64,nv=56,tol=1.,dens=1.,F_=(),deep=1.5):
 """Padded skin. The mesh carries the padding and the deep folds; the exact skin with every crease goes to the normal map."""
 ends=lambda n:.5-.5*np.cos(np.linspace(0,pi,n+1));lo,hi=L[:,1].min(),L[:,1].max()
 def rings():
  m=(L.max(0)+L.min(0))/2;h=np.ptp(L,0)/2;p=np.array([m+(L-m)*np.clip(1-d/h,0,1) for d in ((0,roll*.3,roll*1.15) if lod<3 else (0,roll*.75))]+[m+np.clip(L-m,h.min()-h,h-h.min())]);return place(p)
 def grid(nu,nv,deep):
  y=lo+(hi-lo)*(.72*ends(nv)+.28*np.linspace(0,1,nv+1));y[0]+=1e-4;y[-1]-=1e-4;ch=chords(L,y);u=.8*ends(nu)+.2*np.linspace(0,1,nu+1);x=ch[:,:1]+(ch[:,1:]-ch[:,:1])*u;p=np.stack([x,np.repeat(y[:,None],nu+1,1)],-1);return place(p,deep)
 def place(p,deep=99.):
  x=p[...,0];g,out=edge_gap(L,p,True);k=np.clip(g/roll,0,1);a=np.linspace(0,1,80);zz=np.hypot(np.diff(a)*roll,1.25*rise*np.diff(np.sqrt(1-(1-a)**2)));more=np.concatenate([(zz-np.diff(a)*roll)[::-1].cumsum()[::-1],[0]]);uv=p+out*np.interp(k,a,more)[...,None]
  z=z0+rise*np.sqrt(1-(1-k)**2)+(shape(x,p[...,1],g)+creased(x,p[...,1],F_,deep))*(lambda t:t*t*t*(t*(6*t-15)+10))(np.clip((g+roll*.15)/(roll*1.75),0,1));return p,z,fr(x,p[...,1],z),uv
 p,z,P,uv=rings() if lod>1 else grid(nu,nv,deep)
 with part(name):
  r,c=sheet('skin','vinyl',P,'Vinyl',tol,'u',dens,(5,5),flat=uv,**(dict(rows=range(len(P)),cols=range(len(L))) if lod>1 else {}))
  if lod==0:q=grid(nu*6,nv*6,0.);fine('skin',q[2],q[3]-uv.reshape(-1,2).min(0))
  B=[(0,j) for j in range(len(L)-1)] if lod>1 else [(0,j) for j in c]+[(i,nu) for i in r[1:]]+[(nv,j) for j in c[::-1][1:]]+[(i,0) for i in r[::-1][1:-1]];q=np.array([p[b] for b in B]);w=np.array([P[b] for b in B]);poly('back','dark',w,q) if lod>1 else island('back',*np.ptp(q,0),'dark','u',1.,'Frame') # only the coarse levels can show the underside
 return p,z
KT=0. # phase of the knob's hollows
LEAN=.0749;B=Fr((0,290,841),(1,0,0),(0,LEAN,1)) # back pad: a across, b up, c toward the sitter
R=lambda a,b,c=0:Fr(B(a,b,-c),(-1,0,0),B.y) # same place looking out of the rear
down=lambda x,y,z:Fr((x,y,z),(1,0,0),(0,-1,0))
def bead(name,path,r=2.2,kind='weld',upto=0,right=(0,0,1)):
 with part(name,upto):along('b',kind,ring(2*r,2*r,r*.98,2),path,right,caps=np.linalg.norm(np.array(path[0])-np.array(path[-1]))>.01,least=(2,4),tol=1.6)
def ellipse(w,h,n):t=np.linspace(0,2*pi,n+1);return np.stack([w/2*np.cos(t),h/2*np.sin(t)],1)
def loop(fr,L):return fr(L[:,0],L[:,1],0*L[:,0])
def welt(name,L,fr,z,r,upto=1):
 """Covered cord round an outline."""
 q=inset(L,.6);keep=thin(np.array([q]).transpose(1,0,2)*1.,(.7,1.6,3.6,8)[lod]);q=q[keep];n=len(q)-1;P=[]
 for i in range(n+1):
  a,b=q[(i-1)%n],q[(i+1)%n];t=unit(b-a);o=np.array([t[1],-t[0]])
  w=np.append(np.radians(np.linspace(-90,190,7)),radians(270)) if lod==0 else np.linspace(0,2*pi,(5,5,4,4)[lod]);P.append(fr(q[i%n][0]+o[0]*r*np.cos(w),q[i%n][1]+o[1]*r*np.cos(w),z+r*np.sin(w)))
 with part(name,upto):sheet('cord','vinyl',np.array(P),'Vinyl',.05 if lod==0 else .3,'v',.8,(n+1,(8,5,4,4)[lod]),even=True)
def press(name,path,right,w,h,kind='enamel',upto=0):
 "Soft rib pressed into sheet metal: low round crown that runs out to nothing at both ends."
 t=np.linspace(0,pi,7);sec=np.array([(w/2*cos(a),h*sin(a)**1.4-.15) for a in t]);n=len(path)-1
 path=np.array(path);l=np.linalg.norm(path[-1]-path[0]);d=np.array([0,.02,.08,.2,.4,.7,1.])*w*.62;d=np.concatenate([d,l-d[::-1]]);path=path[0]+(path[-1]-path[0])*(d/l)[:,None];n=len(path)-1
 def fade(i,q):
  if lod>1:return np.array(q)
  e=min(1,min(d[i],l-d[i])/(w*.62));return np.array(q)*[max(.04,np.sqrt(max(0,1-(1-e)**2))),max(.02,sin(pi*e/2)**1.3)]
 with part(name,upto):along('r',kind,sec,np.array(path),right,scale=fade,grain='v',least=((6,5),(4,4),(2,3),(2,3))[lod],tol=(.8,1.2,1.,1.)[lod],caps=lod>1)
def mount(name,s,zt,zb,t=3.):
 "Pressed arm lying flat on the pan: plain inner edge, outer edge folded down; the fold runs out behind the bolt and the round front end is flat (g1-chair-under2)."
 q=(6,4,2,1)[lod];I=rounded([(200,-.4),(53.2,-.4),(51.9,-66),(85.4,-179.5),(200,-179.5)],[0,.1,55,.1,0],q);I=I[(I[:,0]<90)];I=I[np.argsort(-I[:,1])];O=rounded([(20,-.4),(77.6,-.4),(75.2,-62),(108.,-170.),(20,-170)],[0,.1,14,.1,0],q);O=O[(O[:,0]>60)];O=O[np.argsort(-O[:,1])]
 def at(L,n):
  d=np.concatenate([[0],np.linalg.norm(np.diff(L,axis=0),axis=1).cumsum()]);return np.stack([np.interp(n*d[-1],d,L[:,k]) for k in(0,1)],1)
 l=np.linalg.norm(np.diff(O,axis=0),axis=1).sum();end=1-16.5/l;f=np.array([0,.22,.4,.58,.76,1.])*11.5/l
 k=np.unique(np.concatenate([[0],[.316,.339,.354,.369,.409] if lod<1 else np.linspace(.3,.44,(6,4,2,2)[lod]),end-f] if lod<2 else [[0,.36],end-f[[0,-1]]]));k=np.sort(k)
 o,n=at(O,k),at(I,k*.985);e=np.clip((end-k)*l/11.5,0,1);e=e*e*(3-2*e);w=np.linalg.norm(n-o,axis=1)[:,None];d=(n-o)/w;R_=[]
 C=[(None,0,0),(None,t,0),(9.,t,0),(6.9,t,.045),(5.2,t,.14),(4.,t,.29),(3.3,t,.49),(3.,t,.74),(2.5,t,1.),(0,t,1.),(0,0,0)] if lod<1 else [(None,0,0),(None,t,0),(6.,t,0),(3.,t,.3),(3.,t,1.),(0,t,1.),(0,0,0)]
 for u,z,h in C:
  x=w if u is None else np.full_like(w,u);R_.append(np.column_stack([o+d*x,zt-z-(zt-t-zb)*h*e]))
 P=np.array(R_).transpose(1,0,2)*[s,1,1]
 with part(name,3):
  sheet('arm','enamel',P[:,2:] if s>0 else P[:,2:][:,::-1],grain='v',rows=range(len(k)),cols=range(len(C)-2))
  e_=[i for i in range(len(k)) if i in(0,len(k)-1) or .28<k[i]<.46];E_=P[e_][:,:2];sheet('edge','enamel',E_ if s>0 else E_[:,::-1],grain='v',rows=range(len(e_)),cols=[0,1]) # straight runs need no rows
  u_=np.vstack([P[:,2],P[e_[::-1],1]]);u_=u_ if s<0 else u_[::-1];poly('under','enamel',u_,u_[:,:2]*(-1,1))
  c=rounded([tuple(n[-1]),(85.4,-179.5),(108.,-170.),tuple(o[-1])],[.1,1.2,12,.1],(7,4,2,1)[lod])[:-1];c=np.array([o[-1],*[p for p in c[np.argsort([np.arctan2(*(p-(n[-1]+o[-1])/2)[::-1]) for p in c])] if min(np.linalg.norm(p-n[-1]),np.linalg.norm(p-o[-1]))>.6],n[-1]]);c=c if np.linalg.norm(c[1]-o[-1])<np.linalg.norm(c[-2]-o[-1]) else np.vstack([c[:1],c[1:-1][::-1],c[-1:]]);c=c*[s,1]
  poly('tip','enamel',np.column_stack([c,np.full(len(c),zt-t)]),c);g=c if s>0 else c[::-1]
  sheet('rim','enamel',np.array([np.column_stack([g,np.full(len(g),z)]) for z in(zt,zt-t)]),tol=.01)
# seat ---------------------------------------------------------------------------------------------------------
def seat():
 SEAT=SEAT_()
 def top(x,y,g):
  c=np.clip(1-(x/250)**2,0,1)*np.clip(1-(y/200)**2,0,1);return 32*c**.95-9.*(G(x-92,y+62,58,104)+G(x+90,y+56,58,108))-7.5*G(x-6,y-62,118,58)
 L=inset(SEAT,3.4);sit=[(-150,-104,.50,84,3.4,1.25,.0016),(150,-100,2.60,80,3.4,1.15,-.0016),(-122,96,-.46,86,3.8,1.05,.0013),(120,100,3.62,90,3.8,1.05,-.0013),(-66,-24,.07,66,4.2,.75,.0012),(34,22,-.14,84,4.2,.8,-.0011)]
 cushion('seat_cushion',L,W,574,9,26,top,54,52,2.,1.,folds(L,11,(6,9.,72,2.7),((9,26),(12,34),1.15),sit),99)
 q=[(0 if lod!=1 else -1.35,556),(-.9,561),(-1.1,566),(-.4,571),(1.2,574.4)]
 with part('seat_boxing'):
  _,c=sheet('wall','vinyl',np.array([loop(W.at(0,0,z),inset(L,i)) for i,z in q]),'Vinyl',1.4,'u')
  l=inset(L,1.2);q=l[c[:-1]]
  if lod==3:poly('lid','dark',W(q[:,0],q[:,1],574.4),q,dens=.1)
  if not lod:island('lid',*np.ptp(q,0),'dark','u',.1,'Frame')
 welt('seat_welt',inset(SEAT,.6),W,575.4,2.4) # cord stands half its thickness out of the side
 holes=[circle(6.7,x,-67,16) for x in(-106,0,106)]
 rimmed('seat_pan',SEAT,W,516,561,'pan','enamel',2.2,7,holes,cup='ply')
 for i,(x,y) in enumerate(((-196,-150),(196,-150),(-226,-20),(226,-20),(-184,160),(184,160))):screw(f'pan_screw{i}',down(x,y,516.1),3.6,1.5)
 with part('label',3):plate('l','paper',rounded([(40.8,-22.3),(40.8,22.3),(-40.8,22.3),(-40.8,-22.3)],[4]*4,4),.25,down(163,-112,515.98).at(turn=-.8),0,dens=2.4)
 with part('tag',3):plate('l','paper',np.array([(44.2,-16),(44.2,16),(-44.2,16),(-44.2,-16),(44.2,-16)],float),.25,down(168,-66.4,515.98).at(turn=181.6),0,dens=2.4)
# back ---------------------------------------------------------------------------------------------------------
def back():
 BACK=BACK_()
 def face(x,y,g):
  b=y-104;c=np.clip(1-(x/150)**2,0,1)*np.clip(1-(b/108)**2,0,1);return 20.5*c**.8+4*(x/150)**2*np.clip(g/40,0,1)-4.4*G(x,b+50,130,22)
 L=inset(BACK,5.4);lean=[(-62,150,-.10,104,3.4,1.0,.0011),(6,66,.12,84,3.8,.95,-.0011),(-70,84,.35,46,3.2,.7,.0016)]
 cushion('back_cushion',L,B,27,13,15,face,42,38,1.8,1.15,folds(L,23,(5,7.,46,2.1),((8,22),(9,24),.95),lean),99)
 CS=((-96,20),(96,20),(-116,190),(116,190));rimmed('back_shell',BACK,B,0,36,'pan','enamel',5.2,8,[circle(6.6,x,b,14) for x,b in CS],26.4)
 for i,x in enumerate((-72,72)):press(f'shell_rib{i}',[R(x,30+126*k,0)(0,0,0) for k in np.linspace(0,1,13)],-R(0,0).x,13,2.1)
 for i,(x,b) in enumerate(CS): # screws sit in small pressed dimples
  with part(f'dimple{i}',1,False):
   K_=[(6.6,0),(6.,-.45),(5.,-1.08)];_,k=sheet('d','enamel',np.array([(lambda e:R(x,b)(e[:,0],e[:,1],z_))(circle(r_,n=14)) for r_,z_ in K_]),tol=1,rows=range(3),least=(3,6),flat=np.array([circle(r_,n=14) for r_,_ in K_]));e=circle(5.,n=14)[k[:-1]];poly('d_end','enamel',R(x,b)(e[:,0],e[:,1],-1.08),e)
  screw(f'corner_screw{i}',R(x,b,-1.05),4.4,2.1)
 # name card holder above the end of the post
 box_=lambda a,b:np.array([(a/2,-b/2),(a/2,b/2),(-a/2,b/2),(-a/2,-b/2),(a/2,-b/2)]);h=R(0,189.6,.15);w_=1 if h.y[2]>0 else -1
 E_=rounded([(41.8,-12.8),(41.8,12.8),(-41.8,12.8),(-41.8,-12.8)],[12.6]*4,(9,4,2,2)[lod]) # edge rolled over all round, 2.1 mm wide on g1-chair-post
 with part('holder',3):
  a_=np.linspace(0,pi/2,(5,3,2,2)[lod]);K_=[inset(E_,2.1*(1-cos(a))) if a>0 else E_ for a in a_];z_=[.2+2.1*sin(a) for a in a_];_,k=sheet('rim','black',np.array([h(l[:,0],l[:,1],z) for l,z in zip([E_]+K_,[-.1]+z_)]),grain='u',tol=.3 if lod<3 else .01,rows=range(len(a_)+1),least=(3,8));l=K_[-1][k[:-1]];poly('p','black',h(l[:,0],l[:,1],2.3),l)
 if lod<2: # raised pocket through which the card slides in, 40 mm wide above the window (g1-chair-post 645 to 886 px)
  a_=ring(40.2,5.6,1.2,(3,1)[lod]);g=h.at(.1,9.5*w_,0)
  with part('holder',3):
   _,k=sheet('pocket_e','black',np.array([g(q[:,0],q[:,1],z) for q,z in((a_,.9),(a_,2.7),(inset(a_,.5),3.1))]),grain='u',tol=.2,rows=range(3),least=(3,6));q=inset(a_,.5)[k[:-1]];poly('pocket','black',g(q[:,0],q[:,1],3.1),q)
 with part('holder_frame',3,False):plate('f','zinc',ring(51.6,16.1,2.,5),1.6,h.at(0,-.5*w_,2.2),.4,[ring(37.2,7.3,.7,2)+A(0,3.5*w_)],tol=(.25,.25,.1,.04)[lod])
 if lod<2:
  g=h.at(0,-.5*w_,2.2);a_,b_=ring(37.2,7.3,.7,2)+A(0,3.5*w_),ring(34.6,4.7,.4,2)+A(0,3.5*w_)
  with part('holder_frame',3,False):sheet('slope','zinc',np.array([g(a_[:,0],a_[:,1],1.6),g(b_[:,0],b_[:,1],.5)]),tol=.25,rows=[0,1],least=(2,5))
 with part('holder_card',3):
  if lod>2:plate('c','paper',box_(40.4,7.4),.6,h.at(0,3.1*w_,3.7),0,dens=2,tol=.01)
  else:plate('c','paper',ring(40.4,7.4,.5,1),.3,h.at(0,3.1*w_,2.34 if lod<2 else 3.9),0,dens=2,tol=(1.,1.,.1,.02)[lod])
 for i,x in enumerate((-33.3,33.3)):
  with part(f'holder_rivet{i}',0):turn('r','zinc',[(3.5,-.2),(3.5,.9),(2.9,1.4),(2.2,1.2),(1.6,.4),(0,.35)],h.at(x,0,2.3),12)
def post():
 y0=304;z0=494;r=36;up=unit(A(0,LEAN,1));cy=y0+LEAN*(z0-841);t=r*tan(atan2(1,LEAN)/2);c=A(0,cy-t,z0+r);th=atan2(up[2],up[1]);q=[(0,42,z0),(0,120,z0),(0,cy-t,z0)]+[tuple(c+r*A(0,sin(a),-cos(a))) for a in np.linspace(0,th,13)[1:]]
 top=[(0,y0+LEAN*(z-841),z) for z in(640,760,880)]+[(0,y0+LEAN*(1011-10+10*sin(a)-841),1011-10+10*sin(a)) for a in np.linspace(0,pi/2,6)];n=len(q)+len(top);k=n-6
 def cut(i,s):s=np.array(s);w=28-(10-10*cos((i-k)/5*pi/2)) if i>=k and lod<2 else 28;s[:,0]*=w/28;return s
 with part('post'):whole(along,'bar','steel',ringc(56,8,1.6,3,0),q+top,(1,0,0),scale=cut,least=(4,4),tol=(1.,1.,1.,.4)[lod])
 # bracket: two folded sides, a slotted back plate and two ears screwed to the shell
 b0,b1=33,101;m=67;Q=lambda x,b,c:B(x,b,-np.asarray(c,float));F0=R(0,m,0);sx=1 if F0.x[0]>0 else -1;sy=1 if F0.y[2]>0 else -1;n_=5 if lod<1 else 3
 def ccw(L):L=np.asarray(L,float);a=(L[:-1,0]*L[1:,1]-L[1:,0]*L[:-1,1]).sum();return L if a>0 else L[::-1]
 def flat(nm,pts,rad,c,t,**k):plate(nm,'bracket',ccw(rounded([(x*sx,(b-m)*sy) for x,b in pts],rad,n_)),t,R(0,m,c),**k)
 def side(nm,s,x,t,pts,rad): # upright sheet; pts are (height on the back, distance from the shell)
  f=Fr(B(s*x,m,0),B.y,-B.z);w=np.dot(f.z,s*B.x)>0;P_=[(b-m,c) for b,c in pts]
  if not w:f=Fr(f.o,f.y,f.x);P_=[(c,b) for b,c in P_]
  plate(nm,'bracket',ccw(rounded(P_,rad,n_)),t,f)
 with part('bracket',3): # U slide: slotted back and two sides embrace the flat post
  w_=27.7 if lod<2 else 31.2;flat('face',[(w_,b0),(w_,b1),(-w_,b1),(-w_,b0)],[.6 if lod<2 else 2]*4,18.8,2.4,b=.4 if lod<2 else 1.,holes=[ring(9,46,4.4,4)] if lod<2 else ())
  for s in(-1,1):
   side('side'+'LR'[s>0],s,28.8,2.4,[(b0,8.4),(b0,17.7 if lod<2 else 19.4),(b1,17.7 if lod<2 else 19.4),(b1,8.4)],[2.5,.4,.4,2.5] if lod<2 else [2.5,.8,.8,2.5])
   if lod<2: # bent over 3.5 mm outside, 1.1 inside
    a_=np.linspace(0,pi/2,5 if lod<1 else 3);c_=np.array([(27.7+3.5*sin(a),17.7+3.5*cos(a)) for a in a_]+[(27.7+1.1*sin(a),17.7+1.1*cos(a)) for a in a_[::-1]]);c_=np.vstack([c_,c_[:1]])[::-1]
    sheet(f'bend{s}','bracket',np.array([Q(c_[:,0]*s,b,c_[:,1]) for b in((b1,b0) if s>0 else (b0,b1))]),tol=.05,rows=[0,1]);[poly(f'bend_end{s}{b}','bracket',Q(c_[:-1,0]*s,b,c_[:-1,1]),c_[:-1]) for b in(b0,b1)]
 for s in(-1,1):
  with part(f'bracket_ear{s}',3): # round-ended plate on the shell, folded back into a tongue that turns on the pivot rivet
   flat('ear',[(s*35,b0+2),(s*57.5,b0+2),(s*57.5,b1-2),(s*35,b1-2)],[1,11,11,1],.1,2.4)
   side('tongue',s,32,2.4,[(b0+6,2.2),(b0+14,16.5),(b1-14,16.5),(b1-6,2.2)],[1,7,7,1])
   if lod<2:
    a_=np.linspace(0,pi/2,4 if lod<1 else 3);c_=np.array([(35.2-3.2*sin(a),3.3-3.2*cos(a)) for a in a_]+[(35.2-.8*sin(a),3.3-.8*cos(a)) for a in a_[::-1]]);c_=np.vstack([c_,c_[:1]])
    sheet('fold','bracket',np.array([Q(c_[:,0]*s,b,c_[:,1]) for b in(b0+6.5,b1-6.5)]),tol=.05,rows=[0,1]);[poly(f'fold_end{b}','bracket',Q(c_[:-1,0]*s,b,c_[:-1,1]),c_[:-1]) for b in(b0+6.5,b1-6.5)]
  f=Fr(B(s*34.4,m,10.8*0)-B.z*10.6,B.y,-B.z);f=f if np.dot(f.z,s*B.x)>0 else Fr(f.o,f.y,f.x)
  with part(f'pivot_rivet{s}',1):turn('r','zinc',[(5.2,-.1),(5.2,.9),(4.2,1.9),(2.4,2.4),(0,2.5)],f,18)
  for j,d in enumerate((-21.5,21.5)):screw(f'ear_screw{s}_{j}',R(s*46,m+d,2.5),4.6,2.6) # 171 px apart on an ear 254 px high (g1-chair-bracket)
 k=R(0,m,21.2);N=40
 with part('knob_stud',1):turn('w','plastic',[(3.6,-.4)]+[q for j in range(4) for q in((4.1,.1+j*1.6),(4.76,.9+j*1.6))]+[(4.1,6.6)],k,14,tol=(.2,3.)[min(lod,1)]) # 3/8 in stud, coarse thread, 5.8 mm of it bare; the knob has a flat back and an 11 mm rim (g1-chair-knobs, .26 mm a pixel by the stud)
 with part('knob',3):turn('k','plastic',[(4.7,-.4),(24.8,5.8),(25.,14.5),(0,18.8)] if lod>2 else [(4.7,-.4),(4.7,5.8),(24.6,5.8),(25.,14.5),(14,18.6),(0,19.3)] if lod>1 else [(3.6,5.8),(23.6,5.8),(24.8,6.4),(25.4,8.),(25.4,14.2),(24.7,15.8),(22.2,17.2),(12,18.9),(0,19.3)],k,48,least=12,shape=lambda t,r:1-.075*min(1,max(0,(r-21.6)/3))*sin(6*((t+KT)%(pi/6)))**.8,tol=1.2 if lod<2 else .1)
# arms ---------------------------------------------------------------------------------------------------------
def arms():
 z=498.5;p=[(-283.5,13,703),(-283.5,13,z),(283.5,13,z),(283.5,13,703)]
 with part('arm_bar'):whole(along,'tube','steel',ringc(28,25,3,3,1),p,(0,1,0),least=(4,5))
 for s in(-1,1):
  n='R' if s>0 else 'L';a=6.2*s;F_=Fr((s*284.5,9,0),(1,0,0),(0,1,0)).at(turn=a) # pads stand further apart at the front
  with part(f'arm_plate{n}',2):plate('p','steel',rounded([(22,-46),(22,46),(-22,46),(-22,-46)],[5]*4,3),4,F_.at(0,4,702.8),.7)
  O=PAD_();ft=F_.at(0,0,706.6)
  if lod<2:tray(f'arm_tray{n}',O,ft,0,22.5,'pan',None,1.8,3.4,(),16,'u')
  else:
   with part(f'arm_tray{n}'):
    K_=[(1.8,16),(1.8,22),(0,22),(0,2.4),(2.4,0)] if lod<3 else [(6,20.5),(0,22),(0,0)];ls=[inset(O,i) if i else O for i,_ in K_];_,c=sheet('wall','pan',np.array([ft(l[:,0],l[:,1],z) for l,(_,z) in zip(ls,K_)]),grain='u',tol=.001,rows=range(len(K_)),least=(len(K_),len(O)))
    poly('floor','pan',ft(ls[-1][:-1,0],ls[-1][:-1,1],K_[-1][1]),ls[-1][:-1]);lod<3 and poly('inside','dark',ft(ls[0][:-1,0],ls[0][:-1,1],16),ls[0][:-1])
  def top(x,y,g,s=s):v=np.clip(1-(x/36)**2,0,1)*np.clip(1-(np.abs(y)/186)**4,0,1);ay=np.abs(y);w=np.clip(1-(x/34)**4,0,1);return 10.*v**.75-5.4*G(x,y-70,27,54)-1.7*np.exp(-((ay-161)/2.2)**2)*w+.8*np.exp(-((ay-154)/4.5)**2)*w
  L=inset(O,2.6 if lod<2 else 4.);use=[(-22,20,.5,44,1.9,1.,.002),(18,96,2.6,40,1.9,1.,-.002),(-18,60,-.4,42,1.8,.9,.002),(20,-40,2.3,38,1.8,.9,.002),(-20,-96,.9,36,1.8,.9,-.002)]+[(i*27,j*163,atan2(j*14,-i*7),21,1.9,2.2,0) for i in(-1,1) for j in(-1,1)]+[(i*14,j*163,j*pi/2+i*.35,15,1.5,1.2,0) for i in(-1,1) for j in(-1,1)]
  cushion(f'arm_pad{n}',L,F_.at(0,0,706.6),16.5,15.5,13,top,18,40,1.9,1.1,folds(L,31+s,(3,5.,15,1.1),((10,30),(6,13),.6),use),99)
  for j,d in enumerate((-34,34)):f=F_.at(0,4+d,702.8);screw(f'arm_screw{n}{j}',Fr(f.o,f.x,-f.y),5.2,3)
  for j,x in enumerate((112,158)):bolt(f'bar_bolt{n}{j}',down(s*x,13,486),13,5.5,upto=1)
  with part(f'spacer{n}',2):plate('s','steel',ring(74,24,3,2),5.4,W.at(s*135,13,510.8),.4)
# mechanism ----------------------------------------------------------------------------------------------------
RIV_=((-14,474),(15,474)) # 88 px apart, 42 px above the edge of the plate
def tilt():
 with part('housing',3): # folded channel, open below, with rolled lower edges
  k=(3,3,1,1)[lod];a_=np.linspace(-pi/2,0,k+1);q=[(0,-12.5)]+[(39.5+8.5*cos(a),-4+8.5*sin(a)) for a in a_]+[(48,11.6),(47.4,12.4),(46,12.4),(45.3,11.6)]+[(39.5+5.8*cos(a),-4+5.8*sin(a)) for a in a_[::-1]]+[(0,-9.8)] # folds of 8.5 mm between side and bottom (g1-chair-under2)
  q=np.array(q+[(-a,b) for a,b in q[::-1]][1:]);d=([5.5*(1-cos(a)) for a in np.linspace(0,pi/2,2)] if lod<3 else [0.])+[139.] # the lower front corner of each side is cut round, 5.5 mm (g1-chair-mech)
  low_=lambda u:12.4-(0 if u>=5.5 or lod>2 else 5.5-(5.5**2-(5.5-u)**2)**.5);sheet('box','enamel',np.array([[(a,-67+u,473.8-min(b,low_(u))) for a,b in q] for u in d]),least=(len(d) if lod<2 else 2,5),tol=(1.,1.,.25,.25)[lod])
  for u,w_ in((d[0],-1),(139.,1)): # cut edges of the sheet, front and rear
   e_=np.array([(a,-min(b,low_(u))) for a,b in q[:-1]]);e_=e_[::w_]if w_<0 else e_;poly(f'cut{int(u>0)}','enamel',np.array([(a,-67+u,473.8+b) for a,b in e_]),e_*[-w_,1])
  if lod<4: # end plate at the front carries the spring rod
   e=ring(90.2,19.4,5.5,(3,2,1,1)[lod]);loops_=np.array([[(a,y,473.7-b*.99) for a,b in e] for y in(-66,-63.5 if lod<3 else -65.9)]);lod<3 and sheet('front','enamel',loops_,least=(2,5));poly('front0','enamel',loops_[0][:-1][::-1],e[:-1][::-1]*[-1,1]);poly('front1','enamel',loops_[1][:-1],e[:-1])
 with part('sleeve',3):
  k=(3,1,0,0)[lod];q4=lambda w,h:np.array([(w/2,h/2),(-w/2,h/2),(-w/2,-h/2),(w/2,-h/2),(w/2,h/2)],float)
  o=ringc(63,15,2.4,k,1) if k else q4(63,15);i=ring(57.2,9.2,1.4,k) if k else q4(57.2,9.2);ys=(34,124);f=[Fr((0,y,494),(1,0,0),(0,0,1)) for y in ys] # tube the post slides in
  sheet('out','enamel',np.array([q(o[:,0],o[:,1]) for q in f]),grain='v',tol=.02);lod<3 and sheet('in','dark',np.array([q(i[:,0],i[:,1]) for q in f]),dens=.9,tol=.02)
  for n_,q in zip('ab',f):poly('end'+n_,'enamel',q(o[:-1,0],o[:-1,1]),o[:-1],[(q(i[:-1,0],i[:-1,1]),i[:-1])] if lod<3 else [])
 for s in(-1,1):bead(f'sleeve_weld{s}',[(s*31.6,36,487.4),(s*31.6,54,487.2),(s*31.6,71,487.4)],2.)
 with part('shaft',1):turn('s','zinc',[(0,-62.6),(3.4,-63.2),(5.4,-64),(7,-62.8),(7,62.8),(5.4,64),(3.4,63.2),(0,62.6)],Fr((0,-54,474),(0,1,0),(0,0,1)),20,shape=lambda t,r:1+(.13*cos(5*t) if r<6 else 0))
 for s in(-1,1):
  # side plate: deep behind, running forward to a point along the pan, open slot for the arm bar
  P_=[(74,461.5),(-58,461.5),(-118,507),(-118,515.6),(-4,515.6),(-4,484.6),(30,484.6),(30,515.6),(74,515.6)];x_=48.2 if s>0 else 51.2
  L=rounded([(a,b-490) for a,b in P_],[6,14,3,1.2,1.2,2.5,2.5,1.2,3],5 if lod<1 else 3)
  with part(f'side_plate{s}'):plate('e','enamel',L,3,Fr((s*x_,0,490),(0,1,0),(0,0,1)),.6,[circle(7.6,y,z-490,16) for y,z in RIV_] if lod<2 else ())
  for k_ in isl:
   if k_.startswith(f'side_plate{s}/'):isl[k_]['holes']=[] # rivets fill these holes
  for j,(y,z) in enumerate(RIV_): # rivets driven flat, their ends 1.4 mm down in the holes of the plate (g1-chair-mech: dark crescent of 5 px at the upper left)
   with part(f'side_rivet{s}{j}',1):turn('r','enamel',[(7.68,-1.4),(0,-1.4)],Fr((s*51.2,y,z),(0,s,0),(0,0,1)),16)
  with part(f'side_bolt{s}',1):turn('b','enamel',[(13.6,-.2),(13.6,1.9),(13.,2.5),(7.2,2.5),(6.8,2.1),(6.7,.25),(0,.25)],Fr((s*51.2,47,478.5),(0,s,0),(0,0,1)),24) # wide ring head behind them, 90 px high with an opening of 45 px
  mount(f'mount_arm{s}',s,515.9,505.6)
  k=down(s*92.4,-162.,512.7)
  with part(f'pan_star{s}',0):turn('w','zinc',[(0,-.4),(9.3,-.4),(9.3,.85),(9.15,1.),(0,1.)],k,24,shape=lambda t,r:1+(.05*cos(12*t) if r>8 else 0))
  bolt(f'pan_bolt{s}',k.at(0,0,1.),13,5.5,False)
 # tilt spring in front of the housing
 S=Fr((0,-67,474),(1,0,0),(0,0,1)) # third direction points to the front
 with part('spring_rod',3):turn('r','zinc',[(5,-1),(5,117.4),(4,118.8),(0,118.8)],S,16,tol=.5,dens=1.5)
 if lod<2:
  N_=(18,11)[lod];M_=int(7.2*N_);t=np.linspace(0,7.2,M_+1);w=t*2*pi;z=3.3+np.maximum(t-.4,0)*12.98;P=S(12.7*np.cos(w),12.7*np.sin(w),z);rad=np.stack([S.x*cos(a)+S.y*sin(a) for a in w]) # 6.6 mm wire, 32 across, one turn every 12.6 mm, closed end turn against the end plate of the housing, front one right against the eye plate (g1-chair-mech: 40 px a turn at .30 mm seen 25 degrees aslant = 13.3)
  with part('spring'):along('coil','zinc',circle(3.3,n=8 if lod==0 else 6),P,rad,least=(M_+1,(9 if lod==0 else 5)),tol=.01)
 with part('spring' if lod>1 else 'spring_solid',3):
  if lod>1:turn('c','zinc',[(0,0),(15.5,1),(15.5,91),(0,91.6)],S,12)
 with part('spring_eye',2): # cast plate square to the rod, its second hole stays empty
  plate('e','enamel',rounded([(47,-18.5),(47,18.5),(-18.5,18.5),(-18.5,-18.5)],[18]*4,(6,4,2,1)[lod]),13,S.at(0,0,91.6),1.8 if lod<2 else 0,[circle(8,29,0,18)] if lod<1 else (),tol=.7)
 with part('spring_collar',2):turn('c','enamel',[(11,104),(11,116.4)],S,18)
 with part('tension_handle',3): # cast grip: thick flat plate with three round arms, nearly straight between them
  q=[];rr_=[]
  for k in range(3):a=pi+k*2*pi/3;q+=[(52*cos(a),52*sin(a)),(22*cos(a+pi/3),22*sin(a+pi/3))];rr_+=[7,60]
  plate('n','enamel',rounded(q,rr_,(6,4,1,1)[lod]),15,S.at(0,0,116),2.6 if lod<2 else 0,[circle(15.4,0,0,24)] if lod<2 else (),tol=(.45,.9,.05,.05)[lod])
 for k_ in isl:
  if k_.startswith('tension_handle/'):isl[k_]['holes']=[] # the ring fills this hole, so no dark opening is painted where far levels close it
 if lod<2: # hexagon socket in a loose ring, sunk in the face
  with part('tension_ring',3,False):
   hx=lambda t:cos(pi/6)/cos((t+pi/6)%(pi/3)-pi/6)
   turn('nut','enamel',[(a,b+49) for a,b in [(10.8,67.2),(15.4,67.2),(15.4,80.),(12.5,80.),(12.3,81.),(11.6,81.8),(10.7,81.7),(9.9,80.8),(9.9,72.4),(0,72.4)]],S,24,tol=(.1,.5)[lod],shape=lambda t,r:hx(t) if r<10.2 else 1.)
 elif lod<3:
  with part('tension_ring',3,False):turn('nut','enamel',[(12.4,130.6),(12.4,131.5),(0,131.5)],S,24,least=8,tol=.3)
 # clamp knob under the sleeve
 k=down(0,100,486.8)
 with part('clamp_stud',3):turn('s','zinc',[(3.97,-.2),(3.97,21.6),(3.2,22.4),(0,22.4)],k,14,tol=.5,dens=1.5)
 with part('clamp_knob',3):turn('c','zinc',[(7.4 if lod<1 else 3.8,17.3),(16.6,17.7),(19.2,19.4),(20.9,21.8),(21.5,24.4),(20.5,24.6),(18.2,21.),(3.8,19)],k,(72,48,24,24)[lod],least=12,cap=True,shape=lambda t,r:1-.085*min(1,max(0,(r-16)/4.5))*(.5-.5*cos(12*t)),tol=.9)
 with part('clamp_washer',0):turn('w','zinc',[(3.8,14.9),(7.,14.9),(7.6,15.5),(7.6,16.7),(7.2,17.3),(3.8,17.35)],k,20,tol=.4)
# base ---------------------------------------------------------------------------------------------------------
LEGS=(90,162,234,306,18);RAD=269
def base():
 with part('column'):turn('tube','steel',([(0,447)] if lod>2 else [(37,440)])+[(37,447),(39.4,449),(42,446.4),(42,410),(41.1,409),(41.1,406.4),(42,405.4),(42,300),(42,181.8),(43.2,180.6),(43.4,179.),(42,172)],W,44,least=7)
 with part('column_cap',2):turn('cap','zinc',[(14,454.2),(22.4,454.3),(25.4,455.2),(29,456.2),(33.6,455.6),(39,452.8),(43.2,448.2),(45.4,442.6),(46,437),(45.8,432.2),(45,431),(43,431),(41.6,432.4)] if lod<2 else [(14,454.2),(30,456.2),(41,451),(46,440),(45.6,431),(36,431.4)],W,48,least=10,tol=.8 if lod<2 else .2)
 with part('stem',3):turn('s','zinc',[(13,446),(13,484)],W,24,tol=1,dens=2.2)
 with part('stem_collar',1):turn('c','zinc',[(12.8,453.),(18.4,453.2),(18.4,459.7),(17.7,460.4),(12.8,460.5)],W,28,tol=.4) # rides on a thrust washer in the column cap
 with part('stem_boss',1):turn('b','enamel',[(13.2,466),(17.6,466),(19,467.2),(19,483.9)],W,28)
 casting()
 with part('stem_end',1):turn('e','zinc',[(14,136),(14,114),(12.6,111.4),(9,109.4),(0,108.6)],W,28,dens=1.8)
 for i,a in enumerate(LEGS):
  t=radians(a);u=A(cos(t),sin(t),0);side=A(-sin(t),cos(t),0);caster(i,Fr((u[0]*RAD,u[1]*RAD,0),u,side).at(turn=(25,140,205,300,80)[i]-a),'A' if i in(0,2,3) else 'B')
def relax(P,turns=60):
 "Lay a curved grid flat with as little stretch as possible (as-rigid-as-possible)."
 h,w=P.shape[:2];q=P.reshape(-1,3);n=h*w;I=np.arange(n).reshape(h,w);a,b,c,d=(I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]);T=np.concatenate([np.stack(k,-1).reshape(-1,3) for k in((a,b,c),(a,c,d),(a,b,d),(b,c,d))])
 e1,e2=q[T[:,1]]-q[T[:,0]],q[T[:,2]]-q[T[:,0]];z=np.linalg.norm(np.cross(e1,e2),axis=1);k=z>1e-3;T,e1,e2,z=T[k],e1[k],e2[k],z[k];l=np.linalg.norm(e1,axis=1);X=np.zeros((len(T),3,2));X[:,1,0]=l;X[:,2,0]=(e1*e2).sum(1)/l;X[:,2,1]=z/l
 L=np.zeros((n,n));C=[]
 for i in range(3):
  j,o=(i+1)%3,(i+2)%3;u,v=X[:,i]-X[:,o],X[:,j]-X[:,o];ct=np.clip((u*v).sum(1)/z,.05,8.);C.append((i,j,ct));np.add.at(L,(T[:,i],T[:,i]),ct);np.add.at(L,(T[:,j],T[:,j]),ct);np.add.at(L,(T[:,i],T[:,j]),-ct);np.add.at(L,(T[:,j],T[:,i]),-ct)
 x=np.concatenate([np.zeros((h,1)),np.linalg.norm(np.diff(P,axis=1),axis=2).cumsum(1)],1);x=x-x[:,-1:]/2;y=np.concatenate([[0],np.linalg.norm(np.diff(P,axis=0),axis=2).mean(1).cumsum()]);U=np.stack([x.ravel(),np.repeat(y,w)],1);inv=np.linalg.inv(L+np.eye(n)*1e-6)
 for _ in range(turns):
  S=sum(ct[:,None,None]*np.einsum('ni,nj->nij',U[T[:,i]]-U[T[:,j]],X[:,i]-X[:,j]) for i,j,ct in C);u,_,v=np.linalg.svd(S);u[:,:,1]*=np.sign(np.linalg.det(u@v))[:,None];R=u@v;B=np.zeros((n,2))
  for i,j,ct in C:t=ct[:,None]*np.einsum('nij,nj->ni',R,X[:,i]-X[:,j]);np.add.at(B,T[:,i],t);np.add.at(B,T[:,j],-t)
  U=inv@(B+1e-6*U)
 return U.reshape(h,w,2)
def soften(P,Kv,C5,turns=70):
 "Evens out the fillets between the legs. Points only move square to the surface; across a valley the next leg is the mirror image."
 P=P.copy();n=np.array([-sin(C5),cos(C5),0]);m=np.array([-sin(C5),-cos(C5),0]);hub=slice(4,Kv)
 for _ in range(turns):
  Q=np.empty((len(P),P.shape[1]+2,3));Q[:,1:-1]=P;a=P[:,1];b=P[:,-2];Q[:,0]=a-2*(a@m)[:,None]*m;Q[:,-1]=b-2*(b@n)[:,None]*n
  U,V=Q[1:-1,2:]-Q[1:-1,:-2],Q[2:,1:-1]-Q[:-2,1:-1];N=np.cross(U,V);N/=np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-9)
  du,dv=np.linalg.norm(U,axis=2),np.linalg.norm(V,axis=2);w=(1/np.maximum(du,1)**2,1/np.maximum(dv,1)**2);D_=(w[0][...,None]*((Q[1:-1,2:]+Q[1:-1,:-2])/2-P[1:-1])+w[1][...,None]*((Q[2:,1:-1]+Q[:-2,1:-1])/2-P[1:-1]))/(w[0]+w[1])[...,None]
  M=(D_*N).sum(2,keepdims=True)*N*.5;k=np.zeros((len(P)-2,P.shape[1],1));k[3:Kv-1]=1;k[Kv-1:Kv+2,1:-1]=(np.array([.8,.5,.25])[:,None,None]);P[1:-1]+=M*k
 return P
def dense(P,k=5):
 "Smooth finer copy of a grid."
 def C(Y,m):
  n=len(Y);M=np.eye(n);R_=np.zeros_like(Y);M[0,1]=M[-1,-2]=-1 # end curvature carries on, so no flat strip at the borders
  for i in range(1,n-1):M[i,i-1:i+2]=1,4,1;R_[i]=6*(Y[i+1]-2*Y[i]+Y[i-1])
  c=np.linalg.solve(M,R_.reshape(n,-1)).reshape(Y.shape);t=np.linspace(0,n-1,(n-1)*m+1);i=np.minimum(t.astype(int),n-2);u=(t-i).reshape((-1,)+(1,)*(Y.ndim-1));v=1-u
  return v*Y[i]+u*Y[i+1]+((v**3-v)*c[i]+(u**3-u)*c[i+1])/6
 P=np.asarray(P,float);return C(C(P,k).swapaxes(0,1),3).swapaxes(0,1)
def casting():
 """Hub and five hollow legs as one casting. Every leg is a skin from valley to valley, so the hub flows into the legs, and each tip
 turns down into its own caster socket. Rows run outward, columns run across from one lower edge over the ridge to the other."""
 C5=36*pi/180
 # ridge (r, z), lower edge (r, half width, z), how leg-like the row is, how closed the tip is
 K=[((41.4,179.6),(41.4,179.6),0),((46.2,179.5),(46.2,179.5),0),((47.4,178.2),(47.4,178.2),0),((47.9,174.8),(47.9,174.8),0)]
 K=[(c,(e[0]*cos(C5),e[0]*sin(C5),e[1]),h,0) for c,e,h in K]
 for c,(ro,z),h in(((52,171.6),(50.2,169.6),.05),((59,169.4),(53.2,164.4),.18),((70,166.8),(56,158),.40),((82,163.8),(58,150.6),.62),((94,160.6),(59,142),.80)):K.append((c,(ro*cos(C5),ro*sin(C5),z),h,0))
 K+=[((99.5,158.8),(51.8,31.4,140.8),.88,0),((108,155.8),(70,27.4,138.2),.92,0),((124,149.8),(92,23.6,132.4),1,0),((150,139.6),(130,20.4,121.6),1,0),((184,126),(172,17.6,108.2),1,0),((216,113.2),(208,15.2,95.6),1,0),((239,104),(235,13.8,85.6),1,.0),((251,99.2),(243.5,13.4,83.6),1,.03),((259,96.),(248,13.1,81.8),1,.08),((266,93.2),(251.4,12.8,79.6),1,.18),((272.4,90.2),(253.8,12.6,77.2),1,.36),((277.6,86.4),(255.4,12.5,74.6),1,.62),((280.4,81.6),(256.2,12.5,71.8),1,.85),((281.3,76.4),(256.5,12.5,69.4),1,.97),((281.5,70),(256.5,12.5,67),1,1),((281.5,64),(256.5,12.5,64),1,1)]
 Kv,Kt,N=8,15,len(K)-1;w=np.linspace(-1,1,25);aw=np.abs(w)
 ix=np.rint(aw*12).astype(int);wide=A(0,.26,.5,.7,.84,.92,.955,.965,.972,.979,.986,.993,1)[ix];deep=A(0,.003,.01,.022,.045,.10,.20,.33,.46,.60,.73,.87,1)[ix] # flat top, small round edge, flat sides with a little draft
 def row(k):
  (rc,zc),(re,se,ze),h,q=K[k];ro=hypot(re,se);p=rc+(ro-rc)*w*w;hub=np.stack([p*np.cos(w*C5),p*np.sin(w*C5),zc+(ze-zc)*w*w],1)
  leg=np.stack([rc+(re-rc)*deep,np.sign(w)*wide*se,zc+(ze-zc)*deep],1);o=hub*(1-h)+leg*h
  if q:x=(rc+re)/2;f=(1-np.cos(pi*w))/2;cir=np.stack([rc+(re-rc)*f,(12.5 if k>14 else se)*np.sin(pi*w),zc+(ze-zc)*f],1);o=o*(1-q)+cir*q
  return o
 G_=soften(np.array([row(k) for k in range(N+1)]),Kv,C5);keep=([0,1,3,5,7,8,9,11,13,15,17,18,19,20,21,22,24],[0,3,5,8,9,11,13,15,18,21,24],[0,3,6,8,12,15,20,24],[0,8,15,18,21,24])[lod];flat_=relax(G_);low=[k for k in keep if Kv<=k<=Kt];tip=[k for k in keep if k>=Kt]
 # inside of the leg: 3.4 thick walls, a roof 5 under the skin, one stiffening rib
 iw=A(-1,-.99,-.9,-.10,-.07,.07,.10,.9,.99,1);roof=A(0,0,1,1,.2,.2,1,1,0,0)
 def under(k):
  e0,e1=G_[k][0],G_[k][-1];(rc,zc),(re,se,ze),h,q=K[k];t=3.4/max(se,1);f=np.where(np.abs(iw)>.95,np.sign(iw)*np.where(np.abs(iw)>.995,1,1-t),iw*(1-t)/.9*.94);d=roof*max(0,(zc-ze)-5.5)*(.70 if k==Kv else .8 if k==Kv+1 else .9 if k==Kv+2 else 1);j=np.clip(np.abs(iw),0,1)
  return np.stack([re+(rc-re)*d/max(1e-6,zc-ze)*.9*(0,.35,.8,1)[min(3,k-Kv)]+(0 if k>Kv else -(1-f*f)*(re-44)),f*abs(e1[1]),ze+d],1)
 if lod<2:
  f=under(Kv);zr=f[:,2].max();ir=np.abs(iw)<.2;yr=f[:,1];rv=hypot(f[0,0],f[0,1])-4.6
  def floor_(r_,out):
   q=np.where(np.abs(iw)>.95,out,r_);return np.stack([np.where(ir,np.sqrt(np.maximum(1,r_*r_-yr*yr)),q*np.cos(iw*C5)),np.where(ir,yr,q*np.sin(iw*C5)),np.where(np.abs(iw)<.08,zr*.8+f[:,2].min()*.2-5.,zr)],1)
  LOW=np.array([floor_(20.,20.),floor_(38.,rv)]+[under(k) for k in range(Kv,Kt+1)])
 in_=relax(LOW) if lod<2 else None # the folded inside is laid flat like the skin, or its walls pull the texture
 with part('casting'):
  for i,a in enumerate(LEGS):
   t=radians(a);pl=lambda P:np.stack([P[...,0]*cos(t)-P[...,1]*sin(t),P[...,0]*sin(t)+P[...,1]*cos(t),P[...,2]],-1)
   j_=A(0,2,4,6,7,8,9,10,12,14,15,16,17,18,20,22,24).astype(int) if lod<1 else np.arange(25);_,c=sheet(f'leg{i}','cast',pl(G_)[:,j_],tol=(.01 if lod<1 else 1.3),rows=keep,least=(2,(13,9,5,5)[lod]),flat=flat_[:,j_]);c=j_[c]
   if lod<1: # exact skin; up to the valley one more column from the mirrored neighbour leg, so both sides share one direction there
    X_,Y_=dense(G_),dense(flat_)-flat_.reshape(-1,2).min(0);m_=5*Kv+1
    def past(P,e,q_,f):
     o=2*P[:,e]-P[:,q_]
     if f:d_=A(cos(C5),f*sin(C5));b=P[:m_,q_,:2];o[:m_,:2]=2*(b@d_)[:,None]*d_-b;o[:m_,2]=P[:m_,q_,2]
     return o[:,None]
    fine(f'leg{i}',pl(np.concatenate([past(X_,0,1,-1),X_,past(X_,-1,-2,1)],1)),np.concatenate([past(Y_,0,1,0),Y_,past(Y_,-1,-2,0)],1))
   if lod<2:
    q=pl(under(Kt));poly(f'stop{i}','cast',q,under(Kt)[:,1:],dens=.6)
    sheet(f'low{i}','cast',pl(LOW),tol=.01,rows=[0,1]+[k-Kv+2 for k in low],least=(2,10),flat=in_,dens=.6) # recess and rib run on to the round boss
   else:
    E=np.array([[G_[k][0],G_[k][-1]] for k in range(N+1)]);sheet(f'low{i}','cast',pl(E),tol=.3,rows=low,least=(2,2),dens=.6);add_=pl(np.array([[0,0,141.]]+[E[Kv][0],E[Kv][1]]));poly(f'belly{i}','cast',add_,A((0,0),(40,-34),(40,34)),dens=.6)
   E=np.array([[G_[k][0],G_[k][-1]] for k in range(N+1)]);sheet(f'heel{i}','cast',pl(E),tol=.3,rows=tip,least=(2,2));b=G_[N][c[:-1]];poly(f'foot{i}','cast',pl(b),b[:,:2])
 with part('hub_boss',1):turn('b','cast',[(23.4,158),(23.4,141.6),(22.4,140.),(20.6,139.4),(18.8,139.8),(18.4,134),(17.4,133),(13.6,133)],W,28)
RW,AX,TOPZ=20.6,-15.,56. # wheel 1 5/8 in, how far it trails, top of the shell
def caster(i,c,v):
 """Hooded caster after g1-chair-caster: one stamped shell, round in front below the swivel, flat cheeks, one rounded crown falling to the
 rear; its lower edge runs slanting past the axle. c is the swivel axis. a = backwards, z = height."""
 h=lambda n:None if i==(0 if v=='A' else 1) else f'caster{0 if v=="A" else 1}_{n}'
 X=Fr(c(AX,0,RW),-c.x,(0,0,1)) # wheel plane: a backwards, b up, third direction along the axle
 with part(f'caster{i}_wheel',share=h('wheel')):turn('w','rubber',[(0,-9.6),(8.2,-9.6),(8.8,-10.6),(17.4,-10.6),(19.6,-9.4),(RW,-6.4),(RW,6.4),(19.6,9.4),(17.4,10.6),(8.8,10.6),(8.2,9.6),(0,9.6)] if lod<2 else [(0,-10.6),(18,-10.6),(RW,-6.4),(RW,6.4),(18,10.6),(0,10.6)],X,24,least=8,tol=.8,start=pi/2,dens=1.25)
 tc=np.radians([78,52,26,0,-26,-52,-78])
 def shell(o):
  "One wall, o mm inside the outer face: columns round the section, rows upwards."
  hw,rn,rc,top=14.4-o,13.2-o,4.2-max(0,o-.4),TOPZ-o;cr=lambda z:np.maximum(rc+.5,-6+(48.6-o)*np.sqrt(np.clip(1-np.where(z>18,(z-18.)/(top+.6-18.),(18.-z)/27.)**2,0,1)))
  col=[(1,0,0)]+[(1,hw-rc,0),(1,hw-rc+rc*sin(pi/4),rc*(1-cos(pi/4))),(1,hw,rc)]+[(2,hw,.62),(2,hw,.3),(2,hw,0)];side=[(4,hw-.5,1.),(4,hw-1.5,-.5)]
  m_=[(k,-q,w) for k,q,w in (col[:6]+side)[::-1]];col=col[:6]+side+[(3,t,0) for t in tc]+m_;R=[]
  for k,q,w in col:
   def at(z):
    if k==1:return cr(z)-w,q+0*z
    if k==2:s_=np.minimum(2.6,(cr(z)-rc)*.6);return s_+(cr(z)-rc-s_)*w,q+0*z
    if k==4:return w-(2.6-np.minimum(2.6,(cr(z)-rc)*.6))*(.75 if w>0 else .6),q+0*z
    return -rn*np.cos(q)+3.*cos(q)*np.clip((TOPZ-z)/22,0,1)**1.3,rn*np.sin(q)+0*z
   x0=38. if k==1 else (2.6+33.5*w if k==2 else w if k==4 else -rn*cos(q));zl=float(np.interp(x0,[-14,-5,8.2,21,38],[34,29.5,14.2,10.2,4.]));zl=zl if o<.1 else zl+.0
   u=np.sin(np.linspace(0,1,11)*pi/2);z=zl+(top-zl)*u;x,y=at(z);R.append(np.stack([x,y,z,(-rn*q if k==3 else (-1. if len(R)<len(col)/2 else 1.)*(rn*(tc[0]+cos(tc[0]))+x+hw-abs(q)))+0*z],1))
  return np.array(R).swapaxes(0,1)
 S,I_=shell(0.),shell(1.3 if lod<2 else 2.4);pos=lambda P:c(-P[...,0],P[...,1],P[...,2])
 with part(f'caster{i}_hood',share=h('hood'),orient=False):
  n_=S.shape[1];cols=([k for k in range(23) if k not in(4,7,15,18)],[0,1,2,5,8,11,14,17,20,21,22],[0,2,5,8,11,14,17,20,22],[0,2,5,11,17,20,22])[lod];cols=[min(k,n_-1) for k in cols];rows=(range(0,11),[0,2,4,6,8,10],[0,2,4,7,10],[0,4,8,10])[lod]
  few=[k for k in cols if lod or k not in(5,17)]
  cr_=([n_-3,n_-2,0,1,2] if lod<2 else [n_-3,0,2])[::-1];few=[k for k in few if 2<=k<=n_-3] # crown and cheeks are laid out apart: each lies flat
  sheet('crown','zinc',pos(S)[:,cr_],tol=.001,rows=list(rows),even=True,least=(2,len(cr_)))
  sheet('shell','zinc',pos(S)[:,few][:,::-1],tol=.001,flat=(S[...,[3,2]]*A(-1,1))[:,few][:,::-1],rows=list(rows),least=(2,len(few)))
  T_=pos(S[-1][cols[:-1]]);poly('top','zinc',T_,S[-1][cols[:-1]][:,:2]*A(-1,1))
  if lod<1:
   for k_,t_ in(('a',[3,5,6]),('b',[16,17,19])):
    for nm_,W_,g_ in(('shell','zinc',1),('inside','dark',-1)):Q_=(S if g_>0 else I_)[0][t_];sg=np.sign(Q_[0,1])*g_;poly('bend_'+nm_+k_,W_,pos(Q_),np.stack([Q_[:,0]*sg,Q_[:,2]],1),dens=1. if g_>0 else 1.3)
  if 1:
   sheet('inner_crown','dark',pos(I_)[:,cr_[::-1]],tol=.001,rows=list(rows) if lod<1 else [0,2,4,7,10] if lod<3 else [0,4,8,10],even=True,least=(2,len(cr_)),dens=1.3)
   sheet('inside','dark',pos(I_)[:,few],tol=.001,flat=I_[...,[3,2]][:,few],rows=list(rows) if lod<1 else [0,2,4,7,10] if lod<3 else [0,4,8,10],least=(2,len(few)),dens=1.3);Q_=pos(I_[-1][cols[:-1]]);poly('roof','dark',Q_,I_[-1][cols[:-1]][:,:2],dens=1.3)
   sheet('lip','zinc',np.array([pos(I_[0])[cols],pos(S[0])[cols]])[:,::-1],tol=.001,rows=[0,1],least=(2,len(cols)),dens=.6)
 with part(f'caster{i}_rings',share=h('rings')):
  turn('n','zinc',[(11.2,TOPZ-.2),(11.2,TOPZ+1.7),(13.2,TOPZ+1.8),(14.2,TOPZ+2.8),(13.5,TOPZ+4.),(9.8,TOPZ+4.7),(9.4,TOPZ+5.),(9.4,TOPZ+9)] if lod<2 else ([(6.,TOPZ-.4),(14.,TOPZ-.3)] if lod<3 else [(10.4,TOPZ-.6)])+[(14.,TOPZ+4.2)]+([(9.4,TOPZ+4.8)] if lod<3 else [])+[(9.4,TOPZ+9)],c,(24,24,32,48)[lod],**(dict(tol=.4) if lod<2 else dict(tol=.05,least=6,shape=lambda t,r:1.)))
 with part(f'caster{i}_studend',0,share=h('studend')):turn('e','zinc',[(3.35,20.9),(3.15,22.2),(2.5,22.7),(0,22.7)],X.at(0,0,0),12)
 for s_ in(-1,1):
  f=X.at(0,0,0) if s_>0 else Fr(X.o,X.x,-X.y);nm='nut' if s_>0 else 'head'
  (locknut(f'caster{i}_nut',f.at(0,0,13.6)) if nm=='nut' else bolt(f'caster{i}_{nm}',f.at(0,0,13.6),11.13,4.37,False,upto=1)) if not h('x') else shared_bolt(i,nm,f,h(nm))
def locknut(name,f): # 1/4 in nut 7/16 across flats and .328 high, round collar against the cheek as photographed on g1-chair-caster
 hx=lambda t:cos(pi/6)/cos((t+pi/6)%(pi/3)-pi/6)
 with part(name+'_hex',1):turn('n','zinc',[(5.4,-.1),(6.5,.7),(6.55,2.1),(6.1,2.8),(6.42,2.81),(6.42,7.9),(5.75,8.33),(3.9,8.33),(3.3,7.6)],f,12,shape=lambda t,r:hx(t) if r in(6.42,) else 1.,tol=.1)
def shared_bolt(i,nm,f,key):
 global part
 old=part
 def part(name,upto=3,orient=True):return old(name,upto,orient,key+('_hex' if name.endswith('_hex') else ''))
 try:locknut(f'caster{i}_nut',f.at(0,0,13.6)) if nm=='nut' else bolt(f'caster{i}_{nm}',f.at(0,0,13.6),11.13,4.37,False,upto=1)
 finally:part=old
def chair():
 FINE.clear();PLEAT.clear();seat();back();post();arms();tilt();base()
 if lod==0:np.savez(D/'art/fine.npz',pleat=np.array(PLEAT),**{k.replace('/','__')+'__'+n:a for k,v in FINE.items() for n,a in zip(('P','uv'),v)})

model=chair
