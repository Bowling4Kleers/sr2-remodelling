"""Colors measured on the old textures: faded brick canvas (142,101,92) with a cream edge band and ring, lining (101,72,64), tiles from the old grid one by one, rim (133,104,97), poles and ribs warm gray (145,135,129), foot near black brown (66,54,49). See guide/paint.md."""
from painter import *
from math import pi
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 "Soft random field, u and v already divided by the size wanted."
 t=np.random.default_rng(seed).standard_normal((512,512),dtype='f');t=cv.GaussianBlur(np.pad(t,8,'wrap'),(0,0),1.1)[8:-8,8:-8];t/=t.std();return cv.remap(t,np.float32((u*2+256)%512),np.float32((v*2+256)%512),cv.INTER_LINEAR,borderMode=cv.BORDER_WRAP)
def grain(p,seed,mm):
 "Laid out by real position so it runs on from piece to piece."
 o=np.zeros(p.shape,'f')
 for ax in range(3):a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*soft(seed,a/mm,b/mm)
 return o
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
def panel(p):
 "Place on the cloth: way out from the middle along the rib, way across from the nearest rib, side."
 r=np.hypot(p.x,p.y);th=np.arctan2(p.y,p.x);d=(th+pi/8)%(pi/4)-pi/8;h=np.abs(d);out=r*np.cos(pi/8-h)/np.cos(pi/8);return r,out,r*np.sin(d),np.round(th/(pi/4))%8
def cloth(p,under):
 r,o,a,n=panel(p);cap=p.key.startswith('cap');E=602. if cap else 1371.;G=[grain(p,300+i,g) for i,g in enumerate((420,150,48,14,4.5))]
 mid=1-np.abs(a)/np.maximum(r*np.sin(pi/8),1);edge=E-o-(3 if cap else 23)*np.clip(o/E,0,1)**4*(1-mid**2) # mm in from the drawn-in edge
 aa=np.abs(a);we=.5*soft(311,p.x/2.6,p.y/26)+.5*soft(312,p.x/26,p.y/2.6)
 # long soft pulls from every rib end and from the crown
 cx,cy=E-o,aa;an=np.degrees(np.arctan2(cy,np.maximum(cx,1)));ds=np.hypot(cx,cy);pull=np.maximum(0,soft(313,an/7.+n*17,ds/900))*np.exp(-ds/(170 if cap else 330))*step(ds,8,70)
 rad=np.maximum(0,soft(314,np.degrees(np.arctan2(p.y,p.x))/5.,o/900))*np.exp(-np.maximum(o-(20 if cap else 560),0)/190.)*step(o,(20 if cap else 330),(70 if cap else 600))
 seam=1-step(aa,8.5,10.);st=ga(aa-6.5,.9)*(.5+.5*np.sign(np.sin(o*2*pi/9)));hem=1-step(edge,24,26);sh=ga(edge-21,.9)*(.5+.5*np.sign(np.sin(a*2*pi/9)))
 H=.10*we+1.5*pull+1.1*rad+.9*seam+.8*hem-.5*st-.5*sh+.10*G[3]+.5*G[2]
 return r,o,a,edge,mid,G,we,pull,rad,seam,st,hem,sh,cap,H
def band(o,edge,cap,G):
 "The cream parts of the old picture."
 w=6*G[2]+2.5*G[3]
 if cap:e=o+.4*w;return np.maximum(step(e,322,362)*(1-step(e,412,440)),step(e,460,488))
 return 1-step(edge+.8*w,72,106)
