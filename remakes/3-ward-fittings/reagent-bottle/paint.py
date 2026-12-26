"""python -X utf8 paint.py [sheet names] [clean] [worn]. Small white bottle: polyethylene, ribbed cap, printed label of green soap."""
from pathlib import Path
exec(compile((Path.cwd().parents[2]/'Office/Kit/vessel_paint.py').read_text(encoding='utf8'),'vessel_paint','exec'))
def picture(W,H,bg,k=22):im=Image.new('RGB',(int(W*k),int(H*k)),bg);d=ImageDraw.Draw(im);return im,d,k
def put(im,d,k,H,x,z,t,h,col,f='arial.ttf',anchor='lm',track=0):
 "Text x mm from the left, z mm above the lower edge, capitals h mm high."
 d.text((x*k,(H-z)*k),t,font=font(f,int(h*k/.72)),fill=col,anchor=anchor)
def logo(im,k,H,x,z,W,h,col,bg):a=wordmark(col,W,h,bg,1.).resize((int(W*k),int(h*k)),Image.LANCZOS);im.paste(a,(int(x*k),int((H-z-h/2)*k)))
FRONT=0.
G=(38,112,58);GB=(66,176,84)
def label_():
 W,H=64.,39.;im,d,k=picture(W,H,(232,229,217));t=lambda x,z,s_,h,f='arial.ttf',c=(28,74,44),a='lm':put(im,d,k,H,x,z,s_,h,c,f,a);d.rectangle([0,(H-17)*k,W*k,H*k],fill=GB);d.rectangle([0,(H-17.5)*k,W*k,(H-17)*k],fill=G)
 d.rectangle([2*k,(H-37)*k,17*k,(H-29.5)*k],fill=G);logo(im,k,H,3,33.25,13,5.4,(236,240,232),G)
 t(19.5,35.2,'Tincture of',3.6,'arialbd.ttf');t(19.5,30.4,'Green Soap',3.6,'arialbd.ttf');t(47.6,30.2,'U.S.P.',1.7,'arialbd.ttf');t(2.2,26.4,'(Liniment Of Soft Soap)   30% Alcohol',1.35);t(2.2,23.9,'FOR EXTERNAL USE ONLY',1.5,'arialbd.ttf');t(2.2,21.5,'Indications: for use in preparation of the skin; antiseptic',1.);t(2.2,19.6,'detergent for hands, scalp and other body areas.',1.)
 w_=(244,246,238);t(3,10.6,'4 FL OZ (118 mL)',4.3,'arialbd.ttf',w_);t(3,4.4,'ULTOR MEDICAL SUPPLY    NDC 0000-3375-04',1.35,'arial.ttf',w_);x=54.;g=np.random.default_rng(4)
 d.rectangle([50.5*k,(H-13.5)*k,62*k,(H-2.6)*k],fill=(240,240,232));x=51.6
 while x<61:b=g.choice([.18,.3,.45]);d.rectangle([x*k,(H-12.7)*k,(x+b)*k,(H-4.6)*k],fill=(30,40,32));x+=b+g.choice([.18,.3])
 return im,W,H
_h=hdpe
def hdpe(p,w):
 bare(p,FRONT,74,11,50)
 c,r,m,h,s=_h(p,w,FRONT,41.,5);r=r+.045*patches(p,177,22)*(w>0);c,h=under_marks(p,c,h,4)
 if w: # dried green drip from the neck
  x=around(p,24.);t=.5*np.sin(p.z/6.)+.3*patches(p,7,3);k=np.exp(-((x-t)/1.5)**2)*step(p.z,26,30);e=np.exp(-((np.abs(x-t)-1.9)/.35)**2)*step(p.z,26,30);nk=step(p.z,70,73.5)*sat(.5+.5*patches(p,9,4));c=mix(c,sat(.28*k+.35*e+.45*nk),(112,132,64));r=r-.08*k
 return c,sat(r),m,h,s
def soap(p,w):im,W,H=label_();return sheetlabel(p,w,im,W,H,np.clip(np.radians((polar(p)[0]-FRONT+180)%360-180)/np.radians(148)*W+W/2,0,W),np.clip(p.z-11,0,H),(116,134,66),((43.5,1.7,5.),),((0,0,3.6),))
def cap(p,w):return capwhite(p,w,11.6,91.,dirt_=(112,122,74))
if __name__=='__main__':run(globals())
