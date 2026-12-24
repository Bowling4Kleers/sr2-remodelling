"""High voltage sign: enamelled triangle and text panel on spacers in front of a rusty plate. Millimetres, front toward -y, wall at y 4.4, lower edge at z 0. Outlines are read from the old model and its picture."""
def loop(P,r,m):return np.asarray(rounded(P,[r]*len(P),m),float)
SCREWS=[(-274,258),(274,258),(0,624),(-272,43),(272,43),(-272,203),(272,203)]
def at(x,y,z):return Fr((x,y,z),(1,0,0),(0,0,1)) # third direction points forward
def model():
 m=(4,3,1,1)[lod]
 with part('backing'):plate('p','rust',loop([(-334,0),(334,0),(334,232),(16,667),(-16,667),(-334,232)],5 if lod<1 else .5,3 if lod<1 else 1) if lod<2 else square([(-334,0),(334,0),(334,232),(16,667),(-16,667),(-334,232)]),8.8,at(0,4.4,0),b=.9,dens=.62)
 T=loop([(-319,236),(319,236),(0,661)],22,m)
 with part('triangle'):plate('t','enamel',T,2.4,at(0,-14.6,0),b=.8,dens=1.25,under='steel',tol=(1,1,.02,.02)[lod])
 Q=loop([(-293,22),(293,22),(293,224),(-293,224)],14,m)
 with part('panel'):plate('q','enamel',Q,2.4,at(0,-14.6,0),b=.8,dens=1.25,under='steel',tol=(1,1,.02,.02)[lod])
 for i,(x,z) in enumerate(SCREWS):
  with part(f'spacer{i}',3,share='spacer'):turn('s','steel',[(9 if lod<3 else 4.5,-1.),(9 if lod<3 else 4.5,11.)],at(x,-4.4,z),12,tol=1.6)
  with part(f'screw{i}',0,share='screw'):turn('s','steel',[(7.6,-.5),(7.2,1.6),(3.6,4.7),(0,5.2)] if lod<2 else [(7.6,-.5),(0,5.2)],at(x,-17.,z),16,tol=.6,dens=1.6)
 for i,(x,z) in enumerate(((-313.5,26),(313.5,26),(-313.5,205),(313.5,205))):bolt(f'bolt{i}',at(x,-4.4,z).at(0,0,0,(8,31,17,49)[i]),af=16.,h=6.5,washer=lod<2,kind='steel',upto=1 if lod<1 else 0)
