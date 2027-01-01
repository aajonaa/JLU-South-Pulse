"""Self-contained .blend files for the three production passes. No embedded Python drivers."""
import bpy,sys,os,math,re,json,time
from mathutils import Vector
from pathlib import Path
base=Path.cwd()
dst=base/'Rebuilt'
dst.mkdir(parents=True,exist_ok=True)
poses={
 'map':('01-Light-Scan',127,48,[(17,'斜光扫过'),(39,'题字显影'),(76,'上升'),(117,'建筑分层'),(159,'顶点采样'),(205,'锁定鼎新楼'),(219,'光圈展开')]),
 'campus':('02-South-Campus',317,64,[(24,'校名石'),(242,'建造开始'),(295,'外墙封顶'),(306,'材质扫光'),(379,'飞向连廊'),(410,'连廊出口'),(540,'树木实例'),(666,'田径场'),(811,'清湖'),(887,'黑白天鹅'),(990,'穿越南区'),(1124,'唐敖庆楼'),(1177,'夕阳'),(1209,'亮灯开始'),(1244,'亮灯完成'),(1300,'校训 · 求实创新　励志图强'),(1361,'片尾俯览')]),
 'tree':('03-Elm',565,14,[(536,'显影'),(574,'树木实例'),(609,'移出')])
}
def caption(s,kind):
 txt=bpy.data.texts.new('从校名石出发 · 说明.txt')
 h=['吉林大学前卫南区  |  从校名石出发','', '这一份保存了实际用于制作影片的 3D 场景与动画。','编辑使用 Blender 4.5。每秒 24 帧，第一帧记为 0。','在时间轴选择标记，按数字键盘 0 到相机视图，F12 查看相应的渲染层。','浏览采用实体模式，材质、灯光与光效请看渲染结果。','片头光圈、外墙扫光、片中文字、调色和配乐在后期完成。','']
 if kind=='map':
  h+=['这是一条独立的动画。F39 看校名石，F127 看分层地图，F214 看鼎新楼的平面轮廓。','灯光晕由后期叠加。']
 elif kind=='campus':
  h+=['时间轴同时保留校名石机位、南区飞行和校训近景。','F219 到 F315 可见建造过程。实际影片用了同机位的白模与完成楼体两个渲染层，按移动的边界合成。','本文件便于观察两段的动画，F307 直接切到完整楼体。','F887 从水面掠过。F1177 到 F1276 是日落。F1361 是片尾。','镜头中的校园是艺术重建。教学楼与树木数量是制作时的场景统计。']
 else:h+=['白榆来自南区工程中的树木原型，带透明通道。']
 h+=['','© OpenStreetMap contributors, ODbL 1.0   https://www.openstreetmap.org/copyright','EOxCloudless by EOX IT Services GmbH   https://cloudless.eox.at/','Contains modified Copernicus Sentinel data 2016, CC BY 4.0   https://creativecommons.org/licenses/by/4.0/','HDRIs and surface textures from Poly Haven   https://polyhaven.com/license']
 txt.write('\n'.join(h))
def display(s,kind):
 for ob in list(s.objects):
  if ob.type=='CAMERA' and ob!=s.camera and all(m.camera!=ob for m in s.timeline_markers):
   bpy.data.objects.remove(ob,do_unlink=True)
   continue
  ob.select_set(False)
  if ob.type!='MESH' or not ob.animation_data or not ob.animation_data.action:continue
  curve=ob.animation_data.action.fcurves.find('hide_render')
  if not curve:continue
  seq=[(int(pt.co[0]),bool(pt.co[1]))for pt in curve.keyframe_points]
  for i,v in seq:
   ob.hide_viewport=v;ob.keyframe_insert(data_path='hide_viewport',frame=i)
 for m in bpy.data.materials:
  tag=m.name.split('.')[0]
  k=re.match('^[a-zA-Z]?([0-9a-fA-F]{6})$',tag)
  if k:
   h=k[1];m.diffuse_color=tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1.,)
  elif kind=='map':
   n=tag.split(' / ')[-1].lower()
   if n in ('granite','ink','plinth','shell','print','seed','light'):m.diffuse_color=(.97,.535,.138,1.)
   elif n in ('land','skygrid'):m.diffuse_color=(.041,.088,.115,1.)
   else:m.diffuse_color=(.13,.591,.659,1.)
  else:
   n=next((n for n in m.node_tree.nodes if n.type in ('BSDF_PRINCIPLED','BSDF_DIFFUSE','EMISSION')),None) if m.use_nodes else None
   if n and not n.inputs[0].is_linked:m.diffuse_color=n.inputs[0].default_value
 for space in [a.spaces.active for a in bpy.context.screen.areas if a.type=='VIEW_3D']:
  space.camera=s.camera;space.region_3d.view_perspective='CAMERA';space.region_3d.view_camera_zoom=12.
  space.clip_start=.086;space.clip_end=51000
  space.region_3d.view_distance=1321 if kind=='map' else 44 if kind=='tree'else 240
  space.overlay.show_overlays=False
  space.shading.type='SOLID';space.shading.color_type='MATERIAL';space.shading.light='STUDIO'
  space.shading.show_cavity=False;space.shading.show_shadows=False;space.show_gizmo=False
 bpy.context.view_layer.objects.active=s.camera
