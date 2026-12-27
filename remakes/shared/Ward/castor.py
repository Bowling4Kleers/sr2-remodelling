"""Light swivel castor with a bolt hole, for every ward stand and cart: exec this file in shape.py, then castor(number, frame).
Millimetres from Blickle's data sheet LRA-TPA 50G (wheel 50 by 19, height 69, offset 23, head 43): https://docs.rs-online.com/a2e2/A700000016162150.pdf ,
head and fork from its section drawing. frame: origin on the floor under the swivel axis, x points ahead, z up; the wheel trails behind. k scales the whole castor."""
def castor(n,f,k=1.,zinc='zinc',tread='tread',hub='hub',pre='castor',bolts=True):
 g=lambda x,y,z:f(np.asarray(x,float)*k,np.asarray(y,float)*k,np.asarray(z,float)*k);AX=25.;F=23.
 # fork: side seen from above, a flat cheek that runs into a round housing
 xs=[-31.3,-30.,-26.,-18.,-14.6] if lod<1 else [-31.3,-27.,-17.] if lod<3 else [-31.3,-23.]
 cy=lambda x:13.+max(0,x+18.)*.42;a=np.radians(np.linspace(126,-126,(17,11,8,5)[lod]));A_=[(x,cy(x)) for x in xs]
 P=np.array(A_+[(19.2*cos(b),19.2*sin(b)) for b in a]+[(x,-y) for x,y in A_[::-1]]);q=len(A_);m=len(P)
 cut=lambda x:AX-np.sqrt(max(0,8.3**2-(x+F)**2)) if x<-14.8 else float(np.interp(x,[-14.7,-5,3.2,7.5,13,19.2],[20.,31.,39.6,44.,50.3,56.]))
 lo=np.array([cut(x) for x,_ in P]);T_=np.gradient(P,axis=0);T_/=np.linalg.norm(T_,axis=1)[:,None];nn=np.stack([-T_[:,1],T_[:,0]],1);nn*=np.sign((nn*(P+[14,0])).sum(1))[:,None];I=P-nn*1.9
 lean=lambda X,z:X+np.where(X<-26,(np.asarray(z)-AX)*.145*np.clip((-26-X)/5.3,0,1),0) # the free edge leans
 c=np.arange(m);side=(c<q)|(c>=m-q);top=[(np.where(side,2.4,0),np.where(side,56.7,60.)),(np.where(side,.7,0),np.where(side,56.,58.)),(np.zeros(m),np.where(side,54.,56.3))]
 if lod:top=top[::2]
 R=[g(lean(P[:,0]-nn[:,0]*d,z),P[:,1]-nn[:,1]*d,z) for d,z in top]+[g(P[:,0],P[:,1],np.minimum(lo,55.9))]
 G=[g(lean(I[:,0],54.8),I[:,1],np.full(m,54.8)),g(I[:,0],I[:,1],np.minimum(lo,54.7))]
 with part(f'{pre}_fork{n}',3):
  ul=np.concatenate([[0],np.linalg.norm(np.diff(P,axis=0),axis=1).cumsum()])*k;fl=lambda Z,s_=1:np.stack([np.stack([s_*ul,-np.asarray(z)*k],1) for z in Z]) # texture lies along the bent strip and straight up
  S_=lambda nm,X,fl_=None:sheet(nm,zinc,np.array(X),tol=.001,least=np.array(X).shape[:2],flat=fl_)
  up=[np.full(m,54.8+2.+(len(top)-j)*1.) for j in range(len(top))];S_('o',R,fl(up+[np.minimum(lo,55.9)]));S_('i',G[::-1],fl([np.minimum(lo,54.7),np.full(m,54.8)],-1)[:, :]*[1,-1]*[-1,1]*[-1,1]);S_('low',[R[-1],G[-1]]);J=[G[0]]*(len(R)-1)+[G[1]];S_('ta',[[r[0] for r in R],[r[0] for r in J]]);S_('tb',[[r[-1] for r in R],[r[-1] for r in J]])
 with part(f'{pre}_deck{n}',2 if lod<3 else 3):
  E=[(lean(np.array(x),56.7)+0.,y-2.4) for x,y in A_[:1]];E=[(-26.6,cy(-31)-2.3),(-13,12.6)]+[(17.6*cos(b),17.6*sin(b)) for b in np.radians(np.linspace(120,-120,(11,8,6,5)[lod]))]+[(-13,-12.6),(-26.6,-cy(-31)+2.3)]+([(-25.4,-5),(-25.,0),(-25.4,5)] if lod<2 else []);E=np.array(E+E[:1])*k
  if ((E[:-1,0]*E[1:,1])-(E[1:,0]*E[:-1,1])).sum()<0:E=E[::-1]
  plate('d',zinc,E,1.9*k,Fr(g(0,0,54.8),f.x,f.y),0,tol=.4)
 with part(f'{pre}_head{n}',3):turn('h',zinc,[(r*k,z*k) for r,z in [(18.4,58.9),(21.5,58.9),(21.5,63.8),(20.6,64.9),(19.2,65.6),(18.6,67),(17.2,68.4),(14.8,69),(8,69)]],f,28,tol=(.5,1.,1.2,1.4)[lod])
 X=Fr(g(-F,0,AX),-f.x,(0,0,1));mm=lambda L:[(a_*k,b_*k) for a_,b_ in L]
 half=[(0,10.7),(7.4,10.7),(8.,10.1),(8.3,4.6),(9.,4.),(15.,4.),(16.2,4.9),(17.3,8.6),(17.9,9.1),(19.5,9.1)];ty=[(19.5,9.1),(21.4,9.5),(23.1,9.1),(24.3,7.8),(24.9,5.6),(25,3)]
 with part(f'{pre}_wheel{n}',3,orient=False):
  turn('t',tread,mm([(r,-z) for r,z in ty]+[(r,z) for r,z in ty[::-1]]),X,32,tol=(.5,.8,1.,1.1)[lod],least=(8,)[0],dens=1.1)
  for s in(1,-1):turn(f'h{s}',hub,mm(half[::-1]),X if s>0 else Fr(X.o,X.x,-X.y),32,tol=(.5,.8,1.,1.1)[lod],dens=1.1)
 if bolts:
  for s in(1,-1):bolt(f'{pre}_axle{n}{"a" if s>0 else "b"}',Fr(g(-F,s*13.,AX),f.x*(-s),(0,0,1)),10*k,4.*k,False,zinc)
