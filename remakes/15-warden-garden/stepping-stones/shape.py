"""Nine stepping stones down a garden slope, about 1 m each. Millimetres. Outline, slope of the sides, places, turns and tilts are the old model's, to the millimetre.
There it is one stone nine times; here three stones take turns, each with its own chipped edge and uneven top."""
PIECE=2600
FOOT=A((-445,-335),(42,-500),(400,-165),(407,265),(25,487),(-430,247));TOP=A((-328,-266),(9,-362),(285,-111),(287,189),(1,330),(-309,174));H=82.
#       foot in the room, direction of the stone's x and y
SET=[((-2433.9,4598.9,302.5),(.6799,-.733,-.0199),(.7326,.6802,-.0267)),((-1732.9,3270.9,257.8),(.6799,-.733,-.0206),(.7325,.6802,-.027)),((-1193.4,2024.4,233.1),(.9991,-.0005,-.0419),(.0009,1.,.0084)),
 ((-50.1,1444.6,177.6),(.9991,0,-.042),(.0004,1.,.0096)),((871.,101.8,123.3),(.9991,0,-.0426),(.0004,1.,.0092)),((1338.5,-1024.8,94.5),(.7314,.6819,-.0116),(-.6814,.7313,.0299)),
 ((1752.9,-2457.8,60.9),(.7316,.6817,-.012),(-.6811,.7315,.03)),((1950.,-3601.8,54.2),(.927,-.3736,-.0344),(.3735,.9276,-.0072)),((2515.9,-4671.2,18.2),(.6528,-.7571,-.0266),(.7566,.6533,-.0278))]
M=5 # steps per side
def outline(P):
 "The six-sided outline in 6 x M points: split stone keeps its crisp corners."
 return np.array([P[i]+(P[(i+1)%6]-P[i])*t for i in range(6) for t in np.arange(M)/M])
def wob(k,seed,amp):
 "Unevenness round the edge, the same at every level."
 g=np.random.default_rng(seed*31+k);n=6*M;return amp*(.25+.8*np.abs(g.standard_normal(n)))*(1-2*(np.arange(n)%2)) # in and out by turns: chips, no soft bulges
def rings(k):
 "(outline, height) from the foot to the middle."
 F_,T_=outline(FOOT),outline(TOP);d=T_-F_;nrm=F_/np.linalg.norm(F_,axis=1)[:,None];w=lambda i,a:wob(k,i,a)[:,None]*nrm
 z=lambda i,a:wob(k,i,a);c=A(-6.,-8.)
 L=[(F_,0*z(1,1.)),(F_+d*.22+w(2,5.),30.+z(3,2.5)),(F_+d*.62+w(4,6.),60.+z(5,3.)),(F_+d*.93+w(6,4.),78.+z(7,1.6)),(T_*.93+w(8,4.),H+3.+z(9,1.4)),(T_*.52+c,H-1.+z(10,2.2))]
 return L,A(*c,H-3.+wob(k,11,3.)[0])
def stone(i):
 o,x,y=SET[i];f=Fr(o,x,y);k=i%3;L,mid=rings(k);n=6*M
 # flat places: straight out from the middle, by true length along the stone
 C=[np.column_stack([q,z]) for q,z in L];U=[None]*6;U[5]=C[5][:,:2]
 for j in(4,3,2,1,0):st=np.linalg.norm(C[j]-C[j+1],axis=1);e=C[j][:,:2]-C[j+1][:,:2];U[j]=U[j+1]+e/np.maximum(np.linalg.norm(e,axis=1),1e-6)[:,None]*st[:,None]
 lo=np.concatenate(U).min(0);hi=np.concatenate(U).max(0);J=(range(6),(0,2,4,5),(0,4),(0,4))[lod];S=(range(n),[a*M+b for a in range(6) for b in(0,3)],range(0,n,M),range(0,n,M))[lod];S=list(S);m=len(S)
 V=np.concatenate([C[j][S] for j in J]);W_=np.concatenate([U[j][S] for j in J]);T=[]
 for a in range(len(J)-1):
  for b in range(m):c=(b+1)%m;T.append((a*m+b,a*m+c,(a+1)*m+c,(a+1)*m+b))
 last=[(len(J)-1)*m+b for b in range(m)]
 if lod<1: # one more ring of ten, then the middle
  q=np.array([C[5][b] for b in range(0,n,3)])*A(.45,.45,1.);u=q[:,:2];g=len(V);V=np.vstack([V,q,mid[None]]);W_=np.vstack([W_,u,mid[None,:2]])
  for b in range(10):
   a0,a1,a2,a3=[last[(3*b+t)%n] for t in range(4)];p,r=g+b,g+(b+1)%10;T+=[(a0,a1,p),(a1,a2,r,p),(a2,a3,r),(p,r,g+10)]
 else: # zigzag, so no corner carries too many triangles
  a,b=0,m-1
  while b-a>1:
   T.append((last[a],last[a+1],last[b]));a+=1
   if b-a>1:T.append((last[a],last[b-1],last[b]));b-=1
 with part(f'stone{"ABC"[k]}{i//3}',3,orient=False,share=f'stone{"ABC"[k]}'):
  add(f(V[:,0],V[:,1],V[:,2]),T,W_-lo,island('top',*(hi-lo),'stone','u',1.,M0))
def model():
 for i in range(9):stone(i)
