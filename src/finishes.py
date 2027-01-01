"""Near-camera stone details and triplanar brick cladding. All coordinates follow the source model."""
from pathlib import Path
import bpy,numpy as np
from campus import key,param,N,L,F,M,vm
base=Path.cwd()
def tile(t,template,name,x,y):
 h=N(t,'TexImage',x,y)
 h.image=bpy.data.images.load(str(base/'scenes'/('brick_'+name+'.jpg')),check_existing=True)
 if name!='Diffuse':h.image.colorspace_settings.name='Non-Color'
 h.projection='BOX';h.interpolation='Linear';h.projection_blend=.0042
 L(t,template.inputs[0].links[0].from_socket,h.inputs[0]);return h.outputs[0]
def wall(s):
 m=bpy.data.materials['D733b33'];t=m.node_tree
 img=t.nodes['Image Texture'];diff=t.nodes['Diffuse BSDF']
 old=diff.inputs[0].links[0].from_socket
 pos=next(n for n in t.nodes if n.type=='NEW_GEOMETRY')
 rough=tile(t,img,'Rough',-1260,-635)
 a=tile(t,img,'Displacement',-1255,-1007)
 norm=tile(t,img,'nor_gl',-1262,-1387)
 c=tile(t,img,'AO',-1247,-1843)
 bs=N(t,'BsdfPrincipled',-19,-806)
 L(t,rough,bs.inputs['Roughness'])
 v=vm(t,'MULTIPLY',old,M(t,.224,(1,1,1,1),c,-795,-1808),-411,-682)
 L(t,v,bs.inputs['Base Color'])
 geo=pos.outputs['Normal']
 right=t.nodes.new('ShaderNodeVectorMath');right.operation='CROSS_PRODUCT';right.location=(-848,-1443)
 L(t,(0,0,1),right.inputs[0]);L(t,geo,right.inputs[1])
 sep=N(t,'SeparateRGB',-881,-1196);L(t,norm,sep.inputs[0])
 x=F(t,'SUBTRACT',sep.outputs[0],.5,-679,-1200);y=F(t,'SUBTRACT',sep.outputs[1],.5,-679,-1433)
 normal=vm(t,'ADD',geo,vm(t,'ADD',vm(t,'MULTIPLY',right.outputs[0],x,-430,-1629),vm(t,'MULTIPLY',(0,0,.764),y,-421,-1936),-180,-1847),-179,-1562)
 bump=N(t,'Bump',106,-1450);L(t,a,bump.inputs['Height']);L(t,normal,bump.inputs['Normal']);bump.inputs['Strength'].default_value=.425;bump.inputs['Distance'].default_value=.034
 L(t,bump.outputs['Normal'],bs.inputs['Normal'])
 mix=N(t,'MixShader',671,-113);L(t,diff.outputs[0],mix.inputs[1]);L(t,bs.outputs[0],mix.inputs[2])
 param(mix.inputs[0],[(12.2,0.),(12.36,1.),(13.92,1.),(14.43,0.)])
 out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL');out.location=(926,0)
 L(t,mix.outputs[0],out.inputs[0])
def stone():
 m=bpy.data.materials['Za6a6a2'];t=m.node_tree
 n=t.nodes;pos=n['Geometry'].outputs['Position']
 # Fine mica, weathered lichen and dark bands across the hand cut stone.
 n['Bump'].inputs['Strength'].default_value=.719
 n['Bump.001'].inputs['Strength'].default_value=.493
 n['Noise Texture'].inputs['Distortion'].default_value=.74
 n['Noise Texture.001'].inputs['Scale'].default_value=78.1
 n['Vector Math'].inputs[1].default_value=(1.35,1.2,3.65)
 t1=N(t,'TexNoise',-640,-742);L(t,pos,t1.inputs[0])
 t1.inputs['Scale'].default_value=12.9;t1.inputs['Detail'].default_value=6.15;t1.inputs['Roughness'].default_value=.677
 v=F(t,'MULTIPLY',F(t,'SUBTRACT',t1.outputs[0],.51,-276,-793),2.81,-83,-769)
 intensity=F(t,'MAXIMUM',.225,F(t,'ADD',v,.805,86,-781),251,-736)
 orig=n['Diffuse BSDF'].inputs[0].links[0].from_socket
 col=vm(t,'MULTIPLY',orig,intensity,546,-407)
 L(t,col,n['Diffuse BSDF'].inputs[0])

