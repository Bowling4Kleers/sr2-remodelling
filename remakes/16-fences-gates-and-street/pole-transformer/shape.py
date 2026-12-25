"""Pole transformer of about 1970: rolled steel can with a clamped lid, two porcelain bushings on top, three low voltage terminals on the street side (-x), two folded hangers on the pole side (+x). Millimetres, z up, skirt on the floor.
Can size, both bushing places, shed heights and tip height are the old model's, because the power lines of the game end there. The hangers stay inside the pole's own bracket, which already reaches into the old can."""
PIECE=1300
CAN=290.
def out(a,r,z,up=False):
 "Frame on the can at an angle in degrees: x along the wall, y up, z outward. up: x outward, y along the wall, z up."
 a=radians(a);c,s=cos(a),sin(a);o=(r*c,r*s,z);return Fr(o,(c,s,0),(-s,c,0)) if up else Fr(o,(-s,c,0),(0,0,1))
def head(name,fr,w=14.,h=7.,share='head'):
 with part(name,1,share=share):plate('n','steel',square([(-w/2,-w/2),(w/2,-w/2),(w/2,w/2),(-w/2,w/2)]),h,fr,.9 if lod<1 else 0)
def can():
 with part('can'):turn('c','tank',[(CAN,1168),(CAN,4),(289,1),(286,0),(284,3),(284,26),(0,26)],n=64,tol=1.5)
 with part('lid'):turn('l','tank',[(291,1161),(298,1161),(301,1165),(301,1183),(298,1189),(291,1192),(150,1203.6),(0,1204)],n=64,tol=1.62)
 for i,t in enumerate((-1,1)): # ears of the lid band, one long bolt between them
  with part(f'ear{i}',2,share='ear'):plate('e','band',rounded([(0,-12),(34,-12),(34,12),(0,12)],[.01,5,5,.01],3) if lod<1 else square([(0,-12),(34,-12),(34,12),(0,12)]),4.,Fr(A(cos(radians(222.)),sin(radians(222.)),0)*299.+A(-sin(radians(222.)),cos(radians(222.)),0)*(t*15.-2.)+A(0,0,1174.),(cos(radians(222.)),sin(radians(222.)),0),(0,0,1)),.5 if lod<1 else 0)
 with part('bandbolt',1):turn('b','steel',[(0,-34),(8,-34),(8,-26),(4.5,-26),(4.5,26),(8,26),(8,34),(0,34)],Fr(A(cos(radians(222.)),sin(radians(222.)),0)*320.+A(0,0,1174.),(cos(radians(222.)),sin(radians(222.)),0),(0,0,1)),12)
PORC=[(49,-6),(49,20),(39,34),(39,90),(111,99),(118,104),(113,111),(39,146),(39,184),(111,193),(118,198),(113,205),(38,240),(32,254),(16,254)]
def bushings():
 for i,(x,y) in enumerate(((-173.,17.),(128.,-33.))):
  z=1202.6-11.6*max(np.hypot(x,y)-150,0)/141.
  with part(f'ringclamp{i}',2,share='ringclamp'):turn('r','band',[(70,0),(70,7),(52,9),(49,9)],Fr((x,y,z)),32,tol=1.5)
  for j in range(3):
   a=radians(30+120*j+i*47);head(f'clampbolt{i}{j}',Fr((x+61*cos(a),y+61*sin(a),z+7.),(cos(a),sin(a),0),(-sin(a),cos(a),0)),12.,7.)
  with part(f'bush{i}',share='bush'):turn('p','porcelain',PORC,Fr((x,y,z),(cos(i*2.1),sin(i*2.1),0),(-sin(i*2.1),cos(i*2.1),0)),48,tol=(1.,1.75,1.8,2.3)[lod])
  with part(f'stud{i}',share='stud'):turn('s','brass',[(17,253),(17,258),(9,259),(9,1473.-z),(0,1473.-z)],Fr((x,y,z)),16)
  with part(f'eye{i}',2,share='eye'):plate('e','band',rounded([(-24,-13),(20,-13),(20,13),(-24,13)],[11,3,3,11],4) if lod<1 else square([(-24,-13),(20,-13),(20,13),(-24,13)]),9.,Fr((x,y,z+258.),(cos(.6+i),sin(.6+i),0),(-sin(.6+i),cos(.6+i),0)),1. if lod<1 else 0)
def terminals():
 for i,a in enumerate((156.,180.,204.)):
  f=out(a,CAN-3.,1085.)
  with part(f'lvflange{i}',1,share='lvflange'):turn('f','band',[(37,0),(37,6),(26,8)],f,24,tol=2.)
  with part(f'lv{i}',share='lv'):turn('p','porcelain',[(27,7),(27,17),(18,23),(18,31),(27,34),(25,39),(16,45),(8,45)],f,24,tol=(2.,2.,2.,1.2)[lod])
  with part(f'spade{i}',3,share='spade'):plate('s','brass',rounded([(-13,-34),(13,-34),(13,16),(-13,16)],[4,4,11,11],3) if lod<1 else square([(-13,-34),(13,-34),(13,16),(-13,16)]),6.,f.at(0,0,44.),.8 if lod<1 else 0)
  head(f'spadebolt{i}',f.at(0,-20.,49.),13.,8.);head(f'spadenut{i}',f.at(0,2.,49.),13.,8.)
def hardware():
 for i,z in enumerate((712.,962.)): # folded hangers, open toward the can
  with part(f'hanger{i}',share='hanger'):plate('h','tank',square([(-8,-55),(40,-55),(40,55),(-8,55),(-8,47),(32,47),(32,-47),(-8,-47)]),86.,out(6.9,CAN,z,True),0)
  head(f'hangerbolt{i}',out(6.9,CAN+39.,z+43.),24.,11.,'hangerbolt')
 for i,a in enumerate((96.,264.)): # lifting lugs
  with part(f'lug{i}',2,share='lug'):plate('l','tank',rounded([(-6,-30),(42,-30),(42,30),(-6,30)],[.01,12,12,.01],4) if lod<1 else square([(-6,-30),(42,-30),(42,30),(-6,30)]),9.,Fr(A(cos(radians(a)),sin(radians(a)),0)*CAN+A(-sin(radians(a)),cos(radians(a)),0)*4.5+A(0,0,1072.),(cos(radians(a)),sin(radians(a)),0),(0,0,1)),.9 if lod<1 else 0,holes=[ring(18,18,8.9,4)+A(24,0)] if lod<1 else [],tol=.25)
 f=out(228.,CAN-3.,1062.)
 with part('valve',2):turn('v','brass',[(0,0),(13,0),(13,11),(9,13),(9,24),(11,26),(11,33),(6,36),(0,36)],f,16)
 with part('boss',2):plate('b','tank',rounded([(-24,-20),(24,-20),(24,20),(-24,20)],[4]*4,2) if lod<1 else square([(-24,-20),(24,-20),(24,20),(-24,20)]),17.,out(192.,CAN-3.,92.),1. if lod<1 else 0)
 head('bossbolt',out(192.,CAN+13.5,92.),19.,9.)
 with part('dataplate',2):plate('d','plate',rounded([(-52,-36),(52,-36),(52,36),(-52,36)],[5]*4,3) if lod<1 else square([(-52,-36),(52,-36),(52,36),(-52,36)]),1.6,out(180.,CAN-.4,900.),0)
def model():can();bushings();terminals();hardware()
