"""JLU South • surveying-light fly-through. Full 3D geometry, no cards or reference imagery."""
from pathlib import Path
import bpy,numpy as np
import json,sys,math
from math import radians as rad,sin,cos
from mathutils import Vector
from campus import pose,key,param
from optics import D
BASE=Path.cwd()
P=BASE/'plan'
def C(s,k=1):
 if not isinstance(s,str):return s
 rgb=[int(s[i:i+2],16)/255 for i in [0,2,4]]
 return tuple(k*(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in rgb)+(1,)
def L(t,x,y):
 if isinstance(x,bpy.types.NodeSocket):t.links.new(x,y)
 elif y.type=='RGBA' and isinstance(x,(int,float)):y.default_value=(x,x,x,1.)
 else:y.default_value=C(x)
def mesh(sc,name,v,f,mi=None,mats=(),coll=None):
 me=bpy.data.meshes.new(name)
 for mm in mats:me.materials.append(mm)
 v=np.require(v,dtype=np.float32,requirements='C');f=np.require(f,dtype=np.int32,requirements='C')
 me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel())
 me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel())
 me.polygons.add(len(f))
 me.polygons.foreach_set('loop_start',np.arange(0,f.size,f.shape[1],dtype=np.int32))
 if mi is not None:me.polygons.foreach_set('material_index',np.require(mi,dtype=np.int32,requirements='C').ravel())
 me.update(calc_edges=True,calc_edges_loose=False)
 o=bpy.data.objects.new(name,me);(coll or sc.collection).objects.link(o)
 return o
class Graph:
 def __init__(self,t):
  self.t=t;self.col={}
 def new(self,n,inps=(),op=None,x=None,y=None):
  q=self.t.nodes.new('ShaderNode'+n)
  if op is not None:q.operation=op
  for i,v in enumerate(inps):
   if v is not None:L(self.t,v,q.inputs[i])
  self.place(q,inps,x,y);return q
 def place(self,q,ins,x=None,y=None):
  if x is None:x=max([-960]+[i.node.location.x for i in ins if isinstance(i,bpy.types.NodeSocket)])+210
  if y is None:y=self.col.get(x,0)
  self.col[x]=y-254
  q.location=(x,y);q.width=160
 def m(self,op,x,y):return self.new('Math',(x,y),op).outputs[0]
 def add(self,x,y):return self.m('ADD',x,y)
 def sub(self,x,y):return self.m('SUBTRACT',x,y)
 def mul(self,x,y):return self.m('MULTIPLY',x,y)
 def ab(self,x):return self.m('ABSOLUTE',x,0.)
 def vm(self,op,a,b):return self.new('VectorMath',(a,b),op).outputs[1 if op in ('DISTANCE','DOT_PRODUCT')else 0]
 def mix(self,f,a,b,kind='MIX'):
  n=self.new('MixRGB',(f,a,b));n.blend_type=kind;return n.outputs[0]
 def tint(self,a,r):return self.mix(1.,a,r,'MULTIPLY')
 def plus(self,a,r):return self.mix(1.,a,r,'ADD')
 def ramp(self,z,a,b,c=0.,d=1.,smooth=False):
  n=self.new('MapRange',(z,a,b,c,d))
  n.interpolation_type='SMOOTHSTEP'if smooth else'LINEAR';n.clamp=True
  return n.outputs[0]
 def tr(self,opt,z):return self.m('MULTIPLY',self.m('LESS_THAN',opt,1),z)
 def param(self,label,data):
  a=self.new('Value',x=-1240);a.label=label
  param(a.outputs[0],data);return a.outputs[0]
 def matout(self,mm,color,mask=None):
  em=self.new('Emission',(color,1)).outputs[0]
  if mask is not None:
   p=self.new('BsdfTransparent',('ffffff',)).outputs[0]
   em=self.new('MixShader',(mask,p,em)).outputs[0]
  self.new('OutputMaterial',(em,));mm.cycles.emission_sampling='NONE'
def sample(t,a,b,seconds):
 v=sorted(t)
 if seconds<=v[0][0]:return v[0][1]
 for (x,y),(u,w)in zip(v,v[1:]):
  if x<=seconds<u:return y+(w-y)*(seconds-x)/(u-x)
 return v[-1][1]
