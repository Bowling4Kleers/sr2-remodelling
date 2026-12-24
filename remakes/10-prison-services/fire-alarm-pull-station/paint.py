"""Dark red cast enamel, white handle, chrome lock. The rounded cast letters are drawn here stroke by stroke. See guide/paint.md."""
from painter import *
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def grain(p,seed,mm):
 "Soft random patches of about mm size, laid out by real position so they run on from piece to piece."
 g=np.random.default_rng(seed);o=np.zeros(p.shape,'f')
 for ax in range(3):
  t=cv.GaussianBlur(g.standard_normal((256,256),dtype='f'),(0,0),1.1);t/=t.std();a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*cv.remap(t,np.float32((a/mm*2+130)%255),np.float32((b/mm*2+130)%255),cv.INTER_LINEAR)
 return o
bow=lambda cx,cy,rx,ry,a,b:[(cx+rx*np.cos(np.radians(t)),cy+ry*np.sin(np.radians(t))) for t in np.linspace(a,b,17)]
# strokes in a cell 0.5 wide and 1 high
ABC=dict(F=[[(.5,1),(0,1),(0,0)],[(0,.52),(.4,.52)]],I=[[(.25,0),(.25,1)]],E=[[(.5,1),(0,1),(0,0),(.5,0)],[(0,.52),(.4,.52)]],L=[[(0,1),(0,0),(.5,0)]],
 A=[[(-.02,0),(.25,1),(.52,0)],[(.07,.32),(.43,.32)]],M=[[(-.04,0),(-.04,1),(.25,.3),(.54,1),(.54,0)]],N=[[(0,0),(0,1),(.5,0),(.5,1)]],W=[[(-.06,1),(.1,0),(.25,.72),(.4,0),(.56,1)]],
 P=[[(0,0),(0,1),(.25,1)]+bow(.25,.74,.25,.26,90,-90)+[(0,.48)]],R=[[(0,0),(0,1),(.25,1)]+bow(.25,.74,.25,.26,90,-90)+[(0,.48)],[(.25,.48),(.5,0)]],D=[[(0,0),(0,1),(.2,1)]+bow(.2,.7,.3,.3,90,0)+bow(.2,.3,.3,.3,0,-90)+[(0,0)]],
 U=[[(0,1),(0,.27)]+bow(.25,.27,.25,.27,180,360)+[(.5,1)]],O=[bow(.25,.73,.25,.27,0,180)+bow(.25,.27,.25,.27,180,360)+[(.5,.73)]])
# the game's own made-up brand, heavy slab letters; low ones reach .72
ABC.update(o=[bow(.25,.36,.27,.36,0,360)],h=[[(.03,0),(.03,1)],[(-.1,1),(.03,1)],[(-.1,0),(.16,0)],[(.36,0),(.6,0)],[(.03,.5)]+bow(.25,.44,.22,.28,150,0)+[(.47,0)]],e=[bow(.25,.36,.27,.36,-45,-360)+[(0,.36)]],x=[[(0,.72),(.5,0)],[(.5,.72),(0,0)],[(-.08,.72),(.12,.72)],[(.38,.72),(.58,.72)],[(-.08,0),(.12,0)],[(.38,0),(.58,0)]])
Q=12 # pixels per mm
def letters(jobs,arrow=False):
 "Cover picture of the raised words: x -98..98, z 0..239."
 im=Image.new('L',(196*Q,239*Q),0);d=ImageDraw.Draw(im);xy=lambda x,z:((x+98)*Q,(239-z)*Q)
 def line(L,w):
  L=[xy(*q) for q in L];d.line(L,fill=255,width=int(w*Q));k=w*Q/2
  for x,y in L:d.ellipse((x-k,y-k,x+k,y+k),fill=255)
 for t,x0,x1,z0,z1,w in jobs:
  x0+=w/2;x1-=w/2;z0+=w/2;z1-=w/2;H=z1-z0;wd=[.0 if c=='I' else 1. for c in t];gap=.42;u=(x1-x0)/(sum(wd)+gap*(len(t)-1)*1.);x=x0
  for c,k in zip(t,wd):
   for s in ABC[c]:line([(x+(a-(.25 if c=='I' else 0))*2*u,z0+b*H) for a,b in s],w)
   x+=u*(k+gap)
 if arrow:d.polygon([xy(*q) for q in((-1.2,88),(3.2,88),(3.2,68),(6,68),(1,59.5),(-4,68),(-1.2,68))],fill=255)
 return np.asarray(im).astype('f')/255
def lay(p,im,soft):
 "The word picture on the faces that look forward, plus its softened relief."
 k=max(1,int(Q/max(p.s,1e-3)*.5))|1;u,v=np.float32((p.x+98)*Q),np.float32((239-p.z)*Q);on=(p.N[...,1]<-.8);a=cv.GaussianBlur(im,(0,0),max(k/2,1.));b=cv.GaussianBlur(im,(0,0),soft*Q);return cv.remap(a,u,v,cv.INTER_LINEAR)*on,cv.remap(b,u,v,cv.INTER_LINEAR)*on
