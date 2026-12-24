"""Cast iron plates in worn grey paint, a bare steel bar and spring collars. The words are relief of the casting. See guide/paint.md."""
from painter import *
H=190.;PL=dict(large=(190.,28.,46.,12.),mid=(172.,25.,42.,-31.),small=(126.,18.5,33.,47.))
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
@lru_cache(20)
def noise(seed):t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((512,512),dtype='f'),(0,0),1.1);return t/t.std()
def flat(seed,x,z,mm):return cv.remap(noise(seed),np.float32((x/mm*2+230)%510),np.float32((z/mm*2+230)%510),cv.INTER_LINEAR)
@lru_cache(1)
def words():
 "BARBELL three times round a plate of radius 1; tops outward."
 N=1500;W=Image.new('L',(N,N),0);f=font('arialbd.ttf',150);cap=f.getbbox('B');ch=cap[3]-cap[1];A=[(c,f.getlength(c)) for c in 'BARBELL'];gap=20;tot=sum(w for _,w in A)+gap*6;k=.145*N/2/ch;r=.665*N/2
 for mid in(30,150,270):
  s=-tot/2
  for c,w in A:
   a=np.radians(mid)-(s+w/2)*k*1.0/(r+.07*N/2);s+=w+gap;im=Image.new('L',(260,260),0);ImageDraw.Draw(im).text((130-w/2,130-ch/2-cap[1]),c,fill=255,font=f);im=im.resize((int(260*k),int(260*k)),Image.LANCZOS).rotate(np.degrees(a)-90,resample=Image.BICUBIC,expand=True);R=r+.072*N/2;x,y=N/2+R*np.cos(a),N/2-R*np.sin(a);W.paste(255,(int(x-im.width/2),int(y-im.height/2)),im)
 return np.asarray(W).astype('f')/255
def scan(p,k,seed,name='Rust004'):a=p.S(name,'Color',k,seed);return np.clip(n(a if a.ndim==2 else a.mean(-1)),-2.5,2.5)
def iron(p,w):
 nm=next(k for k in PL if k in p.key);Rr,rim,rh,t=PL[nm];q=np.radians(t);S_=np.sign(p.x[p.on].mean()) if p.on.any() else 1.;a0,b0=p.y*S_,p.z-H;a=a0*np.cos(q)+b0*np.sin(q);b=-a0*np.sin(q)+b0*np.cos(q);R=np.hypot(a,b);front=p.N[...,0]*S_>.6;back=p.N[...,0]*S_<-.6;edge=~front&~back;ang=np.arctan2(b,a);sd=dict(large=0,mid=700,small=1500)[nm]
 u=np.where(edge&(R>Rr-8),ang*Rr,a)+sd+np.where(back,900,0);v=np.where(edge&(R>Rr-8),p.x*1.,b)+np.where(back,300,0);G1,G2,G3,G4=[flat(s_,u,v,mm) for s_,mm in((5,95),(6,34),(7,12),(8,4.5))];R0=scan(p,2.6,3)
 o=n(p.S('PaintedMetal014','Roughness',3,4));c=full(p,(99,100,104))*(1+.03*o)[...,None];r=.56+.05*o;m=np.zeros(p.shape,'f');h=.5+.02*o+.018*G4;s=p.slope('PaintedMetal009',3.,17.,4)
 im=words();N=im.shape[0];k=max(1.,N/2/Rr/max(p.s,1e-3));W=cv.GaussianBlur(im,(0,0),max(.6,.45*k));B=cv.GaussianBlur(im,(0,0),max(1.,.9*N/2/Rr));X,Y=np.float32((a/Rr+1)*N/2),np.float32((1-b/Rr)*N/2);field=front&(R<Rr-rim-3)&(R>rh+2)
 wd=cv.remap(W,X,Y,cv.INTER_LINEAR)*field;bd=cv.remap(B,X,Y,cv.INTER_LINEAR)*field;h=h+.42*bd
 if not w:return c*(1+.05*wd)[...,None],r,m,h,s
 p.ao=np.maximum(p.ao,.3);Q=soil(p);low=step(-p.z,-70,-10)
 c=mix(c,.4*step(G1+.5*G2,-.3,1.5),(116,116,118));c=mix(c,.35*step(-G1+.5*G2,.1,1.6),(72,72,75))
 # paint is rubbed off rims, ribs, hub and the tops of the letters, down to dark bare iron
 rimz=(R>Rr-rim+1)&~back;e=1.05*p.crest+.42*G2+.36*G3+.22*G4+.55*rimz+.45*edge*(R>Rr-8)+.75*wd+.4*(R<rh+1)*front-.55*(field&(wd<.3))-.25;gone=step(e,.75,.95)
 ir=full(p,(112,106,100))*(1+.07*R0+.05*G3)[...,None];rs=step(.6*G2+.6*G3+.4*G4-.35*p.crest-.35*rimz+.5*low,.15,1.1);ir=mix(ir,.75*rs,(88,64,50));c=mix(c,gone,ir);r=r*(1-gone)+(.47+.28*rs)*gone;m=.75*gone*(1-.85*rs);h=h-.07*gone
 # rust in the sunk fields and beside the letters
 k=sat(cv.GaussianBlur(wd,(0,0),max(1.,2.*p.s))*1.7)*(1-wd)*field;c=mix(c,.45*k,(62,52,46));f2=step(G2+.6*G3+.5*G4+.35*field+.6*low+.5*back,1.15,2.3)*(1-gone);c=mix(c,.8*f2,(84,62,49));c=mix(c,.30*f2*step(G4+.5*R0,.3,1.4),(122,82,56));r=r+.22*f2;h=h+.03*f2*G4
 d=sat(p.crease*1.2)*step(G2+.8,-.4,1.);c=mix(c,.4*d,(58,48,42));c=mix(c,.5*low*step(G2+.5*G3,-.7,.8),(118,104,86));r=r+.15*low
 return dirt(p,Q,c,sat(r),sat(m),h,s,grime=(52,44,38),dust=(134,126,114))
