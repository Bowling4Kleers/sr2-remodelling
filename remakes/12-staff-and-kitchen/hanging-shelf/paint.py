"""Grey laminated board with chipboard showing in its broken edges, brackets of painted steel. See guide/paint.md."""
from painter import *
CH=[(1,838,46,17),(1,-318,30,8),(1,214,50,9),(0,-560,38,10),(0,545,26,8)] # edge (0 lower front, 1 upper front), place, half length, depth
B0,B1=245.,296.;BX=(-728.5,696.)
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def grain(p,seed,mm):
 "Soft random patches of about mm size, laid out by real position so they run on from piece to piece."
 g=np.random.default_rng(seed);o=np.zeros(p.shape,'f')
 for ax in range(3):
  t=cv.GaussianBlur(g.standard_normal((512,512),dtype='f'),(0,0),1.1);t/=t.std();a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*cv.remap(t,np.float32((a/mm*2+256)%510),np.float32((b/mm*2+256)%510),cv.INTER_LINEAR)
 return o
def rusted(p,G2,G3,G4):c=full(p,(88,63,49))*(1+.08*G3+.05*G4)[...,None];c=mix(c,.4*step(G2+.5*G4,.2,1.6),(124,83,55));return mix(c,.4*step(-G2+.6*G3,.3,1.6),(58,45,39))
def sc1(p,name,kind,k,i):
 a=p.S(name,kind,k,i);return n(a.mean(2) if a.ndim==3 else a)