def enamel(p,rgb,rough):
 o=n(p.S('PaintedMetal014','Roughness',3,4)) if 'PaintedMetal014' in sc.ROWS else n(p.S('Plastic004','Roughness',3,4));return full(p,rgb)*(1+.02*o)[...,None],rough+.035*o,np.zeros(p.shape,'f'),np.full(p.shape,.55,'f')+.01*o,p.slope('PaintedMetal009',3.4,13.4,4)
def chips(p,c,r,h,e,at,under,lip):
 "Paint gone where e passes at, with a thin raised border."
 gone=step(e,at,at+.10);k=sat(cv.GaussianBlur(gone,(0,0),max(1.,1.4*p.s))*1.7)*(1-gone);c=mix(c,.4*k,lip);return c*(1-gone)[...,None]+under*gone[...,None],r*(1-gone)+.5*gone,h*(1-gone)+.44*gone,gone
def red(p,w):
 c,r,m,h,s=enamel(p,(125,39,29),.40);tray=p.key.split('/')[-1].startswith(('tray','floor')) or 'step' in p.key;face='face' in p.key;wd=np.zeros(p.shape,'f')
 if face:
  im=letters([('FIRE',-83,-27,195,224,4.6),('ALARM',4,84,195,224,4.6),('DohMex',-23,23,11.6,18.4,1.5)]);wd,b=lay(p,im,.45);h=h+.26*b;r=r+.05*wd;c=c*(1-wd)[...,None]+np.array((216,210,196),'f')*wd[...,None]
 slot=np.zeros(p.shape,'f')
 if 'step' in p.key:slot=(p.N[...,1]<-.7)*step(-np.maximum(np.abs(p.x-1)-31,np.abs(p.z-46)-5),-.2,.2);h=h-.35*slot
 seam=(~face)*(p.y>1.2)*(p.y<2.9)*(not tray)*1. if 'side' in p.key else np.zeros(p.shape,'f')
 if not w:return c*(1-.9*np.maximum(slot,.8*seam))[...,None],r,m,h,s
 p.ao=np.maximum(p.ao,.4);q=soil(p);G0=grain(p,3,120);G1=grain(p,5,45);G2=grain(p,16,13);G3=grain(p,7,5.5);G4=grain(p,8,2.2)
 up=step(p.N[...,2],.3,.9);c=mix(c,.22*step(G0+.5*G1,-.4,1.6),(156,70,48));c=mix(c,.30*up,(164,92,70));r=r+.10*up+.05*step(G1,-.2,1.5) # sun and dust fade the top
 zinc=full(p,(150,140,132))*(1+.06*G3)[...,None];e=1.30*p.crest+.42*G2+.34*G3+.16*G4+.22*G1-(1.2 if tray else 0)-.45*(1-p.crest)
 if face:e=np.maximum(e,(.5*wd*step(G2+.6*G3,.6,1.6)+.40*G3+.3*G4)*wd)
 c,r,h,gone=chips(p,c,r,h,e,1.42,zinc,(106,34,26));m=m+.55*gone
 k=p.crest*step(G1+.5*G2,-.8,1.)*(1-gone);c=mix(c,.38*k,(186,106,74)) # rubbed thin first
 t=step(p.S('Scratches003',i=5,k=2.2),.45,.95)*step(G1,-.1,1.4)*(1-gone);c=mix(c,.30*t,(178,108,84));r=r+.07*t
 if face:
  k=ga(np.maximum(p.z-172,0)*0+np.hypot(p.x-1.5,(p.z-14)*1.6),46)*step(G1+.4*G2,-.9,1.)*(p.z<30);c=mix(c,.30*k,(74,30,26)) # hands below the tray
  rim=sat(cv.GaussianBlur(wd,(0,0),max(1.,.9*p.s))*1.8)*(1-wd);c=mix(c,.42*rim,(70,20,18));c=mix(c,.30*wd*step(G1+.6*G2,-.4,1.5),(170,150,122))
  k=ga(np.hypot(p.x,p.z-176)-15.4,.9);c=mix(c,.6*k,(52,18,16))
 if tray:k=step(p.N[...,2],.3,.8)*step(G1+.5*G2,-1.4,.6);c=mix(c,.42*k,(138,112,100));r=r+.2*k
 if 'side' in p.key:k=step(p.y+1.2*G2+.7*G3,24.6,25.4);c=mix(c,.8*k,(196,188,168));r=r+.2*k;c=c*(1-.8*seam)[...,None] # wall paint overlap
 if 'back' in p.key:c=mix(c,.5,(92,60,54))
 c=mix(c,.95*slot,(14,12,12));r=r+.2*slot;c,r,m,h,s=dirt(p,q,c,sat(r),sat(m),h,s,grime=(52,28,24),dust=(150,120,108))
 if face:c=mix(c,.72*wd*(p.z<25)*(1-.6*step(G2+.6*G3,.8,1.8)),(206,198,182)) # the small brand stays readable through the grime
 if face:R=np.hypot(p.x,p.z-176);k=step(-R,-13.6,-12.8);c=mix(c,k,(150,146,139));c=mix(c,k*np.maximum(ga(R-5.6,.8),step(-R,-2.4,-1.6)),(48,44,42)) # seen only at the farthest level, where the lock is gone
 return c,r,m,h,s
