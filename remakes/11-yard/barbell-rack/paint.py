"""Grey painted tube rack, cast iron plates and worn steel pegs. The plates are painted as on the loaded barbell. See guide/paint.md."""
from painter import *
PY=-377.;PL=dict(large=(188.,28.,46.,12.),mid=(170.,25.,42.,-31.),small=(125.,18.5,33.,47.));PZ=dict(large=1600.4,mid=901.4,small=477.4);PEGS=[479.,903.,1252.,1602.]
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
@lru_cache(20)
def noise(seed):t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((512,512),dtype='f'),(0,0),1.1);return t/t.std()
def tex(seed,a,b,mm):return cv.remap(noise(seed),np.float32((a/mm*2+256)%510),np.float32((b/mm*2+256)%510),cv.INTER_LINEAR)
flat=tex
def grain(p,seed,mm):
 "Soft random patches of about mm size by real position, so they run on from piece to piece."
 o=np.zeros(p.shape,'f')
 for ax in range(3):a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*tex(seed,a,b,mm)
 return o
def rusted(p,G2,G3,G4):c=full(p,(88,63,49))*(1+.08*G3+.05*G4)[...,None];c=mix(c,.4*step(G2+.5*G4,.2,1.6),(122,82,55));return mix(c,.4*step(-G2+.6*G3,.3,1.6),(58,45,39))
@lru_cache(1)
def print_():
 im=Image.new('L',(1360,480),0);d=ImageDraw.Draw(im);f=font('ariblk.ttf',300);b=d.textbbox((0,0),'ULTOR',font=f);g=Image.new('L',(b[2]-b[0],b[3]-b[1]),0);ImageDraw.Draw(g).text((-b[0],-b[1]),'ULTOR',fill=255,font=f);im.paste(g.resize((1000,250),Image.LANCZOS),(180,115));return np.asarray(im).astype('f')/255
def welds(p):
 "How far a place is from the nearest weld seam or bolted joint, in millimetres."
 k=p.key;d=np.full(p.shape,1e3,'f');y,z=p.y,p.z;box=lambda a,b,c,u,v,w:np.sqrt(np.maximum(np.abs(a)-u,0)**2+np.maximum(np.abs(b)-v,0)**2+np.maximum(np.abs(c)-w,0)**2)
 if 'frame' in k and 'weld' not in k:
  for zz,g in((50.,1),(2019.,-1)):d=np.minimum(d,np.where((np.abs(y-567)<54)&(np.abs(z-zz)<54),np.abs((y-567)+g*(z-zz))*.707,1e3))
  for zz in(100.,1969.):d=np.minimum(d,box(y-PY,z-zz,0*y,51,2,1))
  for i in range(3):d=np.minimum(d,np.where(y>610,box(z-1055-308.4*i,0*y,0*y,93,1,1),1e3))
 if 'post' in k and 'weld' not in k:d=np.minimum(np.abs(z-100),np.abs(z-1969))
 if 'mount' in k:d=np.minimum(d,np.abs(np.abs(((z-1055+154.2)%308.4)-154.2)-88))
 if 'gusset' in k:d=np.minimum(d,np.minimum(np.abs(np.abs(y-PY)-51),np.abs(z-100)))
 return d
