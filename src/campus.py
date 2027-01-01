"""Cinematic 24 fps edition: JLU Qianwei South. No internet or external scripting required in saved scenes."""
import os, math, json, sys, random
import bpy
from pathlib import Path
from mathutils import Vector,Quaternion,Euler
from math import radians as rad, pi, sin, cos
from evening import node as N,link as L,tint as M,combine as F
BASE=Path.cwd()
def key(x,k,at):
 for n,v in at:
  setattr(x,k,v)
  x.keyframe_insert(data_path=k,frame=round(n*24))
def param(x,at):key(x,'default_value',at)
def pose(s,data,name,collection,step=1):
 c=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,c);collection.objects.link(o)
 c.lens_unit='MILLIMETERS';c.sensor_width=36;c.sensor_fit='HORIZONTAL';c.clip_start=.125;c.clip_end=45000
 c.dof.use_dof=False;o.rotation_mode='QUATERNION'
 prev=None
 for ii,(i,x,y,z,h,d,f,b) in enumerate(data):
  if ii and ii%step and ii!=len(data)-1:continue
  q=Quaternion((0,0,1),-rad(h))@Quaternion((1,0,0),rad(90-d))@Quaternion((0,0,1),-rad(b))
  if prev and prev.dot(q)<0:q.negate()
  o.location=(x,y,z);o.rotation_quaternion=q;c.lens=f
  prev=q
  for k in ['location','rotation_quaternion']:o.keyframe_insert(data_path=k,frame=i)
  c.keyframe_insert(data_path='lens',frame=i)
 for obj in [o,c]:
  for fc in obj.animation_data.action.fcurves:
   for k in fc.keyframe_points:k.interpolation='LINEAR'
 return o
cams={}
def cameras(s,mode):
 global cams
 s.timeline_markers.clear()
 track=json.loads((BASE/'plan/track.json').read_text(encoding='utf-8'))
 coll=bpy.data.collections.new('前卫南区 · 飞行摄影');s.collection.children.link(coll)
 for nm,label in [('intro','01 / 吉林大学校名石'),('flight','02 / 鼎新楼至五月花广场'),('pond','04 / 清湖·暮色'),('motto','03 / 校名石背面 · 校训')]:
  cams[nm]=pose(s,track[nm],label,coll)
 import motto
 motto.focus(cams['motto'])
 s.camera=cams['intro']
 for i,nm in [(0,'intro'),(216,'flight'),(1275,'motto'),(1330,'flight')]:
  mark=s.timeline_markers.new(cams[nm].name,frame=i);mark.camera=cams[nm]
 s.frame_start=0;s.frame_end=1391;s.render.fps=24;s.render.fps_base=1.
def select(s,mode,i):
 name='motto'if mode.startswith('finale') else 'pond'if mode.startswith('pond') or (mode.startswith('see') and i==1300) else 'intro'if i<100 else 'flight'
 s.camera=cams[name]
 s.render.use_motion_blur='still' not in mode
def vm(t,op,a,b,x,y):
 m=N(t,'VectorMath',x,y);m.operation=op;L(t,a,m.inputs[0]);L(t,b,m.inputs[1]);return m.outputs[0]