def canvas(p,w):
 r,o,a,edge,mid,G,we,pull,rad,seam,st,hem,sh,cap,H=cloth(p,0)
 c=full(p,(147,109,100));c=mix(c,.50*step(mid+.22*G[0],.1,1.35),(152,109,90));c=mix(c,.70*step(-mid+.18*G[1],-.65,.35),(142,113,111)) # brick in the middle of a panel, grayer to the ribs
 b=band(o,edge,cap,G);c=mix(c,b,(200,168,144));c=c*(1+.018*G[1]+.018*G[2]+.015*G[3]+.03*we)[...,None]
 rr=.90+.02*G[2]+.012*we;s=folds(p,H)
 if not w:return c,rr,0*rr,.5+.02*H,s
 p.ao=np.maximum(p.ao,.5)
 if not cap:c=mix(c,.52*step(edge+20*G[2]+9*G[3],185,95)*(1-b),(118,86,82)) # dirt that gathers above the band
 c=mix(c,.22*step(.8*G[0]+.4*G[1]+.15*G[2],.1,2.2),(166,136,126));c=mix(c,.09*step(-G[1]+.4*G[2],.5,2.2),(112,88,84))
 c=mix(c,.20*np.clip(pull+rad,0,1),(168,134,122));c=mix(c,.30*ga(aa_(a)-10.5,2.2),(98,72,68));c=mix(c,.28*(st+sh)*(1-.5*b),(214,190,168))
 c=mix(c,.35*ga(edge-27,2.5),(112,84,74));c=mix(c,.42*step(edge+7*G[2]+5*G[3],16,2),(128,102,86)) # grimy lower rim
 c=mix(c,.5*step(G[4]+.6*G[2]-edge/60.,1.3,2.1)*step(edge,140,60),(92,80,68)) # small mildew dots near the hem
 e=step(p.crest+.25*G[3],.5,1.);c=mix(c,.15*e,(190,160,146));rr=rr+.04*G[0]+.035*G[1]
 q=soil(p);q.dust=.35*q.dust;q.grime=.5*q.grime;return dirt(p,q,c,sat(np.clip(rr,.6,.99)),0*rr,.5+.02*H,s,grime=(92,74,64),dust=(178,156,142))
aa_=np.abs
def lining(p,w):
 r,o,a,edge,mid,G,we,pull,rad,seam,st,hem,sh,cap,H=cloth(p,1)
 c=full(p,(112,79,70))*(1+.04*G[1]+.03*G[2]+.02*G[3]+.03*we)[...,None];rr=.92+.015*G[2];s=folds(p,H)
 if not w:return c,rr,0*rr,.5+.02*H,s
 p.ao=np.maximum(p.ao,.72);c=mix(c,.5*step(edge+22*G[2]+8*G[3],110,20),(82,54,50));c=mix(c,.25*step(G[0]+.6*G[1],.4,1.8),(132,98,86));c=mix(c,.4*ga(aa_(a)-10.5,2.4),(74,52,48));c=mix(c,.2*(st+sh),(170,140,124))
 c=mix(c,.25*ga(edge-27,2.5),(74,52,46));rr=rr+.035*G[1];q=soil(p);q.dust=.3*q.dust;q.grime=.4*q.grime;return dirt(p,q,c,sat(np.clip(rr,.6,.99)),0*rr,.5+.02*H,s,grime=(66,48,42),dust=(150,128,116))
