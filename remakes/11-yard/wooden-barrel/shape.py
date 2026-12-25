"""Oak barrel of the prison yard, standing. Millimetres, ground at z 0, bung toward -y. Height, belly and ends are the old model's; round where it has ten sides."""
PIECE=2600
HT=890.8;MID=HT/2;NS=26
_g=np.random.default_rng(5);_w=_g.uniform(.78,1.22,NS);_w[0]=1.2
JT=np.concatenate([[0],np.cumsum(_w)/_w.sum()])*2*pi;JT=JT-pi/2-JT[1]/2 # joints; stave 0 is centred on the front and carries the bung
def rad(z):return 367.5-64.*((np.asarray(z,float)-MID)/MID)**2
HOOPS=[(3.,47.),(156.,194.),(306.,344.),(547.,585.),(697.,735.),(844.,888.)] # lower and upper edge
_top=[(279.,849.),(281.,876.),(283.4,882.6),(287.2,887.4),(292.,890.1),(297.,HT),(301.3,889.6),(304.,886.4)]
PROF=_top+[(float(rad(z)),z) for z in(800.,715.,630.,540.,MID,HT-540,HT-630,HT-715,HT-800)]+[(r,HT-z) for r,z in _top[::-1]]
ARC=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(np.array(PROF),axis=0).T))])
ROWS=(range(len(PROF)),(0,2,5,7,9,12,15,17,19,22,24),(0,5,9,12,15,19,24),(0,5,12,19,24))
def ringpts(r,z,n=None):
 t=JT[:-1] if n is None else np.linspace(0,2*pi,n+1)[:-1];return np.stack([r*np.cos(t),r*np.sin(t),t*0+z],1)
def model():
 rows=list(ROWS[lod])
 with part('staves'):
  for i in range(NS):
   a,b=JT[i],JT[i+1];e=5./367
   A_=[(a,2.4),(a+e,0),((a+b)/2,-.8),(b-e,0),(b,2.4)] if lod<1 else [(a,1.),(b,1.)] if lod<2 else [(a,0.),(b,0.)]
   P=np.array([[((PROF[k][0]+(d if k<5 or k>19 else -d))*np.cos(t),(PROF[k][0]+(d if k<5 or k>19 else -d))*np.sin(t),PROF[k][1]) for t,d in A_] for k in rows])
   F_=np.array([[(ARC[k],(t-a)*340) for t,d in A_] for k in rows]);sheet(f's{i}','stave',P,tol=.001,grain='u',flat=F_)
 with part('head',face=(0,0,1)):
  q=ringpts(283.,853.);H_=[]
  if 1:
   t=np.linspace(0,2*pi,(18,8,6,6)[lod]+1)[:-1];o=np.stack([-35+25*np.cos(t),205+25*np.sin(t),t*0+853],1);H_=[(o,o[:,:2])]
   c=np.vstack([o,o[:1]]);sheet('w','char',np.array([c,c-(0,0,22.)]),tol=.01);poly('e','char',o-(0,0,22.),o[:,:2]-o[:,:2].min(0))
  poly('h','board',q,q[:,:2],H_,grain='v')
 with part('foot',face=(0,0,-1)):q=ringpts(283.,HT-853.);poly('h','board',q,q[:,:2],grain='v')
 with part('bung',3):turn('b','board',[(25.,-4.),(25.,4.6),(23.6,6.)]+[(0,6.)],Fr((0,-rad(MID)+.6,MID),(1,0,0),(0,0,1)),(18,10,10,10)[lod],tol=(.6,.1,1.5,1.5)[lod])
 if lod>2:return # the last level shows the hoops as paint on the staves
 for j,(z0,z1) in enumerate(HOOPS):
  c0,c1=float(rad(z0)),float(rad(z1))
  if j in(0,5):c0,c1=((304.2,c1) if j==0 else (c0,304.2))
  k=3.4 if lod<1 else 9. if lod<2 else 20.;g_=2.6 if lod<2 else 2.6;sec=[(c0-k,z0),(c0+g_,z0),(c1+g_,z1),(c1-k,z1)];sec=sec if lod<2 or j in(0,2,3,5) else sec[1:] if j<2 else sec[:3];t=JT[0]+np.linspace(0,2*pi,53) if lod<1 else np.append(JT[:-1],JT[0]+2*pi)
  with part(f'hoop{j}'):sheet('h','hoop',np.array([[(r*np.cos(a),r*np.sin(a),z) for a in t] for r,z in sec]),tol=.001,grain='u',even=True)
  if 1:
   L_=-pi/2+(.42,-.5,.95,-1.1,.35,-.62)[j];w=70./c0;C_=[(0,.15),(0,2.3),(w*.33,2.2),(w*.67,1.6),(w,.15)]
   with part(f'lap{j}',0):
    S_=[(0,z0+.5,c0),(1,z0+.5,c0),(1,z1-.5,c1),(0,z1-.5,c1)];sheet('l','hoop',np.array([[((c+(2.5 if lod<1 else .2)+h*k)*np.cos(L_+a),(c+(2.5 if lod<1 else .2)+h*k)*np.sin(L_+a),z) for a,h in C_] for k,z,c in S_]),tol=.001,grain='u',**(dict(rows=(1,2)) if lod>1 else {}))
   for k,(f,h) in enumerate(((.24,2.2),(.72,1.5))):
    a=L_+w*f;c=(c0+c1)/2+(2.4 if lod<2 else -.9)+h;o=A(np.cos(a),np.sin(a),0)
    with part(f'rivet{j}{k}',0,share='rivet'):f=Fr(o*c+A(0,0,(z0+z1)/2),(-np.sin(a),np.cos(a),0),(0,0,1));poly('r','hoop',f(A(5.,0,-5,0),A(0,5.,0,-5),1.6),A((5,0),(0,5),(-5,0),(0,-5))) if lod>1 else turn('r','hoop',[(6.4,-1.),(6.,.9),(4.2,2.),(0,2.6)],f,12,tol=(.6,.6,5.,1.5)[lod],dens=1.5)
