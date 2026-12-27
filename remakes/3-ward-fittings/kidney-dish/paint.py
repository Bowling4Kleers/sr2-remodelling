"""python -X utf8 paint.py [sheet names] [clean] [worn]. Kidney dish: drawn stainless steel, satin walls, bright rolled edge; dried brown tide inside, washed dull, scratched floor."""
from pathlib import Path
exec(compile((Path.cwd().parents[2]/'Office/Kit/vessel_paint.py').read_text(encoding='utf8'),'vessel_paint','exec'))
def steel(p,w):
 k=p.key.split('/')[1].split('.')[0];inn=k in('in','floor');under=k in('under','ring');rim=k=='rim';z=p.z
 c,r,m,h,s=metal(p,0,(168,167,162) if rim else (164,163,158),'Metal009',3.,.4 if rim else 1.4,.17 if rim else .27,.02 if rim else .035,0,.0,.18 if rim else .5);T=np.zeros(p.shape,'f')
 if under:
  q=30;im=Image.new('L',(90*q,40*q),0);d=ImageDraw.Draw(im)
  for y,t,b in((-2.9,'ULTOR',4.6),(2.9,'18-8 STAINLESS  26 OZ.',2.5)):d.text((45*q,(20+y)*q),t,font=font('arialbd.ttf',int(b*q/.72)),fill=255,anchor='mm')
  T=cv.remap(np.asarray(im)[:,::-1].astype('f'),np.float32((p.x+45)*q),np.float32((20-(p.y-12.5))*q),cv.INTER_LINEAR,borderValue=0)/255;T=cv.GaussianBlur(T,(0,0),max(.5,.10*p.s));h=h-.22*T;c=c*(1-.45*T)[...,None];r=r+.12*T
 if w:
  g=patches(p,31,14);f=patches(p,33,5);fine=patches(p,35,1.6);so=soil(p)
  lay=sat(.40+.34*g+.14*f)*(.35 if rim else 1.);c=mix(c,.10*lay,(128,124,113));r=r+.09*lay;du=.16*so.dust*(not inn);c=mix(c,du,(140,133,120));r=r+.25*du # film of years of washing
  if inn:
   lv=9.5+.07*p.x+1.1*f+.8*g;t=np.exp(-((z-lv)/(.55+.25*sat(.5+f)))**2);t2=np.exp(-((z-lv-6.5-1.6*g)/.5)**2)*sat(.2+.9*g);bed=step(lv-z,0,2.2)*sat(.42+.34*g+.10*fine);st=sat(.85*t+.38*t2);v=np.maximum(bed*.40,st) # tide lines of a dried brown liquid, thin film below
   c=mix(c,v,(82,54,36));r=r+.24*v;m=m*(1-.55*v);h=h+.03*st
   pu=np.exp(-(((p.x-62)/27.)**2+((p.y-14)/17.)**2+.5*f)**3)*(k=='floor');ed=np.exp(-(((p.x-62)/27.)**2+((p.y-14)/17.)**2+.35*f-1)**2/.012)*(k=='floor');c=mix(c,sat(.42*pu+.55*ed),(72,42,28));r=r+.2*sat(pu+ed);m=m*(1-.5*sat(pu*.8+ed)) # last drops dried on the floor
   for a0,b0,z1,wd in((-88,10,33,2.6),(-80,26,27,1.7),(70,34,30,2.2)):q=np.hypot(p.x-a0,p.y-b0);sd=np.where(np.abs(p.x-a0)<30,p.x-a0+(p.y-b0)*.3,99)+1.1*np.sin(z/6.+a0)+.5*f;ru_=np.exp(-(sd/wd)**4)*step(z1-z+2*f,0,1.5)*(q<34)*(k=='in');eg=np.exp(-((np.abs(sd)-wd)/.35)**2)*step(z1-z+2*f,0,1.5)*(q<34)*(k=='in');v=sat(.22*ru_+.45*eg);c=mix(c,v,(86,56,38));r=r+.2*v;m=m*(1-.45*v) # runs down the wall
   ru=sat(p.crease*1.3)*sat(.4+.5*g);c=mix(c,.35*ru,(84,62,44));r=r+.1*ru
  else:
   dr=drops(p,73,7,72.,(6,40),(2.5,5.));c=mix(c,.16*sat(dr),(176,174,166));r=r+.12*sat(dr) # hard water spots
   lo=step(z,9+3*g,1.5)*sat(.35+.4*g);c=mix(c,.24*lo,(86,78,66));r=r+.14*lo;m=m*(1-.2*lo) # table grime round the foot
   if under:wr=np.exp(-((z-0)/.25)**2);c=mix(c,.35*wr,(120,117,110));r=r+.12*wr
  sc_=sat(so.scr*step(g,.0,.9))*(1.5 if k=='floor' else .9);c=c*(1+.16*sc_[...,None]);r=r+.08*sc_;h=h-.03*sc_
  for a,b,q,dp in((104,-20,6.5,.13),(-70,40,8.,.10),(20,50,5.,.09)):e=np.exp(-(((p.x-a)**2+(p.y-b)**2+((z-28)*1.0)**2)/q**2)**1.4)*(not under)*(k!='floor');h=h-dp*e;r=r+.05*e # knocks in the wall
  if rim:e=sat(.35+.6*fine)*step(p.crest,.2,.8);c=mix(c,.10*e,(120,116,108));r=r+.05*e
 return c,sat(r),sat(m),h,s
if __name__=='__main__':run(globals())