def tube(p,w,hook=False):
 o=n(p.S('PaintedMetal014','Roughness',3,4));c=full(p,(134,137,141))*(1+.025*o)[...,None];r=.52+.05*o;m=np.zeros(p.shape,'f');h=.55+.015*o;s=p.slope('PaintedMetal009',3.,22.,4);k=False
 if k:u=(-p.y+95)*6-300*6;ink=cv.remap(print_(),np.float32(u),np.float32((519.5+17-p.z)*6),cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT)*(p.N[...,0]<-.7)
 if not w:return (mix(c,.85*ink,(214,212,204)) if k else c),r,m,h,s
 p.ao=np.maximum(p.ao,.35);G0,G1,G2,G3,G4=[grain(p,a,b) for a,b in((3,240),(5,90),(6,32),(7,11),(8,4.))];up=step(p.N[...,2],.3,.9)
 c=mix(c,.40*step(G0+.5*G1,-.3,1.5),(152,154,154));c=mix(c,.35*step(-G0+.5*G1,.1,1.6),(108,111,115));c=mix(c,.30*up,(162,163,160));r=r+.14*up
 if k:c=mix(c,.85*ink*(1-.8*step(G2+.7*G3+.5*G4,.5,1.1)),(206,204,196))
 d=welds(p);low=np.exp(-np.maximum(p.z,0)/45.);e=1.0*p.crest+.42*G2+.36*G3+.22*G4+1.0*np.exp(-d/11.)+.55*low-.35;gone=step(e,.98,1.12);R=rusted(p,G2,G3,G4);bare=full(p,(124,119,112));ru=step(.6*G2+.5*G3+.4*G4+1.2*np.exp(-d/16.)+.8*low,-.3,.6)
 if hook:
  seat=step(p.z,1001,1004)*step(-p.z,-1046,-1020)*step(p.N[...,2]-.45*p.N[...,1],.1,.6);gone=np.maximum(gone,seat*step(G2+.6*G3+1.5,-.2,.5));ru=ru*(1-.85*seat)
 ring_=sat(cv.GaussianBlur(gone,(0,0),max(1.,1.3*p.s))*1.8)*(1-gone);c=mix(c,.4*ring_,(150,148,143));halo=sat(cv.GaussianBlur(gone,(0,0),max(1.,5*p.s))*1.5)*(1-gone)*ru;c=mix(c,.38*halo,(128,92,66))
 c=c*(1-gone)[...,None]+mix(bare,ru,R)*gone[...,None];r=r*(1-gone)+(.45+.35*ru)*gone;m=.8*gone*(1-ru);h=h-.13*gone
 side=step(np.abs(p.N[...,2]),.5,.3);run=side*step(.7*G2+.6*tex(11,p.x+p.y,p.z*.25,9),.3,1.6)
 z0=1950. if 'post' in p.key or 'frame' in p.key else 0.
 if z0:run=run*(p.z<z0)*np.exp(-np.maximum(z0-p.z,0)/75.);c=mix(c,.6*run*(1-gone),(116,76,50));r=r+.10*run
 mud=step(-p.z,-150,-10)*step(G1+.6*G2+.5,-.8,1.2);c=mix(c,.42*mud,(132,117,95));r=r+.16*mud
 if 'upright' in p.key+('upright' if 'frame' in p.key else ''):hand=step(p.y,500,520)*step(p.z,1000,1150)*step(-p.z,-1700,-1500)*step(G2+.7,-.6,1.);c=mix(c,.25*hand,(84,82,79));r=r-.12*hand
 return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(56,48,41),dust=(146,140,128))
def hook(p,w):
 c,r,m,h,s=tube(p,w)
 if w:
  z=(p.z-1055+154.2)%308.4+900.8;seat=np.exp(-(np.hypot(p.y-636,z-1106)/24.)**4);arm=step(p.N[...,2]-p.N[...,1]*.8,.5,1.)*step(p.y,640,660)*.75;k=np.maximum(seat,arm)*step(tex(6,p.y+p.x,p.z,30)+.6*tex(7,p.y+p.x,p.z,9)+1.,-.3,.5)*(np.abs(p.N[...,0])<.6);c=mix(c,.85*k,(136,133,128));r=r*(1-k)+.36*k;m=np.maximum(m,.85*k)
 return c,r,m,h,s
def weld(p,w):
 a=n(p.S('Metal009','Roughness',4,3));G2,G3,G4=[grain(p,a_,b) for a_,b in((6,32),(7,9),(8,3.))];c=full(p,(116,115,113))*(1+.05*a)[...,None];r=.55+.05*a;m=np.zeros(p.shape,'f');h=.5+.06*np.sin(p.u*1.5+.8*G3)+.04*G4;s=p.slope('Rust004',4.,12.,3)
 if w:k=step(G2+.7*G3+.5*G4,-.9,.6);c=c*(1-.9*k)[...,None]+rusted(p,G2,G3,G4)*(.9*k)[...,None];r=r+.25*k;return dirt(p,soil(p),c,sat(r),m,h,s,grime=(52,44,38),dust=(140,132,118))
 return c,r,m,h,s
