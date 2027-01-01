"""Blue hour: emissive windows, architectural floodlights and riverside lanterns."""
import bpy,math,random
from math import pi,sin,cos
from mathutils import Vector
def link(t,x,y):
 if isinstance(x,bpy.types.NodeSocket):t.links.new(x,y)
 else:y.default_value=x
def node(t,ty,x,y):
 obj=t.nodes.new('ShaderNode'+ty);obj.location=x,y
 return obj
def combine(t,kind,a,b,x,y):
 g=node(t,'Math',x,y);g.operation=kind;link(t,a,g.inputs[0]);link(t,b,g.inputs[1]);return g.outputs[0]
def tint(t,r,a,b,x,y):
 m=node(t,'MixRGB',x,y);link(t,r,m.inputs[0]);link(t,a,m.inputs[1]);link(t,b,m.inputs[2]);return m.outputs[0]
def windows(s):
 from campus import param,key
 for m in bpy.data.materials:
  if not m.use_nodes:continue
  k=m.name.split('.')[0]
  t=m.node_tree
  if k.startswith('W'):
   glass=next((bs for bs in t.nodes if bs.type=='BSDF_PRINCIPLED'),None)
   if glass:
    glass.inputs['Emission Color'].default_value=(.031,.155,.379,1)
    param(glass.inputs['Emission Strength'],[(48,0),(50,.007),(52,.051),(53.18,.066)])
  if k.startswith('T'):
   for g in t.nodes:
    if g.type=='EMISSION':param(g.inputs[1],[(39,g.inputs[1].default_value),(49,.062),(52.4,.041)])
  if k.startswith('E'):
   for g in t.nodes:
    if g.type=='EMISSION':param(g.inputs[1],[(49.5,g.inputs[1].default_value),(51.6,2.21)])
  if k.startswith('G'):
   p=next((c for c in t.nodes if c.type=='BSDF_PRINCIPLED'),None)
   if not p:continue
   # The connected components are pane assemblies. They share a light across all faces.
   v=next((g for g in t.nodes if g.type=='NEW_GEOMETRY'),None)or node(t,'NewGeometry',-1710,-980)
   rand=v.outputs['Random Per Island']
   if k in ('G536777','G4c5c69','G59646c','G435360','G50626b'):
    from boulevard import office
    rand=office(t,v,rand)
   mask=combine(t,'GREATER_THAN',rand,.585,-1140,-1280)
   cool=combine(t,'GREATER_THAN',rand,.928,-1140,-1490)
   power=combine(t,'MULTIPLY',mask,combine(t,'MULTIPLY',rand,1.209,-881,-1430),-639,-1230)
   power=combine(t,'ADD',power,.007,-418,-1110)
   fall=node(t,'Value',-560,-1794);param(fall.outputs[0],[(47.5,0),(49.18,.009),(50.28,.174),(51.16,.713),(52.04,1.15)])
   power=combine(t,'MULTIPLY',power,fall.outputs[0],-115,-1242)
   glass=tint(t,cool,(1,.543,.225,1),(.52,.759,1,1),-816,-1510)
   link(t,glass,p.inputs['Emission Color']);link(t,power,p.inputs['Emission Strength'])
   if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
  if k.startswith('C'):
   out=next(g for g in t.nodes if g.type=='OUTPUT_MATERIAL')
   bs=next(g for g in t.nodes if g.type=='BSDF_DIFFUSE')
   if not bs.inputs[0].links:continue
   mask=bs.inputs[0].links[0].from_node
   if mask.type!='MIX_RGB' or not mask.inputs[0].links:continue
   old=mask.inputs[0].links[0].from_socket
   pos=next(g for g in t.nodes if g.type=='NEW_GEOMETRY').outputs['Position']
   no=node(t,'TexNoise',-320,-980);no.inputs['Scale'].default_value=.181;no.inputs['Detail'].default_value=.56;link(t,pos,no.inputs[0])
   glow=combine(t,'GREATER_THAN',no.outputs[0],.551,-77,-855)
   strength=combine(t,'MULTIPLY',glow,old,105,-604)
   fade=node(t,'Value',-9,-856);param(fade.outputs[0],[(48.55,0),(50.36,.148),(51.3,.813),(52.27,1.184)])
   strength=combine(t,'MULTIPLY',strength,fade.outputs[0],264,-575)
   em=node(t,'Emission',381,-351);em.inputs[0].default_value=(.442,.235,.128,1)
   link(t,strength,em.inputs[1]);mix=node(t,'AddShader',646,-80);link(t,em.outputs[0],mix.inputs[0]);link(t,bs.outputs[0],mix.inputs[1])
   out.location=(951,10);link(t,mix.outputs[0],out.inputs[0])
   if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