def bar(p,w):
 x=np.abs(p.x);ang=np.arctan2(p.z-H,p.y);v=ang*17.5;a=n(p.S('PaintedMetal014','Roughness',3,3));c=full(p,(158,156,153))*(1+.05*a)[...,None];r=.36+.05*a;m=np.ones(p.shape,'f');h=.5+.02*a;s=p.slope('Plastic004',4.,7.,3)
 kn=step(x,108,112)*step(-x,-412,-408);kx=np.maximum(np.sin((x+v)*np.pi/1.7),np.sin((x-v)*np.pi/1.7));h=h-.16*kn*sat(kx*1.6-.6);c=c*(1-.12*kn*sat(kx*1.6-.6))[...,None];r=r+.08*kn
 if not w:return c,r,m,h,s
 G1,G2,G3,G4=[flat(s_,x,v,mm) for s_,mm in((5,110),(6,36),(7,12),(8,4.))];grip=ga(x-260,130);hook=ga(x-591,55);e=.55*G1+.5*G2+.45*G3+.35*G4-1.1*grip-1.*hook+.9*step(x,770,800)+.2;rs=step(e,.6,1.9);c=mix(c,.85*rs,(90,64,49));c=mix(c,.30*rs*step(G4+.5*G3,.3,1.5),(126,84,56));r=r+.35*rs;m=m*(1-.9*rs);h=h+.03*rs*G4
 c=mix(c,.30*step(G2+.4*G3,-.4,1.4)*(1-rs),(120,114,108));c=mix(c,.4*grip*(1-rs)*step(G2+.6*G3,.2,1.4),(92,82,72));r=r-.07*hook
 return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(52,44,38),dust=(134,126,114))
def spring(p,w):
 a=n(p.S('PaintedMetal014','Roughness',4,3));c=full(p,(150,148,145))*(1+.05*a)[...,None];r=.32+.05*a;m=np.ones(p.shape,'f');h=.5+.02*a;s=p.slope('Plastic004',4.,8.,3)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.35);G2=flat(6,p.y*1.+p.x,p.z,22);G3=flat(7,p.y+p.x,p.z,8);G4=flat(8,p.y+p.x,p.z,3.);rs=step(.5*G2+.5*G3+.4*G4+.7*step(-p.z,-H-32,-H-14),.35,1.3);c=mix(c,.85*rs,(90,62,47));r=r+.38*rs;m=m*(1-.9*rs)
 return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(52,44,38),dust=(134,126,114))
if __name__=='__main__':run(globals())
