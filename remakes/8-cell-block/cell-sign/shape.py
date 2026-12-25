"""Cell number plate: white folded steel panel with four through bolts. Millimetres, front toward -y, lower edge at z 0. Sizes and places are the old model's."""
PW,PH,FY,BY=383.,365.,-8.5,23.
BOLTS=[(-109.,75.),(-109.,291.),(108.,76.),(108.,290.)]
at=lambda x,y,z:Fr((x,y,z),(1,0,0),(0,0,1)) # third direction points forward
back=lambda x,y,z:Fr((x,y,z),(-1,0,0),(0,0,1))
def model():
 Q=[(-PW/2,0.),(PW/2,0.),(PW/2,PH),(-PW/2,PH)]
 with part('panel'):
  if 1:
   L=np.asarray(rounded(Q,[4.]*4,4 if lod<1 else 1),float) if lod<2 else square(Q);fr=at(0,BY,0);t=BY-FY;R=[(1.6,4.),(1.6,0.),(0.,0.),(0.,t-2.8),(.8,t-.8),(2.8,t)] if lod<1 else [(1.6,4.),(1.6,0.),(0.,0.),(0.,t-2.2),(2.2,t)]
   I=[inset(L,a) if a else L for a,_ in R];_,c=sheet('fold','enamel',np.array([fr(q[:,0],q[:,1],z) for q,(_,z) in zip(I,R)]),M0,1.,'u',1.,(len(R),4),even=True)
   for m,k,kind,dn in(('low',0,'rear',.8),('top',-1,'enamel',1.6)):q=I[k][c[:-1]];poly(f'p_{m}',kind,fr(q[:,0],q[:,1],R[k][1]),q,[],M0,'u',dn)
 for i,(x,z) in enumerate(BOLTS):
  a=(9,40,23,52)[i]
  for nm,fr,h in((f'bolt{i}',at(x,FY,z).at(0,0,0,a),13.),(f'nut{i}',back(x,19.,z).at(0,0,0,a*2),16.)):
   if lod==1: # plain eight-sided washer, so that the hexagon still has something to sit on
    with part(nm,3):turn('w','bolt',[(21.6,-.4),(21.6,1.6),(0,1.6)],fr,16,tol=.01,shape=lambda t,r:1.)
    bolt(nm,fr.at(0,0,1.6),af=30.,h=h,washer=False,kind='bolt',upto=3)
   else:bolt(nm,fr,af=30.,h=h,washer=lod<1,kind='bolt',upto=3)
  with part(f'nut{i}_end',2):turn('e','bolt',[(10.,15.),(10.,30.7),(8.6,32.2),(0,32.2)] if lod!=1 else [(10.,15.),(10.,31.8),(0,32.2)],back(x,19.,z),(16,8,8,8)[lod],tol=.7 if lod<2 else .3)