def tune(t,seq,channel):
 n=t.new('Value',x=-1370);n.label=channel
 return n
def controls(data):
 group=bpy.data.node_groups.new('双脉冲 · 测绘光标 / 24 fps','ShaderNodeTree')
 G=Graph(group)
 a,b,water,tree,lift,h,gold,pts,focus,board,enter,drop,unit=[tune(G,data,st)for st in ['第一轮扫描','第二轮扫描','水系','树影','楼层','体量','填色','点阵','鼎新楼','激活','校名','开机','像素']]
 for j,n in enumerate([a,b,water,tree,lift,h,gold,pts,focus,board,enter,drop,unit]):
  for row in data:
   if j in (2,3,4,5):break
   n.outputs[0].default_value=row[j+1]
   n.outputs[0].keyframe_insert('default_value',frame=row[0])
 a,b,gold,pts,focus,board,enter,drop,unit=[n.outputs[0]for n in [a,b,gold,pts,focus,board,enter,drop,unit]]
 pos=G.new('NewGeometry').outputs['Position']
 xy=G.vm('MULTIPLY',pos,(1.,1.,0.))
 s=D(-1,-214)
 d=G.vm('DISTANCE',xy,s)
 u=G.vm('DISTANCE',xy,(-686.,238.,0.))
 t=G.vm('DOT_PRODUCT',G.vm('SUBTRACT',pos,s),(cos(.592),sin(.592),0))
 da=G.sub(d,a);db=G.sub(u,b)
 width=G.add(.093,G.mul(G.m('MAXIMUM',a,0),.0123))
 wave=G.m('DIVIDE',da,width)
 seen=G.ramp(wave,-2.3,2.4,1,0,True)
 core=G.ramp(G.ab(wave),0.,1.31,1.,0.)
 after=G.ramp(G.ab(wave),.27,7.2,1.,0.)
 echo=G.mul(G.mul(G.ramp(G.ab(G.add(wave,3.1)),.02,.27,1,0),.65),seen)
 main=G.add(G.mul(core,2.17),G.add(G.mul(after,.31),echo))
 shot=G.ramp(G.ab(db),.47,16.2,1,0)
 pure=G.ramp(G.ab(db),.12,3.87,1,0)
 trail=G.ramp(G.ab(db),0.,63.,.41,0)
 cut=G.add(G.add(G.mul(shot,1.43),pure),trail)
 main=G.mul(main,G.param('光晕衰减 / 蓝图',[(2.,1.),(3.42,1.),(3.68,.43),(4.03,0.)]))
 cut=G.mul(cut,G.param('光晕衰减 / 点云',[(5.6,0.),(5.94,1.),(7.04,1.),(7.48,0.)]))
 glow=G.plus(G.tint(C('ffecab',1.21),main),G.tint(C('fff5be',1.74),cut))
 # A physical focal point moves from the rock to the central hall.
 pulse=G.param('烫金',[(3.72,-380),(4.12,158),(4.41,1075),(4.73,2211),(5.82,3060)])
 turn=G.ramp(G.sub(d,pulse),-219,217,1,0,True)
 fade=G.param('顶点定位',[(6.23,0),(6.89,.23),(7.44,1),(8.,1),(8.38,.84),(8.74,0.)])
 wire=G.mul(fade,G.ramp(db,-115,19,1,0))
 shake=G.add(t,G.mul(G.new('SeparateXYZ',(pos,)).outputs[2],.54))
 scan=G.sub(shake,G.param('刻字',[(.99,-5.1),(1.29,-4.23),(1.55,1.3),(1.78,5.71),(1.96,7.75),(2.6,9.)]))
 rock=G.ramp(scan,-.54,.27,1.,0.)
 goldedge=G.ramp(G.ab(scan),0.,.294,1.,0.)
 guide=G.param('掠影',[(.72,.0),(1.12,.02),(1.42,.36),(1.74,1),(2.91,.76),(3.39,.1)])
 visible=G.mul(guide,rock)
 ink=G.ramp(scan,-.764,-.13,1.,0.)
 accent=G.param('点描增益',[(0.,.115),(2.3,.147),(3.39,.76),(3.92,1),(6.65,1.04),(7.68,1.0),(8.28,.44),(8.8,.046)])
 flat=G.param('还原',[(0.,0.),(8.16,0.),(8.45,.031),(8.66,.4),(8.81,1.)])
 # Spatially antialiased guide lattice. Period adapts to camera height.
 x=G.vm('DOT_PRODUCT',xy,(cos(.592),sin(.592),0))
 y=G.vm('DOT_PRODUCT',xy,(-sin(.592),cos(.592),0))
 def line(ax,scale):
  raw=G.m('DIVIDE',ax,scale);p=G.ab(G.m('PINGPONG',raw,1.))
  return G.ramp(p,.0,.029,1.,0.)
 grid=G.m('MAXIMUM',line(x,unit),line(y,unit))
 coarse=G.mul(unit,5)
 heavy=G.m('MAXIMUM',line(x,coarse),line(y,coarse))
 grid=G.add(G.mul(grid,.63),G.mul(heavy,.481))
 fall=G.ramp(G.m('DIVIDE',d,unit),48,264,1,0)
 grid=G.mul(grid,fall)
 # Directional shading for tessellated strokes and the lifted architecture.
 geo=G.new('NewGeometry')
 n=geo.outputs['Normal']
 f=G.vm('DOT_PRODUCT',n,(.481,-.599,.642))
 f=G.ramp(f,-1,1,.31,1.18)
 edge=G.new('LayerWeight',(.3,)).outputs['Facing']
 outputs=dict(online=seen,ring=glow,heat=turn,led=wire,guide=guide,ink=ink,stone=visible,engrave=goldedge,scan=rock,unit=unit,grid=grid,board=board,light=f,accent=accent,focus=focus,flat=flat,point=pts,first=main,second=cut,rim=edge)
 for k,v in outputs.items():
  group.interface.new_socket(name=k,in_out='OUTPUT',socket_type=v.bl_idname)
 dst=group.nodes.new('NodeGroupOutput');dst.location=(max(n.location.x for n in group.nodes)+258,0)
 for k,v in outputs.items():L(group,v,dst.inputs[k])
 return group
