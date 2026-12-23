"""Flat printed artwork at 20 pixels per mm: key legends, badge and lock light panel seen from above, labels seen from below.
Approval marks, barcodes and small print are lifted from library photo dell-keyboard-label. Key legends follow dell-at102w-top and ref50."""
import json,cv2 as cv,numpy as np
from math import cos,sin,radians
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import layout as L
D=Path(__file__).resolve().parent;LIB=Path.home()/'Desktop/coding brah/PrisonNext/Library';S=20
W,H=int(480*S),int(190*S);px=lambda x,t:((x+240)*S,(95-t)*S)
im=Image.new('L',(W,H),0);d=ImageDraw.Draw(im)
BRAND=D.parents[1]/'Brand' # Ultor artwork cut from the game's own textures
def stamp(im,name,x,y,h):
 """Brand artwork with its left edge at x and its middle at y, h pixels tall."""
 g=Image.open(BRAND/name).getchannel('A');g=g.crop(g.getbbox());g=g.resize((round(h*g.width/g.height),round(h)),Image.LANCZOS);im.paste(255,(round(x),round(y-h/2)),g)
def font(mm,f='arial'):return ImageFont.truetype(f'C:/Windows/Fonts/{f}.ttf',round(mm*S/.716)) # mm is the height of a capital
def text(x,t,s,mm,f='arial',a='ls',dr=None):(dr or d).text(px(x,t),s,255,font=font(mm,f),anchor=a)
def line(*p,w=.42):d.line([px(*q) for q in p],255,round(w*S),joint='curve')
def poly(p,fill=255):d.polygon([px(*q) for q in p],fill)
def arrow(x,t,dx,dy,l,b=.95,w=.4):
 """Straight arrow with a solid head, as printed on the editing and cursor keys."""
 line((x,t),(x+dx*(l-1.2),t+dy*(l-1.2)),w=w);e=(x+dx*l,t+dy*l);k=(x+dx*(l-1.9),t+dy*(l-1.9));poly([e,(k[0]-dy*b,k[1]+dx*b),(k[0]+dy*b,k[1]-dx*b)])
def shift(x,t):
 p=[(0,2.9),(1.75,1.35),(.85,1.35),(.85,0),(-.85,0),(-.85,1.35),(-1.75,1.35)];p=[(x+1.8+a,t+b) for a,b in p];line(*p,p[0],p[1],w=.46)
F_='arialbd';w_max=lambda k:k['w']*L.U-6.3-2.2
for k in L.KEYS:
 w=k['w']*L.U-6.3;h=k['h']*L.U-5.4;s=k['words'];x=k['x']-w/2+1.35;top=k['t']+.7+h/2-1.35
 if s=='Caps Lock':text(x,top-2.3,'Caps',2.3,F_);text(x,top-5.7,'Lock',2.3,F_);continue
 if not s:continue
 if s in('F',) or (len(s)==1 and s.isalpha()):text(x-.1,top-4.4,s,4.4,F_);continue
 if s in('up','down','left','right'):
  a=dict(up=(0,1),down=(0,-1),left=(-1,0),right=(1,0))[s];arrow(x+3.2-a[0]*3.,top-3.2-a[1]*3.,*a,6.,1.4,.62);continue
 if s=='win': # the maker's mark where such keyboards carry the logo of the system; drawn a little bolder, as small logos are for printing on keys
  g=Image.open(BRAND/'mark.png').getchannel('A');g=g.crop(g.getbbox());n=round(5.4*S);g=Image.fromarray(cv.dilate(np.asarray(g),cv.getStructuringElement(cv.MORPH_ELLIPSE,(2*round(g.height*.012)+1,)*2))).resize((round(n*g.width/g.height),n),Image.LANCZOS);q=px(x-.1,top+.2);im.paste(255,(round(q[0]),round(q[1])),g);continue
 if s=='menu': # list box with a pointer, traced from dell-at102w-top
  line((x,top),(x+3.4,top),(x+3.4,top-3.7),(x,top-3.7),(x,top),(x+.3,top),w=.24);poly([(x,top),(x+3.4,top),(x+3.4,top-.95),(x,top-.95)])
  for i in range(3):line((x+.6,top-1.6-i*.65),(x+2.7,top-1.6-i*.65),w=.24)
  a,b=x+2.5,top-1.8;q=[(a,b),(a,b-3.1),(a+.72,b-2.45),(a+1.2,b-3.5),(a+1.75,b-3.25),(a+1.28,b-2.2),(a+2.2,b-2.15)];d.polygon([px(*z) for z in q],255,0);continue
 if s=='+' and k['h']==2 or s in('/','*','-'):text(x,top-(3.4 if s=='*' else 2.6),{'-':'\u2013'}.get(s,s),4.2,F_);continue
 r=s.split('\n')
 if k['row']==1 and len(r)==2 and len(r[0])==1:text(x,top-2.9,'_' if r[0]=='\u2013' else r[0],2.9,F_);text(x,top-8.3,r[1],3.5,F_);continue # symbol above digit
 if len(r)==2 and len(r[0])==1 and len(r[1])==1:text(x,top-3.1,r[0],3.1,F_);text(x,top-8.1,r[1],3.1,F_);continue
 if r[0].isdigit() or r[0]=='.':
  text(x-.1,top-3.9,r[0],3.9,F_)
  if len(r)>1:
   if r[1] in('left','right','up','down'):
    a=dict(up=(0,1),down=(0,-1),left=(-1,0),right=(1,0))[r[1]];arrow(x+2.-a[0]*2.,top-8.2-a[1]*2.,*a,4.,.95,.48)
   else:text(x,top-8.9,r[1],2.1,F_)
  continue
 y=top-2.25
 for q in r:
  if q=='<-':arrow(x+6.2,y-1.6,-1,0,6.2,1.2,.55);y-=3.2;continue
  if q=='<-|':line((x+6.,y+.8),(x+6.,y-1.7),w=.55);arrow(x+6.,y-1.7,-1,0,5.8,1.2,.55);y-=3.2;continue
  if q=='|<->|':
   line((x,y+.8),(x,y-1.6),w=.5);arrow(x+6.,y-.4,-1,0,5.8,1.1,.5);line((x+6.,y-2.3),(x+6.,y-4.7),w=.5);arrow(x,y-3.5,1,0,5.8,1.1,.5);continue
  if q=='^':shift(x-.1,y-3.4);continue
  if q[0]=='_':q=q[1:]
  text(x,y,q,min(2.25,2.25*w_max(k)/max(1,d.textlength(q,font=font(2.25,F_))/S)),F_);y-=3.35
