"""Old wall grille: ring in pale gray paint with gray stains, chipped down to dark brown rust in many small broken spots; bars in dark brown rust with flat black mill scale, orange rims and blooms, and a few spots worn to steel (scans Rust004 and Metal063 as on the valve wheel). Tones of the old model's two textures. Laid out by real position, so it runs on round the edges. No long grain, or the bars read as wood. See guide/paint.md."""
from painter import *
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 "Soft random field, u and v already divided by the size wanted."
 t=np.random.default_rng(seed).standard_normal((512,512),dtype='f');t=cv.GaussianBlur(np.pad(t,8,'wrap'),(0,0),1.1)[8:-8,8:-8];t=np.pad(t/t.std(),(0,1),'wrap');return cv.remap(t,np.float32((u*2+256)%512),np.float32((v*2+256)%512),cv.INTER_LINEAR)
def grain(p,seed,a):
 o=np.zeros(p.shape,'f');k=np.abs(p.N)**2
 for ax,(u,v) in enumerate(((p.y,p.z),(p.x,p.z),(p.x,p.y))):o+=k[...,ax]*soft(seed+1000*ax,u/a,v/a)
 return o/np.sqrt((k**2).sum(-1)+1e-6)
def folds(p,H):gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
UP,LEVEL=(-470.,-172.,127.,425.),(443.,831.,1242.)
def near(p):
 "1 at a crossing or where a bar meets the ring, 0 away from them."
 d=np.min([np.hypot(p.x-a,p.z-b) for a in UP for b in LEVEL],0);e=(1-np.hypot(p.x/578.,(p.z-818)/749.5))*600;return np.maximum(np.exp(-(np.clip(d-38,0,None)/42.)**2),np.exp(-(np.clip(e,0,None)/38.)**2)).astype('f')
def rust(p,w,smooth=0.):
 "Dark brown rust skin; on it flat flakes of black mill scale with thin orange rims, a few orange blooms and a few spots worn to dark steel."
 a=n(p.S('Rust004','Color',4.5,3));b=n(p.S('Metal063','Color',5,7));G=[grain(p,3+i,m) for i,m in enumerate((300,105,36,12,4.5))];F=grain(p,11,2.1);N_=near(p)
 c=full(p,(72,58,43))*(1+.10*G[0]+.07*G[1]+.035*G[2]+.05*a+.03*b)[...,None];r=.80+.03*a+.02*G[1];m=np.zeros(p.shape,'f')+.06
 c=mix(c,.45*step(-G[0]+.6*G[1]+.25*a,.3,1.9),(54,43,35)) # large darker stretches
 q=.62*G[0]+.55*G[1]+.48*G[2]+.42*G[3]+.26*G[4]+.14*F-.9*N_;k=step(q,.66,.90);rim=np.exp(-((q-.56)/.17)**2) # mill scale, flat, broken edge
 bloom=step(-.30*G[0]+.60*G[1]+.45*G[2]+.32*a+.30*G[3]+1.25*N_-.9*k,1.0,2.3);c=mix(c,.62*bloom,(122,82,45));r=r+.05*bloom
 c=mix(c,.36*rim*step(G[2]+.5*G[3]+.5*a,-.4,1.2),(118,82,48));c=mix(c,.30*(1-k)*step(.7*G[2]+.7*G[3]+.4*G[4]+.3*a,.5,2.),(104,74,50));c=mix(c,.28*(1-k)*step(-.6*G[2]-.6*G[3]-.5*G[4],.5,1.9),(50,40,33))
 sc=full(p,(45,40,37))*(1+.08*G[2]+.08*G[3]+.07*b+.05*a)[...,None];c=c*(1-.88*k)[...,None]+sc*(.88*k)[...,None];r=r*(1-k)+(.56+.03*b)*k;m=m+.22*k
 t=step(-.5*G[0]+.55*G[1]+.75*G[2]+.32*G[3]-1.2*N_-.5*bloom,1.6,2.1);c=mix(c,.72*t,(72,69,66));r=r-.27*t*(1-.3*k);m=m+.45*t # worn to steel
 pit=step(-.55*G[3]-.6*G[4]-.35*a,1.35,2.2)*(1-k)*(1-t);c=mix(c,.32*pit,(44,34,28))
 H=(.10*k+.025*rim+.060*G[4]+.060*F+.02*G[3]-.07*pit+.03*bloom*G[4])*(1-.45*k-.5*t)*(1-.5*smooth)+.06*k;s=1.15*(1-.4*k-.5*t)[...,None]*p.slope('Rust004',4.5,14.,3)*(1-.6*smooth);return c,r,m,H,s,G
