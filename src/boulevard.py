"""Distant roads, window bays on curtain-wall towers and soft blue fill over the campus."""
import bpy
import numpy as np
from campus import key,param,N,L,F,M,vm
from mathutils import Vector
def office(t,v,rand):
 # The glass shell on these two linked medical towers is a single solid.
 # Partition it by storey and office to stop a whole facade switching on at once.
 f=vm(t,'MULTIPLY',v.outputs['Position'],(.202,.218,.245),-2481,-2250)
 fl=N(t,'VectorMath',-2301,-2294);fl.operation='FLOOR'
 L(t,f,fl.inputs[0])
 n=N(t,'TexWhiteNoise',-2086,-2332);n.noise_dimensions='3D'
 L(t,fl.outputs[0],n.inputs[0])
 k=n.outputs[0]
 lev=N(t,'SeparateXYZ',-2247,-2566);L(t,f,lev.inputs[0])
 iy=F(t,'FRACT',lev.outputs[2],.0,-2077,-2616)
 pane=F(t,'GREATER_THAN',iy,.318,-1862,-2616)
 normal=N(t,'SeparateXYZ',-2240,-2828);L(t,v.outputs['True Normal'],normal.inputs[0])
 z=F(t,'ABSOLUTE',normal.outputs[2],.9,-2043,-2865)
 face=F(t,'LESS_THAN',z,.5,-1829,-2865)
 w=F(t,'MULTIPLY',pane,face,-1631,-2633)
 return F(t,'MULTIPLY',k,w,-1430,-2327)
def ink(m,t,col,power,fade):
 out=next(g for g in t.nodes if g.type=='OUTPUT_MATERIAL')
 old=out.inputs[0].links[0].from_socket
 v=N(t,'Value',-476,-1114);param(v.outputs[0],fade)
 power=F(t,'MULTIPLY',power,v.outputs[0],-250,-971)
 a=N(t,'Emission',163,-819)
 L(t,col,a.inputs[0]);L(t,power,a.inputs[1])
 b=N(t,'AddShader',413,40);L(t,old,b.inputs[0]);L(t,a.outputs[0],b.inputs[1])
 out.location=(671,110);L(t,b.outputs[0],out.inputs[0])
 m.cycles.emission_sampling='NONE'