a=np.asarray(im).copy()
# badge and lock light panel
im=Image.new('L',(W,H),0);d=ImageDraw.Draw(im);stamp(im,'lockup.png',*px(*L.BADGE),8.4*S);badge=np.asarray(im).copy()
im=Image.new('L',(W,H),0);d=ImageDraw.Draw(im)
for x,s in zip(L.LEDS,(('Num','Lock'),('Caps','Lock'),('Scroll','Lock'))):text(x,L.LEDT-5.8,s[0],2.3,F_,a='ms');text(x,L.LEDT-9.4,s[1],2.3,F_,a='ms')
panel=np.asarray(im)
cv.imwrite(str(D/'art/top.png'),np.dstack([panel,badge,a])) # red legends, green badge, blue panel
# --- underside labels, flattened from the photograph
ph=[r for r in json.loads((LIB/'photos.json').read_text(encoding='utf8')) if r['id']=='dell-keyboard-label'][0];src=cv.imread(str(LIB/ph.get('file',ph.get('path'))));k=src.shape[1]/1900
def flat(q,w,h):
 w,h=int(w*24),int(h*24);b=cv.warpPerspective(src,cv.getPerspectiveTransform(np.float32(q)*k,np.float32([(0,0),(w,0),(w,h),(0,h)])),(w,h),flags=cv.INTER_CUBIC);g=cv.cvtColor(b,cv.COLOR_BGR2GRAY).astype('f');bg=cv.GaussianBlur(cv.dilate(cv.GaussianBlur(g,(0,0),2),np.ones((45,45))),(0,0),24);return b,np.clip((.72-g/bg)/.34,0,1)
def reset(ink,boxes,words,s,name,marks=()):
 ink=ink.copy();ink[:14]=0;ink[-16:]=0;ink[:,:14]=0;ink[:,-14:]=0
 m=Image.fromarray(np.uint8(ink*255));e=ImageDraw.Draw(m)
 for b in boxes:e.rectangle([int(c*s) for c in b],0)
 for x,y,t,h,f,a_ in words:
  e.text((x*s,y*s),t,255,font=ImageFont.truetype(f'C:/Windows/Fonts/{f}.ttf',round(h*s/.716)),anchor=a_)
 for q in marks:stamp(m,*q)
 m.save(D/f'art/{name}.png');return m
# the photographed maker, model and registration lines give way to the prop's own brand
B='arialbd';raw,ink=flat([(162,120),(1413,120),(1416,1160),(120,1153)],*L.LABEL[2:])
reset(ink,[(1040,66,1410,152),(700,186,1236,247),(1334,1090,1540,1170),(50,1246,1530,1318)],[(1052,139,'S104',62,B,'ls'),(716,243,'ULTK104SK',49,B,'ls'),(62,1300,'ULTOR\u00ae CORPORATION',37,'ARIALN','ls')],1,'label',[('wordmark.png',1340,1126,58)])
raw,ink=flat([(101,1163),(1667,1182),(1664,1650),(77,1630)],*L.BAR[2:]);s_=ink.shape[1]/1368
reset(ink,[(120,14,175,80),(56,330,112,390)],[],s_,'bar')
raw,ink=flat([(1590,186),(1870,186),(1870,430),(1590,430)],14,14);reset(ink,[],[],1,'passed')
# small part number sticker, set like the one on ref52
im=Image.new('L',(int(L.TAG[2]*24),int(L.TAG[3]*24)),0);e=ImageDraw.Draw(im)
for y,t in((3.4,'124007-103   A'),(6.4,'798008907'),(9.4,'MADE IN MALAYSIA')):e.text((2.2*24,y*24),t,255,font=ImageFont.truetype('C:/Windows/Fonts/consolab.ttf',round(1.9*24/.63)),anchor='ls')
im.save(D/'art/tag.png')