def laminate(p,w):
 a=sc1(p,'Plastic010','Roughness',2.,3);G0,G1,G2,G3,G4=[grain(p,i,k) for i,k in((3,420),(5,130),(6,40),(7,13),(8,4.5))];top=p.N[...,2]>.8;under=p.N[...,2]<-.8;front=p.N[...,1]<-.6;back=p.N[...,1]>.8
 fl=cv.GaussianBlur(np.random.default_rng(12).standard_normal(p.shape,dtype='f'),(0,0),max(.6,.9*p.s));fl/=fl.std() # fine fleck of the printed sheet
 c=full(p,(122,123,121))*(1+.014*fl+.015*G1)[...,None];r=.36+.035*a+.03*G1;m=np.zeros(p.shape,'f');h=.55+.012*a;s=p.slope('Plastic010',2.,2.,3)
 # chipboard core where the edge is broken
 f=lambda z:-270+7*(z-B0)/(B1-B0);d=np.full(p.shape,9.,'f')
 for e,x,hw,dp in CH:
  y0,z0=(f(B1),B1) if e else (f(B0),B0);R=np.hypot((p.x-x)/(hw*.94),np.hypot(p.y-y0,p.z-z0)/(dp*1.15+2.5));d=np.minimum(d,R)
 core=step(1-d+.10*G4+.05*G3,-.03,.03);lip=ga(d-1.03-.10*G4,.05)*(1-core)
 g=np.random.default_rng(5);t=cv.GaussianBlur(g.standard_normal((700,700),dtype='f'),(0,0),sigmaX=1.5,sigmaY=.9);t/=t.std();fx=cv.remap(t,np.float32((p.x*2.+(p.y+p.z)*.6)%698),np.float32(((p.z-p.y)*2.)%698),cv.INTER_LINEAR);t2=t.T.copy();fy=cv.remap(t2,np.float32((p.x*1.7+90)%698),np.float32(((p.z-p.y)*1.9+40)%698),cv.INTER_LINEAR)
 cc=full(p,(122,103,79))*(1+.11*fx+.11*fy)[...,None];cc=mix(cc,.55*step(fx,1.,1.9),(154,134,104));cc=mix(cc,.6*step(-fy,1.1,2.),(74,58,43))
 if w:cc=mix(cc,.45*step(d,.45,1.),(84,68,54));cc=mix(cc,.25*step(G3+.4*G4,0,1.5),(98,82,68))
 if not w:c=c*(1-core)[...,None]+cc*core[...,None];return c,r*(1-core)+.86*core,m,h-.12*core+.07*core*fx,s
 q=soil(p);p.ao=np.maximum(p.ao,.45)
 c=mix(c,.30*step(G0+.5*G1,-.2,1.6),(133,133,128));c=mix(c,.28*step(-G0+.6*G2,.2,1.7),(108,108,105))
 c=mix(c,.55*lip,(92,70,52));h=h+.05*lip
 if top.any():
  T=top.astype('f');yy=p.y;haze=T*step(-yy,-60,190)*step(G1+.5*G2+.6,-.6,1.2);r=r+.13*haze;c=mix(c,.24*haze,(140,140,136));k=step(np.maximum(q.scr-.35,0)*2.2+.2*haze,.35,1.)*T;c=mix(c,.42*k,(152,152,147));r=r+.10*k
  for cx,cy,a_,b_,t0 in((-470,40,150,112,.05),(120,70,120,95,-.08),(560,20,95,130,.14)): # boxes stood here for years
   u=(p.x-cx)*np.cos(t0)+(yy-cy)*np.sin(t0);v=-(p.x-cx)*np.sin(t0)+(yy-cy)*np.cos(t0);dd=np.maximum(np.abs(u)-a_,np.abs(v)-b_);ins=step(-dd,-1,2)*T;c=mix(c,.30*ins,(130,131,129));r=r-.07*ins;ln=np.exp(-np.maximum(dd,0)/16.)*(dd>-1)*T*step(G2+.7*G3+.9,-.5,1.1);c=mix(c,.36*ln,(100,94,85));r=r+.08*ln
  for cx,cy,rr,q0,col in((-120,150,33,.62,(122,74,44)),(-86,118,33,.30,(116,80,56)),(330,130,39,.55,(96,72,52))): # a can and two cups
   D_=np.hypot(p.x-cx,yy-cy)-rr;k=(ga(D_,2.)+.22*step(-D_,0,3))*step(G2+.8*G3+.7,-.6,.9)*T;c=mix(c,q0*k,col);r=r+.05*k
  wall=T*np.exp(-np.maximum(262-yy,0)/26.);c=mix(c,.52*sat(wall*(.8+.35*G3)),(104,97,87));r=r+.14*wall
 if front.any():
  F=front.astype('f');k=F*step(262-p.z+6*G2,-6,14)*step(G1+.5*G2+.7,-.8,1.1);c=mix(c,.42*k,(104,95,82));r=r+.04*k # hands
  k=F*step(np.abs(p.z-280+3*G2),3.5,.8)*step(grain(p,15,160),.7,1.4);c=mix(c,.55*k,(66,63,60));h=h-.02*k
 if under.any():
  U_=under.astype('f');c=mix(c,.30*U_*step(G1+.6*G2,-.4,1.4),(116,111,102));r=r+.10*U_
  for bx in BX:k=U_*np.exp(-np.maximum(np.abs(p.x-bx)-11.5,0)/7.)*(p.y>-195);c=mix(c,.40*k,(74,68,61))
 if back.any():B=back.astype('f');c=mix(c,.5*B*step(G2+.4*G3,-.8,1.2),(112,98,82));r=r+.2*B
 c=mix(c,.35*step(p.crest+.25*G2+.2*G3,.8,1.4)*(1-core),(98,92,84));c=c*(1-core)[...,None]+cc*core[...,None];r=r*(1-core)+.88*core;h=h-.12*core+.07*core*fx
 return dirt(p,q,c,sat(np.clip(r+.06*G1+.05*G2,.2,.97)),m,h,s,grime=(58,52,45),dust=(138,133,123))
