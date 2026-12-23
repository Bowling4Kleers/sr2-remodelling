"""Render views of the exported levels: blender -b --python scene.py -- wear|clay|clean LEVEL soft|rake views..."""
from pathlib import Path
import bpy,sys
from mathutils import Vector
D=Path(__file__).resolve().parent;out=D/'proof'
# direction, point of interest, field width in metres, image size
views={
 'front':((-.35,-1,.75),(0,0,.02),.52,1400,800),
 'top':((0,-.12,1),(0,0,.02),.49,1500,650),
 'rear':((.5,1,.6),(0,0,.02),.54,1400,800),
 'under':((0,.02,-1),(0,0,.01),.49,1500,650),
 'keys':((-.25,-1,1.0),(-.10,-.02,.03),.17,1400,900),
 'wells':((-.6,-1,.55),(-.19,.03,.03),.12,1300,900),
 'lip':((-.5,-1,.35),(-.20,-.075,.015),.09,1300,800),
 'side':((-1,-.12,.12),(0,0,.018),.20,1400,460),
 'lamps':((.1,-1,1.1),(.176,.052,.036),.09,1300,700),
 'logo':((-.1,-1,1.1),(-.185,.074,.034),.075,1300,600),
 'space':((.1,-1,.9),(-.03,-.055,.02),.17,1400,800),
 'numpad':((.3,-1,.9),(.178,-.01,.03),.12,1200,1000),
 'capsl':((-.3,-1,.9),(-.195,-.02,.03),.06,1200,800),
 'label':((0,.02,-1),(0,-.025,0),.115,1200,1000),
 'leg':((-.35,-.5,-1),(.19,.045,0),.10,1200,900),
 'channel':((.2,-.35,-1),(0,.06,0),.12,1300,800),
 'grip':((-.2,-.5,-1),(.165,-.062,0),.12,1300,700),
 'screw':((-.12,-.3,-1),(.071,-.076,0),.022,1100,800),
 'edge':((-.2,-1,.25),(-.06,-.083,.010),.03,1300,800),
 'exit':((.3,1,.12),(0,.0855,.012),.05,1200,700),
}
def load(mode,l):
 bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=16 if mode=='clay' else 56;sc.cycles.max_bounces=5
 p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
 for d in p.devices:d.use=d.type=='OPTIX'
 sc.cycles.device='GPU';sc.cycles.use_denoising=True;sc.cycles.seed=310;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
 sc.world=bpy.data.worlds.new('Studio');sc.world.color=(.135,.143,.161);sc.render.image_settings.file_format='PNG'
 f={'clay':D/'proof','clean':D/'Clean/game','wear':D/'game'}[mode]/f'Keyboard_LOD{l}.glb';bpy.ops.import_scene.gltf(filepath=str(f))
 if mode=='wear' and not l and 'save' in args:bpy.context.preferences.filepaths.save_version=0;bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(D/'Keyboard.blend'),compress=True)
 bpy.ops.mesh.primitive_plane_add(size=100,location=(0,0,-.00001));g=bpy.data.materials.new('Desk');g.use_nodes=True;b=g.node_tree.nodes['Principled BSDF'];b.inputs[0].default_value=(.10,.095,.088,1);b.inputs['Roughness'].default_value=.6;bpy.context.object.data.materials.append(g)
 cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO';cam.data.clip_start=.0002;return sc
def expose(sc,name,mode,l,light):
 for o in list(sc.objects):
  if o.type=='LIGHT':bpy.data.objects.remove(o,do_unlink=True)
 a,t,w,x,y=views[name];p=Vector(t);a=Vector(a).normalized();cam=sc.camera;cam.location=p+a*1.2;cam.data.ortho_scale=w;cam.rotation_euler=(-a).to_track_quat('-Z','Y').to_euler();sc.render.resolution_x=x;sc.render.resolution_y=y
 bpy.data.objects['Plane'].hide_render=a.z<0;z=-1 if a.z<0 else 1
 def lamp(v,e,s,s2,c):
  d=bpy.data.lights.new('L','AREA');d.energy=e*.36;d.shape='RECTANGLE';d.size=s;d.size_y=s2;d.color=c;o=bpy.data.objects.new('L',d);sc.collection.objects.link(o);o.location=p+Vector(v).normalized()*1.;o.rotation_euler=(p-o.location).to_track_quat('-Z','Y').to_euler()
 s=1 if a.y<0 else -1
 if name=='under':s=-1
 if light=='soft':lamp((-.6,s*.5,1.1*z),40,.9,.9,(1,.94,.85));lamp((1.1,-s*.5,.55*z),14,.7,.9,(.82,.91,1));lamp((.3,-s,1.*z),13,.6,.7,(1,.98,.94))
 else:lamp((-.9,s*.55,.24*z),30,.10,.5,(1,.96,.9));lamp((.7,-s*.9,.8*z),7,.7,.7,(.82,.9,1))
 sc.render.resolution_percentage=(100,66,42,24)[l] if 'small' in args else 100
 sc.render.filepath=str(out/f'{name}_{light}_{mode}{l}.png');bpy.ops.render.render(write_still=True)
args=sys.argv[sys.argv.index('--')+1:]
mode=next(a for a in args if a in('wear','clay','clean'))
for l in [int(s) for s in args if s.isdigit()]:
 sc=load(mode,l)
 for v in [a for a in args if a in views]:
  for light in [a for a in args if a in('soft','rake')]:expose(sc,v,mode,l,light)
