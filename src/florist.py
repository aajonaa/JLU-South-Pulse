"""Full-size near-field landscaping for the opening camera in the Qianwei South film."""
import bpy,numpy as np
from math import sin,cos,sqrt,pi,exp
from random import Random
from optics import D
from scan import C,mesh
from mathutils import Vector
TAU=2*pi
class Batch:
 def __init__(self):
  self.v=[];self.f=[];self.k=[]
 def vertex(self,q):
  self.v.append(tuple(q));return len(self.v)-1
 def tri(self,a,b,c,k):
  self.f.append((a,b,c));self.k.append(k)
 def connect(self,a,b,k,loop=False):
  assert len(a)==len(b)
  for i in range(len(a) if loop else len(a)-1):
   j=(i+1)%len(a)
   self.tri(a[i],a[j],b[j],k)
   self.tri(b[j],b[i],a[i],k)
 def stack(self,rings):
  prev=None
  for points,mat in rings:
   row=[self.vertex(p)for p in points]
   if prev is not None:self.connect(prev,row,mat,True)
   prev=row
  return row
 def cap(self,ring,at,ink):
  c=self.vertex(at)
  for i,x in enumerate(ring):self.tri(ring[i-1],x,c,ink)
 def tube(self,P,start,end,k,n=5):
  u=Vector(P[-1])-Vector(P[0]);u.normalize()
  v=u.orthogonal().normalized();w=u.cross(v)
  self.stack([([Vector(p)+(v*cos(TAU*j/n)+w*sin(TAU*j/n))*(start+(end-start)*i/(len(P)-1))for j in range(n)],k)for i,p in enumerate(P)])
 def build(self,s,label,materials,coll):
  obj=mesh(s,label,self.v,self.f,self.k,materials,coll=coll)
  obj.data.polygons.foreach_set('use_smooth',np.ones(len(self.f),'?'))
  obj.location=D(-1,-214,0.);obj.rotation_euler.z=.592
  print('DETAIL',label,len(self.v),len(self.f),flush=True)
  self.__init__()
  return obj

