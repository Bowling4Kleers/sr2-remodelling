"""Old steel door: pale grey paint peeled off in big islands over red primer and orange rust, red edge bands, stained high voltage notice. See guide/paint.md."""
from painter import *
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
def G_(p,o=0):return [grain(p,i+o,k) for i,k in((3,260),(5,95),(6,34),(7,12),(8,4.2))]
# outline of what is left of the grey paint, read from the old picture: right and up in millimetres, seen from the front
PAINT=[(551,2075),(491,2125),(74,2167),(-313,2143),(-551,2100),(-546,1790),(-432,1740),(-358,1877),(-343,1777),(-224,1703),(-179,1665),(-135,1491),(-120,1293),(-179,1143),(-150,746),(-45,646),(0,522),(30,410),(134,485),(193,410),(253,447),(312,746),(297,944),(223,1069),(312,1243),(417,1094),(432,1268),(536,1417),(551,1615)]
Q=.25
@lru_cache(4)
def field(back):
 im=Image.new('L',(int(1340*Q*4),int(2237*Q*4)),0);d=ImageDraw.Draw(im);d.polygon([((x+670)*Q*4,(2237-z)*Q*4) for x,z in PAINT],fill=255);a=np.asarray(im.resize((int(1340*Q),int(2237*Q)),Image.LANCZOS)).astype('f')/255
 return cv.GaussianBlur(a,(0,0),30*Q)
def local(p):
 "Right and up on the face that is looked at. The back carries the same outline with its own edges."
 return np.where(p.N[...,1]>.5,-p.x,p.x),p.z
def streaks(u,z,seed,wide,tall):
 t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((256,512),dtype='f'),(0,0),1.2);t/=t.std();return cv.remap(t,np.float32((u/wide*2+3000)%510),np.float32((z/tall*2+20)%254),cv.INTER_LINEAR)
def rust_(p,G,u,z,tone=(143,78,43)):
 "Rusted sheet: orange with darker clouds, fine pits and rain lines."
 G0,G1,G2,G3,G4=G;a=sc1(p,'Rust004','Color',2.6,3);b=sc1(p,'Rust004','Roughness',2.6,3);st=streaks(u,z,17,16,420)
 c=full(p,tone)*(1+.09*a+.05*G4)[...,None];c=mix(c,.5*step(G0+.5*G1,-.3,1.6),(112,58,38));c=mix(c,.4*step(-G0+.7*G1,.1,1.7),(170,98,50));c=mix(c,.38*step(st+.4*G2,.4,2.),(92,50,36));c=mix(c,.4*step(G2+.8*G3,.9,2.1),(78,44,34));c=mix(c,.35*step(-G2+.8*G3,1.1,2.2),(186,120,66))
 return c,.84+.05*b,.36+.035*a+.05*G3+.035*G4