def matgen(group):
 cache={}
 def mat(kind):
  if kind in cache:return cache[kind]
  mm=bpy.data.materials.new('数字沙盘 / '+kind);mm.use_nodes=True
  m=mm.node_tree;m.nodes.clear()
  G=Graph(m)
  g=G.new('Group');g.node_tree=group;g.location=(-1457,296)
  p=g.outputs
  gold,led,grid,light,lit,dim,live,step=[p[i] for i in ['heat','led','grid','light','accent','focus','online','flat']]
  def hot(a,b,k=1):return G.mix(gold,C(a,k),C(b,k))
  def shade(x):return G.tint(x,light)
  def lines(x,y,k=.5):return G.mix(G.mul(grid,k),x,y)
  def apply(c,ring=1,af=1):
   if af!=1:c=G.tint(c,af)
   c=G.mix(live,'030913',c)
   c=G.mix(dim,c,G.tint(c,.253))
   if ring:c=G.plus(c,G.tint(p['ring'],ring))
   return c
  ink=None;name=kind.split('.')[0]
  # Full colour values are display-referred here, then converted to scene-linear emission.
  if name=='skygrid':
   col=G.mix(grid,'050914','153445')
   col=G.plus(col,G.tint(p['ring'],.263))
  elif name=='shell':
   i=int(kind[-1])
   col=shade([hot('1b4051','bb681d'),hot('41697a','fab950'),hot('48839b','8d4d18'),hot('b4f4ff','ffdc7d',1.13)][i])
   if i==3:col=G.tint(col,lit)
   if i==2:col=G.plus(col,G.tint(hot('426979','a76626'),led))
   factor=[.34,.219,.44,.33][i]
   col=G.mix(led,col,G.tint(col,factor))
   col=apply(col,.314)
  elif name=='seed':
   col=G.tint(C('ffe96a',6.25),G.mul(led,lit))
   ink=G.ramp(led,.005,.145)
  elif name=='tree':
   i=int(kind[-1])
   col=[hot('2f5765','205457'),hot('528190','18a2a2'),hot('aaecf2','5ae8df',1.64)][i]
   col=G.mix(led,col,[C('423724'),C('ad8e35'),C('ffdf68',2.04)][i])
   col=apply(shade(col),.547)
  elif name=='specks':
   p0=G.new('NewGeometry').outputs['Position']
   vary=G.new('TexNoise',(p0,None,16.74)).outputs[0]
   col=G.mix(G.ramp(vary,.298,.743),'ce7416',C('ffe5a0',4.7))
   traverse=G.param('粒子流',[(.95,-5.1),(1.29,-4.23),(1.55,1.3),(1.78,5.71),(1.96,7.75),(2.6,9.)])
   x=G.vm('DOT_PRODUCT',G.vm('SUBTRACT',p0,D(-1,-214)),(cos(.592),sin(.592),.54))
   q=G.sub(x,traverse)
   ink=G.mul(G.ramp(q,-1.41,.67,1.,0.),G.ramp(q,-7.6,-1.27))
  elif name=='land':
   i=int(kind[-1]);main=['091625','112b40','58d5ee','184559','20728b','1a4352','0d2332','215670','539caf'][i]
   col=G.mix(gold,main,['0b1422','0c1d2a','23cde6','29516f','277791','2b494a','182632','426269','346074'][i])
   if i in (0,1,5,6):col=lines(col,'31617c',.44)
   if i in (8,2,4):col=G.tint(col,lit)
   col=apply(col,.87)
  elif name=='surface':
   i=int(kind[-1])
   col=[hot('0874bb','1679da',1.432),hot('0a2537','0b2935'),hot('184b66','1b4278'),hot('87cfde','8adee7'),hot('8af1ff','64edff',1.38),hot('33657f','3196d2'),hot('4993a8','258086')][i]
   col=lines(col,'66c8db',.117 if i==0 else .07)
   if i in [4,5,6]:col=G.tint(col,lit)
   col=apply(col,.774)
  elif name=='print':
   i=int(kind[-1]);col=['40261a','bc5422',C('ffb638',2.36),C('ffeb9c',3.61)][i]
   col=G.tint(col,G.ramp(step,.32,.99,.576,1))
  elif name in ('granite','plinth','ink'):
   show=p['stone'];cut=p['engrave']
   if name=='granite':
    if kind[-1]=='0':
     wall=shade(G.mix(p['rim'],'663817','e8a637'));col=G.mix(p['scan'],'07111b',wall)
     col=G.plus(col,G.tint(C('ffe0ac',3.6),cut))
    if kind[-1]=='1':
     col=G.mix(p['scan'],'152431',C('ffdf8d',3.71))
     col=G.plus(col,G.tint(C('f9db90',10),cut))
    if kind[-1]=='2':col=G.mix(p['scan'],'0a1f2c',C('ffc248',.387))
   if name=='ink':
    if kind[-1]=='0':col=G.mix(p['ink'],'0d1c25',C('fff0ab',2.67))
    if kind[-1]=='1':col=G.mix(p['ink'],'355b64',C('fff3c9',2.05))
   if name=='plinth':
    col=G.mix(show,'06111d','27252b'if kind[-1]=='0'else C('f7b230',.697))
    col=G.plus(col,G.tint(p['ring'],.51))
  else:raise ValueError(kind)
  G.matout(mm,col,ink);cache[kind]=mm
  return mm
 return mat
