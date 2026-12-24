"""Twin alarm horn: two square flared horns at right angles, bolted to one six sided housing on a wall plate. Millimetres, mouths toward -y, wall at y 200, lowest point z 0. Every station of the flare, the housing and the block inside the mouth is measured on the old model."""
PIECE=600
STA=np.array([(0,294,289),(54,212,200),(123,150,145),(184,113,109),(246,82,76)],float) # distance behind the mouth, width, height
def flare(d):
 "Outer width and height at a distance behind the mouth, a smooth curve through the measured places."
 from numpy.polynomial import polynomial as q
 c=[q.polyfit(STA[:,0]/100,np.log(STA[:,i]),3) for i in(1,2)];return [float(np.exp(q.polyval(d/100,k))) for k in c]
CO=(range(21),(0,2,3,5,7,8,10,12,13,15,17,18,20),(0,5,10,15,20),(0,5,10,15,20)) # corners kept: the middle of each at every level
def rg(w,h,r):
 "Rounded square that starts in the middle of a corner, the same 20 points at every level."
 q=np.roll(ring(w,h,max(r,1.),4)[:20],-2,0);return np.vstack([q,q[:1]])
def horn(i,s):
 globals()['PIECE']=1300;cn=lambda w,h,r:corners(ring(w,h,r if lod<2 else 0,n));f=Fr((s*271.,-96.,144.5),(.7071,s*.7071,0),(0,0,1));n=(3,1,1,1)[lod]
 def rows(L,b=1):return np.array([f(a[:,0],a[:,1],0*a[:,0]-d) for d,w,h,r in L for a in[rg(w,h,r)]])[::b]
 o=(246,215,184,154,123,95,72,50,32,16,4) if lod<1 else (246,184,123,72,32,0) if lod<2 else (246,184,123,54,0) if lod<3 else (246,150,60,0)
 O=[(d,*flare(d),4+6*(1-d/246)) for d in o]
 with part(f'horn{i}',share='horn'):
  sheet('out','paint',rows(O),split=(5,10,15),tol=.01,rows=range(len(O)),cols=CO[lod])
  a,b=flare(0)
  if lod<2:sheet('lip','paint',rows([O[-1],(1,a-1.,b-1.,10),(0,a-4,b-4,9),(0,256,251,6),(1.5,253,248,5),(13,253,248,5)] if lod<1 else [O[-1],(0,256,251,6),(13,253,248,5)],-1),tol=.01,rows=range(6 if lod<1 else 3),cols=CO[lod],even=True)
  else:sheet('lip','paint',rows([(0,a,b,10),(0,254,249,5)],-1),tol=.01,rows=(0,1),cols=CO[lod],even=True)
  j=(13,28,46,68,92,120,155,196) if lod<1 else (13,32,72,123,196) if lod<2 else (0,32,80,123,196) if lod<3 else (0,60,123,196)
  I=[(d,flare(d)[0]-8-(8 if d<14 and lod<2 else 0),flare(d)[1]-8-(8 if d<14 and lod<2 else 0),6) for d in j]
  I[0]=(0,254,249,5) if lod>1 else (13,253,248,5)
  sheet('in','inner',rows(I,-1),split=(5,10,15),tol=.01,rows=range(len(I)),cols=CO[lod]);q=rg(I[-1][1],I[-1][2],6)[list(CO[lod])[:-1]];poly('end','inner',f(q[:,0],q[:,1],0*q[:,0]-196),q)
 with part(f'block{i}',share='block'): # the sound comes round this block, as in every folded horn
  L=[(199,60,56,3),(128,60,56,3),(124,76,71,4),(84,76,71,4),(82,74,69,3),(82,65,59,3),(70,65,59,3),(68,62.5,56.5,2)] if lod<1 else [(199,60,56,3),(126,60,56,3),(124,76,71,4),(82,76,71,4),(82,65,59,3),(68,64,58,3)] if lod<2 else [(199,64,60,3),(125,76,71,4),(68,66,60,2)]
  _,c=sheet('side','inner',rows(L),tol=.01,cols=CO[lod],rows=range(len(L)),even=True);q=rg(*L[-1][1:])[list(CO[lod])[:-1]];poly('face','inner',f(q[:,0],q[:,1],0*q[:,0]-68),q,dens=1.4)
 with part(f'flange{i}',share='flange'):plate('p','paint',ring(112,106,9,4) if lod<1 else ring(112,106,9,2) if lod<2 else ring(112,106,0),14.,f.at(0,0,-257.4),1.2)
 for k,(a,b) in enumerate(((-47,-44),(47,-44),(47,44),(-47,44))):
  with part(f'bolt{i}{k}',2,share='bolt'):turn('b','bolt',[(6.8,-.4),(6.8,3.6),(5.6,4.8),(0,5.)] if lod<2 else [(6.6,-.4),(5.8,4.8),(0,5.)],Fr(f(a,b,-243.4),f.x,f.y),n=12,tol=(.5,1,2,3)[lod],least=(3,2))
def housing():
 globals()['PIECE']=1300
 L=[(-95,198),(-151,145),(-30,24),(0,54),(30,24),(151,145),(95,198)]
 q=rounded(L,[4,5,4,3,4,5,4],(3,1,1,1)[lod]) if lod<2 else square(L)
 with part('house'):plate('h','paint',q,165.,Fr((0,0,62)),3.)
 f=Fr((0,200,144.5),(1,0,0),(0,0,1)) # z of this place points at the room
 with part('wallplate'):plate('w','paint',ring(262,112,14,4) if lod<1 else ring(262,112,14,2) if lod<2 else ring(262,112,0),7.,f,1.)
 for k,(a,b) in enumerate(((-118,-40),(118,-40),(118,40),(-118,40))):
  with part(f'lag{k}',2,share='bolt'):turn('b','bolt',[(6.8,-.4),(6.8,3.6),(5.6,4.8),(0,5.)] if lod<2 else [(6.6,-.4),(5.8,4.8),(0,5.)],Fr(f(a,b,7.),f.x,f.y),n=12,tol=(.5,1,2,3)[lod],least=(3,2))
def model():
 for i,s in enumerate((-1,1)):horn(i,s)
 housing()
