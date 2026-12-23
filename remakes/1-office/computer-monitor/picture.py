"""What the office monitors show, 800 x 600, in the plain grey look office computers had around 1995-2000.
register  the records program over the whole desk, with the task bar below
desktop   nothing open: teal desk, small pictures on the left, task bar
off       switched off (draw returns None)
Invented for this prop: numbers only, no people's names, ULTOR as the only name and its mark on the Start button.
python picture.py saves art/screen_*.png to look at."""
from PIL import Image,ImageDraw,ImageFont
import numpy as np,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'Brand'));import brand
W,H=800,600;BAR=572;GREY=(204,202,196);DARK=(118,117,113);WHITE=(255,255,255);BLACK=(16,16,18);NAVY=(22,34,104);TEAL=(0,118,116);RUST=(176,66,22)
F={k:ImageFont.truetype(f'C:/Windows/Fonts/{n}.ttf',s) for k,n,s in(('n','micross',13),('b','tahomabd',13),('h','tahomabd',19))}
def pen(d):
 def raised(x0,y0,x1,y1,fill=GREY):
  d.rectangle((x0,y0,x1,y1),fill);d.line((x0,y1,x0,y0,x1,y0),WHITE);d.line((x0,y1,x1,y1,x1,y0),BLACK);d.line((x0+1,y1-1,x1-1,y1-1,x1-1,y0+1),DARK)
 def sunk(x0,y0,x1,y1):d.rectangle((x0,y0,x1,y1),WHITE);d.line((x0,y1,x0,y0,x1,y0),DARK);d.line((x0+1,y1-1,x0+1,y0+1,x1-1,y0+1),BLACK);d.line((x0,y1,x1,y1,x1,y0),WHITE)
 return raised,sunk,lambda x,y,s,f='n',c=BLACK,a='lm':d.text((x,y),s,c,F[f],a)
def mark(im,cx,cy,size,color,strength=1.):
 "The Ultor mark, shrunk cleanly onto the picture."
 s=np.clip(brand.shape('mark',size*8)*1.,0,1);m=Image.fromarray(np.uint8(s*255*strength)).resize((round(size*s.shape[1]/s.shape[0]),size),Image.LANCZOS);im.paste(Image.new('RGB',m.size,color),(round(cx-m.width/2),round(cy-m.height/2)),m)
def taskbar(im,d,task):
 raised,sunk,t=pen(d);d.rectangle((0,BAR,W,H),GREY);d.line((0,BAR+1,W,BAR+1),WHITE)
 raised(3,BAR+4,66,H-3);mark(im,17,BAR+15,17,RUST);t(30,BAR+15,'Start','b')
 if task: # the open program: a pressed button, its face lighter
  x0,y0,x1,y1=72,BAR+4,252,H-3;d.rectangle((x0,y0,x1,y1),(230,229,225));d.line((x0,y1,x0,y0,x1,y0),BLACK);d.line((x0+1,y1-1,x0+1,y0+1,x1-1,y0+1),DARK);d.line((x0,y1,x1,y1,x1,y0),WHITE)
  sheet(d,x0+6,y0+4,.44);t(x0+27,BAR+16,'ULTOR Records  -  Cell...','b')
 x0=W-92;y0=BAR+4;d.rectangle((x0,y0,W-4,H-3),GREY);d.line((x0,H-3,x0,y0,W-4,y0),DARK);d.line((x0,H-3,W-4,H-3,W-4,y0),WHITE)
 x,y=x0+7,BAR+10;d.polygon([(x,y+3),(x+3,y+3),(x+7,y),(x+7,y+11),(x+3,y+8),(x,y+8)],(226,204,72),BLACK);d.arc((x+6,y+1,x+12,y+10),-60,60,BLACK) # loudspeaker
 t(W-10,BAR+15,'2:32 PM',a='rm')
def sheet(d,x,y,k):
 "Record card: small picture of the program."
 q=lambda *a:[round(v*k)+(x if i%2==0 else y) for i,v in enumerate(a)];d.rectangle(q(2,3,30,29),WHITE,BLACK);d.rectangle(q(2,3,30,9),NAVY,BLACK)
 for i in range(3 if k<.7 else 4):d.line(q(6,14+i*(4 if k>.7 else 5),26,14+i*(4 if k>.7 else 5)),DARK)