def install(s):
 rnd=Random(43167)
 U=rnd.uniform;choose=rnd.choice
 for name in ('花园 · 校名石金菊与鼠尾草','校名石 · 花坛边沿的雏菊'):
  obj=bpy.data.objects.get(name)
  if not obj:raise RuntimeError(name)
  obj.hide_render=obj.hide_viewport=True
 coll=bpy.data.collections.new('校名石 · 花境与盆栽')
 s.collection.children.link(coll)
 mats=[]
 def finish(label,col,rough=.512,texture=0.,trans=0.,boost=.031):
  m=bpy.data.materials.new('近景 · '+label);m.use_nodes=True
  t=m.node_tree;n=t.nodes;l=t.links.new
  p=n['Principled BSDF']
  p.inputs['Base Color'].default_value=C(col)
  p.inputs['Roughness'].default_value=rough
  p.inputs['Specular IOR Level'].default_value=.293
  p.inputs['Emission Color'].default_value=C(col)
  p.inputs['Emission Strength'].default_value=boost
  p.location=(-150,240)
  m.diffuse_color=C(col);m.cycles.emission_sampling='NONE'
  if texture:
   tex=n.new('ShaderNodeTexCoord');tex.location=(-1100,220)
   noise=n.new('ShaderNodeTexNoise');noise.location=(-895,220)
   noise.inputs['Scale'].default_value=texture;noise.inputs['Detail'].default_value=5.7;noise.inputs['Roughness'].default_value=.658
   l(tex.outputs['Object'],noise.inputs[0])
   mix=n.new('ShaderNodeMixRGB');mix.location=(-610,260)
   mix.inputs[1].default_value=C(col,.41);mix.inputs[2].default_value=C(col,1.48)
   l(noise.outputs['Fac'],mix.inputs[0]);l(mix.outputs[0],p.inputs['Base Color'])
   relief=n.new('ShaderNodeBump');relief.location=(-478,-61)
   relief.inputs['Strength'].default_value=.277;relief.inputs['Distance'].default_value=.0019 if texture>50 else .0029
   l(noise.outputs['Fac'],relief.inputs['Height']);l(relief.outputs[0],p.inputs['Normal'])
  out=n['Material Output'];out.location=(485,276)
  if trans>0.:
   tx=n.new('ShaderNodeBsdfTranslucent');tx.location=(-90,475)
   tx.inputs['Color'].default_value=C(col,1.137)
   mix=n.new('ShaderNodeMixShader');mix.location=(224,274)
   mix.inputs[0].default_value=trans
   l(tx.outputs[0],mix.inputs[2]);l(p.outputs[0],mix.inputs[1]);l(mix.outputs[0],out.inputs[0])
  mats.append(m);return len(mats)-1
 bed=finish('石灰岩','ae9180',.675,76.)
 lip=finish('浅色花岗石','d3b8a4',.473,80.)
 dark=finish('磨边','745747',.66,38.)
 soil=finish('栽植土','30241d',.886,90.)
 clay=finish('赤陶','a55434',.602,44.)
 rim=finish('陶盆釉边','bf6d46',.358,20.)
 bark=finish('棕色叶鞘','887047',.705,52.)
 veins=finish('叶轴','819342',.569,0.,.139)
 leaf=[finish('叶片 '+str(j+1),x,.511,0,.235,.052)for j,x in enumerate(('25422b','416332','587a34','799442','456f33','1c532e','426a27','578a3e'))]
 petal=[finish('花瓣 '+str(j+1),x,.465,0,.253,.148)for j,x in enumerate(('8d061e','d80a22','f53943','b70229','c30935','af215b','c44475','d22b36','eca110','ffd427','ffec67','fff1cf','b763ba','87266d','a62e63','fff6d8'))]
 pollen=[finish('花蕊 '+str(j+1),x,.715,0,.207,.19)for j,x in enumerate(('ffb625','ffdd66','a54310','c5541e'))]
 # Continuous bowed planting bed. All units are metres, relative to the engraved slab.
 M=Batch();W=4.561
 def front(x):return -.735-1.622*sqrt(max(0.,1.-(abs(x)/W)**7.32))
 edge=[(W*sin(t),front(W*sin(t)))for t in np.linspace(-pi/2,pi/2,145)]
 edge+=[(W-.115+.115*cos(t),-.735+.115*sin(t))for t in np.linspace(0,pi/2,9)[1:]]
 edge+=[(x,-.620)for x in np.linspace(W-.115,-W+.115,87)[1:-1]]
 edge+=[(-W+.115+.115*cos(t),-.735+.115*sin(t))for t in np.linspace(pi/2,pi,9)[:-1]]
 outer=[]
 for j,(x,y) in enumerate(edge):
  a,b=edge[j-1];c,d=edge[(j+1)%len(edge)]
  r=sqrt((a-c)**2+(b-d)**2)
  outer.append((x,y,(d-b)/r,(a-c)/r))
 def layer(offset,z):return [(x+offset*u,y+offset*v,z)for x,y,u,v in outer]
 ring=M.stack([(layer(d,z),k)for d,z,k in [
  (-.015,.226,dark),(-.015,.263,dark),(-.012,.268,dark),(-.004,.271,bed),(.000,.277,bed),
  (0.,.337,bed),(.003,.342,lip),(.012,.348,lip),(.014,.353,lip),(.014,.366,lip),(.012,.370,lip),(.007,.372,lip),
  (-.049,.372,lip),(-.053,.370,lip),(-.055,.365,lip),(-.055,.345,dark)]])
 M.cap(ring,(0.,-1.52,.351),soil)
 M.build(s,'石材花池 · 弧线与磨边',mats,coll)
 # Four tapered terracotta planters. The spreading fronds are built from paired leaflets.
 def blade(origin,delta,normal,arc,width,k,steps=7,fold=.32):
  origin=Vector(origin);delta=Vector(delta)
  tangent=delta.cross(Vector(normal));tangent.normalize()
  up=tangent.cross(delta).normalized()
  pp=None
  for m in range(steps+1):
   a=m/steps
   d=sin(a*pi)
   half=width*(.012+(.96*d**.83)*(1.21-.41*a))
   q=origin+delta*a+Vector((0.,0.,4.*arc*a*(1-a)))
   row=[M.vertex(q+tangent*(j*half)+up*(abs(j)*half*fold))for j in (-1,0,1)]
   if pp:M.connect(pp,row,k)
   pp=row
 for side in (-1.,1.):
  for ix,(dx,y)in enumerate([(5.05,-.106),(5.786,.037)]):
   x=side*dx;fac=1.032 if ix==0 else .938
   def circle(r,h):
    z=.245+h*fac
    return [(x+r*cos(a)*fac,y+r*sin(a)*fac,z)for a in np.arange(56)*(TAU/56.)]
   ring=M.stack([(circle(r,z),k)for r,z,k in [
    (.133,0,clay),(.144,.008,clay),(.145,.014,clay),(.143,.023,clay),(.142,.028,clay),
    (.196,.281,clay),(.198,.285,clay),(.202,.286,rim),(.204,.291,rim),(.203,.294,rim),
    (.200,.298,clay),(.205,.317,clay),(.211,.320,rim),(.225,.322,rim),(.231,.328,rim),
    (.231,.375,rim),(.225,.381,rim),(.211,.382,rim),(.201,.38,rim),(.196,.377,rim),(.194,.33,clay)]])
   h=.245+.332*fac
   M.cap(ring,(x,y,h+.027),soil)
   base=Vector((x,y,h))
   for j in range(17):
    t=j*2.39996+rnd.random()*.32+ix+side*.356
    d=Vector((cos(t),sin(t),0));ang=Vector((-sin(t),cos(t),0));z=Vector((0,0,1.))
    r=(j+.5)/17.
    size=fac*U(.89,1.08)
    reach=(.148+.464*r)*size;rise=(1.364-.947*(r**1.95))*size
    root=base+d*(.012+.033*r)
    def stem(q):
     return root+d*(reach*(q**1.782))+z*(q*rise+(.27+.102*r)*sin(q*pi)*q**.78)
    M.tube([stem(q)for q in np.linspace(0,.315,8)],.015,.0083,bark,6)
    M.tube([stem(q)for q in np.linspace(.299,1,15)],.0086,.0015,veins,5)
    sway=U(.75,1.16);color=choose([leaf[0],leaf[1],leaf[4],leaf[6],leaf[5]])
    for k in range(14):
     a=k/13.
     for fb in (-1,1):
      loc=.345+.617*a+U(-.009,.005)
      origin=stem(loc)
      length=(.097+.159*sin(a*pi)**.66)*sway*U(.855,1.03)
      tangent=(stem(loc+.015)-stem(loc-.015)).normalized()
      tip=(ang*(fb*U(.65,.875))+tangent*(.35+.374*a)-z*(.314+.214*r)+d*.069)*length
      shade=color if rnd.random()>.31 else choose(leaf[1:6])
      blade(origin,tip,(0,0,1),length*(.163+.061*r),U(.0083,.0163),shade,7,-.32)
    blade(stem(.952),stem(1.09)-stem(.952),ang,.0041,.012,color,7,.22)
 M.build(s,'四季青 · 赤陶盆与羽状复叶',mats,coll)
 # Inclined daisy heads. Alternate petal lengths, tint and curl for the two whorls.
 def flower(x,y,h,size,palette,style):
  origin=Vector((x,y,h))
  normal=Vector((U(-.51,.51),U(-.916,-.16),U(.25,.93))).normalized()
  tangent=normal.cross(Vector((1.,0.,0.))).normalized()
  bit=normal.cross(tangent).normalized()
  theta=U(0,TAU)
  col=choose(palette);side=choose(palette)
  n=rnd.randint(9,14)if style!=1 else rnd.randint(12,16)
  for whorl in range(2):
   for l in range(n):
    a=theta+TAU*(l+.47*whorl+U(-.094,.09))/n
    d=tangent*cos(a)+bit*sin(a);k=bit*cos(a)-tangent*sin(a)
    r=size*U(.893,1.15)*(1-.245*whorl)
    curl=U(-.14,.19)+.143*whorl
    width=r*U(.32,.452)
    ink=col if rnd.random()>.335 else side
    prev=None
    for b,w,z in [(.084,.104,.012),(.47,.742,.092),(.81,1.,.227),(.967,.681,.243),(1.01,.267,.211)]:
     c=origin+d*(r*b)+normal*(r*(z+curl*b*b+.082*whorl))
     half=width*w
     row=[M.vertex(c+k*(half*j)+normal*(half*.214*abs(j)))for j in (-1,0,1)]
     if prev:M.connect(prev,row,ink)
     prev=row
  inner=choose([pollen[0],pollen[1],pollen[0]])if style!=1 else pollen[2]
  core=M.stack([([origin+size*((tangent*cos(a)+bit*sin(a))*rr+normal*zz)for a in np.arange(11)*TAU/11],tone)
    for rr,zz,tone in [(.29,.023,pollen[2]),(.283,.126,pollen[3]),(.212,.202,inner),(.146,.228,inner)]])
  M.cap(core,origin+normal*(size*.263),inner)
 def plant(x,y,loc,j):
  reach=U(.078,.164)
  base=Vector((x,y,.34))
  h=.478+loc*.233+U(-.043,.044)
  h-=.031*exp(-x*x*.542)*loc
  dx=U(-.024,.024);dy=U(-.021,.021)
  M.tube([base,(x+dx*.48,y+dy*.48,(h+.35)*.5),(x+dx,y+dy,h)],.0031,.0018,veins,4)
  for a in range(rnd.randint(7,10)):
   theta=U(-.4,.4)+a*2.4
   v=(a+.3)/10.
   root=base+Vector((dx*v,dy*v,(h-.343)*v*.844))
   length=reach*U(.68,1.02)
   delta=(cos(theta)*length,sin(theta)*length,U(-.051,.019)+v*.078)
   blade(root,delta,(0,0,1),length*.36,U(.0181,.0364),choose(leaf),4,.396)
  if rnd.random()<(.34 if loc<.3 else .22):return
  palette=[[12,13,13,14,14],[5,6,12,13,14],[5,6,12,14],[8,9,9,10],[1,1,2,3,7],[0,0,1,1,2,3]]
  style=(0 if loc<.141 else 1 if loc<.255 else 2 if loc<.361 else 3 if loc<.631 else 4 if loc<.777 else 5)
  pal=palette[style]
  if rnd.random()<.019:pal=[10,11,15]
  r=U(.021,.043) if loc<.361 else U(.031,.052)
  flower(x+dx,y+dy,h,r,[petal[i]for i in pal],int(style==3))
 # The front row follows the full arc, without stepped corners.
 for j in range(13):
  loc=(j+.62)/13
  n=82 if j%2==0 else 81
  for i in range(n):
   x=-4.346+(i+.5)*8.692/n+U(-.027,.027)
   a=front(x)+.042;b=-.642
   y=a+(b-a)*loc+U(-.035,.035)
   plant(x,y,loc,j)
 M.build(s,'雏菊与金盏菊 · 叶脉与花冠',mats,coll)
 # Fine grass in the close strip just outside the plinth, tapering the density upstage.
 turf=[]
 for i,col in enumerate(('4a6429','607535','495d24','74933b','667f3a','8f9d41')):
  turf.append(finish('草尖 '+str(i),col,.72,0.,.34,.071))
 rng=np.random.default_rng(4109)
 spots=rng.uniform([-11.,-6.411],[11.,3.7],size=(138400,2))
 x,y=spots.T
 mask=(y < -2.85) | (abs(x)>6.526) | (y>2.862)
 x,y=x[mask],y[mask]
 grade=np.clip(1.212-.103*np.maximum(.0,y+4.1),.35,1.)
 n=len(x)
 blade=rng.uniform(.016,.046,n)*grade
 ground=rng.uniform(.057,.064,n)
 thickness=rng.uniform(.0017,.0054,n)
 dirn=rng.uniform(-pi,pi,n)
 x1=thickness*np.cos(dirn);y1=thickness*np.sin(dirn)
 wind=blade*(.285+.115*np.sin(x*6.-y)+rng.normal(0.,.249,n))
 drift=blade*rng.normal(.0,.169,n)
 inds=np.arange(n,dtype='i')*5
 pts=np.stack((np.column_stack((x-x1,y-y1,ground)),np.column_stack((x+x1,y+y1,ground)),np.column_stack((x+wind*.32+x1*.77,y+drift*.38+y1*.77,ground+blade*.576)),np.column_stack((x+wind*.32-x1*.77,y+drift*.38-y1*.77,ground+blade*.576)),np.column_stack((x+wind,y+drift,ground+blade))),axis=1).reshape(-1,3)
 f=(inds[:,None,None]+np.array([[0,1,2],[2,3,0],[3,2,4]],'i')[None,:,:]).reshape(-1,3)
 ix=rng.integers(0,len(turf),n,dtype='i')
 o=mesh(s,'草尖 · 校名石前的剪草带',pts,f,np.repeat(ix,3),mats=[mats[t]for t in turf],coll=coll)
 o.location=D(-1,-214,0.);o.rotation_euler.z=.592
 o.data.polygons.foreach_set('use_smooth',np.ones(len(f),'?'))
 # The granite plane is in focus, with a modest falloff to the red facade.
 for cam in [o for o in s.objects if o.type=='CAMERA'and o.name.startswith('01 /')]:
  cam.data.dof.use_dof=True;cam.data.dof.aperture_fstop=1.95
  cam.data.dof.aperture_blades=9
  focus=Vector(D(-1.,-214.69,1.31))
  for i in (-1,0,12,24,32,39):
   s.frame_set(i)
   cam.data.dof.focus_distance=(cam.matrix_world.translation-focus).length
   cam.data.dof.keyframe_insert(data_path='focus_distance',frame=i)
 s.frame_set(0)
