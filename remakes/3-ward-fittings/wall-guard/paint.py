"""python -X utf8 paint.py [sheet names] [clean] [worn]. Wall guard: orange stained oak under varnish, dark slate pebbled vinyl covers, molded returns and brackets, mill aluminium, zinc plate and screws."""
from pathlib import Path
exec(compile((Path.cwd().parents[2]/'Office/Kit/vessel_paint.py').read_text(encoding='utf8'),'vessel_paint','exec'))
ga=lambda d,s:np.exp(-(np.asarray(d,'f')/s)**2)
HX=globals().get('LONG',1367.)/2;XC=HX-102.
def noise1(u,ln,seed):
 "Slow noise along one direction, ln millimetres between its bends."
 g=np.random.default_rng(seed).standard_normal(4096).astype('f');q=np.asarray(u,'f')/ln+700.;i=np.floor(q).astype(int)%4095;f=q-np.floor(q);f=f*f*(3-2*f);return g[i]*(1-f)+g[i+1]*f
def dash(p,u,v,seed,ln,wd):
 "Noise drawn out along the grain: ln long, wd wide, millimetres."
 g=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((1024,1024),dtype='f'),(0,0),1.);g/=g.std();return cv.remap(g,np.float32((u/ln*2+297)%1022),np.float32((v/wd*2+153)%1022),cv.INTER_LINEAR)
def board(p):
 "Place in the solid wood: u along the grain, a and b across it. The returns are pieces of their own, cut at 45 degrees."
 x,d,z=p.x,-p.y,p.z;k=p.key
 if k.startswith('post'):return d*3.+400*(1+p.seed%7),z-90.,x%97,11
 s=np.where(x>0,1.,-1.);ret=np.abs(x)>XC-(102-d)*.4142+.02;X=np.abs(x)-XC;u=np.where(ret,(X-(d-102))/1.4142+900.*(2+s),x);a=np.where(ret,102-((102-d)-X)/1.4142,d);return u,a,z,3
def lines(p,u,v,seed,ln,wd,dens):
 "Pores: short dark lines along the grain, each its own length; ln long, wd wide, dens = share of the places that hold one."
 o=np.zeros(p.shape,'f')
 for q in range(3):
  row=v/(wd*2.6)+q*.37;j=np.floor(row);g=np.random.default_rng(seed+q);sh=g.random(8192).astype('f');jj=j.astype(int)%8192;cx=u/(ln*1.7)+sh[jj]*50;i=np.floor(cx);k=(i.astype(int)*7919+jj*104729)%8192;h1=g.random(8192).astype('f')[k];h2=g.random(8192).astype('f')[k]
  t=np.abs(cx-i-.5)*1.7;o=np.maximum(o,(h1<dens)*step(t,.18+.32*h2,.10+.22*h2)*ga(row-j-.5,.30))
 return o
def grain(p):
 "Flat sawn oak: year rings cut at a shallow angle give long arches along the board; pores lie in the early wood as fine lines."
 u,a,z,sd=board(p);px=1/max(float(np.median(p.s)),1e-3);cz=121+7*noise1(u,520,sd)+1.6*noise1(u,150,sd+1);dep=34+a*.55+5.5*noise1(u,300,sd+2)+1.3*noise1(u,95,sd+3)
 r=np.sqrt(dep**2+((z-cz)*1.05)**2)+.35*dash(p,u,z,sd+31,150,9.);ph=r/5.2+.45*noise1(r,22,sd+5);f=ph-np.floor(ph);early=step(f,.35,.88)*step(1.-f,.0,.12)
 wd=max(.24,.55*px);v=z+.8*a;po=np.maximum(lines(p,u,v,sd+20,11,wd,.20)*(.35+.65*early),lines(p,u,v+3,sd+40,7,wd,.42)*step(early,.35,.8));ray=lines(p,u,v+9,sd+60,3.5,max(.8,1.4*px),.03)
 return early,po,ray,dash(p,u,z,sd+25,150,2.2),dash(p,u,z,sd+26,300,9.)
