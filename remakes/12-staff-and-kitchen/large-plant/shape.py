"""Potted plant with sword leaves in a dark red vase. Millimetres, z up, front toward -y.
EDGES are the old model's own leaf corners: left and right edge at five heights, then the tip. New: smooth leaves with a middle fold and real thickness that grow out of the soil, short young leaves at the foot, a round vase with rolled lip and foot ring, domed soil."""
EDGES=[[[(-64,-6,506),(-49,-32,505)],[(-116,-7,664),(-74,-83,663)],[(-151,-37,802),(-114,-105,800)],[(-190,-67,922),(-158,-128,920)],[(-230,-104,1010),(-208,-145,1009)],(-259,-152,1069)],
 [[(-44,2,419),(-31,30,419)],[(-110,3,776),(-74,82,776)],[(-140,18,954),(-108,88,951)],[(-172,42,1082),(-144,104,1080)],[(-208,64,1186),(-188,106,1186)],(-237,107,1266)],
 [[(-50,0,453),(-28,-20,453)],[(-116,4,824),(-20,-86,824)],[(-136,-8,1106),(-39,-98,1106)],[(-150,-32,1367),(-65,-112,1367)],[(-180,-90,1635),(-132,-135,1635)],(-225,-166,1837)],
 [[(-36,15,455),(-10,29,455)],[(-89,4,828),(26,68,828)],[(-86,7,1110),(31,72,1110)],[(-82,19,1374),(20,75,1374)],[(-74,72,1645),(-16,104,1645)],(-68,157,1853)],
 [[(-12,-2,418),(-40,-10,420)],[(62,-105,757),(-22,-128,761)],[(86,-164,928),(10,-184,928)],[(100,-222,1048),(34,-240,1048)],[(114,-279,1144),(69,-290,1146)],(107,-340,1216)],
 [[(-18,9,418),(8,-5,419)],[(1,134,757),(79,96,760)],[(26,194,928),(96,160,926)],[(56,247,1046),(118,216,1046)],[(85,300,1142),(126,278,1144)],(133,340,1213)],
 [[(-5,-20,453),(0,10,453)],[(29,-78,824),(52,52,824)],[(49,-88,1106),(72,44,1106)],[(77,-86,1367),(97,28,1367)],[(141,-79,1635),(153,-14,1635)],(230,-75,1837)],
 [[(16,-23,501),(18,7,501)],[(61,-50,660),(66,36,659)],[(107,-43,797),(111,34,795)],[(156,-38,918),(160,30,916)],[(209,-28,1006),(212,19,1004)],(259,-3,1065)]]
C=A(-28.,12.,0.) # the vase's middle
YOUNG=[((-78,28,501),40),((-63,-69,556),46),((-8,78,553),46),((42,-38,534),42),((37,17,505),38)] # tips of the old short leaves, width
def spline(K,n):
 "Smooth line through the points K, n places evenly spread."
 K=np.asarray(K,float);Q=np.vstack([2*K[0]-K[1],K,2*K[-1]-K[-2]]);d=np.sqrt(np.linalg.norm(np.diff(Q,axis=0),axis=1));t=np.r_[0,d.cumsum()];T=np.linspace(t[1],t[-2],n);out=[]
 for u in T:
  i=int(np.clip(np.searchsorted(t,u,'right')-1,1,len(K)-1));p=Q[i-1:i+3];s=t[i-1:i+3];a=[p[j]*(s[j+1]-u)/(s[j+1]-s[j])+p[j+1]*(u-s[j])/(s[j+1]-s[j]) for j in range(3)];b=[a[j]*(s[j+2]-u)/(s[j+2]-s[j])+a[j+1]*(u-s[j])/(s[j+2]-s[j]) for j in range(2)];out.append(b[0]*(s[2]-u)/(s[2]-s[1])+b[1]*(u-s[1])/(s[2]-s[1]))
 return np.array(out)
