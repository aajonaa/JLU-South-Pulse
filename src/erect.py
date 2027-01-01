"""A timed assembly of the sliced source mesh. Slabs and formwork are transient, not stored survey geometry."""
from pathlib import Path
import bpy,numpy as np,json
from scan import mesh,C
from campus import key,param
P=Path('plan')
def paint(name,rgb,power=0.,metal=0.,rough=.56):
 a=bpy.data.materials.new(name);a.use_nodes=True;a.diffuse_color=C(rgb)
 t=a.node_tree;p=t.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=C(rgb)
 p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 if power:
  p.inputs['Emission Color'].default_value=C(rgb)
  p.inputs['Emission Strength'].default_value=power
  a.cycles.emission_sampling='NONE'
 return a
def show(o,t,until=None):
 anim=[(t-1/24,True),(t,False)]
 if until is not None:anim.extend([(until-1/24,False),(until,True)])
 key(o,'hide_render',anim)
def build(s,mode):
 work=bpy.data.collections.new('建造 · 鼎新楼 / 楼板、幕墙与金色边线');s.collection.children.link(work)
 cutoff=13.45 if mode.startswith('assembly') else 12.79
 for o in s.objects:
  if o.name in ('鼎新楼','鼎新大讲堂','鼎 新 楼','鼎 新 楼.001'):
   key(o,'hide_render',[(9.03,False),(9.08,True),(cutoff-1/24,True),(cutoff,False)])
  if '鼎新南广场' in o.name or '广场 · 行人'in o.name:
   key(o,'hide_render',[(9.02,False),(9.08,True),(10.42,True),(10.5,False)])
 cap=paint('骨架 · 浅米色混凝土','e9e1d2',.008)
 pane=paint('骨架 · 蓝灰玻璃','526d7f',.009,.36,.177)
 trim=paint('骨架 · 暖白石材','f5f2ed',.029)
 cover=paint('骨架 · 灰蓝屋面','b7bdc3',.002)
 line=paint('测量线 · 琥珀金','ffb43e',4.)
 hot=paint('测量线 · 亮金','ffedac',10.)
 form=paint('模板 · 淡金','ffe5a3',.331,.157)
 base=paint('基座 · 混凝土','b4a896',.016)
 def obj(tag,nm,mats):
  a=np.load(P/(tag+'.npz'))
  o=mesh(s,nm,a['xyz'],a['tri'],a['mat'],mats,work)
  return o
 plate=obj('foundation','落位 · 塔楼投影',[base,cap,line,hot])
 show(plate,9.,10.53)
 data=json.loads((P/'sections.json').read_text(encoding='utf-8'))
 for row in data:
  k,low,high,start,span=[row[x] for x in ['id','low','high','begin','span']]
  dz=high-low
  shell=obj('level%02d'%k,'第 %02d 段 · 梁柱与窗框'%(k+1),[cap,pane,trim,cover])
  shell.location.z=low
  wall=start+(.213 if k==0 else .153 if k<7 else .116 if k<10 else .064)
  key(shell,'scale',[(wall-.072,(1.,1.,.0001)),(wall,(1.,1.,.044)),(wall+span*.86,(1.,1.,1.))])
  show(shell,wall-.035,cutoff)
  if k>=10:continue
  frame=obj('pier%02d'%k,'钢筋定位 · %02d'%(k+1),[form])
  frame.location.z=low+.14
  caprow=obj('deck%02d'%k,'楼板边线 · %02d'%(k+1),[trim,form,line,hot])
  key(frame,'scale',[(start-.05,(1.,1.,.001)),(start,(1.,1.,.18)),(start+span*.74,(1.,1.,dz+.45)),(start+span,(1.,1.,dz+.44))])
  show(frame,start-.014,wall+span*.91)
  key(caprow,'location',[(start-.022,(0.,0.,low+.142)),(start+span*.9,(0.,0.,high+.034))])
  show(caprow,start-.014,wall+span)
  caprow.visible_shadow=False
