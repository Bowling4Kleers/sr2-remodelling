"""One section of a painted picket fence: post, ten boards, two rails. Millimetres, boards toward -y, ground at z 0.
Sizes and places are the old model's. New: worn long edges, a sloped post top, five different boards (each used twice) that stand a little uneven, one with its point broken off."""
PIECE=2600
XS=[-1003.5+227.*i for i in range(10)];Z0,ZS,Z1=92.,1206.,1294.
#      tilt in degrees, length change, side step
SET=[(.25,0,0),(-.45,-5,2),(.10,3,-2),(.55,-8,1),(-.20,0,3),(-.35,-4,-3),(.40,0,-1),(-.10,-7,2),(.20,-2,0),(-.50,-6,-2)]
#      tip sideways, shoulder left and right, foot left and right
VAR=[(0,0,3,0,2),(5,-6,2,3,0),(-4,4,-5,0,4),(3,0,6,2,3),(-6,-3,0,4,0)]
def board(i):
 k=i%5;t,s_sl,sr,fl,fr=VAR[k];x0=XS[i];w=68.;P=[(-w,fl),(w,fr),(w,1114+sr),(t,1202-2*abs(t)*.3),(-w,1114+s_sl)]
 if k==3:P[3:4]=[(t+21,1172),*([(t+7,1166)] if lod<2 else []),(t-9,1181)] # the broken point
 P=np.array(P,float);n=len(P);c=np.vstack([P,P[:1]]);I=inset(c,1.)-c;I[-1]=I[0];a,dz,dx=SET[i];ca,sa=cos(np.radians(a)),sin(np.radians(a));u=np.append(0,np.hypot(*np.diff(c,axis=0).T)).cumsum()
 def at(q,y):x,z=q[:,0],q[:,1]-557.;return np.column_stack([x0+dx+x*ca-z*sa,0*x+y,Z0+557.+dz+x*sa+z*ca])
 g=4. if lod<1 else 0.;rows=[(g,-46.),(0.,-46.+g),(0.,-14.)] if g else [(0.,-46.),(0.,-14.)];R=np.array([at(c+I*b,y) for b,y in rows])
 with part(f'board{"ABCDE"[k]}{i//5}',3,orient=False,share=f'board{"ABCDE"[k]}'):
  # the rim in one strip per edge, so the grain runs straight along every side
  names=['r0','r1','r2',*('q3','q4')[:n-5],'r3','r4']
  for j in range(n):sheet(names[j],'board',R[::-1,j:j+2],tol=.001,rows=range(len(rows)),cols=(0,1),flat=np.array([np.column_stack([(u[j:j+2]),(0*u[j:j+2]-y+b)]) for b,y in rows[::-1]]),dens=.8)
  f=P+I[:-1]*g;poly('front','board',at(f,-46.),f);poly('back','board',at(P,-14.),P*A(-1,1),dens=.8)
def beam(n,kind,x0,x1,y0,y1,z0,z1,b,down,share=None):
 "Sawn length along x with four worn edges."
 b=b if lod<1 else 0.;S=[(y0,z1-b),(y0,z0+b),(y0+b,z0),(y1-b,z0),(y1,z0+b),(y1,z1-b),(y1-b,z1),(y0+b,z1),(y0,z1-b)] if b else [(y0,z1),(y0,z0),(y1,z0),(y1,z1),(y0,z1)];S=np.array(S);v=np.append(0,np.hypot(*np.diff(S,axis=0).T)).cumsum();X=A(x0,x1)
 with part(n,3,share=share):
  sheet('s',kind,np.array([[(x,y,z+down*(x>0)) for x in X] for y,z in S]),tol=.001,rows=range(len(S)),cols=(0,1),flat=np.array([[(x,-q) for x in X] for q in v]),grain='u')
  q=S[:-1];poly('e1','sawn',np.column_stack([0*q[:,0]+x1,q[:,0],q[:,1]+down]),q)
  if lod<3:poly('e0','sawn',np.column_stack([0*q[:,0]+x0,q]),q*A(-1,1)) # sits inside the post, dropped far away
def post():
 b=5. if lod<1 else 0.;x0,x1,y0,y1=-1226.,-1116.,-44.,46.;S=np.array([(x0+b,y0),(x1-b,y0),(x1,y0+b),(x1,y1-b),(x1-b,y1),(x0+b,y1),(x0,y1-b),(x0,y0+b),(x0+b,y0)] if b else [(x0,y0),(x1,y0),(x1,y1),(x0,y1),(x0,y0)],float);u=np.append(0,np.hypot(*np.diff(S,axis=0).T)).cumsum();m=A((x0+x1)/2,(y0+y1)/2)
 with part('post',3,orient=False):
  sheet('s','post',np.array([[(x,y,z) for x,y in S] for z in(0.,1213.)]),tol=.001,rows=(0,1),cols=range(len(S)),flat=np.array([np.column_stack([u,0*u+z]) for z in(0.,1213.)]))
  T=np.array([[(x,y,1213.) for x,y in S],[(*m,1239.)]*len(S)]) # four sloped faces
  sheet('cap','post',T,tol=.001,rows=(0,1),cols=range(len(S)),flat=np.array([S,np.tile(m,(len(S),1))]));q=S[:-1];poly('foot','sawn',np.column_stack([q,0*q[:,0]]),q*A(-1,1),dens=.5)
def model():
 post()
 for i in range(10):board(i)
 beam('railA','rail',-1171.,1226.,-14.,15.,857.,1010.,3.,-2.);beam('railB','rail',-1171.,1226.,-14.,15.,289.,442.,3.,3.)