def world(s,mode):
 t=s.world.node_tree;t.nodes.clear();w=s.world
 path=N(t,'LightPath',-120,-580);cam=path.outputs["Is Camera Ray"]
 co=N(t,'TexCoord',-1490,200).outputs['Generated']
 def hdr(name,turn,cap,bal,y):
  m=N(t,'Mapping',-1230,y);L(t,co,m.inputs[0]);m.inputs['Rotation'].default_value=(0,0,rad(turn))
  n=N(t,'TexEnvironment',-934,y)
  n.image=bpy.data.images.load(str(next((BASE/'scenes').glob(name+'*.hdr'))),check_existing=True)
  L(t,m.outputs[0],n.inputs[0])
  return vm(t,'MULTIPLY',vm(t,'MINIMUM',n.outputs[0],(cap,)*3,-628,y),bal,-404,y)
 day=hdr('kloofendal_48d',42,14,(.938,1.,1.096),630)
 late=hdr('kloppenheim_06',128.6,20,(.508,.415,.364),171)
 blue=hdr('qwantani_dusk_2',128.6,10,(.032,.049,.086),-264)
 a=N(t,'Value',-263,896);a.label='日落';param(a.outputs[0],[(37,0),(40,.05),(44,.33),(47.85,.958),(49.26,1.)])
 b=N(t,'Value',-63,767);b.label='暮色';param(b.outputs[0],[(48.72,0),(49.96,.109),(50.77,.426),(51.67,.741),(52.57,.964),(53.22,1)])
 col=M(t,a.outputs[0],day,late,-4,544)
 col=M(t,b.outputs[0],col,blue,199,329)
 lim=vm(t,'MINIMUM',col,(1.83,2.1,2.63),400,305)
 strength=N(t,'Value',408,-443)
 param(strength.outputs[0],[(37,1.07),(44,.939),(47.27,.89),(49.5,.714),(50.2,.696),(51.7,.953),(53.2,1.22)])
 cn=N(t,'MixRGB',692,451);cn.blend_type='MULTIPLY';L(t,lim,cn.inputs[1]);cn.inputs[0].default_value=1;L(t,strength.outputs[0],cn.inputs[2])
 beauty=vm(t,'MULTIPLY',col,(1.944,2.018,2.116),699,123)
 from horizon import sky,atmosphere
 palette=atmosphere(s)
 if 'day'not in mode:
  from boulevard import horizon
  horizon(s,palette)
 beauty=sky(t,co,beauty,palette)
 env=M(t,cam,cn.outputs[0],beauty,920,314)
 bg=N(t,'Background',1122,319);L(t,env,bg.inputs[0])
 out=N(t,'OutputWorld',1351,319);L(t,bg.outputs[0],out.inputs[0])
 lamp=next(i for i in s.objects if i.type=='LIGHT' and i.data.type=='SUN')
 def direction(yaw,el):
  h,a=rad(yaw),rad(el)
  return (Vector((sin(h)*cos(a),cos(h)*cos(a),sin(a)))).to_track_quat('Z','Y')
 lamp.rotation_mode='QUATERNION'
 key(lamp,'rotation_quaternion',[(t,direction(y,e))for t,y,e in [(37,166,48),(40.4,184,40),(44.3,212,26),(47,243,14),(48.87,255,6.64),(50.85,263,4.48),(52.2,268,1.47),(53.3,273,-3.1)]])
 key(lamp.data,'energy',[(37,5.66),(43,5.01),(46.9,4.68),(48.62,4.01),(49.94,3.24),(51.27,2.02),(52.29,.718),(53.1,0.)])
 key(lamp.data,'color',[(37,(1,.956,.881)),(43,(1,.807,.614)),(46.88,(1,.633,.358)),(48.9,(1,.426,.142)),(50.4,(1,.29,.086))])
 key(lamp.data,'angle',[(37,.033),(45,.022),(49,.016),(50.5,.044)])
 key(s.view_settings,'exposure',[(0,-.041),(15.88,-.025),(16.73,.116),(17.16,.239),(17.59,.012),(18.18,-.041),(37,-.041),(44,.038),(48.4,.169),(49.6,.063),(50.56,.129),(51.25,.164),(52.3,.203),(53.5,.412),(55.65,.371),(57.3,.286)])
def init(mode):
 bpy.ops.wm.open_mainfile(filepath=str(BASE/'scenes/summer.blend'),load_ui=False,use_scripts=False)
 s=bpy.context.scene;s.name='前卫南区 · 从校名石出发'
 s.animation_data_clear();s.world.animation_data_clear()
 s.render.use_sequencer=False;s.render.use_motion_blur=True;s.render.motion_blur_shutter=.3542
 s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=100
 s.cycles.use_denoising=True;s.cycles.use_animated_seed=False
 s.cycles.samples=48;s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=2;s.cycles.transparent_max_bounces=3
 cameras(s,mode)
 return s
def water():
 m=bpy.data.materials['W1C6D74'];n=m.node_tree.nodes
 p=n.get('Principled BSDF');p.inputs['Roughness'].default_value=.086;p.inputs['Metallic'].default_value=.175
 n.get('Bump').inputs['Strength'].default_value=.241;n.get('Bump').inputs['Distance'].default_value=.21
 c=n.get('Mix (Legacy)');c.inputs[1].default_value=(.007,.041,.064,1);c.inputs[2].default_value=(.017,.092,.108,1)
 shift=n.get('Vector Math').inputs[1]
 param(shift,[(0,(-.47,1.12,0)),(58,(11.13,2.18,0))])
def build(mode):
 s=init(mode)
 water()
 if mode.startswith(('lake','flight','shore','pond','edit','swan','see','evening')):
  import swans
  swans.add(s)
  key(s.render,'motion_blur_shutter',[(33.3,.3542),(35.45,.292),(36.38,.194),(36.83,.122),(37.124,.114),(37.24,.207),(37.5,.3542),(39.61,.3542),(42.9,.3167),(44.84,.239),(45.75,.203),(46.54,.275),(46.952,.223),(47.48,.163),(47.81,.213),(48.77,.351),(49.86,.3542)])
 if mode.startswith(('finish','edit','rock','finale')):
  import finishes
  finishes.stone()
  finishes.garden(s)
  finishes.wall(s)
  if mode.startswith(('finishmacro','edit','finale')):
   import florist
   florist.install(s)
 if 'day'not in mode:
  import night
  night.illuminate(s)
 if mode.startswith(('edit','finale')):
  import motto
  motto.install(s)
 if mode.startswith(('assembly','edit')):
  import erect
  erect.build(s,mode)
 if mode.startswith(('shore','edit')):
  import shore
  shore.add(s)
 world(s,mode)
 s.frame_set(0)
 return s
if __name__=='__main__':
 s=build('flight');print('set',s.name,len(s.objects),flush=True)
