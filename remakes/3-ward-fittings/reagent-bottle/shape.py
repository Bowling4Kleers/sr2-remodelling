"""Ward: 4 oz white bottle of green soap, screw cap. Millimetres, origin in the middle of the foot, label toward +x as the green block in the game.
Outer size and taper from the game mesh; neck, cap and label from the photographed white HDPE bottles and the Grafco 85-3375 label."""
exec(compile((K/"steel_file.py").read_text(encoding="utf8"),"steel_file.py","exec"))
exec(compile((K/"vessel.py").read_text(encoding="utf8"),"vessel.py","exec"))
PROF=[(12,2.6,0),(17.5,2.4,1),(21,0,3),(26,2.2,1),(28.5,8.4,3),(21.9,54,3),(20,60.8,1),(14.6,67.6,2),(10.8,72.2,1),(10.2,74.4,3),(10.2,75.3,1),(12.6,76,1),(10.2,76.7,1),(10.2,78.3,3)]
def model():
 g=Vessel(PROF,rim=78.3,n=24)
 with part('bottle'):g.skin('wall','hdpe',1.6)
 ribbed('cap',11.6,78,91,60,.7)
 g.wrap('label','soap',LAB-74,LAB+74,11,50,off=.15,dens=2.6)
LAB=90