def desktop():
 im=Image.new('RGB',(W,H),TEAL);d=ImageDraw.Draw(im);d.fontmode='1';raised,sunk,t=pen(d);mark(im,W/2,250,190,(18,140,137));s=np.clip(brand.shape('wordmark',240),0,1);m=Image.fromarray(np.uint8(s*255)).resize((round(30*s.shape[1]/s.shape[0]),30),Image.LANCZOS);im.paste(Image.new('RGB',m.size,(18,140,137)),(round(W/2-m.width/2),372),m)
 def pc(x,y):d.rectangle((x+3,y+2,x+27,y+20),GREY,BLACK);d.rectangle((x+6,y+5,x+24,y+16),(20,60,130),DARK);d.rectangle((x+1,y+22,x+29,y+29),GREY,BLACK);d.line((x+19,y+25,x+26,y+25),DARK);d.point((x+5,y+25),(40,170,60))
 def net(x,y):
  for a,b in((x,y),(x+13,y+11)):d.rectangle((a+1,b+1,a+17,b+13),GREY,BLACK);d.rectangle((a+4,b+4,a+14,b+10),(20,60,130),DARK);d.rectangle((a+5,b+14,a+13,b+16),GREY,BLACK)
 def bin_(x,y):
  d.polygon([(x+6,y+8),(x+26,y+8),(x+23,y+30),(x+9,y+30)],(214,213,208),BLACK);d.ellipse((x+5,y+4,x+27,y+12),(236,235,231),BLACK)
  for i in range(4):d.line((x+10+i*4,y+14,x+11+i*3.4,y+28),DARK)
 def folder(x,y):d.polygon([(x+2,y+6),(x+12,y+6),(x+15,y+10),(x+29,y+10),(x+29,y+27),(x+2,y+27)],(233,206,96),BLACK);d.line((x+3,y+12,x+28,y+12),(250,236,170))
 def book(x,y):d.rectangle((x+6,y+3,x+26,y+29),(150,34,30),BLACK);d.rectangle((x+6,y+3,x+10,y+29),(100,20,18),BLACK);d.rectangle((x+13,y+8,x+23,y+13),WHITE,BLACK)
 I=[(pc,'Computer'),(net,'Network'),(bin_,'Waste Bin'),(lambda x,y:sheet(d,x,y,1),'ULTOR Records'),(book,'Count Log'),(folder,'Work Details')]
 for i,(f,s) in enumerate(I):f(38,14+i*76);t(54,56+i*76,s,c=WHITE,a='mm')
 x,y=452,330;d.polygon([(x,y),(x,y+16),(x+4,y+12),(x+7,y+18),(x+9,y+17),(x+6,y+11),(x+11,y+11)],WHITE,BLACK) # the pointer
 taskbar(im,d,None);return im
def register():
 im=Image.new('RGB',(W,H),GREY);d=ImageDraw.Draw(im);d.fontmode='1';raised,sunk,t=pen(d)
 d.rectangle((0,0,W,21),NAVY);t(8,11,'ULTOR Records  -  Cell Register','b',WHITE)
 for i in range(3):
  x=W-56+18*i;raised(x,4,x+15,18)
  if i==0:d.line((x+4,14,x+10,14),BLACK,2)
  if i==1:d.rectangle((x+3,7,x+11,14),outline=BLACK);d.line((x+3,8,x+11,8),BLACK)
  if i==2:d.line((x+4,7,x+10,14),BLACK,2);d.line((x+10,7,x+4,14),BLACK,2)
 for x,s in zip((10,46,84,138,188,246),('File','Edit','Record','View','Reports','Help')):t(x,33,s)
 x=8
 for s in('New','Save','Print','','First','Back','Next','Last','','Find','Count','Close'):
  if not s:x+=14;continue
  raised(x,46,x+58,68);t(x+29,57,s,a='mm');x+=62
 sunk(8,76,W-9,186);t(22,94,'CELL REGISTER','h',NAVY);d.line((22,108,W-24,108),DARK)
 for i,(a,b) in enumerate((('Register no.','40718'),('Block','C'),('Tier','2'),('Cell','C-214'),('Custody','Medium'),('Moved in','03/14/00'),('Work detail','Laundry'),('Last count','06:00'),('Status','Present'))):
  x=22+(i%3)*256;y=124+(i//3)*21;t(x,y,a+':');t(x+92,y,b,'b')
 E=542;sunk(8,194,W-9,E);X=[10,104,170,226,306,406,508,616,W-28];d.rectangle((10,196,W-11,214),GREY)
 for x,s in zip(X,('Register no.','Block','Tier','Cell','Custody','Moved in','Work detail','Status')):raised(x,196,X[X.index(x)+1]-1,214);t(x+7,205,s)
 g=np.random.default_rng(214);n=0
 for y in range(215,E-17,18):
  b='ABCD'[(n//5)%4];tier=1+n//2%3;row=(str(40700+n*9+int(g.integers(0,8))),b,str(tier),f'{b}-{tier}{int(g.integers(1,40)):02d}',str(g.choice(['Minimum','Medium','Medium','Close'])),f'{int(g.integers(1,13)):02d}/{int(g.integers(1,29)):02d}/{str(g.choice(["98","99","00"]))}',str(g.choice(['Laundry','Kitchen','Yard','Shop','None','Library'])),str(g.choice(['Present']*7+['Infirmary','Court'])));on=n==2
  if on:d.rectangle((10,y,W-29,y+17),NAVY);row=('40718','C','2','C-214','Medium','03/14/00','Laundry','Present')
  for x,s in zip(X,row):t(x+7,y+9,s,c=WHITE if on else BLACK)
  d.line((10,y+17,W-29,y+17),(214,213,208));n+=1
 raised(W-27,196,W-11,212);raised(W-27,E-18,W-11,E-2);d.rectangle((W-27,213,W-11,E-19),(228,227,222));raised(W-27,216,W-11,258)
 for x0,x1,s in((8,250,'Record 3 of 412'),(254,560,'Count verified 06:00'),(564,W-9,'NUM')):sunk(x0,548,x1,566);d.rectangle((x0+1,549,x1-1,565),GREY);t(x0+7,557,s)
 taskbar(im,d,True);return im
def draw(kind='register'):return dict(register=register,desktop=desktop,off=lambda:None)[kind]()
if __name__=='__main__':
 for k in('register','desktop'):draw(k).save(Path(__file__).with_name('art')/f'screen_{k}.png')
