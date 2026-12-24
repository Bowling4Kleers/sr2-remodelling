"""Black moulded tray (35,34,34) and cream paper, edges (209,203,188), top a little darker: tones of the old model's own pictures. Plastic with a fine grain, polished rims, dust in the corners. Three blocks of typed lines on the top sheet as on the old picture, no names or numbers. See guide/paint.md."""
from painter import *
from settings import font_named
ga=lambda a,b:np.exp(-(a/b)**2)
def full(p,c):return np.broadcast_to(np.array(c,'f'),(*p.shape,3)).copy()
def soft(seed,u,v):
 "Soft random field, u and v already divided by the size wanted."
 t=cv.GaussianBlur(np.random.default_rng(seed).standard_normal((512,512),dtype='f'),(0,0),1.1);t/=t.std();return cv.remap(t,np.float32((u*2+256)%510),np.float32((v*2+256)%510),cv.INTER_LINEAR)
def grain(p,seed,mm):
 "Laid out by real position so it runs on from piece to piece."
 o=np.zeros(p.shape,'f')
 for ax in range(3):a,b=[(p.y,p.z),(p.x,p.z),(p.x,p.y)][ax];o+=np.abs(p.N[...,ax])*soft(seed,a/mm,b/mm)
 return o
def folds(p,H):
 "Relief of a height field in millimetres."
 gy,gx=np.gradient(cv.GaussianBlur(H.astype('f'),(0,0),.6));return np.stack([-gx,gy],-1)*p.s
C_,S_=np.cos(np.radians(2.04)),np.sin(np.radians(2.04))
def flat(p):return p.x*C_+p.y*S_,-p.x*S_+p.y*C_
def shell(p,w):
 a=n(p.S('Plastic012A','Roughness',2.,4));b=n(p.S('SurfaceImperfections008',k=1.4,i=5));e=grain(p,1,.75)+.7*grain(p,2,.45)
 c=full(p,(38,37,37))*(1+.03*a+.02*b+.02*e)[...,None];r=.44+.035*a+.035*b+.01*e;m=np.zeros(p.shape,'f');h=.5+.01*e;s=folds(p,.017*e) # fine grain as etched in the mould
 if not w:return c,r,m,h,s
 p.ao=np.maximum(p.ao,.45);X,Y=flat(p);G1,G2,G3=grain(p,11,75),grain(p,12,17),grain(p,13,5);up=np.abs(p.N[...,2])
 c=c*(1+.05*G1+.04*G2)[...,None];r=r+.045*G1+.03*G2
 z=step(p.crest+.35*G2+.25*G3,.7,1.4);c=mix(c,.20*z,(70,69,67));r=r-.12*z # rims rubbed smooth by hands
 l=np.where(np.abs(p.N[...,0])>np.abs(p.N[...,1]),Y,X);k=step(soft(21,l/60,p.z/1.1)+.5*soft(22,l/20,p.z/.6)+.3*G1,2.2,2.7)*(1-step(up,.5,.8));c=mix(c,.16*k,(70,69,67));r=r+.05*k # a few thin scrapes along the walls
 f=ga(p.z-28,30)*0+sat(1-p.ao)*step(up,.4,.9);c=mix(c,.30*sat(f*1.6+.15*G2),(96,92,85));r=r+.12*sat(f)
 q=soil(p);q.dust=.55*q.dust;o=dirt(p,q,c,sat(np.clip(r,.25,.95)),m,h,s,grime=(24,23,22),dust=(98,95,89));return (np.minimum(o[0]*1.02,235).astype('f'),*o[1:])
def fibre(p):return grain(p,31,.9)+.7*grain(p,32,2.6)
TEXT=[["DAILY SUPPLY REQUEST","Office and staff room","Please send the items below with the","next delivery and return the signed","copy to the front desk.","Paper, pens, folders, tape"],
["KITCHEN AND LAUNDRY","Stores and cleaning","Towels and aprons are to be counted","before each shift. Missing pieces are","noted on the back of this sheet.","Soap, cloths, gloves, bags"],
["REPAIRS REQUESTED","All floors","Report loose handles, broken lamps and","leaking taps to the workshop. Keep the","walkways clear until the work is done.","Hinges, washers, bulbs, paint"]]
def typed():
 "The typed page seen from the tray's front, 10 pixels per mm, 1 where there is ink."
 im=Image.new('L',(2270,2860),0);d=ImageDraw.Draw(im);f=font_named('cour.ttf',50);rn=np.random.default_rng(3);y=500
 for b in TEXT:
  for i,l in enumerate(b):
   x=330
   for ch in l:d.text((x+rn.integers(-1,2),y+rn.integers(-2,3)),ch,fill=int(rn.integers(215,256)),font=f,stroke_width=3 if i<1 else 2);x+=36
   y+=78 if i in(1,4) else 62
  y+=225
 return sat(cv.GaussianBlur(np.asarray(im,'f')/255,(0,0),1.3)*1.25)