# the old table picture, tile by tile, far row first
GRID=[[0,0,(168,150,138),(140,113,99),(178,160,146),(154,128,115),(168,148,140),0,0],[0,(140,109,101),(196,174,158),(167,145,137),(132,97,90),(175,144,134),(204,178,164),(134,109,101),0],
[(150,126,116),(120,91,84),(175,148,137),(181,150,140),(181,150,140),(178,146,137),(175,142,134),(132,93,82),(150,126,116)],[(140,115,107),(165,134,123),(173,142,132),(206,182,165),(132,100,90),(203,178,161),(173,142,132),(165,133,126),(148,121,109)],
[(107,77,66),(204,184,172),(173,138,132),(140,105,96),(173,146,132),(140,105,99),(173,142,132),(204,180,166),(121,86,79)],[(143,113,107),(159,132,123),(173,146,140),(202,180,168),(140,105,98),(206,178,165),(170,142,129),(165,138,123),(151,125,115)],
[(150,126,116),(126,95,84),(173,138,132),(173,146,132),(173,150,140),(173,146,137),(167,140,132),(123,97,90),(150,126,116)],[0,(137,109,101),(196,172,156),(170,139,129),(131,101,90),(172,149,139),(196,174,156),(134,113,101),0],[0,0,(168,150,138),(156,125,115),(178,158,146),(139,113,106),(168,148,140),0,0]]
def tile(p,w):
 G=[grain(p,330+i,g) for i,g in enumerate((300,90,30,9,2.6))];x=p.x+.5*G[2];y=p.y+.5*G[1];i=np.clip(np.round(x/165),-4,4).astype(int);j=np.clip(np.round(-y/165),-4,4).astype(int);u=x-i*165.;v=y+j*165.
 C=np.array([[c or (150,124,114) for c in row] for row in GRID],'f');c=C[j+4,i+4];rg=np.random.default_rng(5);R=rg.uniform(-1,1,(9,9,6)).astype('f')[j+4,i+4]
 q=np.abs(np.stack([u,v],-1))-(77.5-7);e=-(np.hypot(*np.moveaxis(np.maximum(q,0),-1,0))+np.minimum(q.max(-1),0)-7)+.5*G[3] # mm in from the tile's own edge
 rim=697-np.hypot(p.x,p.y);e=np.minimum(e,rim-4+.4*G[3]);on=step(e,-.4,.8)
 cl=soft(340,(p.x+R[...,3]*400)/55,(p.y+R[...,4]*400)/55);f=soft(341,(p.x+R[...,4]*400)/13,(p.y+R[...,5]*400)/13)
 c=c*(1+.05*R[...,0]+.055*cl+.04*f+.012*G[4]+.02*(u*R[...,1]+v*R[...,2])/80)[...,None];pal=step(c.sum(-1),470,560)
 c=mix(c,.32*step(ga(e,9),.2,1.),(118,90,80));H=1.7*on*(1-.45*ga(e,3.2))+.09*cl*on+.05*f*on
 net=ga(np.abs(soft(342,(p.x+R[...,3]*300)/16,(p.y+R[...,5]*300)/16)),.045)*pal*step(cl,-.3,1.);c=mix(c,.22*net*on,(146,112,94))
 jo=full(p,(108,87,78))*(1+.05*G[2]+.06*G[3]+.05*G[4])[...,None];c=mix(jo,on,c);H=H+(1-on)*(.12*G[3]+.10*G[4]);r=.88-(.38+.05*cl)*on;s=folds(p,H)
 if not w:return c,r,0*r,.5+.1*H,s
 p.ao=np.maximum(p.ao,.6);c=mix(c,.45*(1-on)*step(G[1]+.4*G[2],-.6,1.2),(82,66,60))
 k=step(soft(343,p.x/20,p.y/20)+.35*G[3]-e/7.,1.75,2.0)*on;c=mix(c,.8*k,(190,164,146));H=H-1.1*k;r=r+.35*k # chipped edges
 rub=step(.6*G[0]+.7*G[1]+.3*G[2],-.1,1.5)*on;r=r+.13*rub+.03*G[2]*on;c=mix(c,.14*rub,(176,156,144));dk=step(-G[1]+.5*G[2]+.4*G[0],.8,2.);c=mix(c,.20*dk*on,(110,88,80));r=r+.08*dk*on
 s=folds(p,H);q=soil(p);q.dust=.45*q.dust;q.grime=.6*q.grime;return dirt(p,q,c,sat(np.clip(r,.22,.95)),0*r,.5+.1*H,s,grime=(78,62,56),dust=(168,152,142))
def painted(p,w,base,light,worn,seed,rust,gl=.46):
 G=[grain(p,seed+i,g) for i,g in enumerate((260,80,24,7,2.))];c=full(p,base)*(1+.035*G[1]+.03*G[2]+.02*G[3])[...,None];H=.05*G[3]+.035*G[4]+.03*G[2];r=gl+.03*G[2]+.02*G[3];m=0*r;s=folds(p,H)
 if not w:return c,r,m,.5+.05*H,s
 p.ao=np.maximum(p.ao,.5);c=mix(c,.30*step(G[0]+.6*G[1]+.3*G[2],.3,1.7),light);c=mix(c,.25*step(-G[1]+.5*G[2],.6,1.9),np.array(base)*.72);r=r+.07*G[1]+.05*G[0]
 e=step(p.crest+.30*G[3]+.18*G[4]+.15*G[2],.72,.95);c=mix(c,.75*e,worn);r=r-.05*e;m=m+.25*e;H=H-.25*e
 n=step(.8*G[3]+.6*G[2]+.5*G[1]+.25*p.crest+rust,2.0,2.35);hal=step(.8*G[3]+.6*G[2]+.5*G[1]+.25*p.crest+rust,1.6,2.3);c=mix(c,.35*hal,(126,84,58));c=mix(c,.85*n,(96,58,38));c=mix(c,.6*n*step(G[4],.2,1.2),(58,36,26));r=r+.30*n;m=m*(1-n);H=H-.3*n+.12*n*G[4]
 s=folds(p,H);q=soil(p);q.dust=.5*q.dust;q.grime=.8*q.grime;return dirt(p,q,c,sat(np.clip(r,.3,.95)),sat(m),.5+.05*H,s,grime=(62,50,44),dust=(156,144,134))
