"""python -X utf8 paint.py [sheet names] [clean] [worn]. White enameled tray: glassy white with a blue-green fired border dipped by hand, knocked corners down to dark steel, knife marks on the floor."""
from pathlib import Path
exec(compile((Path.cwd().parents[2]/'Office/Kit/vessel_paint.py').read_text(encoding='utf8'),'vessel_paint','exec'))
A_=np.radians(1.27)
def flat_(p):
 "Place on the tray before it was turned, and how far inside its outer edge."
 x=p.x*np.cos(A_)-p.y*np.sin(A_);y=p.x*np.sin(A_)+p.y*np.cos(A_);x=x+7.*sat(x/289)*sat(1-np.abs((y-95)/np.where(y>95,320,510)))*(x>240)
 r=60.;qx,qy=np.abs(x)-(289-r),np.abs(y)-(415-r);return x,y,r-(np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0))
CHIPS=[(-262,-391,23,15,.8),(264,388,14,9,.75),(-281,120,7,4,1.5),(284,-210,5,3,1.6),(60,-408,8,3.6,.05),(-150,406,5,3,0),(281,205,6,3.4,1.5),(-277,-290,3.2,2.4,0),(170,398,3,2.2,0),(-254,-366,6,4,.4),(-60,150,2.2,1.8,0),(120,-60,1.8,1.6,0),(-190,-330,2.,1.7,0),(205,60,1.7,1.5,0)] # where, half length, half width, turn
def white(p,w):
 low=p.N[...,2]<-.25;p.ao=np.where(low,np.maximum(p.ao,.82),p.ao);p.crease=np.where(low,.3*p.crease,p.crease) # it stands on a table only while it is baked
 k=p.key.split('/')[1].split('.')[0];low=k in('under','base');x,y,d=flat_(p);g=patches(p,3,60);f=patches(p,5,14);fine=patches(p,7,3.)
 c=np.broadcast_to(np.array([206,208,205],'f'),(*p.shape,3)).copy()*(1+.012*g+.008*f)[...,None];r=.18+.045*f+.02*g;m=np.zeros(p.shape,'f');h=.5+.030*g+.018*f+.006*fine;s=.9*p.slope('Plastic010',4.,5.,3) # uneven poured glaze
 line=(15.+1.4*g+.3*f) if low else 55.+3.4*np.sin(x/41+.6)*np.cos(y/67)+2.0*g+.35*f;b=step(line-d,-.35,.35);thin=np.exp(-np.maximum(line-d,0)/1.6)*b;run_=np.exp(-((d-line)/.8)**2)
 bl=np.broadcast_to(np.array([66,101,108],'f'),(*p.shape,3)).copy()*(1+.018*g+.012*f)[...,None];bl=mix(bl,.45*thin,(150,172,176));edge=np.exp(-np.maximum(d,0)/2.6)*(not low);bl=mix(bl,.30*edge,(34,68,76));c=c*(1-b[...,None])+bl*b[...,None];h=h+.05*b+.03*run_;r=r+.02*b
 if k=='base': # small fired mark
  q=14;im=Image.new('L',(70*q,40*q),0);dr=ImageDraw.Draw(im);dr.rounded_rectangle((11*q,8.5*q,59*q,31.5*q),2.5*q,outline=255,width=int(.8*q));dr.text((35*q,16.6*q),'ULTOR',font=font('arialbd.ttf',int(8.*q/.72)),fill=255,anchor='mm');dr.text((35*q,26.4*q),'HOSPITAL WARE',font=font('arialbd.ttf',int(3.3*q/.72)),fill=255,anchor='mm')
  T=cv.remap(np.asarray(im)[:,::-1].astype('f'),np.float32((x+35)*q),np.float32((20-y)*q),cv.INTER_LINEAR,borderValue=0)/255;T=cv.GaussianBlur(T,(0,0),max(.4,.10*p.s));c=mix(c,.88*T*(1-.25*sat(fine) if w else 1),(44,84,96));h=h+.015*T
 pin=step(spots_(p,11,.9),3.35,3.6);c=mix(c,.7*pin,(66,62,60));h=h-.05*pin # specks in the glaze
 if not w:return c,sat(r),m,h,s
 so=soil(p)
 # washed for years: dull film, most where hands and cloth do not reach
 gut=np.exp(-((d-76)/9.)**2)*(not low);stp=np.exp(-((d-98)/5.)**2)*(not low);film=sat(.20+.20*g+.10*f+.45*gut*(.6+.5*g)+.25*stp);c=mix(c,.42*film*(1-b),(168,160,138));c=mix(c,.22*film*b,(112,118,112));r=r+.17*film
 sp=np.exp(-(((x-95)/120.)**2+((y+150)/85.)**2+.5*g)**2)*(k=='floor');ed=np.exp(-(((x-95)/120.)**2+((y+150)/85.)**2+.32*g+.12*f-1)**2/.0022)*(k=='floor');c=mix(c,.10*sp+.34*sat(ed)*sat(.5+.6*g),(150,118,78));r=r+.06*sp+.1*sat(ed) # ring of a puddle that dried
 sc1=sat(p.S('Scratches003',k=1.3,i=31)*1.7)*sat(.30+.55*g);sc2=sat(p.S('Scratches003',k=2.9,i=33,)*1.5)*sat(.1+.5*f);sc_=sat(sc1+.6*sc2)*(1. if k=='floor' else .45)*(.4 if low else 1);c=mix(c,.34*sc_*(1-b),(104,104,102));c=mix(c,.30*sc_*b,(150,172,172));r=r+.20*sc_;h=h-.035*sc_ # gray lines left by instruments
 if k=='floor':
  z=np.zeros(p.shape,'f')
  for cx,cy,L,an in((-90,40,60,.5),(-70,52,44,.62),(40,170,70,-.3),(130,20,52,1.2),(-20,-240,80,.15),(60,-110,38,-.9),(-150,230,56,1.0),(20,60,30,.2)):
   u=(x-cx)*np.cos(an)+(y-cy)*np.sin(an);v=-(x-cx)*np.sin(an)+(y-cy)*np.cos(an)+.004*u*u*.3;z=np.maximum(z,np.exp(-(v/.42)**2)*step(L*.5-np.abs(u),0,9)*sat(.55+.5*fine))
  c=mix(c,.62*z,(92,91,90));r=r+.2*z;h=h-.05*z
 # knocked spots: glass gone in a ragged shell, dark first coat round it, brown steel in the middle
 ch=np.full(p.shape,-9.,'f')
 for cx,cy,a,b_,t in CHIPS:
  u=(x-cx)*np.cos(t)+(y-cy)*np.sin(t);v=-(x-cx)*np.sin(t)+(y-cy)*np.cos(t);ch=np.maximum(ch,(1-np.hypot(u/a,v/b_))*min(a,b_)+(.30*f+.42*fine)*min(1.,b_/6.)*2.2)
 if low:ch=np.where(d<11,ch,-9.)
 bed=step(ch,-.2,.25);core=step(ch,.9,1.7)*sat(.7+.4*fine);lip=np.exp(-((ch+.35)/.4)**2);stain=np.exp(-np.maximum(-ch,0)/3.2)*(1-bed)*sat(.4+.5*f)
 c=mix(c,.42*lip,(226,228,222));c=mix(c,.38*stain,(138,104,72));c=mix(c,bed,(34,32,33));rs=n(p.S('Rust004','Color',4,9)) if 'Rust004' in sc.ROWS else fine;tone=np.array([50,37,31],'f')*(1+.26*np.clip(rs,-2,2)+.12*np.clip(fine,-2,2))[...,None];c=c*(1-(core*.92)[...,None])+tone*(core*.92)[...,None];r=r*(1-bed)+bed*(.56+.30*core+.05*fine);h=h-.20*bed-.03*core+.05*core*np.clip(rs,-2,2)+.03*core*fine;m=m*(1-bed)
 rub=sat(p.crest*1.1)*sat(.25+.6*f)*b;c=mix(c,.25*rub,(132,160,162));r=r+.10*rub
 if low:
  ft=np.exp(-((p.z-0)/.5)**2)*(d>55);c=mix(c,.55*ft*sat(.6+.5*f),(112,108,102));r=r+.3*ft;gr=sat(.25+.35*g+.2*f)*(1-b);c=mix(c,.26*gr,(132,122,104));r=r+.12*gr # ring it stands on, scoured gray
 return c,sat(r),sat(m),h,s
def spots_(p,seed,mm):
 a=np.random.default_rng(p.seed+seed).standard_normal(p.shape,dtype='f');return n(cv.GaussianBlur(a,(0,0),max(.6,mm*p.s*.4)))
if __name__=='__main__':run(globals())