def garden(s):
 from scan import mesh,C
 from optics import D
 import math
 rng=np.random.default_rng(1752)
 lawn=bpy.data.materials['L95885b']
 v=np.array([D(-72,-220.53,.064),D(72,-220.53,.064),D(72,-113,.064),D(-72,-113,.064)])
 o=mesh(s,'校名石 · 草皮收边',v,np.array([[0,1,2],[0,2,3]],int),mats=[lawn])
 def mat(name,col):
  m=bpy.data.materials.new(name);m.use_nodes=True
  p=m.node_tree.nodes.get('Principled BSDF')
  p.inputs['Base Color'].default_value=C(col)
  p.inputs['Roughness'].default_value=.806
  p.inputs['Emission Color'].default_value=C(col);p.inputs['Emission Strength'].default_value=.058
  m.cycles.emission_sampling='NONE'
  return m
 mats=[mat('花草 / '+i,i)for i in ('41501d','708d34','536d24','849743','546a2b','2d5027','b02846','d6445c','d54d54','981739','f7b225','d8901c')]
 n=36000
 x=rng.uniform(-11.7,9.7,n);y=rng.uniform(-219.85,-210.84,n);z=rng.uniform(.047,.063,n)
 mask=(y < -216.84)|(x<=-7.535)|(x>=5.535)
 x,y,z=x[mask],y[mask],z[mask]
 n=len(x);a=rng.uniform(-3.14,3.14,n);r=rng.uniform(.0031,.009,n);e=x+r*np.cos(a);f=y+r*np.sin(a)
 v0=np.column_stack(D(x,y,z))
 v1=np.column_stack(D(e,f,z))
 v2=np.column_stack(D(x+rng.uniform(.0,.036,n),y+rng.normal(0,.011,n),z+rng.uniform(.024,.079,n)))
 v=np.stack([v0,v1,v2],1).reshape((-1,3))
 o=mesh(s,'校名石 · 草尖',v,np.arange(n*3).reshape((-1,3)),rng.integers(0,5,n),mats)
 def uv(u,v,h):return D(-1+u,-214+v,h)
 pts=[];fc=[];ms=[]
 def tri(a,b,c,k):
  i=len(pts);pts.extend([a,b,c]);fc.append([i,i+1,i+2]);ms.append(k)
 for j in range(356):
  u=rng.uniform(-4.574,4.574)
  vv=-2.287+max(0.,abs(u)-3.417)*1.256+rng.uniform(-.032,.136)
  h=rng.uniform(.379,.557)+max(0.,abs(u)-3.42)*.132
  for k in range(5):
   angle=rng.uniform(0.,6.28);dx=.091*math.cos(angle);dy=.076*math.sin(angle)
   p=uv(u,vv,.39);q=uv(u+dx*.65-dy*.41,vv+dy*.65+dx*.41,h-.055)
   a=uv(u+dx,vv+dy,h+rng.uniform(-.16,.035));b=uv(u+dx*.64+dy*.34,vv+dy*.64-dx*.34,h-.055)
   ink=rng.integers(3,6);tri(p,q,a,ink);tri(a,b,p,ink)
  if j%4!=0:
   tone=rng.integers(6,10)
   a=rng.uniform(0,6.28)
   p=uv(u,vv,h)
   for k in range(10):
    r=rng.uniform(.03,.058);angle=a+k*.6283
    def bud(d,z,c):return uv(u+d*math.cos(c),vv+d*.59*math.sin(c),h+z+d*.74*math.sin(c))
    e=bud(r*.94,.023,angle-.332);q=bud(r*1.11,.031,angle);f=bud(r,.025,angle+.34)
    tri(p,e,q,tone);tri(q,f,p,tone)
    tri(bud(.014,-.009,angle-.324),bud(.017,-.008,angle+.37),bud(0,.005,angle),10)
 mesh(s,'校名石 · 花坛边沿的雏菊',pts,np.asarray(fc),ms,mats)
