"""Sheet metal hood over a steel door: a folded box frame, open below, with a roof of two corrugated sheets that lap in the middle. Millimetres, underside at z 0, wall side toward -y, front toward +y. Built straight and turned at the end, because the game stores it turned by .87 degrees.
Width, depth, back and front height, the shallow curve of the roof, the ribs and the lap are the old model's. New: real ribs, sheet edges, an open underside with lips and two angle bars, a flashing along the wall, screws, rivets and wall bolts."""
def box(w,h,x=0,y=0):return A((x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2),(x-w/2,y-h/2),(x+w/2,y-h/2))
PIECE=3000
T_=np.arctan2(23.,1520.);CT,ST=cos(T_),sin(T_)
def turned(P):P=np.asarray(P,float);return np.stack([P[...,0]*CT-P[...,1]*ST,P[...,0]*ST+P[...,1]*CT,P[...,2]],-1)
def fr(o,x,y):return Fr(turned(o),turned(x),turned(y))
X,Y=760.2,704.6 # half width, half depth
CREST=np.polyfit((-Y,-235.,235.,Y),(299.,270.5,198.,92.5),3);crest=lambda y:np.polyval(CREST,y) # the old roof line; 15 mm lower at the wall, where the flashing lies on it
NW,XR,DEEP=20,759.,15.;PI_=2*XR/NW
XS=np.linspace(-XR,XR,NW*8+1);RB=(PI_**2/16+DEEP**2/4)/DEEP;TB=2*np.arctan(2*DEEP/PI_) # round arcs that meet halfway up, where the line is straight
_x=np.r_[RB*np.sin([0,TB/2]),PI_/2-RB*np.sin([TB/2,0])];_z=np.r_[RB*(1-np.cos([0,TB/2])),DEEP-RB*(1-np.cos([TB/2,0]))]-DEEP;_x=np.r_[_x,PI_-_x[-2::-1]];_z=np.r_[_z,_z[-2::-1]]
XS=np.r_[np.concatenate([-XR+PI_*k+_x[:-1] for k in range(NW)]),XR];WAVE=np.r_[np.tile(_z[:-1],NW),_z[0]] # valley at both ends, crest at 0
ARC=np.concatenate([[0],np.hypot(np.diff(XS),np.diff(WAVE)).cumsum()])
NC=NW*6;COLS=(list(range(NC+1)),list(range(NC+1)),[0]+[k for k in range(NC) if k%3]+[NC],list(range(0,NC+1,3)))
def roof(name,kind,ys,rows,up,edge=0,down=False,dens=1.,lip=0.):
 "Corrugated sheet. ys are all its rows, rows the ones each level keeps, edge its thickness where the front end shows."
 ys=np.asarray(ys,float);h=crest(ys)[:,None]+WAVE+up;P=np.stack([np.broadcast_to(XS,h.shape),np.broadcast_to(ys[:,None],h.shape),h],-1);uv=np.stack([np.broadcast_to(ARC,h.shape),np.broadcast_to(ys[:,None],h.shape)],-1);r=list(rows[lod])
 if edge:
  e=P[-1:].copy();e[...,2]-=edge;P=np.concatenate([P,e]);t=uv[-1:].copy();t[...,1]+=edge+1;uv=np.concatenate([uv,t]);r+=[len(ys)] if lod<1 else []
 c=COLS[lod]
 if lip: # the outer ribs are turned down onto the side sheets
  a,b=P[:,:1].copy(),P[:,-1:].copy();a[...,2]-=lip;b[...,2]-=lip;P=np.concatenate([a,P,b],1);a,b=uv[:,:1]-A(lip,0),uv[:,-1:]+A(lip,0);uv=np.concatenate([a,uv,b],1);c=[0]+[k+1 for k in c]+[NC+2]
 if down:P=P[:,::-1];uv=uv[:,::-1]*A(-1,1);c=[NC-k for k in c][::-1]
 sheet(name,kind,turned(P),tol=.001,rows=r,cols=c,flat=uv,dens=dens)
UP,LOW,UND=(-701.8,-470.,-235.,45.),(-20.,235.,470.,Y),(-701.8,-235.,12.,235.,Y-.1)
def roofs():
 with part('upper',orient=False):roof('s','roof',UP,((0,2,3),(0,2,3),(0,2,3),(0,3)),2.4,2.,lip=4.4)
 with part('lower',orient=False):roof('s','roof',LOW,((0,1,3),(0,1,3),(0,1,3),(0,3)),0.,1.9,lip=2.)
 with part('under',orient=False):roof('s','under',UND,((0,1,3,4),(0,1,3,4),(0,1,3,4),(0,4)),-2.,0,True,.55)