def door(p,w):
 u,z=local(p);back=p.N[...,1]>.5;edge=np.abs(p.N[...,1])<.5;o=40*int(back.mean()>.5);G=G_(p,o);G0,G1,G2,G3,G4=G
 a=sc1(p,'PaintedMetal014','Roughness',3.,3);tone=(160,166,169)
 if not w:return full(p,tone)*(1+.02*a)[...,None],.5+.05*a,np.zeros(p.shape,'f'),.6+.02*a,p.slope('PaintedMetal014',3.,8.,3)
 p.ao=np.maximum(p.ao,.35);q=soil(p);f=cv.remap(field(0),np.float32((u+670)*Q-.5),np.float32((2237-z)*Q-.5),cv.INTER_LINEAR)
 v=f+.085*G1+.10*G2+.075*G3+.045*G4-.5*step(.7*G1+.8*G2+.5*G3,1.0,1.6)*step(f,.2,.8)-.42*step(.35*G1+.75*G3+.55*G2,1.15,1.55)*step(1720-z+260*G0,-120,260)
 v=np.where(edge,.5+.3*G1+.22*G2+.12*G3+.05*G4,v)
 grey=step(v,.50,.525);red=step(v,.395,.43)*(1-grey);lip=ga(v-.525,.03)*grey
 c,r,h=rust_(p,G,u,z);s=p.slope('Rust004',2.6,24.,3);inside=np.minimum(np.minimum(u+562,562-u),np.minimum(z-108,2129-z))
 k=(step(52-inside+16*G2+7*G3,0,44)*.75)*(~edge);c=mix(c,k,(88,52,44));r=r+.03*k # dark old primer along the bands
 k=step(f,.12,.45);c=mix(c,.35*k,(116,62,40))
 pr=full(p,(146,76,64))*(1+.04*G3+.03*G4)[...,None];pr=mix(pr,.4*step(G2+.5*G3,-.2,1.5),(118,64,54));c=c*(1-red)[...,None]+pr*red[...,None];r=r*(1-red)+.72*red;h=h*(1-red)+(.52+.02*G4)*red
 g=full(p,tone)*(1+.02*a+.012*G4)[...,None];g=mix(g,.35*step(G0+.5*G1,-.3,1.5),(144,150,154));g=mix(g,.4*step(-G0+.6*G2,.1,1.7),(176,179,178));st=streaks(u,z,23,20,560);g=mix(g,.45*step(st+.4*G2,.5,2.),(140,138,130))
 stain=ga(u-172-9*G1,58)*step(1010-z,0,80)*step(z,560,660)+ga(u-20-10*G1,60)*step(1500-z,0,60)*step(z,1180,1380);g=mix(g,.62*sat(stain)*step(streaks(u,z,29,13,300)+.5*G2+.4,-.6,1.3),(172,136,78)) # rust water ran over the paint
 near=sat(cv.GaussianBlur(1-grey,(0,0),max(1.,7*p.s))*1.5);g=mix(g,.42*near*step(G2+.7*G3+.6,-.6,1.2),(168,130,96));sc=step(q.scr,.45,.95);g=mix(g,.4*sc,(206,206,202))
 gr=.52+.05*a+.10*step(G1+.5*G2,-.4,1.3)+.05*sc;c=c*(1-grey)[...,None]+g*grey[...,None];r=r*(1-grey)+gr*grey;h=h*(1-grey)+(.66+.015*a+.16*lip)*grey # paint edges curl up
 bub=grey*step(G3+.7*G4,1.35,1.9)*step(near,.1,.5);h=h+.10*bub
 s=tuple(x*(.55*grey+(1-grey)) for x in s) if isinstance(s,tuple) else s*(.55*grey+(1-grey))[...,None]
 # one long scratch low on the leaf, as in the old picture
 d=np.abs((u+305)*.88+(z-262)*.47);t=(u+305)*-.47+(z-262)*.88;k=step(-d+1.2*G3,-3.6,-1.2)*step(-np.abs(t)+9*G3,-96,-70)*(~edge);c=mix(c,.7*k,(168,142,104));h=h-.14*k;r=r-.15*k
 k=step(200-z+45*G1+22*G2,0,150);c=mix(c,.36*k,(66,48,38));r=r+.06*k
 for x,y in((-516,1015),(-592,1035),(530,1000),(-340,2100),(0,2100),(330,2100)):k=ga(u-x-3*G3,8)*(z<y)*np.exp(-np.maximum(y-z,0)/170.)*(~edge);c=mix(c,.55*k,(96,52,34));r=r+.1*k*grey
 if not back.mean()>.5:d=np.maximum(np.abs(u-15)-190,np.abs(z-1528.5)-222.5);k=np.exp(-np.maximum(d,0)/9.);c=mix(c,.35*k,(70,60,50))
 return dirt(p,q,c,sat(np.clip(r,.3,.96)),np.zeros(p.shape,'f'),h,s,grime=(56,42,34),dust=(150,136,118))