def bolt(p,w):
 a=n(p.S('PaintedMetal014','Roughness',4,3));c=full(p,(150,149,145))*(1+.04*a)[...,None];r=.42+.05*a;m=np.full(p.shape,.9,'f');h=.5+.02*a;s=p.slope('Rust004',4.,10.,3)
 if w:G2,G3,G4=[grain(p,a_,b) for a_,b in((6,24),(7,8),(8,3.))];k=step(.6*G2+.6*G3+.4*G4-.4*p.crest,-.9,.6);c=c*(1-.9*k)[...,None]+rusted(p,G2,G3,G4)*(.9*k)[...,None];r=r+.35*k;m=m*(1-.92*k);return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(52,44,38),dust=(140,132,118))
 return c,r,m,h,s
def plastic(p,w):
 a=n(p.S('Plastic004','Roughness',4,3));c=full(p,(40,40,41))*(1+.03*a)[...,None];r=.62+.05*a;m=np.zeros(p.shape,'f');h=.5+.02*a;s=p.slope('Plastic004',4.,8.,3)
 if w:G2,G3=grain(p,6,28),grain(p,7,9);c=mix(c,.45*step(G2+.6*G3,-.8,1.4),(92,88,81));r=r+.1;return dirt(p,soil(p),c,sat(r),m,h,s,grime=(46,42,37),dust=(140,132,118))
 return c,r,m,h,s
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
 nm=next(k for k in PL if k in p.key);Rr,rim,rh,t=PL[nm];q=np.radians(t);S_=np.sign(p.x[p.on].mean()) if p.on.any() else 1.;a0,b0=(p.y-PY)*S_,p.z-PZ[nm];a=a0*np.cos(q)+b0*np.sin(q);b=-a0*np.sin(q)+b0*np.cos(q);R=np.hypot(a,b);front=p.N[...,0]*S_>.6;back=p.N[...,0]*S_<-.6;edge=~front&~back;ang=np.arctan2(b,a);sd=dict(large=0,mid=700,small=1500)[nm]
 u=np.where(edge&(R>Rr-8),ang*Rr,a)+sd+np.where(back,900,0);v=np.where(edge&(R>Rr-8),p.x*1.,b)+np.where(back,300,0);G1,G2,G3,G4=[flat(s_,u,v,mm) for s_,mm in((5,95),(6,34),(7,12),(8,4.5))];R0=scan(p,2.6,3)
 o=n(p.S('PaintedMetal014','Roughness',3,4));c=full(p,(99,100,104))*(1+.03*o)[...,None];r=.56+.05*o;m=np.zeros(p.shape,'f');h=.5+.02*o+.018*G4;s=p.slope('PaintedMetal009',3.,17.,4)
 im=words();N=im.shape[0];k=max(1.,N/2/Rr/max(p.s,1e-3));W=cv.GaussianBlur(im,(0,0),max(.6,.45*k));B=cv.GaussianBlur(im,(0,0),max(1.,.9*N/2/Rr));X,Y=np.float32((a/Rr+1)*N/2),np.float32((1-b/Rr)*N/2);field=front&(R<Rr-rim-3)&(R>rh+2)
 wd=cv.remap(W,X,Y,cv.INTER_LINEAR)*field;bd=cv.remap(B,X,Y,cv.INTER_LINEAR)*field;h=h+.42*bd
 if not w:return c*(1+.05*wd)[...,None],r,m,h,s
 p.ao=np.maximum(p.ao,.3);Q=soil(p);low=0*p.z
 c=mix(c,.4*step(G1+.5*G2,-.3,1.5),(116,116,118));c=mix(c,.35*step(-G1+.5*G2,.1,1.6),(72,72,75))
 # paint is rubbed off rims, ribs, hub and the tops of the letters, down to dark bare iron
 rimz=(R>Rr-rim+1)&~back;e=1.05*p.crest+.42*G2+.36*G3+.22*G4+.55*rimz+.45*edge*(R>Rr-8)+.75*wd+.4*(R<rh+1)*front-.55*(field&(wd<.3))-.25;gone=step(e,.75,.95)
 ir=full(p,(112,106,100))*(1+.07*R0+.05*G3)[...,None];rs=step(.6*G2+.6*G3+.4*G4-.35*p.crest-.35*rimz+.5*low,.15,1.1);ir=mix(ir,.75*rs,(88,64,50));c=mix(c,gone,ir);r=r*(1-gone)+(.47+.28*rs)*gone;m=.75*gone*(1-.85*rs);h=h-.07*gone
 # rust in the sunk fields and beside the letters
 k=sat(cv.GaussianBlur(wd,(0,0),max(1.,2.*p.s))*1.7)*(1-wd)*field;c=mix(c,.45*k,(62,52,46));f2=step(G2+.6*G3+.5*G4+.35*field+.6*low+.5*back,1.15,2.3)*(1-gone);c=mix(c,.8*f2,(84,62,49));c=mix(c,.30*f2*step(G4+.5*R0,.3,1.4),(122,82,56));r=r+.22*f2;h=h+.03*f2*G4
 d=sat(p.crease*1.2)*step(G2+.8,-.4,1.);c=mix(c,.4*d,(58,48,42));c=mix(c,.5*low*step(G2+.5*G3,-.7,.8),(118,104,86));r=r+.15*low
 return dirt(p,Q,c,sat(r),sat(m),h,s,grime=(52,44,38),dust=(134,126,114))