def page(p,w):
 "Plain office paper, a little yellowed at the edges, soft waves from handling."
 X,Y=flat(p);X=X-4.5;f=fibre(p);G1,G2,G3=[soft(i,X/g,Y/g) for i,g in((41,95),(42,34),(43,11))];c=full(p,(196,191,179))*(1+.010*f+.014*G1+.010*G2)[...,None];r=.80+.02*f+.03*G1;m=np.zeros(p.shape,'f');H=.020*f+.30*G1+.10*G2
 cr=sum(ga(X*np.cos(t)+Y*np.sin(t)-d+3*soft(50+i,X/40,Y/40),.9)*step(soft(60+i,X/45,Y/45),.1,.9) for i,(t,d) in enumerate(((.5,-118.),(2.3,-60.),(1.1,70.)))) # three faint creases
 H=H-.22*cr;s=folds(p,H)
 if p.key.split('/')[-1]=='lt':ink=cv.remap(typed(),np.float32((113.5-Y)*10),np.float32((143-X)*10),cv.INTER_LINEAR);c=mix(c,.93*ink*(1+.05*G3),(30,29,32))
 if not w:return c,r,m,m+.5,s
 p.ao=np.maximum(p.ao,.6);ed=np.minimum(143-np.abs(X),113.5-np.abs(Y));k=step(16-ed+7*G2+3*G3,0,22);c=mix(c,.30*k,(178,164,138));c=mix(c,.16*cr,(150,143,130));r=r+.05*G2+.05*k
 k=step(ga(X+120,45)*ga(Y+80,45)+.3*G2+.2*G3,.75,1.2);c=mix(c,.16*k,(140,130,115));r=r-.08*k;c=mix(c,.14*step(G1+.5*G2,.6,1.8),(172,166,154)) # thumb marks at the front corner
 q=soil(p);q.dust=.3*q.dust;o=dirt(p,q,c,sat(np.clip(r,.5,.97)),m,m+.5,s,grime=(138,130,116),dust=(182,176,164));return (np.minimum(o[0]*1.05,245).astype('f'),*o[1:])
def pages(p,w):
 "Edges of many sheets: fine lines, some sheets standing out, shadow gaps."
 X,Y=flat(p);l=np.where(np.abs(p.N[...,0])>np.abs(p.N[...,1]),Y,X);t=np.interp(X-4.5,(-143,143),(28.,39.));lo=np.interp(X,(-158,157.5),(6.3,10.3));q=(p.z-lo)/t*31+.06*soft(70,l/60,p.z/9) # the sheets fan out to the rear as the stack does
 a=soft(71,l/420,q/.30);b=soft(72,l/300,q/.9);f=soft(73,l/2.,q/.25);g=step(-a-.5*b,1.15,2.2);H=.10*a+.10*b-.28*g+.02*f
 c=full(p,(213,207,192))*(1+.055*a+.045*b+.012*f)[...,None];c=mix(c,.62*g,(120,112,96));m=np.zeros(p.shape,'f');r=.86+.02*a;s=folds(p,H)
 if not w:return c,r,m,m+.5,s
 p.ao=np.maximum(p.ao,.5);G1,G2=grain(p,74,60),grain(p,75,18);k=step(soft(76,l/200,q/1.6)+.4*G1,.7,1.8);c=mix(c,.24*k,(186,168,134));r=r-.03+.05*G1+.04*G2;q_=soil(p);q_.dust=.4*q_.dust
 o=dirt(p,q_,c,sat(np.clip(r,.5,.97)),m,m+.5,s,grime=(128,118,100),dust=(180,173,160));return (np.minimum(o[0]*1.30,245).astype('f'),*o[1:])
if __name__=='__main__':run(globals())
