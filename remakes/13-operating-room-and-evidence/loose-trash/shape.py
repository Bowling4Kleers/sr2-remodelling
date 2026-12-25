"""Empty long-neck beer bottle of the loose trash, millimetres, z up, foot on 0. Radii and heights are the old model's: body 43 from 15 to 127, shoulder over 36 at 155 to 26 at 170, neck to 17 at 257, lip 19, top 282. New: round everywhere, soft heel and shoulder, dished bottom, crown lip with two rings, open mouth."""
from math import asin
def outline():
 o=[(0,4.5),(34,0)]
 o+=[(34+9*sin(t),9.5-9.5*cos(t)) for t in np.radians((28,58,90))]
 o+=[(43,127),(41.9,138),(39.3,147.5),(36,154.6),(31.8,161.2),(28.5,166.8),(26.2,173),(24.7,181),(17.2,253.6)] # shoulder
 o+=[(18.6,256.4),(19,259),(18.6,265.3),(16.2,267.4),(16.2,271),(17,272.8),(16.8,279),(14,282),(11,280.6),(9.4,226),(0,226)] # crown lip and bore
 return o
def model():
 with part('bottle'):turn('b','glass',outline(),W,start=radians(85.),tol=TOLS[lod])
TOLS=(1.2,.85,1.,.9)
