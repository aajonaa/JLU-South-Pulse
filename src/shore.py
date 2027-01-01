"""Surface-scale details along the photographed Qing Lake shore. Keeps the mapped outline and roof silhouette."""
import bpy,numpy as np
from math import sin,cos,pi,sqrt,exp,atan2
from mathutils import Vector
from random import Random
from scan import C
from florist import Batch
from campus import key
tau=2*pi
# Local segment of the OSM lake edge, consistent with the diffuse water mesh.
bank=[(-537.05,-194.39),(-533.34,-190.69),(-528.93,-188.46),(-524.10,-188.46),(-517.45,-188.71),(-510.98,-186.90),(-507.53,-182.60),(-504.51,-178.05),(-504.08,-171.93),(-504.49,-162.15),(-504.94,-157.90)]
origin=np.array([-520.08215,-172.87579])
def local(x,y,z=0.):return Vector((x-origin[0],y-origin[1],z))
class Work(Batch):
 def __init__(self):
  super().__init__()
 def segments(self,p1,p2,w,h,m):
  a=Vector(p1);b=Vector(p2);t=(b-a).normalized()
  u=Vector((0.,0.,1.)).cross(t)
  if u.length<.0001:u=t.orthogonal()
  u.normalize()
  v=t.cross(u).normalized()
  corners=[u*(j*w)+v*(k*h) for j,k in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]]
  lo=[self.vertex(a+x)for x in corners];hi=[self.vertex(b+x)for x in corners]
  self.connect(lo,hi,m,True)
  self.tri(lo[0],lo[2],lo[1],m);self.tri(lo[0],lo[3],lo[2],m)
  self.tri(hi[0],hi[1],hi[2],m);self.tri(hi[0],hi[2],hi[3],m)
 def leaf(self,base,end,bow,half,normal,m,n=4,fold=.38):
  p=Vector(base);d=Vector(end)-p
  a=Vector(normal);u=d.cross(a).normalized()
  v=u.cross(d).normalized();bow=Vector(bow)
  prev=None
  for i in range(n+1):
   k=i/n
   ctr=p+d*k+bow*(4*k*(1-k))
   width=half*(.014+sin(k*pi)**.784*(1.225-k*.515))
   ids=[self.vertex(ctr+u*j*width+v*abs(j)*fold*width)for j in (-1,0,1)]
   if prev:self.connect(prev,ids,m)
   prev=ids
def surface(label,hex,rough=.65,scale=0.,trans=.0,spec=.26,detail=.0032,emission=.025):
 m=bpy.data.materials.new('清湖 · '+label);m.use_nodes=True
 n=m.node_tree.nodes;link=m.node_tree.links.new
 p=n['Principled BSDF'];out=n['Material Output'];out.location=(527,210)
 p.location=(30,190);base=C(hex)
 m.diffuse_color=base
 p.inputs['Base Color'].default_value=base;p.inputs['Roughness'].default_value=rough
 p.inputs['Specular IOR Level'].default_value=spec
 p.inputs['Emission Color'].default_value=base;p.inputs['Emission Strength'].default_value=emission
 m.cycles.emission_sampling='NONE'
 if scale:
  t=n.new('ShaderNodeTexCoord');t.location=(-1204,215)
  q=n.new('ShaderNodeTexNoise');q.location=(-873,227)
  q.inputs['Scale'].default_value=scale;q.inputs['Roughness'].default_value=.632;q.inputs['Detail'].default_value=5.3
  link(t.outputs['Object'],q.inputs[0])
  mix=n.new('ShaderNodeMixRGB');mix.location=(-550,252)
  mix.inputs[1].default_value=C(hex,.32);mix.inputs[2].default_value=C(hex,1.51)
  link(q.outputs[0],mix.inputs[0]);link(mix.outputs[0],p.inputs['Base Color'])
  b=n.new('ShaderNodeBump');b.location=(-265,-110)
  b.inputs['Strength'].default_value=.46;b.inputs['Distance'].default_value=detail
  link(q.outputs[0],b.inputs['Height']);link(b.outputs[0],p.inputs['Normal'])
 if trans:
  tx=n.new('ShaderNodeBsdfTranslucent');tx.location=(15,395);tx.inputs['Color'].default_value=C(hex,1.26)
  v=n.new('ShaderNodeMixShader');v.location=(368,392);v.inputs[0].default_value=trans
  link(tx.outputs[0],v.inputs[2]);link(p.outputs[0],v.inputs[1]);link(v.outputs[0],out.inputs[0])
 return m