def red(p,w):
 u,z=local(p);G0,G1,G2,G3,G4=G=G_(p,7);a=sc1(p,'PaintedMetal014','Roughness',3.,5);c=full(p,(132,62,52))*(1+.03*a+.02*G4)[...,None];r=.56+.05*a;h=.6+.02*a;s=p.slope('PaintedMetal014',3.,10.,5);m=np.zeros(p.shape,'f')
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.38);q=soil(p);band='band' in p.key;c=mix(c,.42*step(G0+.6*G1,-.3,1.5),(146,76,64));c=mix(c,.45*step(-G0+.7*G1,0,1.6),(120,60,54));k=step(streaks(u,z,33,12,380)+.4*G2,.6,2.);c=mix(c,.32*k,(96,52,46));r=r+.10*step(G1+.5*G2,-.4,1.3)
 e=.9*p.crest+.55*G2+.45*G3+.3*G4+.35*G1
 if band:
  e=e+.55*step(np.abs(u),650,669)+.9*step(z,2080,2232)+.7*step(150-z,0,120)
  k=step(z,2110,2150)+step(118-z+20*G2,0,40);c=mix(c,.5*sat(k),(92,54,48))
 gone=step(e,1.15,1.27);c2,r2,h2=rust_(p,G,u,z,(118,66,44));c=c*(1-gone)[...,None]+c2*gone[...,None];r=r*(1-gone)+r2*gone;h=h*(1-gone)+(h2+.06)*gone
 halo=sat(cv.GaussianBlur(gone,(0,0),max(1.,4*p.s))*1.6)*(1-gone);c=mix(c,.4*halo,(110,58,42));k=step(q.scr,.45,.95);c=mix(c,.3*k*(1-gone),(178,112,98))
 if band:
  for x in(-618,618):
   for y in(62,604,1095,1703,2178):d=np.hypot(u-x,z-y);k=np.exp(-np.maximum(d-9,0)/6.);c=mix(c,.6*k,(74,42,34));k=ga(u-x-2*G3,6)*(z<y)*np.exp(-np.maximum(y-z,0)/60.);c=mix(c,.5*k,(98,52,34))
 return dirt(p,q,c,sat(np.clip(r,.3,.95)),m,h,s,grime=(50,36,30),dust=(152,134,118))
def iron(p,w):
 G0,G1,G2,G3,G4=G=G_(p,13);a=sc1(p,'PaintedMetal014','Roughness',4.,3);hinge='barrel' in p.key;rod='rod' in p.key or 'grip' in p.key;riv='rivet' in p.key;metal_=hinge or rod or riv
 c=full(p,(150,149,144) if metal_ else (140,70,60))*(1+.04*a)[...,None];r=(.40 if metal_ else .58)+.05*a;m=np.full(p.shape,.9 if metal_ else 0.,'f');h=.55+.02*a;s=p.slope('Rust004',4.,10.,3)
 if w:
  bias=-.1 if hinge else -.35 if riv else .15;k=step(.6*G2+.6*G3+.45*G4+.3*G1+bias-.3*p.crest*metal_+.5*p.crest*(not metal_),.0,.55);c=c*(1-k)[...,None]+rusted(p,G2,G3,G4)*k[...,None]*1.12;r=r*(1-k)+(.84+.03*G3)*k;m=m*(1-.95*k);h=h+.05*G3*k
  if hinge:
   z=(p.z+1000)%1;t=np.min([np.abs(p.z-zc-d) for zc in(398.,1181.,2050.) for d in(-34.8,-11.6,11.6,34.8)],0);g=step(3.2-t,0,2.2);c=mix(c,.75*g,(44,32,26));r=r+.2*g;m=m*(1-.8*g)
  return dirt(p,soil(p),c,sat(np.clip(r,.2,.96)),sat(m),h,s,grime=(46,34,28),dust=(146,132,116))
 return c,r,m,h,s
