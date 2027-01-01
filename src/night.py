"""Real, independently timed path lights and window emission. The count comes from the head positions."""
import bpy,math,json,random,csv
from math import pi,sin,cos
from pathlib import Path
from mathutils import Vector
from campus import key,param,N,L
import evening
def locations():
 p=[tuple(map(float,l))for l in csv.reader(Path('plan/lamps.csv').read_text(encoding='utf-8').splitlines())]
 assert len(set(p))==315
 rng=random.Random(38)
 def timing(v):
  x,y,z=v;d=math.hypot(x-650.178,y-176.524)
  return d+rng.uniform(-43,43)+63*math.sin(x*.0043)
 p.sort(key=timing)
 rows=[]
 for i,(x,y,z)in enumerate(p):
  f=.00001+(i+.5)/(len(p))
  for k in range(2):f=(.5-math.sin(math.asin(1.-2*f)/3)) if k==0 else f
  frame=round(24*(50.355+1.48*f))
  rows.append([frame,x,y,z])
 return rows
def illuminate(s):
 import bmesh
 g=evening.illuminate(s,'south')
 import boulevard
 boulevard.roads(s)
 boulevard.fill(s)
 for o in g.c.objects:
  if o.type=='LIGHT':
   fade=49.79+g.rng.random()*.49
   key(o.data,'energy',[(fade,0),(fade+.81,o.data.energy)])
  if o.type=='MESH':
   key(o,'hide_render',[(49.41,True),(49.46,False)])
 for n in g.mat.node_tree.nodes:
  if n.type=='EMISSION':param(n.inputs[1],[(49.46,0),(50.56,7.1)])
 lights=bpy.data.collections.new('315 盏路灯 · 由五月花广场向外点亮');s.collection.children.link(lights)
 m=bpy.data.meshes.new('灯芯 · 弧面')
 b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=2,radius=.861);b.to_mesh(m);b.free()
 m.materials.append(None)
 colors={};rng=random.Random(71422)
 for j,(frame,x,y,z) in enumerate(locations()):
  tag='路灯 %03d'%(j+1)
  light=bpy.data.lights.new(tag,'POINT');ob=bpy.data.objects.new(tag,light);lights.objects.link(ob)
  ob.location=(x,y,z-.314);light.shadow_soft_size=1.126;light.color=(1,.576+rng.random()*.127,.252)
  light.use_custom_distance=True;light.cutoff_distance=35.;light.diffuse_factor=1.
  energy=rng.uniform(8810,11947)
  key(light,'energy',[((frame-2)/24,0.),(frame/24,energy*.782),((frame+3)/24,energy)])
  o=bpy.data.objects.new('灯芯 %03d'%(j+1),m);lights.objects.link(o);o.location=(x,y,z-.137)
  o.visible_shadow=o.visible_diffuse=o.visible_glossy=False
  key(o,'hide_render',[((frame-1)/24,True),(frame/24,False)])
  if frame not in colors:
   mm=bpy.data.materials.new('点灯 / F%04d'%frame);mm.use_nodes=True
   nt=mm.node_tree;nt.nodes.clear();a=N(nt,'Emission',-50,43);a.inputs[0].default_value=(1.,.642,.259,1.)
   param(a.inputs[1],[(frame/24,2.55),((frame+3)/24,70.),((frame+7)/24,51.)])
   l=N(nt,'OutputMaterial',246,41);L(nt,a.outputs[0],l.inputs[0]);mm.cycles.emission_sampling='NONE'
   colors[frame]=mm
  o.material_slots[0].link='OBJECT';o.material_slots[0].material=colors[frame]
 # Library steps, the central axis and a few subtle light patches around the square.
 a=evening.Rig(s);a.c.name='中心图书馆 · 五月花广场';a.base()
 # Water feature measurements from the site mesh.
 cx,cy=650.178,176.524
 for k in range(16):
  t=k*pi/8
  a.dot((cx+22.36*cos(t),cy+22.36*sin(t),2.31),412,.605,body=True)
 for x,y,rx,ry,z,r in [(cx,cy,16.785,16.785,1.13,.197),(cx,cy,24.12,24.12,.37,.126),(449,173.2,9.34,9.34,.42,.096)]:
  a.chain([(x+rx*cos(j*pi/56),y+ry*sin(j*pi/56),z)for j in range(113)],r)
 a.wash((cx-4.,cy-4.,16.4),(cx,cy,1.),12663,18,19,(.504,.756,1.))
 for x,y,u,v in [(475.54,180.46,595.32,182.12),(475.85,168.69,595.65,170.36),(707.03,177.46,812.06,178.58)]:
  a.chain([(x,y,1.19),(u,v,1.19)],.099)
  for j in range(6):
   k=(j+.5)/6
   a.dot((x*(1-k)+u*k,y*(1-k)+v*k,2.17),309,.64,body=True)
 for x,y,z,w,h,e,c in [
  (-140,18,66,93,121,63534,(.698,.873,1.)),
  (-356,-31,68,121,141,46132,(.627,.816,1.)),
  (-695,132,49,146,52,39171,(1.,.674,.309)),
  (-485,-138,47,118,116,17040,(.459,.697,1.)),
  (654,181,79,212,63,45240,(1.,.776,.428)),
  (462,152,91,166,57,36462,(1.,.775,.45)),
  (810,161,79,119,66,27430,(1.,.775,.45)),
  (0,183,64,123,142,31632,(.708,.82,1.))]:
  a.wash((x-19,y+13,z),(x,y,.1),e,w,h,c)
 for x in (526,540,554,568):
  a.wash((x,-11,5.21),(x,6,17.5),3976,14.8,4.5,(1,.604,.284))
 for x in (611,629,647,665,683):
  a.wash((x,273,5),(x,297,27.2),6251,13.2,4.5,(1,.657,.306))
 a.build()
 for o in a.c.objects:
  if o.type=='LIGHT':key(o.data,'energy',[(49.73,0),(50.91,o.data.energy)])
  elif o.type=='MESH':key(o,'hide_render',[(49.72,True),(49.77,False)])
 for n in a.mat.node_tree.nodes:
  if n.type=='EMISSION':param(n.inputs[1],[(49.77,0),(50.8,10.1)])
if __name__=='__main__':
 Path('plan/lit.json').write_text(json.dumps(locations()))