def white(p,w):
 c,r,m,h,s=enamel(p,(214,208,192),.42);im=letters([('PULL',-43,-6,100,114.5,2.4),('DOWN',7,44,100,114.5,2.4)],True);wd,b=lay(p,im,.35)
 if 'low' in p.key:wd=wd*0;b=b*0
 h=h+.2*b;red_=(142,32,28);c=c*(1-wd)[...,None]+np.array(red_,'f')*wd[...,None]
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.45);q=soil(p);G1=grain(p,5,36);G2=grain(p,6,13);G3=grain(p,7,5);G4=grain(p,8,2.)
 c=mix(c,.30*step(G1+.4*G2,-.5,1.6)*(1-wd),(188,170,132));e=1.25*p.crest+.42*G2+.34*G3+.16*G4+.5*step(-p.z,-97,-93)*(np.abs(p.x-1)>13)-.7*(1-p.crest);c,r,h,gone=chips(p,c,r,h,e,1.55,full(p,(146,142,136))*(1+.05*G3)[...,None],(150,140,120));m=m+.6*gone
 k=wd*step(G2+.8*G3+.5*G4,1.5,2.4);c=mix(c,.6*k,(200,180,162)) # red print rubbed off the letters
 rim=sat(cv.GaussianBlur(wd,(0,0),max(1.,.8*p.s))*1.8)*(1-wd);c=mix(c,.35*rim,(128,104,80));k=ga(p.z-95,7)*step(G2+.5*G3+.6,-.4,1.2)*(1-gone);c=mix(c,.34*k,(116,96,72));r=r+.05*k # fingers on the lower edge
 return dirt(p,q,c,sat(r),sat(m),h,s,grime=(70,54,42),dust=(172,160,138))
def chrome(p,w):
 a=n(p.S('Metal009','Roughness',4,3)) if 'Metal009' in sc.ROWS else n(p.S('SurfaceImperfections014',k=3.,i=3));c=full(p,(186,184,178))*(1+.04*a)[...,None];r=.27+.05*a;m=np.ones(p.shape,'f');h=.5+.012*a;s=p.slope('SurfaceImperfections014',4.,6.,3) if 0 else p.slope('Plastic004',4.,5.,3)
 X,Z=p.x,p.z-176;R=np.hypot(X,Z);f=p.N[...,1]<-.8;k=f*step(-np.maximum(np.abs(X)-.9,np.abs(Z)-3.8),-.15,.15);k=np.maximum(k,f*step(-(np.hypot(X,Z-1.6)-1.9),-.15,.15));g=f*ga(R-5.6,.35);c=c*(1-.93*k)[...,None]*(1-.55*g)[...,None];m=m*(1-k);r=r+.4*k;h=h-.3*k-.12*g
 if not w:return c,sat(r),m,h,s
 G2=grain(p,6,8);G3=grain(p,7,3);G4=grain(p,8,1.4);t=f*step(p.S('Scratches003',i=5,k=5.),.35,.9)*np.exp(-R/7);c=mix(c,.3*t,(120,116,110));r=r+.15*t+.10*step(G2,-.4,1.4);v=step(.7*G4+.6*G3+1.2*p.crest*.4+.6*step(R,12.,15.),1.7,2.2);c=mix(c,.75*v,(112,66,36));r=r+.4*v;m=m*(1-.8*v);k=ga(R-10.6,.7);c=mix(c,.5*k,(66,48,38));m=m*(1-.4*k)
 return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(62,46,38),dust=(150,136,120))
def screw(p,w):
 a=n(p.S('Plastic004','Roughness',5,3));c=full(p,(128,43,32))*(1+.04*a)[...,None];r=.46+.05*a;m=np.zeros(p.shape,'f');h=.5+.03*a;s=p.slope('Plastic004',5.,12.,3)
 dx,dz=p.x-83,p.z-15.5;k=(p.N[...,1]<-.6)*step(-np.abs(dx*.8+dz*.6),-.55,-.3);h=h-.3*k;b=(p.N[...,1]<-.6)*step(-np.abs(dx*.8+dz*.6),-1.5,-.8);c=mix(c,.7*b,(150,142,132));m=m+.5*b;c=c*(1-.8*k)[...,None]
 if not w:return c,r,sat(m),h,s
 c=mix(c,.4*p.crest,(158,146,136));return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(52,28,24),dust=(150,120,108))
def dark(p,w):
 a=n(p.S('Plastic004','Roughness',4,3));c=full(p,(38,36,35))*(1+.07*a)[...,None];r=.6+.05*a;h=.5+.03*a;s=p.slope('Plastic004',4.,12.,3)
 if w:c=mix(c,.3*step(grain(p,6,6),-.2,1.5),(92,80,70))
 return c,sat(r),np.zeros(p.shape,'f'),h,s
if __name__=='__main__':run(globals())
