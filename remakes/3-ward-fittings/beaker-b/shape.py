"""Ward: low beaker, 2 litre class, white ladder print, a finger of brown liquid. Millimetres, origin in the middle of the foot, spout toward +y as in the game, print toward -x.
Outer size from the game mesh; form and print from the photographed Schott Duran, Pyrex and Kimax beakers."""
exec(compile((K/"steel_file.py").read_text(encoding="utf8"),"steel_file.py","exec"))
exec(compile((K/"vessel.py").read_text(encoding="utf8"),"vessel.py","exec"))
PROF=[(22,2,0),(62,0,3),(70.8,3.9,1),(73.8,8.2,0),(75,13.6,3),(75,136,3),(76.2,150.4,1),(78.6,156.4,3),(77.9,158.8,1),(76.8,159,3),(73.9,150.4,3),(72.7,136,2),(72.7,15.5,3),(71.7,10.6,0),(69.2,6.9,1),(65.4,4.7,0),(60,3.9,2),(20,5.2,0)]
def model():
 g=Vessel(PROF,spout=dict(reach=12.5,half=22,round=1,drop=2.4,z0=134,pow=1.7,wall=76.2,thin=.35),turn=90)
 with part('glass'):g.skin('wall','glass',1.3)
 g.liquid('liquid','brown',31,2.5)