def steel(p,w):return painted(p,w,(140,108,100),(162,132,122),(158,146,138),360,.15)
def enamel(p,w):
 k=p.key.split('/')[0];low=step(p.z,260,150)*.7 if k=='post' else 0
 if k in('rib','strut'):p.ao=np.maximum(p.ao,.7)
 return painted(p,w,(143,132,126),(162,152,146),(176,170,162),370,-.22+low)
def fitting(p,w):return painted(p,w,(72,55,50),(92,74,68),(120,106,98),380,-.35,.50)
def cement(p,w):
 G=[grain(p,390+i,g) for i,g in enumerate((300,80,20,5,2.))];c=full(p,(186,166,151))*(1+.035*G[1]+.03*G[2]+.025*G[3])[...,None];pit=step(G[3]+.5*G[2],1.6,2.);H=.12*G[3]+.08*G[4]+.1*G[2]-.6*pit;r=.88+.02*G[2];s=folds(p,H)
 if not w:return c,r,0*r,.5+.03*H,s
 p.ao=np.maximum(p.ao,.75);R=np.hypot(p.x,p.y);c=mix(c,.4*pit,(130,112,100));c=mix(c,.35*step(G[0]+.6*G[1]+(R-500)/300,.4,1.8),(142,122,108));c=mix(c,.4*step(R+20*G[2],655,690),(118,94,80));r=r+.03*G[1];q=soil(p);q.dust=.3*q.dust;return dirt(p,q,c,sat(r),0*r,.5+.03*H,s,grime=(104,88,76),dust=(180,166,154))
def iron(p,w):
 "Plain sand cast iron: grain without direction, turned grooves every 16 mm, rust only down in them."
 sand=[grain(p,400+i,g) for i,g in enumerate((1.7,3.2,7.5))];big=grain(p,410,130);R=np.hypot(p.x,p.y);top=step(p.N[...,2],.55,.85)
 zone=top*(step(R,143,145)*(1-step(R,203,205))+step(R,228,230)*(1-step(R,277,279))+step(R,74,76)*(1-step(R,121,123))*0);d=np.abs((R+8)%16-8);gr=zone*(1-step(d,.9,1.9)) # one groove every 16 mm, perfectly round
 lip=zone*ga(d-2.8,.9)
 c=full(p,(70,61,57))*(1+.025*big+.030*sand[0]+.030*sand[1]+.02*sand[2])[...,None];H=.13*sand[0]+.05*sand[1]+.02*sand[2]-1.3*gr;r=.70+.025*sand[1]+.02*sand[0]+.02*big;m=0*r+.10;c=mix(c,.55*gr,(40,33,30));s=folds(p,H)
 if not w:return c,r,m,.5+.04*H,s
 p.ao=np.maximum(p.ao,.55);e=step(p.crest+.10*sand[1]+.08*sand[2],.62,.95);c=mix(c,.38*e,(108,98,92));r=r-.08*e;c=mix(c,.22*lip,(98,87,81));r=r-.05*lip
 ru=gr*step(sand[2]+.7*big+.4*sand[1],.5,1.3);c=mix(c,.7*ru,(104,66,44));r=r+.12*ru;r=r+.055*soft(411,p.x/60,p.y/60)
 q=soil(p);q.dust=.25*q.dust;q.grime=.4*q.grime;return dirt(p,q,c,sat(np.clip(r,.4,.95)),sat(m),.5+.04*H,s,grime=(48,40,36),dust=(118,106,98))
if __name__=='__main__':run(globals())
