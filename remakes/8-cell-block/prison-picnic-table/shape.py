"""Heavy picnic table: three wide top planks and two benches of two planks on two frames of bent galvanized pipe. Millimetres, long side along x, floor z 0. Planks, pipes, loops and cross pipes stand where the old model has them."""
PIECE=2400
XF=872. # middle of the end frames
CUT=lambda n:tuple(k*(n+1)+e for k in range(4) for e in((0,n) if n else (0,)) if k*(n+1)+e)
def plank(name,share,cx,cy,w,t,top,turned=False):
 "One plank with worn round edges; a turned copy lies the other way round so that its marks do not repeat."
 n=(3,1,0,0)[lod];s=-1 if turned else 1;r0=8.
 def B(i,z):q=ring(2210-2*i,w-2*i,max(r0-i,.6) if n else 0,max(n,1));return np.stack([cx+s*q[:,0],cy+s*q[:,1],0*q[:,0]+z],1),q
 arc=[(6.5*(1-sin(a)),6.5*(1-cos(a))) for a in np.radians([0,30,60,90])] if lod<1 else [(6.5*.6,0),(0,3.6)]
 R=[(5.,top-t),(0,top-t+5)]+[(i,top-d) for i,d in reversed([(a,b) for a,b in((6.5,0),(3.25,.9),(.9,3.25),(0,6.5))])] if lod<1 else [(0,top-t),(0,top-4),(4,top)] if lod<2 else [(0,top-t),(0,top)]
 with part(name,share=share):
  P=np.array([B(i,z)[0] for i,z in R]);_,c=sheet('e','wood',P,tol=.01,rows=range(len(R)),grain='u',split=CUT(n) if n else (),dens=.7)
  for k,m,d in((0,'low',.42),(len(R)-1,'top',1.)):a,q=B(*R[k]);poly(m,'wood',a[c[:-1]],q[c[:-1]],dens=d)
def loop_pipe(i,sx,sy):
 "Bent pipe: inner leg up to the top, flat run on the floor, outer leg up to the bench."
 r=102.;z0=26.5;yi,yo=262.5,744.5;m=(10,4,2,2)[lod];a=np.linspace(0,pi/2,m+1);p=[(yi,715.5)]+[(yi+r*(1-cos(t)),z0+r*(1-sin(t))) for t in a]+[(yo-r*(1-sin(t)),z0+r*(1-cos(t))) for t in a]+[(yo,381.5)]
 with part(f'loop{i}',share='loop'):along('p','zinc',circle((26.5,26.5,27.,30.)[lod],n=(20,10,8,4)[lod]),[(sx*XF,sy*y,z) for y,z in p],(sx,0,0),tol=.05,least=(len(p),4),dens=.85)
def angle(name,share,x,s,y0,y1,top):
 "Angle strip: flat leg under the planks, the other one beside the pipe."
 L=np.array([(-29.7,0),(21.3,0),(21.3,-3.2),(-26.5,-3.2),(-26.5,-51),(-29.7,-51),(-29.7,0)],float) if lod<2 else np.array([(-29.7,0),(21.3,0),(-29.7,-51),(-29.7,0)],float)
 with part(name,share=share):plate('a','zinc',L*A(s,1),y1-y0,Fr((x,y1 if s>0 else y0,top),(1,0,0),(0,0,1)) if s>0 else Fr((x,y1,top),(1,0,0),(0,0,1)),0,dens=.9)
def bolt_(i,x,y,z,sh):
 with part(f'bolt{i}',2,share='bolt'):turn('d','bolt',[(10.5,-.6),(8.4,2.9),(0,4.4)] if lod<2 else [(10,-.6),(0,4)],Fr((x,y,z),(1,0,0),(0,1,0)),n=(12,8,4,4)[lod],tol=.001,shape=lambda t,r:1.) if lod<1 else turn('d','bolt',[(10.5,-.6),(8.4,2.9),(0,4.4)] if lod<2 else [(10,-.6),(0,4)],Fr((x,y,z),(1,0,0),(0,1,0)),n=(12,16,16,16)[lod],tol=.001,shape=lambda t,r:1.)
def model():
 for i,y in enumerate((-284.,2.,286.)):plank(f'top{i}',None,0,y,250,29,747.)
 for k,(a,b) in enumerate(((-1,True),(1,False))):plank(f'benchin{k}','benchin',0,a*713.8,150,24,407.,b);plank(f'benchout{k}','benchout',0,a*884.,150,24,407.,b)
 for i,(sx,sy) in enumerate(((-1,-1),(-1,1),(1,-1),(1,1))):loop_pipe(i,sx,sy)
 for i,s in enumerate((-1,1)):
  with part(f'cross{i}',share='cross'):along('p','zinc',circle(17.5,n=(16,8,5,4)[lod]),[(s*XF,-246.,296.),(s*XF,246.,296.)],(s,0,0),tol=.05,dens=.9)
  angle(f'ang{i}','ang',s*XF,s,-405,405,717.9)
  for j,q in enumerate((-1,1)):angle(f'angb{i}{j}','angb',s*XF,s,q*799-160,q*799+160,382.9)
  with part(f'brace{i}',share='brace'):along('p','zinc',circle(14.,n=(14,7,4,3)[lod]),[(s*(XF-12),0,300.),(s*330.,0,700.)],(0,1,0),tol=.05,dens=.8)
 with part('batten'):plate('b','zinc',ring(60,740,0),22.,Fr((0,2.,696.5),(1,0,0),(0,1,0)),1.2,dens=.7)
 with part('rail'):plate('b','zinc',ring(720,34,0),5.,Fr((0,0,692.),(1,0,0),(0,1,0)),.8,dens=.7)
 B=[(s*XF-s*4,y+d,747.) for s in(-1,1) for y in(-284.,2.,286.) for d in(-80,80)]+[(0.,y+d,747.) for y in(-284.,2.,286.) for d in(-80,80)]+[(s*XF-s*4,t*y+d,407.) for s in(-1,1) for t in(-1,1) for y in(713.8,884.) for d in(-42,42)]
 for i,(x,y,z) in enumerate(B):bolt_(i,x,y,z,'')