def oak(p,w):
 x,d,z=p.x,-p.y,p.z;ea,po,ray,b1,b2=grain(p);G1,G2,G3=patches(p,3,80),patches(p,5,18),patches(p,7,4);p.ao=np.maximum(p.ao,.34)
 c=mix(full(p,(178,120,76)),.50*ea+.07*b1,(136,80,44))*(1+.035*b1+.045*b2+.03*G1)[...,None];c=mix(c,.72*po,(84,48,28));c=mix(c,.22*ray,(206,146,92))
 r=.34+.05*ea+.03*b1+.06*G1+.03*G2+.14*po;hm=-.030*po-.010*ea;m=np.zeros(p.shape,'f');front=d>85
 mi=np.abs(np.abs(x)-(XC-(102-d)*.4142));j=ga(mi,.35+.3/p.s);c=mix(c,.85*j,(58,30,16));hm=hm-.12*j;r=r+.2*j # glue line of the mitre
 if w:
  so=soil(p);cr=sat(p.crest);lip=step(np.abs(z-123.5),26,31)*step(68.6-np.abs(z-123.5),0,2)*step(d,84,96)
  wv=sat(lip*step(.9*b2+.45*b1+.5*patches(p,21,110),.75,1.7)*step(z,120,130)+.55*cr*lip*step(b2+.5*b1,.2,1.3));c=mix(c,.62*wv,(206,158,108));r=r+.24*wv # varnish gone on the upper lip
  for x0,z0,L_,a_,dp in((-455,176,64,.03,1.5),(-118,71,88,-.02,1.9),(214,168,42,.10,1.2),(402,76,56,.0,1.6),(66,181,30,-.2,1.0),(1010,176,70,.03,1.6),(-960,72,82,.02,1.8)):
   u=(x-x0)*np.cos(a_)+(z-z0)*np.sin(a_);v=-(x-x0)*np.sin(a_)+(z-z0)*np.cos(a_)+.8*G3*.3;k=step(np.abs(u),L_/2,L_/2-9)*ga(v,3.4+.4*G2)*(d>80);hm=hm-dp*.55*k;c=mix(c,.72*sat(k*1.2),(84,48,28));e=step(np.abs(u),L_/2+3,L_/2-6)*ga(np.abs(v)-5.2,1.1)*(d>80);c=mix(c,.6*e,(214,170,122));r=r+.25*k+.2*e # crushed by a bed corner, varnish split along the rim
  g=np.random.default_rng(9)
  for i in range(int(17*HX/683)):
   x0,z0,L_,a_,wd=g.uniform(-HX+90,HX-90),g.choice([84,98,112,126,140,152,166,178])+g.normal(0,5),g.uniform(40,230),g.normal(0,.035),g.uniform(.5,2.6);u=(x-x0)*np.cos(a_)+(z-z0)*np.sin(a_);v=-(x-x0)*np.sin(a_)+(z-z0)*np.cos(a_)+.00025*u*u;k=ga(v,wd)*step(np.abs(u),L_/2,L_/2-20)*sat(.45+.45*G3+.3*b1)*front;t=i%3;c=mix(c,(.72,.55,.6)[t]*k,((48,42,38),(120,116,108),(214,172,124))[t]);r=r+(.2,.1,.22)[t]*k;hm=hm-(0,0,.05)[t]*k
  up=sat(p.N[...,2]);gr=up*step(z,150,186)*step(d,60,80)*sat(.5+.4*G2);c=mix(c,.34*gr,(78,46,28));r=r-.06*gr # hands
  du=up*step(z,150,186)*step(78-d,0,16)*sat(.6+.4*G2);cv_=sat(1.15-p.ao)*front*sat(.4+.5*G2);f=sat(.08+.2*so.film);c=mix(c,.6*du,(150,140,124));r=r+.35*du;c=mix(c,.34*cv_,(70,46,32));c=mix(c,.12*f,(130,108,84));r=r+.12*f
 return c,sat(r),m,np.clip(.5+hm*p.s/6.,0,1),p.slope('Wood066',min(4.,1.3*float(np.median(p.s))),18.5,1,True)
def endgrain(p,w):
 ea,po,ray,b1,b2=grain(p);c=mix(full(p,(146,88,48)),.6*ea,(92,50,26));return c,.6+.1*ea,np.zeros(p.shape,'f'),np.clip(.5-.02*ea,0,1),p.slope('Wood066',3.,8.,1)