def stardust(s,mm):
 rng=np.random.default_rng(8216)
 size=1196
 x=rng.uniform(-6.3,6.2,size);y=rng.normal(-.58,.731,size);z=np.clip(rng.exponential(1.24,size),.089,4.8)
 p=np.column_stack(D(x-1.,y-214.,z))
 r=rng.uniform(.0037,.0142,size)[:,None,None]
 v=p[:,None,:]+r*np.array([[1,0,0],[-1,0,0],[0,1,0],[0,-1.29,0],[0,0,1.136],[0,0,-.951]])[None,:,:]
 f=np.array([[4,0,2],[4,2,1],[4,1,3],[4,3,0],[5,2,0],[5,1,2],[5,3,1],[5,0,3]],int)+np.arange(size)[:,None,None]*6
 o=mesh(s,'粒子 · 余辉',v.reshape((-1,3)),f.reshape((-1,3)),mats=[mm])
 o.shape_key_add(name='散点')
 for j,(a,b,h) in enumerate([(1.03,1.72,.49),(1.8,2.55,.94)]):
  k=o.shape_key_add(name='拂动 %s'%j)
  move=rng.normal(size=p.shape)*np.array([.31,.19,.34])+(.22,.1,h)
  k.data.foreach_set('co',np.float32(v+move[:,None,:]).ravel())
  key(k,'value',[(a,0.),(b,1.)])
 key(o,'hide_render',[(.99,True),(1.03,False),(2.92,False),(2.99,True)])
