"""Filtered per-sample atmospheric perspective and a calibrated dusk over the city."""
from math import sin,cos,radians as rad
import bpy
from evening import node as N,link as L,tint as M,combine as F
from campus import param,key,vm
def atmosphere(s):
 name='Haze'
 view=s.view_layers[0]
 a=view.aovs.add()
 a.name=name;a.type='VALUE'
 g=bpy.data.node_groups.new('透视 · 空气散射（米）','ShaderNodeTree')
 g.interface.new_socket(name=name,in_out='OUTPUT',socket_type='NodeSocketFloat')
 dst=g.nodes.new('NodeGroupOutput');dst.location=650,160
 cam=N(g,'CameraData',-650,130)
 val=F(g,'SUBTRACT',cam.outputs['View Distance'],58,-460,150)
 fac=N(g,'Value',-444,-121)
 param(fac.outputs[0],[(37,.000247),(43,.000256),(46,.000254),(48,.000243),(49.7,.000211),(51.13,.000158),(52.4,.000145),(55.1,.000122)])
 dist=F(g,'MULTIPLY',val,.000097,-241,441)
 thick=F(g,'MAXIMUM',dist,1.,-25,385)
 val=F(g,'MAXIMUM',val,0.,-260,130)
 val=F(g,'MULTIPLY',val,fac.outputs[0],-59,156)
 val=F(g,'MULTIPLY',val,thick,132,368)
 val=F(g,'POWER',.36787944,val,164,137)
 val=F(g,'SUBTRACT',1.,val,409,147)
 L(g,val,dst.inputs[0])
 for m in bpy.data.materials:
  if not m.users or not m.use_nodes:continue
  t=m.node_tree
  o=t.nodes.new('ShaderNodeOutputAOV');o.name=name;o.aov_name=name;o.location=870,-1920
  p=t.nodes.new('ShaderNodeGroup');p.node_tree=g;p.location=640,-1920
  L(t,p.outputs[0],o.inputs['Value'])
 s.use_nodes=True;t=s.node_tree;t.nodes.clear()
 render=t.nodes.new('CompositorNodeRLayers');render.location=(-770,221)
 blur=t.nodes.new('CompositorNodeBlur');blur.location=(-443,84);blur.filter_type='GAUSS'
 blur.inputs['Size'].default_value[0]=1.55;blur.inputs['Size'].default_value[1]=1.55
 assert name in render.outputs,tuple(i.name for i in render.outputs)
 L(t,render.outputs[name],blur.inputs[0])
 color=t.nodes.new('CompositorNodeMixRGB');color.location=(-150,253)
 L(t,render.outputs['Image'],color.inputs[1]);L(t,blur.outputs[0],color.inputs[0])
 palette=[(37,(.743,.901,1.148,1)),(44,(.836,.787,.677,1)),(47,(.936,.607,.403,1)),(48.05,(1.048,.488,.274,1)),(49.62,(1.051,.438,.252,1)),(50.9,(.773,.268,.179,1)),(51.67,(.439,.169,.181,1)),(52.26,(.283,.138,.158,1)),(53.3,(.08,.062,.129,1)),(55,(.033,.052,.106,1))]
 param(color.inputs[2],palette)
 final=t.nodes.new('CompositorNodeComposite');final.location=397,247
 L(t,color.outputs[0],final.inputs[0])
 return palette
def sky(t,co,base,palette):
 # Zenith, low horizon and the apparent solar disc share a unit direction.
 sep=N(t,'SeparateXYZ',116,-1179);L(t,co,sep.inputs[0])
 def ramp(x,a,b,i,j):
  m=N(t,'MapRange',i,j);m.interpolation_type='SMOOTHERSTEP';m.clamp=True
  L(t,x,m.inputs[0]);L(t,a,m.inputs[1]);L(t,b,m.inputs[2]);return m.outputs[0]
 z=sep.outputs[2]
 glow=N(t,'Value',524,-891)
 param(glow.outputs[0],[(42.24,0),(45.92,.27),(47.79,.946),(48.46,1),(50.93,1),(52.21,.691),(53.26,0)])
 g=glow.outputs[0]
 m=N(t,'MixRGB',857,-1163)
 param(m.inputs[1],palette)
 h1=ramp(z,.002,.168,439,-1197)
 L(t,h1,m.inputs[0]);L(t,base,m.inputs[2])
 center=m.outputs[0]
 # Clean deep sienna gradient follows the clouds below the white hotspot in the HDR.
 grad=ramp(z,.008,.481,425,-1455)
 col=M(t,grad,(2.54,.739,.143,1),(.184,.128,.438,1),853,-1458)
 cloud=M(t,.207,(.32,.176,.219,1),base,893,-1750)
 tinted=vm(t,'MULTIPLY',col,cloud,1144,-1475)
 tint=M(t,g,center,tinted,1391,-1222)
 h2=ramp(z,-.016,.072,870,-2051)
 mist=N(t,'MixRGB',1666,-1002);param(mist.inputs[1],palette)
 L(t,h2,mist.inputs[0]);L(t,tint,mist.inputs[2])
 # Broad amber halo, a tighter aureole and an anti-aliased bright disc.
 dot=N(t,'VectorMath',561,-2218);dot.operation='DISTANCE';L(t,co,dot.inputs[0])
 def vec(h,a):
  h,a=map(rad,(h,a));return (cos(a)*sin(h),cos(a)*cos(h),sin(a))
 param(dot.inputs[1],[(k,vec(h,a))for k,h,a in [(43,-142,17),(46.3,-122,10.6),(47.73,-108,6.91),(48.54,-105,5.99),(49.72,-102.42,5.16),(51.26,-99.5,3.98),(52.37,-97,3.12),(53.2,-88,-1)]])
 dis=dot.outputs[1]
 halo=F(t,'POWER',.000224,dis,1206,-2066)
 halo2=F(t,'POWER',1e-20,dis,1206,-2267)
 disc=F(t,'SUBTRACT',1.,ramp(dis,.0136,.0164,958,-2530),1270,-2499)
 h=F(t,'ADD',F(t,'MULTIPLY',halo,3.7,1405,-2050),F(t,'MULTIPLY',halo2,9.56,1405,-2251),1635,-2113)
 h=F(t,'MULTIPLY',g,h,1874,-1940)
 h=F(t,'MULTIPLY',h,ramp(z,-.024,.049,1460,-2755),1991,-1703)
 v=vm(t,'MULTIPLY',h,(1.,.301,.037),2086,-1818)
 f=vm(t,'ADD',mist.outputs[0],v,2281,-1181)
 l=F(t,'MULTIPLY',g,disc,1678,-2452)
 stark=vm(t,'MULTIPLY',l,(51,28,6),1997,-2245)
 return vm(t,'ADD',f,stark,2524,-1391)