def beads(p):
 "1 on a weld bead: in the four corners of each crossing, along the line where the equal bars meet, and round each end at the ring. Painted only, 9 mm wide, edge a little uneven."
 m=np.zeros(p.shape,'f');q=1.6*soft(33,p.x/16,(p.z+p.y)/16)
 for a in UP:
  for b in LEVEL:
   dx,dz=np.abs(p.x-a),np.abs(p.z-b);m=np.maximum(m,step(4.6+q-np.abs(dx-dz)*.71,-.8,.8)*(np.maximum(dx,dz)<44)*step(np.minimum(dx,dz),3.,12.))
 e=(1-np.hypot(p.x/578.,(p.z-818)/749.5))*(578*749.5/np.hypot(749.5*p.x/np.hypot(p.x,p.z-818).clip(1),578*(p.z-818)/np.hypot(p.x,p.z-818).clip(1)));return np.maximum(m,step(9.+q-e,-.8,.8)).astype('f')
def bar(p,w):
 c,r,m,H,s,G=rust(p,w);B=beads(p);R_=np.sin((p.x+p.z+1.3*p.y)/1.9+1.2*soft(31,p.x/19,p.z/19))
 c=mix(c,.38*B,(56,45,37))*(1+B*.03*R_)[...,None];r=r-.08*B;H=H*(1-.5*B)+B*(.30+.07*R_);s=s*(1-.6*B)[...,None]+folds(p,H);h=.5+.03*H # bead: smoother and darker than the bars, low ripples
 if not w:return c,sat(r),sat(m),h,s
 p.ao=np.maximum(p.ao,.35);q=soil(p);q.dust=.22*q.dust*(p.N[...,2]>.3);q.grime=.4*q.grime
 return dirt(p,q,c,sat(np.clip(r,.36,.95)),sat(m),h,s,grime=(38,32,27),dust=(104,94,80))
def ring(p,w):
 G=[grain(p,51+i,a) for i,a in enumerate((260,80,30,12,5))];F=grain(p,60,2.2);f=grain(p,61,1.2)
 c=full(p,(181,181,178))*(1+.02*G[0]+.015*G[2]+.012*G[3]+.012*F)[...,None];c=mix(c,.55*step(.8*G[1]+.7*G[2]+.35*G[3],.5,2.1),(134,130,122)) # gray stains
 r=.60+.03*G[1]+.03*G[2]+.02*F;edge=0*r if not w else .55*step(p.crest,.25,.9)*step(G[1]+G[2],-.4,1.2)
 b=.62*G[3]+.70*G[4]+.42*G[2]+.25*G[1]+.22*F+edge-1.55*np.exp(-((p.x-92)/68.)**2-((p.z-22)/58.)**2);k=step(b,1.52,1.72);halo=step(b,1.05,1.6)*(1-k);c=mix(c,.42*halo,(148,132,108))
 d=full(p,(80,63,42))*(1+.12*F+.10*G[3]+.08*f)[...,None];d=mix(d,.45*step(G[4]+F,.4,1.8),(116,84,50));c=c*(1-k)[...,None]+d*k[...,None];r=r*(1-k)+.88*k
 rim=np.exp(-((b-1.46)/.07)**2);peel=grain(p,70,3.);H=.34*(1-k)+.05*peel*(1-k)+.03*G[4]+k*(.12*F+.08*f)+.08*rim+.05*G[3]
 h=.5+.03*H
 if not w:return c,sat(r),0*r,h,folds(p,H)
 run=soft(81,p.x/8.,p.z/110.)*np.clip(1-np.abs(p.N[...,2])*1.2,0,1);c=mix(c,.26*step(run+.4*G[1],1.0,2.3)*(1-k),(150,126,94)) # thin rust runs down the upright faces
 p.ao=np.maximum(p.ao,.35);q=soil(p);q.grime=.55*q.grime;q.dust=.4*q.dust;return dirt(p,q,c,sat(r),0*r,h,folds(p,H),grime=(70,62,50),dust=(150,144,132))
if __name__=='__main__':run(globals())
