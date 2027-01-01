"""Epilogue at the reverse of the very same campus marker seen at the beginning."""
import math,bpy
from math import atan2,degrees,hypot
from mathutils import Vector
from campus import key,param,N,L,F,M,vm
from optics import D,ca,sa
def trajectory(t):
 # Keep the four characters either side of the optical centre, even as the camera arcs.
 k=(t-52.92)/2.83;u=-3.621+5.148*k-.359*k*k
 v=-202.176-2.908*k+.14*k*k;z=2.288+.311*k-.044*k*k
 tx=-1.031+.065*k;tz=1.476-.078*k
 gap=v+213.457
 horizontal=hypot(gap,u-tx)
 h=180+degrees(atan2(u-tx,gap)-.592)
 down=degrees(atan2(z-tz,horizontal))
 focal=44.4+3.435*k
 return (*D(u,v,z),h,down,focal,.645-1.4*k)
def focus(c):
 d=c.data;d.dof.use_dof=True;d.dof.aperture_fstop=1.183;d.dof.aperture_blades=9
 target=Vector(D(-1.,-213.446,1.372));d.dof.aperture_ratio=1.
 key(d.dof,'focus_distance',[(t,(target-Vector(trajectory(t)[:3])).length)for t in (52.84,53.47,54.10,54.75,55.18,55.94)])
def install(s):
 collar=bpy.data.collections.new('校训 · 题红与轮廓光');s.collection.children.link(collar)
 def spot(name,source,pt,w,h,energy,col):
  lamp=bpy.data.lights.new(name,'AREA');k=bpy.data.objects.new(name,lamp);collar.objects.link(k)
  k.location=D(*source);d=Vector(D(*pt))-k.location
  k.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
  lamp.spread=2.59;lamp.shape='RECTANGLE';lamp.size=w;lamp.size_y=h;lamp.color=col
  key(lamp,'energy',[(50,0),(52.84,energy*.85),(53.52,energy),(55.84,energy*.769)])
  return k
 spot('题字 · 暖光',(-3.67,-210.29,4.83),(-.53,-213.34,1.17),4.03,1.07,216.,(1.,.752,.459))
 spot('花岗岩 · 天光',(3.94,-210.3,2.76),(.21,-213.78,1.43),4.09,2.82,151.,(.504,.72,1.))
 spot('石顶 · 勾边',(-1.3,-216.99,4.86),(-1.,-213.44,1.29),6.206,1.28,475.,(1.,.706,.387))
 for x in (-3.62,-1.,1.62):
  spot('石阶 · 掠射',(x,-212.42,.541),(x,-213.44,1.14),1.43,.22,8.9,(1.,.557,.233))
 m=bpy.data.materials['Ba81014'];t=m.node_tree
 matched=[]
 for obj in s.objects:
  if not (obj.name.startswith('路灯 ') or obj.name.startswith('灯芯 ')):continue
  dist=(obj.location-Vector(D(-1.,-213.44,1.39))).length
  if obj.type=='MESH' and dist<182.:
   v=.127 if dist<40 else .348
   key(obj,'scale',[(52.69,(1.,)*3),(53.053,(v,)*3),(55.44,(v,)*3),(55.917,(1.,)*3)])
  if obj.type=='LIGHT' and dist<66.:
   matched.append(obj.name)
   energy=next(fc for fc in obj.data.animation_data.action.fcurves if fc.data_path=='energy').evaluate(1258)
   z=energy*.0017 if dist<23 else energy*.329
   key(obj.data,'energy',[(52.5,energy),(52.88,z),(55.56,z),(55.87,energy)])
 assert matched, 'Missing lights behind the motto'
 foreground(s)
 p=t.nodes.get('Principled BSDF')
 p.inputs['Roughness'].default_value=.437;p.inputs['Metallic'].default_value=.127
 g=N(t,'NewGeometry',-2189,-743)
 d=vm(t,'SUBTRACT',g.outputs['Position'],D(-1.,-213.44,1.39),-1979,-898)
 dot=N(t,'VectorMath',-1756,-1060);dot.operation='DOT_PRODUCT';L(t,d,dot.inputs[0]);L(t,(-ca,-sa,-.227),dot.inputs[1])
 progress=N(t,'Value',-1802,-754);progress.label='扫过背面题字'
 param(progress.outputs[0],[(52.84,-5.),(53.214,-2.926),(54.238,2.983),(54.72,5.)])
 dis=F(t,'SUBTRACT',dot.outputs[1],progress.outputs[0],-1470,-831)
 dis=F(t,'ABSOLUTE',dis,.0,-1276,-760)
 glint=F(t,'POWER',.000126,dis,-1012,-732)
 fall=F(t,'POWER',.081,dis,-996,-1008)
 ink=M(t,fall,(.517,.006,.004,1.),(1.,.671,.167,1.),-745,-856)
 gain=F(t,'MULTIPLY',glint,5.114,-732,-538)
 spread=F(t,'MULTIPLY',fall,.823,-768,-1279)
 add=F(t,'ADD',gain,spread,-509,-706)
 red=N(t,'Value',-556,-1155)
 param(red.outputs[0],[(50.4,0),(53.36,.071),(54.51,.057),(55.69,.064)])
 power=F(t,'ADD',add,red.outputs[0],-291,-659)
 L(t,ink,p.inputs['Emission Color']);L(t,power,p.inputs['Emission Strength'])
 m.cycles.emission_sampling='NONE'


def foreground(s):
 import numpy as np
 from scan import mesh
 rng=np.random.default_rng(333)
 inks=['41501d','708d34','536d24','849743','546a2b','2d5027']
 mats=[bpy.data.materials['花草 / '+n]for n in inks]
 count=48320
 x=rng.uniform(-8.35,6.35,count);y=rng.uniform(-211.115,-207.675,count)
 z=rng.uniform(.054,.068,count)
 a=rng.uniform(0,6.283,count)
 r=rng.uniform(.005,.012,count)
 p0=np.column_stack(D(x,y,z))
 p1=np.column_stack(D(x+r*np.cos(a),y+r*np.sin(a),z))
 p2=np.column_stack(D(x+rng.normal(-.017,.012,count),y+rng.normal(0,.016,count),z+rng.uniform(.039,.093,count)))
 verts=np.stack((p0,p1,p2),1).reshape((-1,3))
 b=mesh(s,'校训 · 草尖',verts,np.arange(count*3).reshape(-1,3),rng.integers(0,len(mats),count),mats)
 key(b,'hide_render',[(49.003,True),(49.06,False)])