class Rig:
 def __init__(self,s):
  self.c=bpy.data.collections.new('蓝调时分 · 建筑与庭院照明');s.collection.children.link(self.c)
  self.rng=random.Random(431)
  self.mat=bpy.data.materials.new('暖白光 · 檐线与庭灯');self.mat.use_nodes=True
  t=self.mat.node_tree;t.nodes.clear();a=node(t,'Emission',0,0);a.inputs[0].default_value=(1,.614,.264,1);a.inputs[1].default_value=7.38
  out=node(t,'OutputMaterial',270,0);link(t,a.outputs[0],out.inputs[0])
  self.mat.cycles.emission_sampling='NONE'
  self.points=[];self.faces=[]
 def base(self,x=0,y=0,a=0):self.X=x;self.Y=y;self.c0=cos(a);self.s=sin(a)
 def pos(self,x,y,z):return (self.X+x*self.c0-y*self.s,self.Y+x*self.s+y*self.c0,z)
 def add(self,name,k,pt,powr,col):
  l=bpy.data.lights.new(name,k);l.energy=powr;l.color=col
  o=bpy.data.objects.new(name,l);self.c.objects.link(o);o.location=self.pos(*pt)
  return o
 def wash(self,pt,dest,energy,wide,high=None,col=(1,.556,.255)):
  o=self.add('洗墙灯','AREA',pt,energy,col)
  o.rotation_euler=(Vector(self.pos(*dest))-o.location).to_track_quat('-Z','Y').to_euler()
  o.data.shape='RECTANGLE';o.data.size=wide;o.data.size_y=high or wide*.433
  o.data.spread=3.1 if pt[2]-dest[2]>5 else 2.48
 def dot(self,pt,energy=45,r=.21,col=(1,.48,.163),body=False):
  o=self.add('园灯','POINT',pt,energy,col);o.data.shadow_soft_size=r
  if body:
   x,y,z=pt;self.tube((x,y,z-r*.6),(x,y,z+r*.6),r*.584)
 def tube(self,p,q,r):
  a,b=Vector(self.pos(*p)),Vector(self.pos(*q))
  axis=(b-a).normalized();u=axis.orthogonal().normalized();v=axis.cross(u)
  idx=len(self.points)
  for x in (a,b):
   for j in range(5):self.points.append(tuple(x+r*(u*cos(1.256637*j)+v*sin(1.256637*j))))
  for j in range(5):self.faces.append((idx+j,idx+(j+1)%5,idx+(j+1)%5+5,idx+j+5))
 def chain(self,ps,r=.057):
  for a,b in zip(ps,ps[1:]):self.tube(a,b,r)
 def roof(self,x,y,z,w,d,rise,up=.05,hip=.12,frontonly=False,r=.077):
  for f in ([-1] if frontonly else [-1,1]):
   self.chain([(x+w*i/48,y+f*(d*.5+.17),z+.093+up*min(w,d)*abs(i/24)**5)for i in range(-24,25)],r)
  if not frontonly:
   for k in [-1,1]:
    self.chain([(x+k*(w/2-hip*d*i/8),y-d*.5*(1-i/8)-.08,z+rise*(i/20+.6*(i/8)**2)+.32+up*min(w,d)*(1-i/8)**1.12)for i in range(9)],r*.758)
   dx=w*.5-hip*d
   self.chain([(x-dx-.37,y,z+rise+.81),(x-dx,y,z+rise+.35),(x+dx,y,z+rise+.35),(x+dx+.37,y,z+rise+.81)],r)
 def path(self,ps,energy=15,reach=.167,post=.68):
  for x,y in ps:
   self.dot((x,y,post+.14),energy,reach,body=True)
 def build(self):
  mesh=bpy.data.meshes.new('檐线、射灯与庭灯');mesh.from_pydata(self.points,[],self.faces);mesh.materials.append(self.mat);mesh.update()
  obj=bpy.data.objects.new('暖白光 · 灯带',mesh);self.c.objects.link(obj);obj.visible_shadow=False
def illuminate(s,n):
 windows(s)
 s.cycles.max_bounces=3;s.cycles.sample_clamp_indirect=2.5
 t=Rig(s)
 # Surface lights are real sources. The emissive tubes provide a continuous specular line.
 if n=='south':
  t.base(-686,238,.592)
  for u in [-87,-55,-27,0,27,55,87]:
   t.wash((u,-62,5.83),(u,-32,24),9197,25,6,(1,.598,.284))
  t.path([(i*32,-105)for i in range(-4,5)],228,.42,3.55)
  t.base()
  for x,y in [(-521,-173),(-519,-171),(-522,-177)]:
   t.dot((x,y,3.69),144,.67)
  for a in range(12):
   x=-520.08+6.96*cos(a*pi/6);y=-172.88+6.96*sin(a*pi/6)
   t.dot((x,y,3.69),18,.154,body=True)
  ps=[(-486.01,-140.23),(-486.38,-141.56),(-486.87,-142.56),(-488.54,-144.67),(-502.27,-153.67),(-505.35,-154.19),(-506.92,-154.28)]
  for i in [-1,1]:t.chain([(x+i*.704,y-i*.97,1.46)for x,y in ps],.035)
  for j in range(6):
   a=j/5;t.dot((-488.54-13.73*a,-144.67-9*a,1.93),16,.123)
  for u in range(9):
   t.dot((-569+13.64*u,-88.5+8.64*u,4.3),288,.366,body=True)
  for x,y in [(-570,-162),(-562,-158),(-550,-157),(-540,-155),(-532,-150),(-519,-142),(-512,-144),(-507,-141),(-505,-132),(-502,-122),(-497,-111),(-494,-100),(-496,-92),(-501,-81),(-513,-76),(-523,-76),(-535,-80),(-546,-88),(-558,-96),(-571,-106),(-583,-115),(-535,-193),(-512,-186),(-507,-176),(-502,-163),(-483,-144),(-470,-142),(-459,-143),(-449,-144),(-437,-151),(-428,-167)]:
   t.dot((x,y,1.21),78,.198,body=True)
  for x,y in [(-527,-145),(-555,-165),(-515,-122),(-474,-124),(-566,-96),(-556,-66),(-501,-54),(-461,-92),(-444,-132),(-590,-118),(-441,-151)]:
   t.wash((x,y,10.37),(x+3,y+2,0),483,5.3,3.4,(1,.629,.269))
  t.wash((-555,-137,8.6),(-550,-128,1),653,11,5)
  t.wash((-517,-182,11),(-515,-170,0),889,15,4,(.393,.489,1))
 t.build()

 return t
