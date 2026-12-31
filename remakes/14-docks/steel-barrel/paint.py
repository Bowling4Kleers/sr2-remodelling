"""White oil drum left by the water: paint bitten through by rust at rims and hoops, brown runs, torn dark patches, printed hazard diamond. See guide/paint.md."""
from painter import *
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def grain(p,seed,mm):
 "Soft random patches of about mm size, laid out by real position so they run on from piece to piece."
 g=np.random.default_rng(seed);o=np.zeros(p.shape,'f')
 for ax in range(3):
  t=cv.GaussianBlur(g.standard_normal((256,256),dtype='f'),(0,0),1.1);t/=t.std();a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*cv.remap(t,np.float32((a/mm*2+130)%255),np.float32((b/mm*2+130)%255),cv.INTER_LINEAR)
 return o
_grain0=grain
def grain(p,seed,mm,*a):
 "The soft patches with finer and finer ones on top: a stain or a chip gets a broken edge like a real one."
 o=_grain0(p,seed,mm,*a);t=1.
 for i,(k,f) in enumerate(((.42,.45),(.17,.27),(.07,.16))):
  if mm*k*p.s>2.5:o=o+f*_grain0(p,seed+700+i,mm*k,*a);t+=f*f
 return o/t**.5
def runs(seed,turn,z,cells,tall):
 "Streaks down the wall that close all the way round: turn 0..1, cells round the drum, tall in mm."
 g=np.random.default_rng(seed).standard_normal((64,cells*2),dtype='f');g=cv.GaussianBlur(np.tile(g,(1,3)),(0,0),1.1)[:,cells*2:cells*4+2];g/=g.std();return cv.remap(g,np.float32(turn*cells*2),np.float32((z/tall*2+20)%62),cv.INTER_LINEAR)
def sign():
 "EXPLOSIVES 1 diamond, drawn upright on its corner at 6 pixels per mm; returns color and cover."
 n_=2260;im=Image.new('RGB',(n_,n_),(0,0,0));m=Image.new('L',(n_,n_),0);d=ImageDraw.Draw(im);c=n_/2;q=lambda r:[(c,c-r),(c+r,c),(c,c+r),(c-r,c)]
 ImageDraw.Draw(m).polygon(q(1112),fill=255);d.polygon(q(1112),fill=(232,229,220));d.polygon(q(1030),fill=(247,154,52));d.polygon(q(1000),fill=(12,10,9));d.polygon(q(974),fill=(247,154,52)) # white border like the game's sticker
 g=np.random.default_rng(7);k=(12,10,9);bx,by=c,c-455
 for i in range(15):
  a=i*2*np.pi/15+.1;r=285 if i%2 else 205;d.polygon([(bx+95*np.cos(a-.16),by+95*np.sin(a-.16)),(bx+r*np.cos(a),by+r*np.sin(a)),(bx+95*np.cos(a+.16),by+95*np.sin(a+.16))],fill=k)
 d.ellipse((bx-112,by-112,bx+112,by+112),fill=k);d.ellipse((bx-58,by-70,bx-16,by-28),fill=(247,154,52))
 for x,y,s in((-375,170,30),(360,150,34),(-320,20,22),(305,-10,26)):d.polygon([(c+x-s,by+y),(c+x,by+y-s*1.3),(c+x+s*.8,by+y+s*.4),(c+x-s*.1,by+y+s)],fill=k)
 def word(t,h,y):
  f=font('arialbd.ttf',h);b=d.textbbox((0,0),t,font=f);d.text((c-(b[0]+b[2])/2,y-(b[1]+b[3])/2),t,font=f,fill=k)
 f=font('ARIALNB.TTF',600);b=f.getbbox('EXPLOSIVES');wm=Image.new('L',(b[2]-b[0],b[3]-b[1]),0);ImageDraw.Draw(wm).text((-b[0],-b[1]),'EXPLOSIVES',font=f,fill=255);wm=wm.resize((1430,335),Image.LANCZOS);im.paste(k,(int(c)-715,int(c)+45-167),wm) # as large as on the game's sticker: 64 % of its width, 15 % of its height
 word('1',290,c+774);return np.asarray(im).astype('f'),np.asarray(m).astype('f')/255
