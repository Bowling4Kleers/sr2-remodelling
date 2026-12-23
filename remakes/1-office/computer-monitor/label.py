"""Rating label lifted from library photo crt-m780-14: flattened, ink separated from the silver film. Every approval mark is the photographed one.
Only the maker's name, address and unit serial are set again, in the prop's own brand."""
import cv2 as cv,numpy as np,json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parent;L=Path.home()/'Desktop/coding brah/PrisonNext/Library'
W,H=1960,1520 # 20 px per mm
def photo(id):
 r=[p for p in json.loads((L/'photos.json').read_text(encoding='utf8')) if p['id']==id][0];return cv.imread(str(L/r.get('file',r.get('path'))))
a=photo('crt-m780-14');k=a.shape[1]/1000
q=np.float32([(83,13),(787,4),(714,446),(196,471)])*k
a=cv.warpPerspective(a,cv.getPerspectiveTransform(q,np.float32([(0,0),(W,0),(W,H),(0,H)])),(W,H),flags=cv.INTER_CUBIC)
cv.imwrite(str(D/'refs/label_flat.png'),a)
g=cv.cvtColor(a,cv.COLOR_BGR2GRAY).astype('f');bg=cv.GaussianBlur(cv.dilate(g,np.ones((61,61))),(0,0),30)
u=g/bg;ink=np.clip((.80-u)/.34,0,1)
cv.imwrite(str(D/'refs/label_ink.png'),255-np.uint8(ink*255))

S=W/1470;u8=lambda f:Image.fromarray(np.uint8(np.clip(f,0,1)*255))
im=u8(ink);d=ImageDraw.Draw(im)
for b in ((8,34,540,160),(555,106,890,160),(1085,112,1452,160),(750,187,808,210),(908,187,968,210),(1250,458,1450,528),(226,898,692,950),(870,944,1215,1100)):d.rectangle([int(k*S) for k in b],0)
def t(x,y,s,h,f='arial',a='ls'):d.text((x*S,y*S),s,255,ImageFont.truetype(f'C:/Windows/Fonts/{f}.ttf',round(h*S)),anchor=a)
t(16,72,'ULTOR® CORPORATION',28);t(16,112,'Consumer Products Division',28);t(16,152,'Stilwater',28)
t(720,152,'CRT DISPLAY',34,a='ms');t(1440,152,'MODEL NO.: S780',37,a='rs');t(756,206,'ULTOR',14.5);t(962,206,'S780',17,a='rs')
t(232,941,'4917SR06XK   83',41,'consolab');t(872,993,'MANUFACTURED:',39,'consolab');t(872,1043,'AUGUST',39,'consolab');t(872,1093,'1999',39,'consolab')
(D/'art').mkdir(exist_ok=True);im.save(D/'art/label_ink.png')
