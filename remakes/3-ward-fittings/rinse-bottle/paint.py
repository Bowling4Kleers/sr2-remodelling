"""python -X utf8 paint.py [sheet names] [clean] [worn]. Quart bottle of rubbing alcohol: white polyethylene, ribbed cap with raised words, red-brown label."""
from pathlib import Path
exec(compile((Path.cwd().parents[2]/'Office/Kit/vessel_paint.py').read_text(encoding='utf8'),'vessel_paint','exec'))
def picture(W,H,bg,k=22):im=Image.new('RGB',(int(W*k),int(H*k)),bg);d=ImageDraw.Draw(im);return im,d,k
def put(im,d,k,H,x,z,t,h,col,f='arial.ttf',anchor='lm',track=0):
 "Text x mm from the left, z mm above the lower edge, capitals h mm high."
 d.text((x*k,(H-z)*k),t,font=font(f,int(h*k/.72)),fill=col,anchor=anchor)
def logo(im,k,H,x,z,W,h,col,bg):a=wordmark(col,W,h,bg,1.).resize((int(W*k),int(h*k)),Image.LANCZOS);im.paste(a,(int(x*k),int((H-z-h/2)*k)))
RB_=(132,52,40)
def label_():
 W,H=78.,138.;im,d,k=picture(W,H,(230,227,216),18);w_=(240,236,226);bk=(34,30,30);t=lambda x,z,s_,h,f='arial.ttf',c=w_,a='lm':put(im,d,k,H,x,z,s_,h,c,f,a)
 d.rectangle([0,0,W*k,(H-88)*k],fill=RB_);d.rectangle([0,(H-66)*k,W*k,H*k],fill=RB_);logo(im,k,H,4,130,28,7.5,w_,RB_);t(74,130,'NDC 83324-172-32',1.6,a='rm')
 t(39,116,'70%',15.,'ariblk.ttf',a='mm');t(39,103,'Isopropyl Alcohol',6.4,'arialbd.ttf',a='mm');t(39,95.6,'First Aid Antiseptic',3.4,a='mm');t(39,91,'For Treatment of Minor Cuts and Scrapes',2.1,a='mm')
 for z in(85.6,68.4):d.rectangle([0,(H-z-.5)*k,W*k,(H-z+.5)*k],fill=bk)
 t(39,80.6,'WARNING',4.,'arialbd.ttf',bk,'mm');t(39,75.4,'FLAMMABLE  Keep away from heat, spark,',2.3,'arialbd.ttf',bk,'mm');t(39,71.8,'electrical, fire or flame',2.3,'arialbd.ttf',bk,'mm')
 d.rectangle([4*k,(H-62.5)*k,74*k,(H-13)*k],outline=w_,width=4);z=58.8
 for q,h,f in(('Drug Facts',3.2,'arialbd.ttf'),('Active ingredient                                   Purpose',1.7,'arialbd.ttf'),('Isopropyl alcohol 70%  . . . . . . . . . . . .  First aid antiseptic',1.6,'arial.ttf'),('Uses',1.8,'arialbd.ttf'),('first aid to help prevent the risk of infection in:',1.6,'arial.ttf'),('minor cuts     scrapes     burns',1.6,'arial.ttf'),('Warnings',1.8,'arialbd.ttf'),('For external use only. Flammable, keep away from fire.',1.6,'arial.ttf'),('Do not use in or near the eyes, on deep wounds.',1.6,'arial.ttf'),('Keep out of reach of children.',1.6,'arialbd.ttf'),('Directions',1.8,'arialbd.ttf'),('clean the affected area, apply a small amount 1 to 3 times daily',1.5,'arial.ttf')):t(6,z,q,h,f);z-=2.2*h if h<3 else 5.
 t(6,7.4,'32 FL OZ (1 QT) 946 mL',3.6,'arialbd.ttf');return im,W,H
_h=hdpe
def hdpe(p,w):
 c,r,m,h,s=_h(p,w,-90.,150. if p.key.startswith('bottle') else None,45,(213,210,201));c,h=under_marks(p,c,h,3,'32 OZ',34.);z=p.z
 if not p.key.endswith('/under'):
  k=(p.y>30)*(np.exp(-((np.abs(z-92)-71)/.5)**2)*(np.abs(p.x)<43)+np.exp(-((np.abs(p.x)-42.5)/.5)**2)*(np.abs(z-92)<71));h=h-.10*k;c=c*(1-.10*k)[...,None]
 return c,r,m,h,s
def alcohol(p,w):
 im,W,H=label_();u,v=np.clip(p.x+W/2,0,W),np.clip(p.z-23,0,H);c,r,m,h,s=sheetlabel(p,w,im,W,H,u,v,(160,120,104),((66,2.2,40.),(20,1.6,70.)),((W,H,3.),),seed=55)
 if w: # red ink bled down by spilled alcohol
  for x,y0,l,ww in((66,88,22,2.6),(20,88,15,1.8),(48,88,9,1.4)):k=np.exp(-((u-x-.4*patches(p,57,4))/ww)**2)*step(v,y0-l,y0-1)*(v<y0);c=mix(c,.45*k,(168,96,80))
  for x,y,R in((57,34,3.),(63,48,2.)):q=np.hypot(u-x,v-y);h=h+.06*np.exp(-(q/R)**4);c=c*(1+.05*np.exp(-((q-R*.8)/.4)**2))[...,None]
 return c,sat(r),m,h,s
def cap(p,w):return capwhite(p,w,17.45,248.,words=(('CLOSE TIGHTLY',pi/2,True),('PUSH DOWN & TURN TO OPEN',-pi/2,False)),seed=29,dirt_=(146,138,120))
if __name__=='__main__':run(globals())
