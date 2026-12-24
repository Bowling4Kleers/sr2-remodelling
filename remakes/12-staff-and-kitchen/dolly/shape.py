"""Two wheel hand truck: one steel tube bent to a loop, three curved flat bars, toe plate, axle on flat braces, solid rubber wheels. Millimetres, toe plate toward -y, floor at z 0. Every place is measured on the old model; tube, bent bars, wheels and rounded plate follow the photos."""
C0=-2.;HW=187.5;R=15.5;AY,AZ=78.7,99.6
def lean(s):
 "Side view of the frame by length: place, and the direction square to the tube."
 z0,r,a=1000.,95.,radians(46.7);l=r*a
 if s<=z0:return A(0,-29.5,s),A(0,1,0)
 b=min((s-z0)/r,a);p=A(0,-29.5+r*(1-cos(b)),z0+r*sin(b));t=A(0,sin(b),cos(b))
 return p+max(0,s-z0-l)*t,A(0,cos(b),-sin(b))
def frame():
 top=1000+95*radians(46.7)+351.;r=66.;a=np.linspace(0,pi/2,9)
 L=[(-HW,6.),(-HW,1000.)]+[(-HW,1000+95*radians(46.7)*f) for f in(.2,.4,.6,.8,1)]+[(-HW+r-r*cos(t),top-r+r*sin(t)) for t in a];L=L+[(-x,s) for x,s in L[::-1]]
 P=[];N=[]
 for x,s in L:p,n=lean(s);P.append(p+A(C0+x,0,0));N.append(n)
 if lod>2:J_=(0,2,5,7,9,11,13,15);J_=[*J_,*(len(P)-1-i for i in J_[::-1])];P=[P[i] for i in J_];N=[N[i] for i in J_]
 q=circle(R*(1.012,1.012,1.05,1.1)[lod],n=14 if lod<3 else 4)
 with part('frame'):along('tube','steel',q,P,N,tol=(.9,.9,.6,.01)[lod],least=(6,5),grain='v',caps=False)
def bars():
 x=np.linspace(-183,183,11)
 for i,z in enumerate((324.,607.,890.)):
  with part(f'bar{i}',share='bar'):along('b','steel',ring(32,5.5,1.4,2) if lod<2 else ring(32,5.5,0),[(C0+a,-27.5+18.5*(1-(a/183)**2),z) for a in x],(0,0,1),tol=.8,least=(3,5),grain='v',caps=False)
def plate_():
 L=rounded([(-267,-233),(267,-233),(267,-3),(-267,-3)],[24,24,5,5],6 if lod<1 else 3 if lod<2 else 1)
 with part('toe'):plate('toe','steel',L,8.5,Fr((1,0,.6)),1.4)
def braces():
 for i,sx in enumerate((-1,1)):
  for j,(z,w) in enumerate(((14.,25.),(226.,25.))):
   a=A(-29.5,z);b=A(AY,AZ);d=unit(b-a);n=A(-d[1],d[0])*w/2;L=np.array([a-n,b-n,b+n,a+n,a-n])
   with part(f'brace{i}{j}',share=f'brace{j}'):plate('b','steel',L,7.,Fr((C0+sx*186.5-3.5,0,0),(0,1,0),(0,0,1)),.8)
 with part('axle'):turn('t','steel',[(R+.7,-243),(R+.7,243)],Fr((0,AY,AZ),(0,1,0),(0,0,1)),n=16,tol=1.6,grain='v')
def wheels():
 for i,s in enumerate((1,-1)):
  f=Fr((s*262.,AY,AZ),(0,s,0),(0,0,1))
  with part(f'tyre{i}',share='tyre'):turn('t','rubber',[(64,-17),(67,-20.2),(72,-22),(85,-22),(90.5,-20.8),(95,-18),(98,-13.6),(99.5,-7),(99.5,7),(98,13.6),(95,18),(90.5,20.8),(85,22),(72,22),(67,20.2),(64,17)],f,n=32,tol=(1.7,1.7,.8,1.)[lod])
  with part(f'rim{i}',share='rim'):turn('r','rim',[(12,-20),(20,-20),(24,-12),(34,-8),(58,-12),(62,-19.5),(66.5,-19.5),(66.5,19.5),(62,19.5),(58,12),(34,8),(24,13),(20,22.5),(12.5,22.5),(12.5,25.),(9.5,27.6),(0,28.)],f,n=32,tol=(1.7,1.7,.8,1.6)[lod])
def model():frame();bars();plate_();braces();wheels()
