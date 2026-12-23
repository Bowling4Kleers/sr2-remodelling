"""Views of the exported printer. scene.py -- MODE LOD LIGHT view...   MODE clay or game, LIGHT soft or rake"""
from pathlib import Path
import bpy,math,sys
from mathutils import Vector
D=Path(__file__).resolve().parent;a=sys.argv[sys.argv.index('--')+1:];MODE,LOD,LIGHT=a[0],int(a[1]),a[2]
# direction the camera sits in, point looked at in mm (desk at 0), width of the view in mm, picture size
VIEWS={
'front':((-.35,-1,.42),(0,10,95),520,1500,1100),'face':((0,-1,.03),(0,0,118),420,1500,900),'rearq':((.5,1,.45),(0,0,95),520,1500,1100),'back':((0,1,.05),(0,0,118),420,1500,900),
'right':((1,-.12,.12),(0,0,115),290,1200,1050),'top':((0,-.25,1),(0,10,100),430,1500,1050),
'panel':((.25,-1,.35),(145,-99,38),74,1300,1000),'lamps':((-.25,-1,.3),(-145,-99,34),74,1300,1000),'tray':((-.2,-1,.5),(30,-90,60),150,1400,900),'lid':((-.15,-1,.9),(0,-45,97),120,1300,900),
'port':((.35,1,.35),(-81,90,24),96,1400,900),'portin':((-.25,1,.5),(-81,95,22),58,1300,900),'inlet':((-.45,1,.35),(-156,88,31),68,1300,950),'switch':((.5,1,.25),(163,90,33),46,1000,1100),
'label':((.1,1,.12),(58,90,43),168,1600,800),'slot':((-.25,-.62,1),(70,38,100),130,1400,1000),'slotb':((.4,1,.75),(80,60,105),150,1400,1000),'corner':((.8,-1,.5),(165,-80,60),110,1300,1000),
'side':((1,-.4,.35),(191,30,60),170,1400,900),'under':((0,-.35,-1),(0,0,2),470,1500,950),'uca':((.3,-.5,-1),(172,-92,1),40,1200,950),'ucb':((.3,.5,-1),(186,88,1),40,1200,950),'caut':((.1,1,.12),(-82,88,67),100,1400,500),'low':((-.7,-1,.12),(-170,-88,14),50,1200,950),'lowb':((.8,.8,.12),(185,85,14),50,1200,950),'wells':((.35,.6,1),(136,40,104),70,1300,950),'rearlow':((-.1,1,.18),(-35,90,28),200,1700,650),'finger':((.2,1,.3),(2,90,22),90,1400,800),'screw':((.25,1,.25),(38.5,88,8.2),14,1000,900),'guideb':((-.5,-.9,.6),(-112,40,112),120,1100,1000),'support':((.35,1,.35),(0,100,150),260,1200,1100),'vent':((1,.25,.2),(191,56,72),62,1200,1000),'papertop':((-.5,-1,.35),(-60,95,225),150,1400,900)}
sc=None
def load():
 global sc
 bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=16 if MODE=='clay' else 48;sc.cycles.max_bounces=5;sc.cycles.transparent_max_bounces=24
 p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX';p.get_devices()
 for d in p.devices:d.use=d.type=='OPTIX'
 sc.cycles.device='GPU';sc.cycles.use_denoising=True;sc.cycles.seed=310;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
 w=bpy.data.worlds.new('Studio');sc.world=w;w.color=(.135,.143,.161);sc.render.image_settings.file_format='PNG'
 bpy.ops.import_scene.gltf(filepath=str(D/('proof' if MODE=='clay' else 'game')/f'Printer_LOD{LOD}.glb'))
 for mt in bpy.data.materials:   # one-sided like the game: an inside-out face disappears
  if mt.use_nodes:
   t=mt.node_tree;o_=next((x for x in t.nodes if x.type=='OUTPUT_MATERIAL'),None)
   if o_ and o_.inputs[0].links:
    sh=o_.inputs[0].links[0].from_socket;mx=t.nodes.new('ShaderNodeMixShader');g_=t.nodes.new('ShaderNodeNewGeometry');tr=t.nodes.new('ShaderNodeBsdfTransparent');t.links.new(g_.outputs['Backfacing'],mx.inputs[0]);t.links.new(sh,mx.inputs[1]);t.links.new(tr.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],o_.inputs[0])
 bpy.ops.mesh.primitive_plane_add(size=6,location=(0,0,-.12105));fl=bpy.data.materials.new('Desk');fl.use_nodes=True;b=fl.node_tree.nodes['Principled BSDF'];b.inputs[0].default_value=(.16,.155,.145,1);b.inputs['Roughness'].default_value=.6;o=bpy.context.object;o.data.materials.append(fl);o.name='Desk'
 cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO';cam.data.clip_start=.0005
def lamp(kind,loc,to,size,e,col=(1,1,1)):
 l=bpy.data.lights.new('L','AREA');l.size=size;l.energy=e;l.color=col;o=bpy.data.objects.new('L',l);sc.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
def shoot(n):
 for o in list(sc.objects):
  if o.type=='LIGHT':bpy.data.objects.remove(o,do_unlink=True)
 d,t,w,x,y=VIEWS[n];d=Vector(d).normalized();t=Vector(t)*.001-Vector((0,0,.12102));sc.objects['Desk'].hide_render=n in('under','uca','ucb')
 cam=sc.camera;cam.location=t+d*1.6;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=w*.001;sc.render.resolution_x=x;sc.render.resolution_y=y
 r=cam.rotation_euler.to_matrix();R_,U_=r@Vector((1,0,0)),r@Vector((0,1,0))
 if LIGHT=='soft':lamp(0,t+(d*.9-R_*.9+U_*1.2),t,1.1,26,(1,.97,.92));lamp(0,t+(d*.8+R_*1.3+U_*.2),t,1.2,9,(.88,.94,1));lamp(0,t+(-d*.4+U_*1.3+R_*.5),t,.8,12)
 else:lamp(0,t+(d*.22-R_*1.5+U_*.5),t,.25,30,(1,.96,.9));lamp(0,t+(d*1.2+R_*.6+U_*.5),t,1.4,5)
 sc.render.filepath=str(D/'proof'/f'{n}_{MODE}{LOD}_{LIGHT}.png');bpy.ops.render.render(write_still=True)
load()
for n in a[3:]:shoot(n)
