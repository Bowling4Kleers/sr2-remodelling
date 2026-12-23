"""Old life ring: thick white paint on canvas, cracked and dirty at the edges; bleached red cloth bands; tarred rope. See guide/paint.md."""
from painter import *
C=(4.,313.9);ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def grain(p,seed,mm):
 "Soft random patches of about mm size, laid out by real position so they run on from piece to piece."
 g=np.random.default_rng(seed);o=np.zeros(p.shape,'f')
 for ax in range(3):
  t=cv.GaussianBlur(g.standard_normal((256,256),dtype='f'),(0,0),1.1);t/=t.std();a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*cv.remap(t,np.float32((a/mm*2+130)%255),np.float32((b/mm*2+130)%255),cv.INTER_LINEAR)
 return o
def polar(p):
 "Distance from the ring axis, and degrees to the nearest band middle."
 a,b=p.x-C[0],p.z-C[1];return np.hypot(a,b),np.abs((np.degrees(np.arctan2(b,a))-45+60)%120-60)
def weave(p,k,deg):return n(p.S('Fabric030','Color',k,2)),p.slope('Fabric030',k,deg,2)
def canvas(p,w):
 a,s=weave(p,3.2,9.);b=n(p.S('Plastic004','Roughness',3,4));c=full(p,(204,204,200))*(1+.018*a+.012*b)[...,None];r=.60+.04*b+.03*a;m=np.zeros(p.shape,'f');h=.5+.03*a
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.55);q=soil(p);R,B=polar(p);G0=grain(p,3,120);G1=grain(p,5,46);G2=grain(p,6,15);G3=grain(p,8,5);G4=grain(p,9,2.2);D=(B-12.6)*4.6
 c=c*(1+.035*G0+.02*G1)[...,None];c=mix(c,.30*step(G1+.5*G2,.2,1.8),(184,176,154)) # yellowed paint
 crack=n(p.S('Metal053C','Color',5,21));line=step(np.abs(G2+.45*G3),.10,.0)*step(G1+.4*G0,-.1,1.1);c=mix(c,.5*line,(116,104,84));h=h-.05*line;r=r+.08*line # fine cracks
 out=step(R,262,297);inn=step(R,180,150);edge=np.maximum(ga(np.maximum(D,0),26),np.maximum(out,.85*inn));k=edge*sat(.70+.28*G1+.2*G2+.12*G3);c=mix(c,.80*k,(108,92,68));r=r+.12*k # brown dirt at the bands, the rope and the hole
 c=mix(c,.45*edge*step(G2+.6*G3+.3*crack,.7,1.9),(66,55,42))
 fl=step(1.0*G2+.55*G3+.5*G1+.35*G4+.75*edge+.45*step(p.z,130,10),2.75,3.0);rim=sat(cv.GaussianBlur(fl,(0,0),1.6)*1.8-fl);c=mix(c,.88*fl,(128,113,88))*(1+.07*a*fl)[...,None];c=mix(c,.35*rim*(1-fl),(226,223,214));h=h-.13*fl;r=r+.22*fl;s=s*(1+.8*fl)[...,None] # paint gone, cloth shows
 rub=step(np.abs(p.N[...,1]),.9,1.)*step(G1-.3*G0,.1,1.5);r=r-.16*rub;c=mix(c,.25*rub,(214,213,208))
 spot=step(G3+.6*G4,2.0,2.7);c=mix(c,.45*spot,(110,100,82))
 under=step(np.abs(p.y),10.5,9.)*step(R,285,292);tw=np.abs((np.degrees(np.arctan2(p.z-C[1],p.x-C[0]))*5.2*3/52+p.y/21)%1-.5)*2;c=mix(c,under,(108,98,78));c=mix(c,.7*under*step(tw,.6,1.),(38,33,26)) # the rope lies here; far levels show only this
 return dirt(p,q,c,sat(r),m,h,s,grime=(86,74,56),dust=(168,160,144))
def cloth(p,w):
 a,s=weave(p,2.3,17.);R,B=polar(p);c=full(p,(102,41,32))*(1+.13*a)[...,None];r=.86+.04*a;m=np.zeros(p.shape,'f');h=.5+.07*a
 fold=ga(B-11.6,.18);h=h-.05*fold;c=c*(1-.18*fold)[...,None]
 e=(p.y>10)*ga(B-4.,.16);st=e*(np.sin(R*2*np.pi/9)>-.35);c=c*(1-.25*e)[...,None];c=mix(c,.75*st,(150,120,98));h=h+.05*st # sewn end on the back
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.55);q=soil(p);G1=grain(p,5,46);G2=grain(p,6,15);G3=grain(p,8,5);G4=grain(p,9,2.2)
 k=step(.8*G1+.5*G2+.4*step(p.N[...,2],0,1),.1,1.9);c=mix(c,.42*k,(134,72,58)) # bleached
 k=step(-.7*G1+.5*G2+.35*G3,.3,1.8);c=mix(c,.5*k,(62,26,22))
 k=ga(B-12.6,2.6)*sat(.6+.3*G2+.2*G3);c=mix(c,.55*k,(74,55,42)) # dirty edges
 k=step(G2+.7*G3+.4*G4+.8*p.crest,1.7,2.4);c=mix(c,.5*k,(146,98,82));h=h-.03*k;r=r+.06*k # worn threads
 k=step(np.abs(p.N[...,1]),.9,1.)*step(G1,.3,1.6);r=r-.17*k
 return dirt(p,q,c,sat(r),m,h,s,grime=(58,42,34),dust=(156,128,108))
def rope(p,w):
 "Three strands with real twist; u runs along the rope, v around it."
 L=52.;v=p.v/63*3;f=(p.u*3/L+v)%1;x=np.abs(f-.5)*2;st=np.sqrt(np.clip(1-(x*.97)**2,0,1));y=(p.u*3/L+v-f).round();yarn=np.sin((p.u*.55-p.v*.95)*1.9);a=n(p.S('Fabric030','Color',5,3))
 tone=(np.mod(y,3)==0);c=full(p,(150,138,110));c=mix(c,.55*tone,(104,92,72));c=c*(.42+.62*st+.05*yarn+.05*a)[...,None];h=.32+.30*st+.025*yarn;r=.86+.04*a;m=np.zeros(p.shape,'f');s=.5*p.slope('Fabric030',5,14.,3)
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.6);q=soil(p);G1=grain(p,5,46);G2=grain(p,6,15);G3=grain(p,8,5);c=mix(c,.6*step(x,.62,1.)*sat(.75+.2*G2),(36,31,25)) # tar left in the grooves
 c=mix(c,.4*step(G1+.5*G2,.2,1.6)*st,(176,166,142));c=mix(c,.35*step(-G1+.4*G3,.3,1.7),(70,62,50));r=r-.13*step(G1+.3*G2,.5,1.6)
 return dirt(p,q,c,sat(r),m,h,s,grime=(52,44,34),dust=(150,140,120))
if __name__=='__main__':run(globals())
