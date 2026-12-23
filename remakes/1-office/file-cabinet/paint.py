"""python -X utf8 paint.py [Fittings] [Case] [clean] [worn]"""
import sys;from pathlib import Path
sys.path.insert(0,str(Path.cwd().parents[1]/'Office/Kit'))
import steel_paint;from steel_paint import *
steel_paint.AT.update(name='LOCKMASTER',paint=(110,111,111),hx=303,hy=438,lock=(255,1673.5),plate=1673.5,pulls=[round(1648-402.25*i-157) for i in range(4)],cards=(['GENERAL','CORRESPONDENCE'],['A THRU F'],['G THRU M'],['N THRU Z']),dents=((-140,310),(205,1120)),
 side_scrapes=((-70,402,190,.02),(-40,392,130,.03),(60,428,90,-.015),(-300,150,120,.05),(180,1010,150,.04),(-210,1320,80,-.05)),front_scrapes=((-90,150,120),(-76,138,90),(120,700,60)))
def top(p,w):
 "Cap sheet: the same enamel with dust, a ring and the outline of a box that stood there."
 c,r,m,h,s=paintcoat(p,w)
 if not w:return c,r,m,h,s
 q=soil(p);box=step(np.maximum(np.abs(p.x+70)-150,np.abs(p.y-120)-110),3,-3);d=sat((.35+.6*q.film*q.speck+.25*q.cloud)*(1-.8*box));k=.62*d;c=mix(c,k,(150,141,122));r=r+.25*k
 e=np.hypot(p.x-150,p.y+260);k=.75*np.exp(-((e-41)/1.6)**2)*sat(.6+.4*q.cloud);c=mix(c,k,(84,74,60));wipe=sat(.5+.5*np.sin(p.y/33+.5*q.cloud))*step(p.y,-150,-300);r=r-.05*wipe;return c,sat(r),m,h,s
_coat=steel_paint.paintcoat
def used(p,w,base=None):
 "Forty years of hands and shoes: dark hand grease round every pull and latch, polished in the middle, shoe marks and rust low down."
 c,r,m,h,s=_coat(p,w,base)
 if not w:return c,r,m,h,s
 q=soil(p);front=step(-p.y,430,437)
 for z in steel_paint.AT['pulls']:
  d=np.hypot((p.x-22)/118,(p.z-z+12)/50)+.16*n(p.S('SurfaceImperfections008',k=1.6,i=55));g=np.exp(-np.maximum(d-.55,0)**2/.13)*front*sat(.45+.4*q.film+.25*q.cloud);c=mix(c,.43*g,(70,64,55));r=r-.07*g
 low=np.exp(-np.maximum(p.z-14,0)/42)*(np.abs(p.N[...,2])<.5);k=low*sat(.35+.55*q.film+.35*q.cloud);c=mix(c,.58*k,(70,59,46));r=r+.08*k
 b=low*step(spots(p,71,9.,.10)+.35*spots(p,72,2.4,.3),0,.7);c=mix(c,.75*b,(118,66,36));r=r+.18*b;h=h-.03*b
 # spot weld dimples beside the rear edges, 6 across every 110
 zz=(p.z-70)%110;zz=np.minimum(zz,110-zz);dw=np.hypot(np.where(p.N[...,1]>.5,np.abs(p.x)-290,np.where(np.abs(p.N[...,0])>.5,p.y-425,99)),zz)*1.;k=np.exp(-(dw/2.6)**2);h=h-.12*k;c=mix(c,.45*np.exp(-((dw-3.4)/1.1)**2),(70,66,60));c=mix(c,.25*k,(150,146,138))
 # sides and back: hand smears where the cabinet was walked round, and grey dirt that ran down with cleaning water
 side=1-front;hand=np.exp(-((p.z-1180)/260)**2)*side*(np.abs(p.N[...,2])<.5)*sat(.15+.7*q.hand+.5*q.film);c=mix(c,.42*hand,(78,71,60));r=r-.05*hand
 across=np.where(np.abs(p.N[...,0])>.5,p.y,p.x);run_=sat(np.sin(across/7.3+1.7*np.sin(across/31.))+np.sin(across/2.9)*.5-.70)*(np.abs(p.N[...,2])<.5)*side*sat(.1+.6*q.film+.4*q.cloud);c=mix(c,.30*run_,(82,75,64));r=r+.06*run_
 return c,sat(r),m,h,s
steel_paint.paintcoat=paintcoat=used
def enamel(p,w):return used(p,w)
run(globals())
