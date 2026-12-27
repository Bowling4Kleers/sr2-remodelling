"The concrete frame as one body: poured section with rounded edges, then every break cut out of it."
from brk import *
from cast import *
C=Cast((-812,-64,-4),(812,64,2380),2.5)
Q=[(-X1,0),(-X0,0),(-X0,Z_IN),(X0,Z_IN),(X0,0),(X1,0),(X1,ZT),(-X1,ZT)]
C.add(prism(Q,Fr3((0,0,0),(1,0,0),(0,0,1)),-59.5,59.5,5.),0)
for b in B:C.cut(b.tool(),0)
save('concrete',C,n=(7000,2600,900,220),tol=(.8,2.2,5.,11.),small=40.)
divide('concrete',[((0,0,1),2238.),((1,0,0),0.),((0,0,1),1119.)]);rehome("concrete")