def frame():
 n=np.array((-Y,-470.,-235.,0.,235.,470.,694.));top=crest(n)-DEEP-2.4
 for i,s in enumerate((-1,1)):
  F=fr((s*(X-2.6),0,0),(0,s,0),(0,0,1));a=s*n;L=np.column_stack([a,top]);L=L[::-1] if s>0 else L;L=np.vstack([[(a.min(),0.),(a.max(),0.)],L,[(a.min(),0.)]])
  with part(f'side{i}'):plate('p','steel',L,2.6,F,.8,under='inner')
 w=X-2.6;zf=crest(694.)-DEEP-2.4;zb=crest(-Y)+3.8
 with part('front'):plate('p','steel',box(2*w,zf-.2,0,zf/2),2.6,fr((0,691.4,0),(-1,0,0),(0,0,1)),.8,under='inner')
 with part('back'):plate('p','inner',box(2*w,zb-.2,0,zb/2),2.6,fr((0,-Y,0),(-1,0,0),(0,0,1)),.8,under='steel')
 a,b,e=w-.3,691.,-Y+2.9;k=26.
 for nme,q in(('f',[(-a,b),(-a+k,b-k),(a-k,b-k),(a,b)]),('b',[(-a,e),(a,e),(a-k,e+k),(-a+k,e+k)]),('l',[(-a,e),(-a+k,e+k),(-a+k,b-k),(-a,b)]),('r',[(a,e),(a,b),(a-k,b-k),(a-k,e+k)])):
  q=np.array(q+q[:1]);q=q if (q[:-1,0]*q[1:,1]-q[1:,0]*q[:-1,1]).sum()>0 else q[::-1]
  with part('lip'+nme):plate('p','inner',q,2.2,fr((0,0,0),(1,0,0),(0,1,0)),0,under='steel')
def bars():
 for i,y in enumerate((-235.,235.)):
  g=(crest(y+1)-crest(y-1))/2;c=1/np.hypot(1,g);t,h=3.2,32.;S=[(0,0),(0,-h),(t,-h),(t,-t),(h,-t),(h,0)];z=crest(y)-DEEP-2.3-(crest(y)-np.interp(y,(-701.8,Y-.1),(crest(-701.8),crest(Y-.1)))+.6 if lod>2 else 0)
  with part(f'bar{i}'):along('b','inner',np.array([(a_-h/2,b_) for a_,b_ in S+S[:1]]),turned([(-X+2.7,y,z),(X-2.7,y,z)]),turned((0,c,g*c)),dens=.8)
def flashing():
 y1=-642.;up=5.4;o=[(-Y,314.),(-Y+4.,314.),(-Y+7.,crest(-Y+7)+up+3.),(-Y+11.,crest(-Y+11)+up),(y1,crest(y1)+up),(y1+2.,crest(y1)-4.),(y1,crest(y1)-4.),(y1-1.2,crest(y1)+3.4),(-Y,crest(-Y)+3.4)]
 S=np.array([(y+Y,z) for y,z in o]+[(0.,314.)])
 with part('flashing'):along('b','flash',S,turned([(-X,-Y,0),(X,-Y,0)]),turned((0,1,0)),tol=.4)
def dome(name,kind,f,r,h,n):
 if lod>1:q=circle(r,n=4)[:-1];poly(name+'_f',kind,f(q[:,0],q[:,1],.0),q);return
 k=n[lod];q=circle(r,n=k);i=q*.62;sheet(name+'_e',kind,np.array([f(a[:,0],a[:,1],z) for a,z in((q,-.6),(q,h*.35),(i,h))][0 if lod<1 else 0:]),grain='u',tol=.001,rows=(0,1,2) if lod<1 else (0,2),cols=range(k+1),even=True);poly(name+'_t',kind,f(i[:-1,0],i[:-1,1],h),i[:-1])
def screws():
 for j,(y,u) in enumerate(((-235.,2.4),(22.,2.4),(235.,0.),(668.,0.))):
  g=(crest(y+1)-crest(y-1))/2
  for i,k in enumerate((1,5,10,14,18)):
   f=fr((-XR+PI_*(k+.5),y,crest(y)+u-(.3 if lod<2 else DEEP-(DEEP+_z[2])-.2 if lod<3 else -.2)),(1,0,0),(0,1,g)).at(turn=17+(53*(5*j+i))%60);n=f'screw{j}{i}';stamp_(n,f,9.,'lead')
   with part(n,2,face=f.z if lod>1 else None):
    dome('w','lead',f,9.,2.6,(12,5))
    if lod<1:t=np.linspace(0,2*pi,7);R=3.6;sheet('h','hard',np.array([f(R*np.cos(t),R*np.sin(t),z) for z in(1.,7.)]),grain='u',tol=.001,cols=range(7),rows=(0,1));t=t[:-1];poly('c','hard',f(R*np.cos(t),R*np.sin(t),7.),R*np.stack([np.cos(t),np.sin(t)],1))
def rivets():
 L=[]
 for s in(-1,1):
  for y,zz in((676.,(18.,56.)),(-Y+18.,(24.,100.,176.,252.))):L+=[((s*X,y,z),(0,s,0)) for z in zz]
 for j,(o,x) in enumerate(L):
  f=fr(o,x,(0,0,1));stamp_(f'rivet{j}',f,4.6,'steel')
  with part(f'rivet{j}',share='rivet',face=f.z if lod>1 else None):dome('r','steel',f,4.6,2.8,(12,6))
def bolts():
 for i,x in enumerate((-620.,-310.,0.,310.,620.)):bolt(f'bolt{i}',fr((x,-Y+2.6,150.),(-1,0,0),(0,0,1)).at(turn=11+37*i),17.,9.,kind='hard')
def model():roofs();frame();bars();flashing();screws();rivets();bolts()