def peg(p,w):
 x=np.abs(p.x);ang=np.arctan2(p.z-p.z[p.on].mean() if p.on.any() else p.z,p.y-PY)*24;a=n(p.S('PaintedMetal014','Roughness',3,3));c=full(p,(154,152,149))*(1+.05*a)[...,None];r=.38+.05*a;m=np.ones(p.shape,'f');h=.5+.02*a;s=p.slope('Plastic004',4.,8.,3)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.35);G2,G3,G4=[tex(k,x,ang,mm) for k,mm in((6,34),(7,11),(8,4.))];up=step(p.N[...,2],-.1,.7);e=.55*G2+.45*G3+.35*G4+1.1*step(-x,-728,-712)-.9*up+.35;rs=step(e,.4,1.5);R=rusted(p,G2,G3,G4);c=c*(1-.88*rs)[...,None]+R*(.88*rs)[...,None];r=r+.34*rs;m=m*(1-.92*rs);h=h+.03*rs*G4
 return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(52,44,38),dust=(134,126,114))
def badge(p,w):
 fr=p.N[...,0]>.5;u=(p.y-567+43)*15.8;v=(1465-p.z)*16;t=cv.remap(print_(),np.float32(u),np.float32(v),cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT)*fr;b=cv.remap(cv.GaussianBlur(print_(),(0,0),6),np.float32(u),np.float32(v),cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT)*fr;fx=np.maximum(np.abs(p.y-567)/85,0);line=step(np.maximum(np.abs(p.y-567)-43,np.abs(p.z-1450)-15),-3.2,-2.9)*step(-np.maximum(np.abs(p.y-567)-43,np.abs(p.z-1450)-15),2.,2.3)*fr
 rv=np.minimum(np.hypot(p.y-567+38,p.z-1450),np.hypot(p.y-567-38,p.z-1450));dome=np.sqrt(np.clip(1-(rv/2.5)**2,0,1))*fr;a=n(p.S('PaintedMetal014','Roughness',4,3));bg=full(p,(38,40,43))*(1+.04*a)[...,None];mt=np.maximum(np.maximum(t,line),(dome>0)*1.);c=mix(bg,mt,(172,170,164));r=.5+.05*a-.12*mt;m=.9*mt;h=.45+.22*b+.10*line+.3*dome;s=p.slope('Plastic004',4.,8.,3)
 if w:G2,G3,G4=[tex(k,p.y+p.x,p.z,mm) for k,mm in((6,30),(7,10),(8,3.5))];k=step(G2+.7*G3+.5*G4+.8*p.crest,1.2,1.9)*(dome<=0);c=c*(1-.85*k)[...,None]+rusted(p,G2,G3,G4)*(.85*k)[...,None];r=r+.25*k;m=m*(1-.9*k);c=mix(c,.25*step(G2+.5*G3,-.5,1.5),(108,103,96));return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(52,44,38),dust=(140,132,118))
 return c,r,m,h,s
if __name__=='__main__':run(globals())