def steel(p,w):
 a=sc1(p,'PaintedMetal014','Roughness',3,3);G1,G2,G3,G4=[grain(p,i,k) for i,k in((5,90),(6,28),(7,9),(8,3.4))];c=full(p,(116,118,115))*(1+.03*a)[...,None];r=.52+.05*a;m=np.zeros(p.shape,'f');h=.55+.02*a;s=p.slope('PaintedMetal014',3.,10.,3)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.45);sx=np.minimum(np.abs(p.x-BX[0]),np.abs(p.x-BX[1]));q=soil(p);dw=np.full(p.shape,1e3,'f')
 for z in(196.,58.):dw=np.minimum(dw,np.hypot(np.hypot(sx,p.z-z),2.*np.maximum(255-p.y,0)))
 for y in(176.,-62.):dw=np.minimum(dw,np.hypot(np.hypot(sx,p.y-y),2.*np.maximum(236-p.z,0)))
 halo=np.exp(-np.maximum(dw-5,0)/6.);e=1.05*p.crest+.45*G2+.38*G3+.25*G4+.9*halo-.25;gone=step(e,1.05,1.2);R=rusted(p,G2,G3,G4);bare=full(p,(134,130,123));ru=step(.6*G2+.5*G3+.4*G4+halo,-.2,.7)
 c=mix(c,.4*step(G1+.5*G2,-.2,1.5),(131,132,128));c=mix(c,.35*step(-G1+.5*G2,.1,1.6),(99,101,99));up=step(p.N[...,2],.3,.8);c=mix(c,.42*up*step(G2+.8,-.6,1.),(146,141,131));r=r+.16*up
 rim_=sat(cv.GaussianBlur(gone,(0,0),max(1.,1.4*p.s))*1.7)*(1-gone);c=mix(c,.42*rim_*ru,(130,92,64))
 c=c*(1-gone)[...,None]+mix(bare,ru,R)*gone[...,None];r=r*(1-gone)+(.44+.36*ru)*gone;m=.8*gone*(1-ru);h=h-.12*gone
 run=ga(sx-1.5*G3,3.2)*(p.y>245)*np.maximum((p.z<190)*np.exp(-np.maximum(190-p.z,0)/38.),(p.z<52)*np.exp(-np.maximum(52-p.z,0)/22.));c=mix(c,.6*run,(112,72,46));r=r+.1*run
 return dirt(p,q,c,sat(np.clip(r+.03*G1,.2,.96)),sat(m),h,s,grime=(56,49,42),dust=(148,141,129))
def screw(p,w):
 a=sc1(p,'PaintedMetal014','Roughness',4,3);G2,G3,G4=[grain(p,i,k) for i,k in((6,20),(7,6),(8,2.4))];c=full(p,(150,149,144))*(1+.04*a)[...,None];r=.40+.05*a;m=np.full(p.shape,.9,'f');h=.55+.02*a;s=p.slope('PaintedMetal014',4.,6.,3)
 cap=np.abs(p.N[...,2])>.6 if (np.abs(p.N[...,2])>.6).mean()>.2 else np.abs(p.N[...,1])>.6;x0=float(p.x[p.on].mean());A_=p.x-x0;B_=(p.y-float(p.y[p.on].mean())) if (np.abs(p.N[...,2])>.6).mean()>.2 else p.z-float(p.z[p.on].mean());cr=np.maximum(step(np.abs(A_),.75,.45)*step(np.abs(B_),2.5,2.1),step(np.abs(B_),.75,.45)*step(np.abs(A_),2.5,2.1))*cap
 h=h-.4*cr;c=mix(c,.85*cr,(26,24,22));r=r+.3*cr;m=m*(1-.8*cr)
 if w:k=step(.6*G2+.6*G3+.4*G4-.4*p.crest+.8*cr,-.5,1.);c=c*(1-.85*k)[...,None]+rusted(p,G2,G3,G4)*(.85*k)[...,None];r=r+.35*k;m=m*(1-.9*k);return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(52,44,38),dust=(140,132,118))
 return c,r,m,h,s
if __name__=='__main__':run(globals())