def build(mode='scan'):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene;s.name='光绘 · 前卫南区';r=s.render;r.engine='CYCLES';r.fps=24;s.frame_start=13;s.frame_end=242
 r.resolution_x=3840;r.resolution_y=2160;r.resolution_percentage=100
 s.cycles.use_denoising=False;s.cycles.samples=32;s.cycles.max_bounces=0;s.cycles.transparent_max_bounces=32;s.cycles.use_animated_seed=False
 s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0;s.view_settings.gamma=1
 s.world=bpy.data.worlds.new('无界');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=C('040813')
 r.use_motion_blur=True;r.motion_blur_shutter=.201
 data=json.loads((P/'scan.json').read_text(encoding='utf-8'))
 s.camera=pose(s,data['scan'],'扫描 · 从校名石到楼体',s.collection)
 state=data['state']
 group=controls(state);mat=matgen(group)
 grid=mesh(s,'无限网格',[(-20100,-20100,-.061),(20100,-20100,-.061),(20100,20100,-.061),(-20100,20100,-.061)],np.asarray([[0,1,2],[2,3,0]]),mats=[mat('skygrid')])
 key(grid,'location',[(2.126,(0,0,0)),(2.47,(0,0,-1.3)),(2.92,(0,0,-13)),(3.54,(0,0,-109)),(4.5,(0,0,-256)),(6.46,(0,0,-196)),(8.97,(0,0,-126))])
 def part(file,label,material,n,channel=None,begin=None,end=None,buildings=False):
  d=np.load(str(P/(file+'.npz')))
  m=[mat(material+'.'+str(i))for i in range(n)]
  o=mesh(s,label,d['xyz'],d['tri'],d['mat'],m)
  if channel:
   for row in state:
    o.location[2]=row[channel];o.keyframe_insert('location',index=2,frame=row[0])
    if buildings:
     o.scale.z=row[6]
     if file=='spine':o.scale.z*=1-row[9]*.998
     o.keyframe_insert('scale',index=2,frame=row[0])
  options=[]
  if begin:options.extend([(begin-.05,True),(begin,False)])
  if end:options.extend([(end-.05,False),(end,True)])
  if options:key(o,'hide_render',options)
  return o
 stardust(s,mat('specks'))
 part('granite','01 · 题名石','granite',3,begin=1.06,end=3.91)
 part('plinth','02 · 基座','plinth',2,begin=1.06,end=3.41)
 part('inks','03 · 吉林大学','ink',2,begin=1.13,end=3.36)
 part('roman','04 · JILIN UNIVERSITY','ink',1,begin=1.13,end=3.16)
 part('base','05 · 道路与基底','land',9,begin=2.09)
 part('surface','06 · 绿地、水系与球场','surface',7,3,2.17)
 sprout=part('bloom','07 · 乔木点位','tree',3,4,2.45)
 key(sprout,'scale',[(2.32,(1,1,.002)),(2.67,(1,1,.042)),(2.99,(1,1,.92)),(3.33,(1,1,1))])
 part('city','08 · 建筑体量','shell',4,5,2.29,buildings=True)
 part('spine','09 · 鼎新楼构件','shell',4,5,2.29,8.92,True)
 part('printing','10 · 鼎新楼平面','print',4,begin=8.58)
 part('spark','11 · 转角取样','seed',1,5,6.20,8.79,True)
 part('localstar','12 · 鼎新楼取样','seed',1,5,6.20,8.41,True)
 s.frame_set(107)
 return s
if __name__=='__main__':
 s=build()
 print(s.name,len(s.objects),flush=True)