def roads(s):
 o=bpy.data.objects['长春市 · 城市路网与周边建筑']
 fade=[(49.36,0),(50.34,.116),(51.246,.335),(52.61,.538),(54.7,.587),(57.5,.489)]
 for i,tone,intensity in [(0,(.986,.566,.274,1),.038),(1,(1,.475,.201,1),.113),(2,(1,.635,.295,1),.561),(3,(1,.453,.216,1),.673)]:
  src=o.data.materials[i]
  m=src.copy();m.name='街面 / '+src.name;o.data.materials[i]=m
  t=m.node_tree;g=N(t,'NewGeometry',-1511,-745)
  r=g.outputs['Random Per Island']
  q=N(t,'TexNoise',-1198,-918);q.inputs['Scale'].default_value=.028;q.inputs['Detail'].default_value=1.49
  L(t,g.outputs['Position'],q.inputs[0])
  cold=F(t,'GREATER_THAN',r,.832,-929,-1118)
  color=M(t,cold,tone,(.412,.649,1.,1.),-291,-668)
  k=F(t,'MULTIPLY',r,.426,-918,-1388)
  variation=F(t,'MULTIPLY',q.outputs[0],1.51,-840,-851)
  k=F(t,'ADD',variation,k,-644,-851)
  p=F(t,'MULTIPLY',k,intensity,-457,-851)
  ink(m,t,color,p,fade)
 # Paired lights along actual median and kerb alignments. Shared geometry for the entire city.
 m=o.data
 def values(group,k,n,dt):
  x=np.empty(len(group)*n,dt);group.foreach_get(k,x);return x.reshape(-1,n)
 vert=values(m.vertices,'co',3,'f')
 loop=values(m.loops,'vertex_index',1,'i').ravel()
 starts=values(m.polygons,'loop_start',1,'i').ravel()
 ids=values(m.polygons,'material_index',1,'i').ravel()
 q=vert[loop[starts[ids==1,None]+np.arange(4)]]
 data=[];tones=[];rng=np.random.default_rng(198115)
 # Segment order is inherited from the road strip polygons.
 for a,b,c,d in q:
  long=b-a;cross=d-a
  dist=np.linalg.norm(long)
  width=np.linalg.norm(cross)
  if width<9.87 or dist<33 or min(np.linalg.norm(a),np.linalg.norm(b))>5670:continue
  u=long/dist;v=cross/width
  for k in range(2):
   x=a+(cross+.409*v if k else -.409*v)
   phase=rng.uniform(4.8,43.9)
   for r in np.arange(phase,dist-4.25,rng.uniform(47,62)):
    if rng.uniform()<.17:continue
    p=x+u*r;p[2]=4.831
    du=u*1.165;dv=v*.876
    data.extend([p-du-dv,p+du-dv,p+du+dv,p-du+dv])
    tones.append(1 if rng.random()<.17 else 0)
  if dist<103:continue
  for k in range(2):
   for r in np.arange(rng.uniform(7,116),dist-9.,rng.uniform(96,173)):
    p=a+float(r)*u+cross*(.257 if k else .743)
    p[2]=.581
    du=rng.uniform(1.84,3.23)*u;dv=.73*v
    data.extend([p-du-dv,p+du-dv,p+du+dv,p-du+dv]);tones.append(2 if k else 3)
 if not data:return
 mesh=bpy.data.meshes.new('长春 · 道路与车灯')
 quad=np.arange(len(data)).reshape(-1,4)
 mesh.from_pydata(data,[],quad.tolist())
 for j,(tone,power)in enumerate([((1.,.596,.173,1.),2.93),((.486,.729,1.,1.),1.984),((1.,.131,.035,1.),1.466),((1.,.816,.578,1.),1.915)]):
  m=bpy.data.materials.new('城市光斑 · %02d'%j);m.use_nodes=True
  t=m.node_tree;t.nodes.clear()
  a=N(t,'Emission',-105,47);L(t,tone,a.inputs[0]);param(a.inputs[1],[(t0,power*k)for t0,k in fade])
  o1=N(t,'OutputMaterial',161,0);L(t,a.outputs[0],o1.inputs[0])
  m.cycles.emission_sampling='NONE';mesh.materials.append(m)
 mesh.polygons.foreach_set('material_index',np.array(tones,'i'));mesh.update()
 inst=bpy.data.objects.new('街景 · 城区灯带',mesh);s.collection.objects.link(inst)
 inst.visible_diffuse=inst.visible_glossy=inst.visible_shadow=inst.visible_transmission=False
 key(inst,'hide_render',[(49.426,True),(49.4792,False)])
 print('CITY',len(tones),np.bincount(tones),flush=True)
def fill(s):
 # Broad architectural fill. It falls off over the boundary instead of affecting the skyline.
 for name,pos,dest,z,watts,tone in [('西区',(-638,-474,815),(-452,149,0),972,676000,(.543,.736,1.)),('东区',(248,554,703),(382,0,0),890,589000,(.635,.766,1.))]:
  d=bpy.data.lights.new('蓝调柔光 · '+name,'AREA')
  d.shape='DISK';d.size=z;d.spread=2.045;d.color=tone;d.use_shadow=True
  obj=bpy.data.objects.new(d.name,d);s.collection.objects.link(obj);obj.location=pos
  obj.rotation_euler=(Vector(dest)-obj.location).to_track_quat('-Z','Y').to_euler()
  key(d,'energy',[(49.88,0),(51.45,watts*.286),(52.98,watts*.833),(54.38,watts*.911),(55.89,watts),(57.93,watts)])
def horizon(s,palette):
 # Match the colour of the distant ground and the sky on both sides of the AOV filter.
 m=bpy.data.materials['X555555'];t=m.node_tree
 dst=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL')
 prev=dst.inputs[0].links[0].from_socket
 glow=N(t,'Emission',34,-707);param(glow.inputs[0],palette)
 dist=N(t,'CameraData',-1121,-741)
 layer=N(t,'LightPath',-1224,-1056)
 r=N(t,'MapRange',-895,-701)
 r.interpolation_type='SMOOTHERSTEP';r.clamp=True
 L(t,dist.outputs['View Distance'],r.inputs[0]);r.inputs[1].default_value=12400;r.inputs[2].default_value=16700
 a=N(t,'Value',-829,-1174);param(a.outputs[0],[(34.15,0.),(37.8,1.)])
 k=F(t,'MULTIPLY',layer.outputs['Is Camera Ray'],a.outputs[0],-505,-921)
 k=F(t,'MULTIPLY',k,r.outputs[0],-284,-776)
 out=N(t,'MixShader',477,143);L(t,k,out.inputs[0]);L(t,prev,out.inputs[1]);L(t,glow.outputs[0],out.inputs[2])
 dst.location=762,122;L(t,out.outputs[0],dst.inputs[0]);m.cycles.emission_sampling='NONE'
