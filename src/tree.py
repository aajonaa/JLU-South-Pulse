"""Animated profile of the same elm datablock instanced along the path."""
from pathlib import Path
from math import sin,cos,pi,radians
import bpy,sys,os,time
from mathutils import Vector
def build(mode='tree'):
 base=Path.cwd()
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene;s.name='白榆 · 树木实例'
 nm='苗木 · 白榆 01'
 with bpy.data.libraries.load(str(base/'scenes/summer.blend'),link=False)as (data,load):
  assert nm in data.objects
  load.objects=[nm]
 elm=load.objects[0];s.collection.objects.link(elm)
 elm.location=(0,0,.1231)
 elm.hide_viewport=elm.hide_render=False
 elm.visible_camera=True;elm.hide_set(False)
 elm.rotation_euler=(0,0,-.7)
 for i in [520,534,552,578,596,612,625]:
  v=(i-534)/78
  elm.rotation_euler[2]=radians(-42+135*v)
  elm.keyframe_insert(data_path='rotation_euler',frame=i)
 # Curved dimensional mark, short calibration ticks at the cardinal points.
 m=bpy.data.materials.new('暖金 · 树冠范围');m.use_nodes=True
 n=m.node_tree;n.nodes.clear()
 p=n.nodes.new('ShaderNodeEmission');p.inputs[0].default_value=(1.,.533,.157,1.)
 p.inputs[1].default_value=3.15
 o=n.nodes.new('ShaderNodeOutputMaterial');o.location.x=274
 n.links.new(p.outputs[0],o.inputs[0])
 m.cycles.emission_sampling='NONE'
 def curve(segments,name,r):
  data=bpy.data.curves.new(name,'CURVE');data.dimensions='3D';data.bevel_depth=r;data.bevel_resolution=2
  for seg in segments:
   e=data.splines.new('POLY')
   e.points.add(len(seg)-1)
   for v,pos in zip(e.points,seg):v.co=(*pos,1.)
  obj=bpy.data.objects.new(name,data);data.materials.append(m);s.collection.objects.link(obj)
  obj.visible_shadow=obj.visible_diffuse=obj.visible_glossy=False
  return obj
 def polar(t,r):return (cos(t)*r,sin(t)*r,.014)
 curve([[polar(j*pi/128,4.345)for j in range(257)]],'树冠直径标示',.0257)
 curve([[polar(i*pi/24,4.596),polar(i*pi/24,5.049 if i%6==0 else 4.801)]for i in range(48)],'分度',.031)
 curve([[polar(j*pi/128,1.398)for j in range(257)]],'树干基部',.0189)
 d=bpy.data.cameras.new('转台');c=bpy.data.objects.new('转台',d);s.collection.objects.link(c)
 d.type='ORTHO';d.ortho_scale=15.94;c.location=(3.75,-45.,13.38)
 c.rotation_euler=(Vector((0,0,6.47))-c.location).to_track_quat('-Z','Y').to_euler();s.camera=c
 s.world=bpy.data.worlds.new('柔光');s.world.use_nodes=True
 w=s.world.node_tree.nodes['Background'];w.inputs['Color'].default_value=(.412,.507,.664,1);w.inputs['Strength'].default_value=1.12
 for name,pos,col,en,angle in [('从左上方投射的主光',(-.62,-.85,1.),(1.,.928,.756),7.275,.135),('暖色轮廓光',(.7,.632,.281),(1,.703,.247),11.6,.059),('漫射补光',(-1.2,.24,.147),(.686,.808,1.),2.17,.433)]:
  d=bpy.data.lights.new(name,'SUN');li=bpy.data.objects.new(name,d);s.collection.objects.link(li);li.location=Vector(pos)*10
  li.rotation_euler=Vector(pos).to_track_quat('Z','Y').to_euler();d.color=col;d.energy=en;d.angle=angle
 s.frame_start=534;s.frame_end=612;s.render.fps=24
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.32
 s.render.engine='CYCLES';r=s.render;c=s.cycles
 c.device='CPU';c.use_denoising=True;c.denoising_use_gpu=False;c.use_adaptive_sampling=False
 c.samples=14;c.max_bounces=2;c.diffuse_bounces=1;c.use_animated_seed=False
 r.use_persistent_data=True;r.threads_mode='FIXED';r.threads=5
 r.film_transparent=True
 r.resolution_x=648;r.resolution_y=864;r.resolution_percentage=100
 r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA';r.image_settings.compression=15
 s.frame_set(534)
 return s
if __name__=='__main__':
 s=build()
 dst=Path.cwd()/'out/specimen';dst.mkdir(exist_ok=True)
 f=list(map(int,sys.argv[1:]))or range(s.frame_start,s.frame_end+1)
 for i in f:
  file=dst/f'f{i:04d}.png'
  if file.exists():continue
  s.frame_set(i)
  s.render.filepath=str(file)
  bpy.ops.render.render(write_still=True)
  print('PLANT',i,flush=True)