def skin(p,w,rgb,rough,deg):
 "Pebbled vinyl of a rail that beds and trolleys have run along for years."
 x,d,z=p.x,-p.y,p.z;G1,G2,G3=patches(p,3,90),patches(p,5,20),patches(p,7,3);b=n(p.S('Plastic013B','Roughness',3,1));p.ao=np.maximum(p.ao,.45);c=full(p,rgb)*(1+.02*b+.02*G1+.012*G3)[...,None];r=rough+.045*b+.05*G1+.03*G2;m=np.zeros(p.shape,'f');hm=.012*b;s=p.slope('Plastic004',5.5,deg,1)
 if w:
  so=soil(p);up=sat(p.N[...,2]);fr=sat(-p.N[...,1]);hi=z>125
  if p.key.startswith(('cover','return')):
   pol=up*sat(.55+.4*G1) if p.key.split('_')[1]=='up' else 0*z;r=r-.15*pol;s=s*(1-.45*pol)[...,None];c=mix(c,.20*pol,(20,27,33)) # hands polish the upper rail
   q_=(z-(225.8 if hi.any() else 24.5))
   for i in range(int((13 if hi.any() else 19)*HX/683)): # each pass of a bed leaves a bundle of hairlines, not a cloud
    g=np.random.default_rng(3100+hi.any()*500+i);x0,q0,L_,sl,t=g.uniform(-HX+40,HX-40),g.uniform(-13,11),g.uniform(60,330)*g.uniform(.35,1),g.normal(0,.012),(0,1,0,2,0)[i%5];near=np.abs(x-x0)<L_*.8
    if not near.any():continue
    for j in range(g.integers(3,8)):
     xj,lj,wj,oj=x0+g.normal(0,L_*.12),L_*g.uniform(.25,1),g.choice([.28,.35,.5,.9]),q0+g.normal(0,3.2);v=q_-oj-(x-x0)*sl;e=np.abs(x-xj)/(lj/2);k=ga(v,wj*(.55+.45*sat(1-e))+.12)*sat((1-e)*3)*step(fr,.2,.5)*sat(.75+.35*G3)
     c=mix(c,(.62,.70,.60)[t]*k,((122,126,126),(190,192,188),(168,122,82))[t]);r=r+(.06,.14,.1)[t]*k;s=s*(1-.35*k)[...,None]
    k=ga(q_-q0-(x-x0)*sl,4.2)*sat((1-np.abs(x-x0)/(L_*.5))*2)*step(fr,.2,.5);c=mix(c,(.14,.10,.12)[t]*k,((96,102,104),(150,154,152),(150,108,72))[t]);r=r-.05*k # rubbed smooth
   if not hi.any(): # one cut, its edges stand up a little
    v=z-23-.10*(x-126);k=ga(v,.55)*step(np.abs(x-126),30,27);c=mix(c,.9*k,(12,14,16));hm=hm-.5*k;e=ga(np.abs(v)-1.7,.7)*step(np.abs(x-126),30,24);c=mix(c,.55*e,(110,116,118));hm=hm+.18*e
    lo=sat(-p.N[...,2])*sat(.45+.5*G2);c=mix(c,.30*lo,(92,90,82));dr=step(patches(p,61,1.3)+.7*G2,2.2,2.9)*step(z,24,10);c=mix(c,.35*dr,(118,112,98)) # mop water
  jn=ga(np.abs(np.abs(x)-(HX-76))-.6,2.6)*(p.key[0]!='a');c=mix(c,.42*jn*sat(.7+.4*G3),(98,96,88))
  du=(up*.75 if p.key.startswith('arm') else up*.10)*sat(.7+.4*G2);c=mix(c,.7*du,(152,144,128));r=r+.35*du;gm=sat(1.1-p.ao)*sat(.5+.4*G2);c=mix(c,.30*gm,(92,90,82));f=sat(.07+.22*so.film+.05*G1);c=mix(c,.17*f,(134,130,118));r=r+.12*f
 return c,sat(r),m,np.clip(.5+hm*p.s/6.,0,1),s
def vinyl(p,w):return skin(p,w,(31,43,52),.50,17.)
def molded(p,w):return skin(p,w,(27,37,45),.46,13.5)
def alu(p,w):
 G2,G3=patches(p,5,14),patches(p,7,1.6);g=n(p.S('Metal041A','Roughness',3,1,True));c=full(p,(196,199,200))*(1+.03*g+.02*G2)[...,None];r=.36+.05*g+.04*G2;m=np.ones(p.shape,'f');p.ao=np.maximum(p.ao,.7)
 if w:k=sat(.15+.2*G2+.5*sat(.95-p.ao));c=mix(c,.4*k,(120,114,102));r=r+.25*k
 return c,sat(r),m,np.clip(.5+.004*G3,0,1),p.slope('Metal041A',3,2.,1,True)
def zinc(p,w):
 G2,G3=patches(p,5,8),patches(p,7,1.4);p.ao=np.maximum(p.ao,.7);c=full(p,(196,196,190))*(1+.05*G3+.05*G2)[...,None];r=.34+.05*G2+.04*G3;m=np.ones(p.shape,'f')
 if w:up=sat(p.N[...,2]);k=sat(.15+.15*G2+.7*up);c=mix(c,.5*k,(140,132,116));r=r+.3*k;m=m*(1-.5*k);ru=step(patches(p,31,2.)+.6*sat(.9-p.ao),2.2,2.8);c=mix(c,.7*ru,(122,76,44));m=m*(1-.8*ru);r=r+.3*ru
 return c,sat(r),sat(m),np.clip(.5+.006*G3,0,1),p.slope('Metal041A',4,2.,1)
if __name__=='__main__':run(globals())