def write(kind):
 if kind=='map':
  import scan
  s=scan.build('scan')
 elif kind=='campus':
  import campus
  s=campus.build('edit')
 elif kind=='tree':
  import tree
  s=tree.build()
 name,frame,samples,marks=poses[kind]
 for f,label in marks:s.timeline_markers.new(label,frame=f)
 r=s.render;r.engine='CYCLES';r.image_settings.file_format='PNG'
 r.image_settings.color_mode='RGBA'if kind=='tree'else'RGB'
 r.film_transparent=kind=='tree';r.use_persistent_data=True
 r.threads_mode='AUTO';r.filepath='//Frames/'+kind+'/f'
 s.cycles.samples=samples;s.cycles.device='CPU';s.cycles.use_adaptive_sampling=kind=='campus'
 s.cycles.adaptive_min_samples=20;s.cycles.adaptive_threshold=.023
 s.cycles.use_auto_tile=False
 s.frame_set(frame)
 display(s,kind)
 caption(s,kind)
 s.frame_set(frame)
 bpy.data.orphans_purge(do_recursive=True)
 for lib in list(bpy.data.libraries):
  print('Library',lib.name,lib.users,flush=True)
  if not lib.users_id and not bpy.data.user_map(subset=[lib])[lib]:bpy.data.libraries.remove(lib)
 bpy.ops.file.pack_all()
 bad=[i.name for i in bpy.data.images if i.users and i.source=='FILE' and not i.packed_file]
 assert not bad and not len(bpy.data.libraries),bad
 for im in bpy.data.images:
  if im.source=='FILE' and im.packed_file:
   im.filepath_raw='//Textures/'+im.name
   for packed in im.packed_files:
    packed.filepath=im.filepath_raw
 print('SAVE',kind,len(s.objects),'at',s.frame_current,s.camera.name,flush=True)
 out=dst/(name+'.blend')
 if out.exists():raise FileExistsError('Move the previous output before rebuilding: '+str(out))
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
 print('STORED',out.name,out.stat().st_size,flush=True)
def check(kind):
 name,frame,samples,marks=poses[kind]
 bpy.ops.wm.open_mainfile(filepath=str(dst/(name+'.blend')),load_ui=False,use_scripts=False)
 s=bpy.context.scene
 assert s.render.fps==24 and s.frame_current==frame and s.camera and s.cycles.samples==samples
 bad=[]
 for im in bpy.data.images:
  if im.source!='FILE' or not im.users:continue
  if not im.packed_file or im.size[0]<1 or im.size[1]<1:bad.append(im.name)
 assert not bad,bad
 if kind=='campus':
  for i,n in [(0,'01'),(261,'02'),(317,'02'),(887,'02'),(1300,'03'),(1364,'02')]:
   s.frame_set(i);print('F',i,s.camera.name)
   assert s.camera.name.startswith(n),(i,s.camera.name)
   o=bpy.data.objects['鼎新楼'];assert o.hide_render==o.hide_viewport==(i==261)
  assert len([o for o in s.objects if o.type=='LIGHT' and o.name.startswith('路灯 ')])==315
  assert bpy.data.objects['路灯 001'].data.energy>0
  assert {o for o in s.objects if o.type=='CAMERA'}=={m.camera for m in s.timeline_markers if m.camera}
 print('OK',kind,len(s.objects),len([im for im in bpy.data.images if im.packed_file]),s.render.resolution_x,len(bpy.data.texts),flush=True)
if __name__=='__main__':
 for arg in sys.argv[1:]:
  if arg.startswith('check-'):check(arg[6:])
  else:write(arg);check(arg)