def rusty(p):
 a=n(p.S('Rust004','Color',2.6,3).mean(2)) if p.S('Rust004','Color',2.6,3).ndim==3 else n(p.S('Rust004','Color',2.6,3));G3=grain(p,31,13);G4=grain(p,32,4.5)
 c=full(p,(98,62,40))*(1+.14*a)[...,None];c=mix(c,.55*step(.6*G3+.5*a,.2,1.7),(140,86,46));c=mix(c,.6*step(-.7*G3+.4*G4,.3,1.7),(54,36,27));return c,.86+.04*a,.40+.04*a+.02*G4,p.slope('Rust004',2.6,22.,3)
def drum(p,w):
 z=p.z;R=np.hypot(p.x,p.y);turn=(np.arctan2(p.x,-p.y)/(2*np.pi)+.5)%1;ang=(turn-.5)*360;S=(turn-.5)*2*np.pi*350;wall=R>340;flat=step(np.abs(p.N[...,2]),.75,.95)*(R<344)
 o=n(p.S('Metal049B','Roughness',2.2,5)) if 'Metal049B' in sc.ROWS else n(p.S('Plastic004','Roughness',3,5));c=full(p,(216,213,205))*(1+.012*o)[...,None];r=.46+.03*o;m=np.zeros(p.shape,'f');h=np.full(p.shape,.62,'f')+.006*o;s=p.slope('Plastic004',3,10.,4)
 seam=wall*ga(np.abs(np.abs(ang)-180)*6.1-0,3.2);h=h+.05*seam
 X,Z=S+35,z-667;on=(np.abs(X)+np.abs(Z)<188)&wall&(p.y<0);im,cov=sign();u,v=np.float32(1130+X*6),np.float32(1130-Z*6);dc=cv.remap(im,u,v,cv.INTER_AREA if p.s<3 else cv.INTER_LINEAR);dm=cv.remap(cov,u,v,cv.INTER_LINEAR)*on
 if p.s<4:k=max(3,int(6/p.s)|1);dc=cv.remap(cv.blur(im,(k,k)),u,v,cv.INTER_LINEAR)
 if not w:c=c*(1-dm[...,None])+dc*dm[...,None];return c,r,m,h,s
 p.ao=np.maximum(p.ao,.45);q=soil(p);G0=grain(p,3,210);G1=grain(p,5,85);G2=grain(p,6,30);G3=grain(p,7,11);G4=grain(p,8,4)
 a1=runs(11,turn,z,26,420);a2=runs(12,turn,z,70,260);a3=runs(13,turn,z,170,190)
 low=lambda z0,up,down:np.where(z>z0,np.exp(-np.abs(z-z0)/up),np.exp(-np.abs(z-z0)/down)) # stain that hangs down from a line
 rim=np.where(wall,np.maximum(np.exp(-np.maximum(884-z,0)/100),.9*np.exp(-np.maximum(z-6,0)/60)),np.exp(-np.maximum(338-R,0)/48));hoop=np.where(wall,np.maximum(low(576,20,75),low(281,20,85)),0)
 bung=np.maximum(ga(np.hypot(p.x,p.y+258)-42,17),.8*ga(np.hypot(p.x,p.y-278)-28,11))*(1-wall)*(z>400);edge=np.maximum.reduce([rim,.88*hoop,bung])
 k=sat(1.15*edge*(.72+.40*a1*wall+.34*G1)+.10*G2*edge);c=mix(c,.74*step(k,.10,.80),(138,108,80)) # soft brown shade round every edge
 k=step(.55*a1+.55*a2+.25*a3+1.5*hoop+.8*rim+.35*G0,0.85,2.3)*wall;c=mix(c,.55*k,(138,102,66));k=step(.8*a2+.5*a3+.9*hoop+.4*G1,1.5,2.7)*wall;c=mix(c,.42*k,(158,122,62)) # brown and ochre runs
 c=mix(c,.10*step(G1+.4*G2,.2,1.8),(158,160,152));r=r+.05*step(G1,.2,1.6)
 c=c*(1-(dm*.94)[...,None])+dc*(dm*.94)[...,None]*(1-.06*step(edge+.3*G1,.2,1.))[...,None];r=r-.08*dm;h=h+.03*dm;c=mix(c,dm*.30*step(.6*a2+.5*a3+.3*G1,.5,1.8),(150,104,62));c=mix(c,dm*.22*step(G1-.3*G2,-.2,1.5),(206,190,160))
 # paint gone: torn borders at the edges, some large patches as in the old picture
 e=1.45*np.where(edge>.35,edge,edge*.6)+.30*a1*wall+.34*G2+.30*G3+.12*G4+.25*G1;gone=step(e,1.62,1.72)
 for A0,Z0,sx,sz,k in((33,232,62,96,1.),(24,128,26,22,.9),(38,112,22,20,.9),(-48,128,34,28,1.),(-6,835,70,52,1.),(112,92,120,34,1.),(150,96,46,40,.9),(98,300,26,20,.8),(-118,160,40,50,.8)):
  d=np.hypot(((ang-A0+180)%360-180)*6.1/sx,(z-Z0)/sz);gone=np.maximum(gone,wall*step(k*(1.15-d)+.34*G2+.24*G3+.05*G4,.42,.50))
 spot=step(.9*G3+.6*G4+.25*G1,2.75,2.95);scr=step(p.S('Scratches003',i=5,k=1.6),.45,.9)*step(G1+.5*a1,.2,1.6);gone=np.maximum(gone,.9*spot);ed=(188-np.abs(X)-np.abs(Z))/2**.5;keep=dm*step(ed+3.*G3+1.6*G4,1.,3.5);gone=gone*(1-keep) # the sticker covers the paint, so rust stops under it and only frays its rim
 kd=dm*step(1.15-np.hypot(X/30,(Z+129)/34),0,.3);c=mix(c,.75*kd,dc);p.ao=np.maximum(p.ao,.95*kd);gone=gone*(1-.97*kd) # one can still read the class number
 rc,rr,rh,rs=rusty(p);dark=step(.7*G1+.35*G2+.8*wall*(z<340),.2,1.3);rc=mix(rc,.62*dark,(50,31,24))
 soft=cv.GaussianBlur(gone,(0,0),max(1.,3.*p.s));lip=sat(soft*1.7)*(1-gone);c=mix(c,.55*lip*sat(.7+.3*G4),(128,84,50));h=h+.05*lip
 c=c*(1-gone)[...,None]+rc*gone[...,None];r=r*(1-gone)+rr*gone;h=h*(1-gone)+rh*gone;s=s*(1-gone)[...,None]+rs*gone[...,None]
 c=mix(c,.35*scr*(1-gone),(146,140,130));r=r+.1*scr
 if (~wall).any():k=(1-wall)*step(ga(R-331,13)*(.8+.4*G2)+.35*step(G1+.5*G2,.9,2.),.35,1.)*(z>400);c=mix(c,.45*k,(116,84,56));r=r-.10*k # water stands in the gutter
 return dirt(p,q,c,sat(r),m,h,s,grime=(72,54,40),dust=(176,164,144))