K=4
@lru_cache(1)
def art():
 "White letters on red and dark letters below, 380 by 445."
 W_,H_=380*K,445*K;a=Image.new('L',(W_,H_),0);b=Image.new('L',(W_,H_),0)
 for im,ft,rows in((a,'ariblk.ttf',(('DANGER',.04,.978,12,118),('HIGH',.24,.78,130,235),('VOLTAGE',.04,.978,245,355))),(b,'arial.ttf',(('NOT FOR PUBLIC',.125,.89,445,508),('USE. VIOLATORS WILL',.035,.975,555,615),('BE PROSECUTED.',.135,.905,660,722)))):
  f=font(ft,420)
  for t,x0,x1,y0,y1 in rows:
   q=f.getbbox(t);cap=f.getbbox('H');g=Image.new('L',(q[2]-q[0],cap[3]-cap[1]+20),0);ImageDraw.Draw(g).text((-q[0],10-cap[1]),t,fill=255,font=f);k=(y1-y0)/900*H_/(cap[3]-cap[1]);g=g.resize((int((x1-x0)*W_),int(g.height*k)),Image.LANCZOS);im.paste(g,(int(x0*W_),int(y0/900*H_-10*k)),g)
 return np.asarray(a).astype('f')/255,np.asarray(b).astype('f')/255
def notice(p,w):
 G0,G1,G2,G3,G4=G_(p,21);fr=p.N[...,1]<-.6;x,y=(p.x-15+190),(1751-p.z);look=lambda t:cv.remap(cv.GaussianBlur(t,(0,0),max(.3,.35*K/max(p.s,1e-3))),np.float32(x*K-.5),np.float32(y*K-.5),cv.INTER_LINEAR)*fr;W1,B1=art();wh,bl=look(W1),look(B1);top=step(181.-y,-.25,.25)*fr
 a=sc1(p,'PaintedMetal009','Roughness',3.,3);c=full(p,(200,201,192))*(1+.015*a)[...,None];c=mix(c,top*(1-wh),(136,25,26));c=mix(c,.93*bl,(40,30,38));r=.42+.05*a;m=np.zeros(p.shape,'f');h=.55+.012*a+.03*np.maximum(top,bl);s=p.slope('PaintedMetal009',3.,5.,3)
 if not w:return c,r,m,h,s
 q=soil(p);c=mix(c,.25*step(G0+.6*G1,-.3,1.5),(176,172,150));t=streaks(p.x,p.z,41,17,330);k=step(t+.5*G2+.35*step(y,170,440),.35,1.7)*(.45+.55*step(y,150,380));c=mix(c,.62*k,(104,112,62));r=r+.22*k # algae in the rain lines
 for X,Y,R in((225,8,60),(150,6,40),(255,430,38),(320,60,30)):k=ga(np.hypot((x-X)/R,(y-Y)/(R*1.6)),1.)*step(G2+.7*G3+.5,-.6,1.2);c=mix(c,.72*k,(44,50,34));r=r+.25*k
 e=np.minimum(np.minimum(x,380-x),np.minimum(y,445-y));gone=step(.6*G2+.55*G3+.35*G4+.9*np.exp(-np.maximum(e,0)/6.)+.15*p.crest,1.35,1.5);c=c*(1-gone)[...,None]+mix(full(p,(150,150,146)),step(G2+.5*G3,.2,1.2),(112,72,48))*gone[...,None];m=.8*gone*step(-G2-.5*G3,-.4,.6);r=r+.1*gone;h=h-.10*gone
 for X in(14,366):
  for Y in(14,431):d=np.hypot(x-X,y-Y);k=np.exp(-np.maximum(d-5,0)/4.);c=mix(c,.6*k,(112,64,38));k=ga(x-X-2*G3,3.5)*(y>Y)*np.exp(-np.maximum(y-Y,0)/45.);c=mix(c,.55*k,(134,78,42))
 k=step(q.scr,.4,.9);c=mix(c,.35*k,(196,190,178));r=r+.08*k
 return dirt(p,q,c,sat(np.clip(r,.25,.95)),sat(m),h,s,grime=(66,62,46),dust=(158,150,130))
if __name__=='__main__':run(globals())
