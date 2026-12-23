"""Raised marks must stand clear of what they sit on, over their whole outline. Blender: -b --python marks_check.py"""
import bpy,json,sys
from pathlib import Path
from mathutils import Vector as V
from math import *
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D));import form as q
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(D/'game/Monitor_LOD0.glb'))
S=.00146;a=radians(5);bad=0
src=(D/'monitor.py').read_text(encoding='utf8').splitlines();k=next(i for i,l in enumerate(src) if l.startswith('def world'))
exec(next(l for l in src if l.startswith('TILT=')));exec('\n'.join(src[k:k+4] if 'return' not in src[k+2] else src[k:k+3]));model_world=world
def world(x,y,z):return V(model_world((x,y,z)))*S
n=(world(0,0,0)-world(0,-1,0)).normalized();dg=bpy.context.evaluated_depsgraph_get()
def hit(x,z):
 ok,p,nn,i,o,m=bpy.context.scene.ray_cast(dg,world(x,-90,z),n)
 return (p-world(x,-90,z)).length/S-90
import mathutils.geometry as mg
ALL=[l for m in json.loads((D/'art/outline.json').read_text()) for l in [m['outer']]+m['holes']]
def near(p):
 e=9.
 for l in ALL:
  for (a_,b_),(c_,d_) in zip(l,l[1:]+l[:1]):
   vx,vz=c_-a_,d_-b_;t=max(0,min(1,((p[0]-a_)*vx+(p[1]-b_)*vz)/((vx*vx+vz*vz) or 1)));e=min(e,hypot(p[0]-a_-t*vx,p[1]-b_-t*vz))
 return e
for m in json.loads((D/'art/outline.json').read_text()):
 P=m['outer'];N=len(P);rise=[]
 for i in range(0,N,max(1,N//24)):
  (x0,z0),(x,z),(x1,z1)=P[i-1],P[i],P[(i+1)%N];ux,uz=x1-x0,z1-z0;L=hypot(ux,uz) or 1;nx,nz=uz/L,-ux/L
  if near((x+nx*.24,z+nz*.24))<.2:continue # an inside corner: the test point lands on the next stroke
  inside=hit(x-nx*.07,z-nz*.07);outside=hit(x+nx*.24,z+nz*.24);rise.append(outside-inside)
 if len(rise)<4:print(m['name'],'too few test points');bad+=1;continue
 low=min(rise);
 if low<.15:bad+=1
 print(f"{m['name']:12s} rise {low:.2f} to {max(rise):.2f} mm",'SUNK' if low<.15 else 'clear')
print('MARKS',bad,'sunk')