def outline(k):
 "Left edge, right edge of leaf k, from the soil to just before the tip, and the tip."
 if k<len(EDGES):
  E=EDGES[k];l=[A(*map(float,e[0])) for e in E[:-1]];r=[A(*map(float,e[1])) for e in E[:-1]];tip=A(*map(float,E[-1]));m=(l[0]+r[0])/2;w=unit(l[0]-r[0]);g=C+(m-C)*A(.62,.62,0)+A(0,0,362);l=[g+w*17]+l;r=[g-w*17]+r
 else:
  tip,w_=YOUNG[k-len(EDGES)];tip=A(*map(float,tip));o=unit((tip-C)*A(1,1,0));w=A(-o[1],o[0],0);g=C+o*20+A(0,0,362);m=g+(tip-g)*A(.35,.35,.5);l=[g+w*w_*.42,m+w*w_*.5];r=[g-w*w_*.42,m-w*w_*.5]
 return l,r,tip
def leaf(k):
 "One closed blade: front with a middle fold, back 3 mm behind it, edges 1 mm thin."
 l,r,tip=outline(k);n=25;m=spline([(a+b)/2 for a,b in zip(l,r)]+[tip],n);h=spline([(a-b)/2 for a,b in zip(l,r)]+[(l[-1]-r[-1])*.02],n)
 # the old blades run straight to the tip: a little fuller below it
 w=np.linalg.norm(h,axis=1);side=h/w[:,None];go=np.gradient(m,axis=0);go/=np.linalg.norm(go,axis=1)[:,None];nn=np.cross(side,go);nn/=np.linalg.norm(nn,axis=1)[:,None]
 in_=(C+A(0,0,1400.))-m;nn=nn if (nn*in_).sum()>0 else -nn # the hollow side looks to the middle and up
 d=np.minimum(w*.24,13.)[:,None];t=np.minimum(3.,w*.2)[:,None];H=h
 P=np.stack([m-nn*(d+t),m+H,m+H*.5-nn*d*.45,m-nn*d,m-H*.5-nn*d*.45,m-H,m-nn*(d+t)],1)
 z0=.35 if k<len(EDGES) else 1.;P[0]=m[0]+(P[0]-m[0])*z0;P[-1]=tip
 # texture places: across from the fold, along the blade
 s=np.r_[0,np.linalg.norm(np.diff(m,axis=0),axis=1).cumsum()];a=np.r_[0,1.03,.52,0,-.52,-1.03,0];x=np.stack([-2.07*w,-1.03*w,-.52*w,0*w,.52*w,1.03*w,2.07*w],1);x[0]*=z0;x[-1]=0;F=np.stack([x+140,np.repeat(s[:,None],7,1)],-1)
 with part(f'leaf{k}'):
  sheet('b','leaf',P,'Leaf',flat=F,tol=(.8,1.4,1.7,1.6)[lod],cols=(range(7),[0,1,3,5,6],[0,1,3,5,6],[0,1,5,6])[lod],least=(4,2))
  co=list((range(6),[0,1,3,5],[0,1,3,5],[0,1,5])[lod]);q=P[0][co];poly('foot','leaf',q,np.stack([(q-m[0])@side[0],(q-m[0])@nn[0]],1),mat='Leaf')
def vase():
 K=[(91,5),(101,12),(103,22),(99,40),(93,80),(104,125),(123,173),(136,225),(140,283),(136,325),(125,356)];sp=spline(K,34)
 prof=[(0,9),(78,9),(82,0),(88,0)]+[tuple(q) for q in sp]+[(116,372),(98,404),(85,424),(82.5,431),(79,435),(75,434.5),(72.5,431),(72,425),(72,352)]
 with part('vase'):turn('v','glaze',prof,Fr(tuple(C),(1,0,0),(0,1,0)),48,tol=(1.2,.8,1.,1.2)[lod])
 with part('soil',face=(0,0,1)):turn('s','earth',[(0,379),(24,377.5),(48,373),(66,368),(77,364)],Fr(tuple(C),(1,0,0),(0,1,0)),24,tol=.8,cap=False)
def model():
 vase()
 for k in range(len(EDGES)+len(YOUNG)):leaf(k)