def add(s):
 rng=Random(5121);U=rng.uniform;choice=rng.choice
 C0=bpy.data.collections.new('清湖 · 檐下与水岸');s.collection.children.link(C0)
 M=Work();mats=[]
 def addm(*a,**kw):
  mats.append(surface(*a,**kw));return len(mats)-1
 def commit(label,sm=False):
  o=M.build(s,label,mats,C0);o.location=(*origin,0.);o.rotation_euler.z=0.
  if not sm:o.data.polygons.foreach_set('use_smooth',np.zeros(len(o.data.polygons),'?'))
  return o
 def group(text,hexes,*a,**kwargs):return [addm(text+' '+str(i+1),v,*a,**kwargs)for i,v in enumerate(hexes)]
 eave=addm('檐板','6d4027',.57,6.,detail=.0031)
 wood=addm('暖木','925938',.471,9.1,detail=.0021)
 cedar=addm('抹角','af7948',.53,14.1)
 pin=addm('金棕色扣件','b6894f',.338,36.,spec=.467)
 base=addm('青灰色石阶','827d70',.813,53.,detail=.0071)
 light=addm('浅石','ccbb9f',.537,43.)
 white=addm('粉白','e4d6bc',.576,19.)
 rail=addm('围栏','55392a',.429,6.)
 roof=addm('屋面起脊','4f6372',.416,104.)
 seam=addm('沟缝','283741',.693,51.)
 coping=addm('金属包边','a5a79d',.452,36.)
 # Retain the OSM-linked pavilion. Carve its existing volumes visually into shafts, plinths and seats.
 house=bpy.data.objects['校舍 1473873902']
 for j,new in enumerate([base,light,roof,roof,white,pin]):house.data.materials[j]=mats[new]
 def point(a,r,h):return Vector((cos(a)*r,sin(a)*r,h))
 def sweep(r,h,w,b,m):
  for j in range(12):
   a=j*pi/6;c=a+pi/6
   M.segments(point(a,r,h),point(c,r,h),w,b,m)
 for r,h,w,d,m in [(6.811,4.46,.077,.1,rail),(6.826,4.583,.064,.137,eave),(6.838,4.671,.089,.049,cedar),(6.849,4.754,.093,.135,white),(6.856,4.842,.117,.061,coping),(6.865,4.876,.087,.023,seam),(5.028,4.31,.292,.265,eave),(5.047,4.158,.317,.06,cedar),(5.086,4.043,.287,.086,wood),(5.103,3.827,.088,.061,eave),(5.127,3.752,.089,.032,cedar),(5.133,3.721,.076,.034,wood),(.876,6.674,.068,.088,coping),(.871,6.961,.073,.065,pin)]:sweep(r,h,w,d,m)
 # Broad roof seams and narrow joint lines down the standing ribs.
 for j in range(12):
  a=j*pi/6;b=a+pi/6
  for u in range(8):
   t=u/8
   def at(r,z):return point(a,r,z).lerp(point(b,r,z),t)
   for r1,z1,r2,z2 in [(6.85,4.827,3.424,5.547),(3.424,5.547,.784,6.727)]:
    v=at(r1,z1);w=at(r2,z2)
    M.segments(v,w,.053 if not u else .019,.033 if not u else .016,coping if not u else seam)
  for i in range(8):
   t=(i+.5)/8
   M.segments(point(a,4.94,4.323).lerp(point(b,4.94,4.323),t),point(a,6.75,4.385).lerp(point(b,6.75,4.385),t),.077,.135,wood)
  for r,z,thick,h,ink in [(5.042,.675,.56,.23,base),(5.042,.828,.491,.077,light),(5.042,.903,.42,.078,base),(5.042,.959,.385,.048,light),(5.042,1.013,.33,.059,eave),(5.042,1.08,.321,.047,cedar),(5.042,3.655,.32,.054,wood),(5.042,3.715,.381,.062,eave),(5.042,3.822,.407,.165,cedar),(5.042,3.938,.47,.075,wood),(5.042,4.06,.541,.16,eave)]:
   M.segments(point(a,r-thick*.5,z),point(a,r+thick*.5,z),thick,h,ink)
  for k in range(12):
   v1=(k+.1)/12;v2=(k+.92)/12;mid=(v1+v2)*.5
   def along(t,h,r=5.042):
    return point(a,r,h).lerp(point(b,r,h),t)
   M.segments(along(v1,3.984),along(mid,3.817),.039,.038,wood)
   M.segments(along(mid,3.817),along(v2,3.984),.039,.038,wood)
  # A pair of sitting areas between each two entrances.
  if j not in (0,3,6,9):
   for rr in (4.689,4.795,4.901,5.007,5.113):
    M.segments(along(.12,.999,rr),along(.88,.999,rr),.098,.055,wood)
   for zz in (1.142,1.377,1.539):
    M.segments(along(.064,zz,5.084),along(.936,zz,5.084),.069,.089,rail if zz!=1.539 else wood)
   for i in range(11):
    k=.1+i*.08
    M.segments(along(k,1.145,5.087),along(k,1.504,5.087),.032,.034,wood)
   for k in (.159,.842):
    M.segments(along(k,.745,4.633),along(k,.745,5.125),.108,.405,base)
    M.segments(along(k,1.,5.063),along(k,1.556,5.063),.062,.063,rail)
 # Concentric steps on the original multi-sided footprint.
 xy=np.unique(np.array([v.co[:]for v in house.data.vertices])[np.array([round(v.co.z,3)==.56 for v in house.data.vertices])][:,:2],axis=0)
 if len(xy)>10:
  xy=xy-origin;xy=xy[np.argsort(np.arctan2(xy[:,1],xy[:,0]))]
  if abs(xy).max()<8.:
   row=M.stack([([(x*f,y*f,h)for x,y in xy],k) for f,h,k in [(1.095,.135,base),(1.095,.276,base),(1.093,.294,light),(1.05,.294,light),(1.05,.416,base),(1.048,.43,light),(1.001,.43,light),(1.001,.536,base),(1.003,.549,base),(1.002,.576,light),(.995,.581,light)]])
   M.cap(row,(0,0,.581),base)
 commit('清湖 · 亭檐、坐凳与石阶')
 # Lower the distant-shot, low-polygon shoreline dressing inside the area receiving new meshes.
 old=bpy.data.objects['入秋 · 行人 水岸与灌木']
 me=old.data;mat=np.empty(len(me.polygons),'i');me.polygons.foreach_get('material_index',mat)
 vid=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',vid)
 start=np.empty(len(me.polygons),'i');me.polygons.foreach_get('loop_start',start)
 v=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',v);v.shape=(-1,3)
 flags=((mat>=29)&(mat<=41)).repeat(np.diff(np.r_[start,len(vid)]))
 pids=np.unique(vid[flags])
 world=np.array(old.matrix_world);w=v[pids]@world[:3,:3].T+world[:3,3]
 x,y,z=w.T
 replace=(x>-538.77)&(x<-501)&(y>-196.)&(y<-158.15)&(z<2.75)
 v[pids[replace]]+=np.linalg.inv(world[:3,:3])[:,2]*(-3.1)
 me.vertices.foreach_set('co',v.ravel());me.update()
 stones=group('花岗岩',['837b6b','736e5c','938777','606057','968979','8c8171','999383','807c72'],.725,14.9,detail=.024,spec=.41)
 granite=group('水边片石',['747065','55524b','918777','7e796d','898476'],.659,9.3,detail=.026,spec=.472)
 # keep outlines softly angular; no perfect ellipsoids
 UP=Vector((0.,0.,1.))
 def curve(k):
  for a,b in zip(bank,bank[1:]):
   A=local(*a);B=local(*b);t=B-A;d=t.length;t.normalize()
   if k<=d:break
   k-=d
  return A+t*k,t,t.cross(UP)
 def stone(p,r,width,height,u,tilt,m,small=False):
  v=UP.cross(u);a,b,c,d=(U(0,tau) for i in range(4))
  sides=10 if small else 17;nr=6 if small else 10
  power=U(.537,.948)
  def smooth(x):return (1 if x>=0. else -1)*(abs(x)**power)
  prev=None
  for i in range(nr+1):
   lat=(i/nr-.5)*pi*.98;z=smooth(sin(lat));f=smooth(cos(lat))
   ids=[]
   for j in range(sides):
    x=tau*j/sides
    R=1+U(-.058,.052)+.15*sin(x*3+a+.481*z)+.093*sin(x*2+b-1.*z)+.096*sin(x*5+c+.781*z)
    h=(z*(1+.075*sin(x*3+a)*f)+tilt*smooth(cos(x))*f+.105*sin(x+d)*f)*height
    ids.append(M.vertex(p+u*(r*(f*R*smooth(cos(x))+.113*z))+v*(width*f*smooth(sin(x))*R)+UP*h))
   if prev:M.connect(prev,ids,m,True)
   prev=ids
  M.cap(ids,p+UP*height+u*(.113*r),m)
 k=.013
 while k<60.1:
  P,T,N=curve(k)
  slow=.607 if 26.2<k<34.3 else 1.
  radius=U(.203,.618)
  p=P+N*U(-.047,.175)+UP*U(.146,.22)
  axis=(T+N*U(-.454,.515)).normalized()
  stone(p,radius,radius*U(.522,1.231),U(.20,.253)+U(.0,.32)*slow,axis,U(-.487,.439),choice(stones))
  for j in range(rng.randint(1,5)):
   sp=p+N*U(.203,.495)+T*U(-.507,.362)
   sz=U(.074,.224)
   stone(sp,sz,sz*U(.665,1.122),sz*U(.526,.948),T,U(-.439,.539),choice(granite),True)
  k+=radius*U(1.072,1.916)
 commit('清湖 · 水边石隙',True)
 leaves=group('菖蒲',['919b47','a3aa55','abb94f','77a14c','778c3a','5b762c','84963f','c3ae5b','6d8937'],.534,0.,.159)
 straw=group('苇梢',['86632e','b99859','b6753d','a17a4a'],.81,0.,.19)
 k=.06
 while k<57.9:
  height=U(.69,1.51)
  close=25.75<k<34.65
  if close:height*=.409
  for m in range(rng.randint(2,6)):
   P,T,N=curve(k+U(-.34,.4))
   center=P+N*U(.009,.507)+UP*.091
   H=height*U(.74,1.134)
   for q in range(rng.randint(20,38)):
    a=U(.0,tau);V=point(a,1,0)
    foot=center+point(a,U(.0,.154),0)
    f=U(.065,.694)
    h=H*U(.555,1.)*(1-f*.942)
    end=foot+UP*h+V*(H*f*.809)
    M.leaf(foot,end,UP*(H*f*U(.21,.423))-V*(H*U(.024,.114)),U(.007,.022)*min(1.,H*1.4),V+UP*U(-.36,.233),choice(leaves),5,.4)
   if not close and rng.random()<.571:
    for _ in range(rng.randint(1,3)):
     a=U(0.,tau);V=point(a,1.,0)
     h=H*U(.82,1.327);f=U(.052,.243)
     top=center+UP*h+V*f
     M.tube([center,center+UP*h*.53+V*f*.323,top],.006,.004,choice(leaves))
     M.tube([top,top+UP*.016+V*f*.019,top+UP*.111+V*f*.18,top+UP*.161+V*f*.247],.018,.012,choice(straw),7)
     M.tube([top+UP*.16+V*f*.245,top+UP*.216+V*f*.351],.004,.001,choice(straw))
  k+=U(.481,3.012) if not close else U(1.846,4.134)
 commit('清湖 · 菖蒲和蒲棒',True)
 pads=group('浮叶',['708836','617c30','548249','718839','567134','938a3d'],.429,46.,.131,detail=.00096,spec=.412)
 for dist in [2.,3.,6.,13.,14.,21.,23.,24.,36.,39.,44.,46.,54.]:
  P,T,N=curve(dist)
  center=P+N*U(.68,1.462)+UP*.171
  for j in range(rng.randint(4,11)):
   p=center+N*U(-.477,.416)+T*U(-.61,.52)+UP*U(-.004,.005)
   a=U(0.,tau);r=U(.054,.156);k=choice(pads)
   h=M.vertex(p);last=None
   for i in range(19):
    x=i/18*tau*.932
    V=point(a+x,r*(1+.128*cos(x)+.047*sin(x*4)),r*(.036*sin(x*5)+.087*cos(x)))
    z=M.vertex(p+V)
    if i:M.tri(h,last,z,k)
    last=z
 commit('清湖 · 浮叶',True)
 # Weeping willow. Leader, limb, spur and long unbranched hanging shoots, in metre units.
 bark=group('柳干',['494437','61533e','534432'],.712,5.,detail=.021)
 twig=addm('小枝','71653b',.734)
 green=group('柳叶',['738831','6e8729','506831','78883a','9ea24d','8e9e3c','596d21','70822a','5d712c'],.594,0.,.287,spec=.333,emission=.019)
 foot=local(-524.77,-184.89,0.)
 trunk=[foot+Vector(v)for v in [(0,0,0),(.023,.024,.369),(.064,-.05,.859),(.063,-.141,1.276),(-.089,-.26,1.774),(-.124,-.438,2.262)]]
 M.tube(trunk,.365,.228,bark[1],15)
 def arch(a,b,c,t):
  return a*((1-t)**2)+b*(2.*t*(1.-t))+c*(t*t)
 def fringe(top,dir,rise,reach,l,col):
  # A gentle breeze towards the lake bends the tip of each shoot.
  br=U(-.193,.168);wind=Vector((.137,-.558,.0))*U(.3,1.1);phase=U(0.,tau)
  R=UP.cross(dir);span=[top];n=max(5,round(l/.089))
  for j in range(1,n+1):
   t=j/n
   center=top+dir*(reach*(1-(1.-t)**3))+UP*(rise*4*t*(1.-t)-l*t)+wind*t**1.8+R*(br*t+.037*sin(5*t+phase))
   p=span[-1]
   span.append(center)
   for s1 in (-1.,1.):
    length=U(.091,.216)*min(1.,.649+1.31*(1.-t))
    pv=p.lerp(center,U(.15,.823))
    bdir=(R*s1*U(.35,.839)+dir*U(-.525,.466)-UP*U(.275,1.0)).normalized()
    end=pv+bdir*length
    leafcolor=choice(green) if rng.random()<.277 else col
    norm=dir+UP*U(-.72,.854)
    M.leaf(pv,end,UP*length*.108,.0145*U(.731,1.42),norm,leafcolor,2,.196)
  M.tube(span,.0062,.0008,twig,3)
 for j in range(19):
  a=j*2.39996+U(-.242,.284);D=point(a,1.,0);R=UP.cross(D)
  begin=trunk[3+j%3]
  h=U(4.254,6.041) if j<12 else U(5.786,7.749)
  spread=U(2.642,4.712) if j<12 else U(.411,2.926)
  end=foot+D*(spread*.777)+UP*h
  elbow=foot+D*(spread*.116)+R*U(-.945,.845)+UP*h*.951
  limb=[arch(begin,elbow,end,m/6)for m in range(7)]
  M.tube(limb,U(.065,.137),.012,choice(bark),8)
  for i in range(5):
   t=U(.46,.746) if i<3 else U(.65,.914)
   bud=arch(begin,elbow,end,t)
   out=(D+R*U(-.822,.847)).normalized()
   top=bud+out*U(.667,1.471)+UP*U(.193,1.188)
   tip=top+out*U(.393,.82)-UP*U(.205,.818)
   M.tube([arch(bud,top,tip,i/5) for i in range(6)],.029,.0055,choice(bark),4)
   length=U(.526,.883)*(tip.z-.48) if j<12 else U(1.29,3.896)
   tint=choice(green)
   for k in range(6):
    t=.329+.124*k
    start=arch(bud,top,tip,t)
    direction=(out+R*U(-1.128,1.038)).normalized()
    L=min(start.z-.665,length*U(.487,1.288))
    fringe(start,direction,L*U(.099,.239),U(.18,.654),L,choice(green) if k%2 else tint)
 commit('清湖 · 垂柳',True)
 # Leading white swan stays in the focal plane while the camera descends, then the focus returns to the far shore.
 import campus
 cam=campus.cams['flight'];dof=cam.data.dof
 dof.aperture_blades=8
 key(dof,'use_dof',[(0.,False),(849/24,True),(907/24,False)])
 key(dof,'aperture_fstop',[(848/24,11.),(869/24,1.8),(880/24,1.21),(887/24,.923),(890/24,1.11),(893/24,2.032),(898/24,3.7),(906/24,13.)])
 key(dof,'focus_distance',[(847/24,85.),(855/24,60.6),(865/24,34.94),(870/24,24.382),(875/24,16.251),(880/24,10.994),(885/24,7.651),(887/24,6.559),(890/24,5.043),(892/24,3.966),(893/24,3.718),(895/24,6.81),(898/24,24.),(905/24,103.)])