def steel(p,w):
 a=n(p.S('Rust004','Color',4,3));c=full(p,(104,86,70))*(1+.1*a)[...,None];r=.62+.05*a;m=np.zeros(p.shape,'f')+.5;h=.5+.04*a;s=p.slope('Rust004',4.,14.,3)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.4);G=grain(p,6,14);k=step(G+.7*a,.0,1.5);c=mix(c,.65*k,(112,70,42));r=r+.2*k;m=m-.42*k;k=p.crest*step(-G,-.6,.8);c=mix(c,.5*k,(150,142,130));r=r-.15*k
 k=(step(-np.hypot(np.abs(p.x)-17.7,p.y+258),-2.3,-1.8)*(np.abs(p.z-880.4)<.4));c=c*(1-.93*k)[...,None];r=np.maximum(r,.95*k);m=m*(1-k);h=h-.3*k # two round holes in the grip bar
 return dirt(p,soil(p),c,sat(r),sat(m),h,s,grime=(46,34,26),dust=(140,124,104))
def rubber(p,w):
 g=grain(p,9,6);c=full(p,(30,29,28))*(1+.08*g)[...,None];r=.78+.03*g;m=np.zeros(p.shape,'f');h=.5+.02*g;s=np.zeros((*p.shape,2),'f')
 if not w:return c,r,m,h,s
 return dirt(p,soil(p),c,sat(r),m,h,s,grime=(60,46,34),dust=(120,110,96))
if __name__=='__main__':run(globals())
