"""python -X utf8 paint.py [sheet names] [clean] [worn]. Low beaker: clear glass with a white ladder scale, brown liquid."""
from pathlib import Path
exec(compile((Path.cwd().parents[2]/'Office/Kit/vessel_paint.py').read_text(encoding='utf8'),'vessel_paint','exec'))
FRONT=180. # spout toward +y stands at the left of the print
def scale():
 V=list(range(200,1801,200));Z=marks_at(V);g=Print(96,8,Z[-1]+8);x=8.;g.line(x,Z[0],x,Z[-1],.5)
 for i,(v,z) in enumerate(zip(V,Z)):
  g.line(x,z,x+14,z,.5)
  if i%2==0:g.text(x+17,z,str(v),5.8,anchor='lm')
 g.text(x-3.6,62,'APPROX. VOL.',3.,turn=90);g.box(-21,48,34,26,3.6);g.text(-21,80,'ULTOR',6.4,'GOTHICB.TTF');g.text(-21,67.5,'2000 ml',5.6);g.text(-21,30.6,'No. 14000',2.8);return g
def glass(p,w):
 g=scale();k=g.on(p,FRONT);o=list(glassy(p,w,k,31.,(74,43,25),film=(95,58,44),lime=((46,1.2,.42),(37,.7,.30)),rim=(-90,158,(3.4,2.2))))
 if w:
  i=Print(96,8,g.z1);i.text(-21,50,'4 A',11,'Inkfree.ttf');pen=i.on(p,FRONT)*step(patches(p,17,7)+.75,.0,.5);o[0]=mix(o[0],.7*pen*k,(70,72,80))
 return tuple(o)
def brown(p,w):return fluid(p,w,(74,43,25),72.7,seed=21,bubbles=12,grains=26)
if __name__=='__main__':run(globals())
