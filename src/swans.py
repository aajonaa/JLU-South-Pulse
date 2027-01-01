"""Two independently sculpted swimming swans. Y points to the bill, Z=0 is lake level."""
import bpy,math
from mathutils import Vector
from math import cos,sin,pi,tau,sqrt
import numpy as np
from campus import N,L,M,F,param,key
from scan import C,mesh,Graph
class Sculpt:
 def __init__(self):
  self.pts=[];self.faces=[];self.tones=[]
 def band(self,rows,mat):
  s0=len(self.pts);n=len(rows[0])
  for i,row in enumerate(rows):
   self.pts.extend([tuple(u) for u in row])
   if not i:continue
   j0=s0+(i-1)*n
   for j in range(n):
    a,b=j0+j,j0+(j+1)%n
    self.faces.extend([(a,a+n,b),(b,a+n,b+n)])
    k=mat if isinstance(mat,int)else mat(i,j)
    self.tones.extend([k,k])
 def oval(self,p,r,k,tilt=0,n=24,nv=14):
  # Cross sections normal to the long axis.
  a,b,c=r
  rings=[]
  for i in range(nv+1):
   phi=pi*i/nv-pi*.5
   row=[]
   for j in range(n):
    theta=tau*j/n
    v=a*cos(phi)*cos(theta);y=b*sin(phi);z=c*cos(phi)*sin(theta)
    row.append(Vector(p)+Vector((v,y*cos(tilt)-z*sin(tilt),z*cos(tilt)+y*sin(tilt))))
   rings.append(row)
  self.band(rings,k)
 def pipe(self,vs,mat,n=20,s=4):
  # A transported transverse frame keeps the throat round as the tangent turns.
  p=[np.array(v)for v in vs]
  points=[]
  for i in range(len(p)-1):
   a=p[max(0,i-1)];b=p[i];c=p[i+1];d=p[min(i+2,len(p)-1)]
   for j in range(s):
    t=j/s
    points.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t**2+(-a+3*b-3*c+d)*t**3))
  points.append(p[-1])
  rings=[];last=Vector((1.,0.,0.))
  for j,w in enumerate(points):
   i=Vector(points[min(j+1,len(points)-1)][:3]-points[max(0,j-1)][:3]).normalized()
   side=(last-i.dot(last)*i).normalized()
   up=side.cross(i).normalized();last=side
   x,y,z,r,h=w
   row=[Vector((x,y,z))+side*max(r,.00012)*cos(tau*l/n)+up*max(h,.00012)*sin(tau*l/n) for l in range(n)]
   rings.append(row)
  self.band(rings,mat)
 def body(self,dark):
  self.pipe([(0,-.767,.174,.005,.009),(0,-.666,.15,.087,.066),(0,-.47,.093,.209,.147),(0,-.218,.085,.296,.222),(0,.079,.086,.302,.238),(0,.277,.09,.249,.208),(0,.427,.11,.173,.171),(0,.501,.16,.069,.082),(0,.505,.177,.008,.004)],0,32,6)
  self.oval((0,.291,.165),(.196,.205,.18),0,tilt=.46)
  for side in (-1,1):
   self.oval((side*.139,-.084,.184),(.167,.433,.146),1,tilt=-.104,n=36,nv=19)
   for layer in range(3):
    for k in range(14-layer*2):
     q=k/(13.-2*layer)
     # Folded flight feathers taper towards the fan of primaries and secondaries.
     h=.146+.18*q+.019*layer;u=(.308-.133*q*q-.015*layer)*side
     y=-.078-.287*(1-q)**.68+.142*layer
     lead=min(.358,y+.269+.117*q)
     c=2+(k+layer)%3
     if dark and k<2 and layer==0:c=5
     length=.289-.041*layer+.029*sin(k*.87)
     vs=[(u*.58,lead,h-.087,.009,.009),(u*.93,lead*.6+y*.4,h-.028,.033,.043),(u,y,h,.038,.041),(u*.83,y-length*.62,h+.013+.044*q,.033,.033),(u*.622,y-length*.92,h+.028+.117*q*q,.019,.023),(u*.579,y-length,h+.027+.149*q*q,.002,.002)]
     self.pipe(vs,c,9,2)
   for k in range(6):
    u=.108+(.057*k)
    self.pipe([(side*(.134-.008*k),.17-u*.37,.27,.016,.02),(side*(.144-.013*k),-.16,.34+.027*k,.062,.043),(side*.11,-.31-u*.58,.343+.014*k,.036,.02),(side*.077,-.437-u*.49,.336+.016*k,.001,.002)],1+k%4,11,3)
 def neck(self,dark):
  lean=-.046 if dark else .0
  delta=.047 if dark else 0.
  p=[(0,.274,.073,.144,.151),(0,.373,.245,.143,.143),(0,.406,.388,.101,.091),(lean*.4,.379,.521,.076,.072),(lean*.84,.322,.67,.064,.07),(lean,.323,.798+delta,.062,.064),(lean,.368,.897+delta,.061,.062),(lean,.458,.935+delta,.067,.071),(lean,.552,.925+delta,.059,.069)]
  self.pipe(p,0,28,6)
  self.oval((lean,.53,.927+delta),(.082,.123,.087),1,-.153,30,16)
  self.oval((lean,.591,.921+delta),(.0648,.095,.051),0,-.238,25,12)
  z=.922+delta
  # Black mask, bill saddle, nostrils and the small white spot in each eye.
  for side in (-1,1):
   def eye(dx,dy,dz):return (lean+side*dx,.585+dy,z+dz)
   self.oval(eye(.0623,.022,.0015),(.016,.0602,.023),6,-.19)
   self.oval(eye(.069,-.013,.011),(.0115,.0115,.0115),7)
   self.oval(eye(.078,-.008,.0155),(.00225,.0026,.0025),5)
  self.oval((lean,.638,z+.013),(.054,.051,.035 if dark else .047),6,tilt=-.4)
  self.pipe([(lean,.615,z-.014,.049,.032),(lean,.673,z-.021,.047,.036),(lean,.728,z-.049,.037,.024),(lean,.768,z-.059,.036,.018),(lean,.782,z-.061,.029,.012),(lean,.79,z-.063,.004,.005)],8,24)
  self.pipe([(lean,.649,z-.044,.021,.013),(lean,.743,z-.071,.034,.006),(lean,.778,z-.076,.026,.006),(lean,.789,z-.072,.005,.007)],6,18)
  self.oval((lean,.783,z-.061),(.028,.014,.009),5 if dark else 6,tilt=-.25,n=18,nv=6)
  for side in [-1,1]:self.oval((lean+side*.027,.698,z-.0167),(.004,.013,.006),6,tilt=-.4,n=14,nv=8)
def materials(dark):
 colors=(['171b22','21222a','31303a','242530','2e343b','e9e5d7','111018','080a0c','ce2f24'] if dark else ['f1eee3','fffdf2','dadbdb','e7e5da','f8f7ee','fffef2','15131c','090909','e87325'])
 out=[]
 for i,k in enumerate(colors):
  m=bpy.data.materials.new(('黑天鹅'if dark else'白天鹅')+' · '+k);m.use_nodes=True
  t=m.node_tree;p=t.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=C(k);p.inputs['Roughness'].default_value=.629 if i<6 else .289
  if i<6:
   p.inputs['Sheen Weight'].default_value=.159
   n=N(t,'TexNoise',-555,-407);g=N(t,'TexCoord',-842,-435)
   L(t,g.outputs['Object'],n.inputs[0]);n.inputs['Scale'].default_value=128;n.inputs['Detail'].default_value=2.31
   b=N(t,'Bump',-257,-426);b.inputs['Distance'].default_value=.0051;b.inputs['Strength'].default_value=.22
   L(t,n.outputs[0],b.inputs['Height']);L(t,b.outputs[0],p.inputs['Normal'])
  m.diffuse_color=C(k);out.append(m)
 return out
def make(s,dark,coll):
 tag='清湖 · '+('黑天鹅' if dark else '白天鹅')
 m=materials(dark)
 root=bpy.data.objects.new(tag+' / 游迹',None);coll.objects.link(root)
 root.empty_display_type='PLAIN_AXES';root.empty_display_size=.29
 q=Sculpt();q.body(dark);q.neck(dark)
 o=mesh(s,tag,q.pts,np.asarray(q.faces),q.tones,m,coll)
 o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),bool));o.parent=root
 o.shape_key_add(name='基准')
 k=o.shape_key_add(name='观望')
 v=np.array(q.pts);a=np.clip((v[:,2]-.32)/.63,0.,1.)**2
 v[:,0]+=a*(v[:,1]-.248)*(-.53 if dark else .553)
 v[:,1]-=a*.038
 v[:,2]-=a*np.clip(v[:,1]-.426,.0,.78)*.328
 k.data.foreach_set('co',np.float32(v).ravel())
 scale=1.08 if not dark else .989
 o.scale=(scale,)*3
 x,y,phase=((-504.89,-185.46,1.569) if dark else (-504.07,-189.392,-.78))
 # Gentle change in heading. Position is integrated along the arc, so the wake follows the body.
 for f in range(0,1406,4):
  t=f/24;u=t-37
  r=.039 if dark else .018
  yaw0=-.319 if dark else -.118
  speed=.445 if dark else .387
  yaw=yaw0-r*u
  x1=x+speed/r*(cos(yaw0)-cos(yaw))
  y1=y+speed/r*(sin(yaw0)-sin(yaw))
  root.location=(x1,y1,.163)
  root.rotation_euler.z=yaw
  root.keyframe_insert('location',frame=f);root.keyframe_insert('rotation_euler',frame=f)
  o.rotation_euler=(.011*cos(3.*t+phase),.018*sin(4.41*t+phase),.013*cos(2.86*t+phase))
  o.location.z=.008*sin(t*5.19+phase)
  o.keyframe_insert('rotation_euler',frame=f);o.keyframe_insert('location',frame=f)
  k.value=.469+.345*sin(t*2.03+phase)+.127*sin(5.4*t+phase)
  k.keyframe_insert('value',frame=f)
 return root
def trails(items):
 t=bpy.data.materials['W1C6D74'].node_tree
 bs=t.nodes.get('Principled BSDF')
 old=bs.inputs['Normal'].links[0].from_socket
 G=Graph(t);height=0.
 for j,root in enumerate(items):
  q=G.new('TexCoord',x=-2620,y=-1900-j*1473);q.object=root
  sep=G.new('SeparateXYZ',(q.outputs['Object'],))
  x=G.ab(sep.outputs[0]);y=sep.outputs[1]
  # Gravity-wave ridges and circular wavelets, both animated in object space.
  ellipse=G.vm('MULTIPLY',q.outputs['Object'],(1.,.605,0.))
  d=G.vm('DISTANCE',ellipse,(0.,-.063,0.));close=G.ramp(d,.17,.443)
  fall=G.mul(close,G.ramp(d,.382,1.44,1.,0.,True))
  phase=G.param('侧浪',[(0.,.291*j),(58.,-554.+j*.291)])
  freq=G.add(G.mul(d,31.64),phase)
  h1=G.mul(G.new('Math',(freq,),'SINE').outputs[0],fall)
  disp=G.add(x,G.mul(y,.376))
  v=G.mul(G.ramp(y,-3.83,-.957),G.ramp(y,-.466,.125,1.,0.))
  v=G.mul(G.mul(v,G.ramp(G.ab(disp),.14,.59,1.,0.,True)),G.ramp(x,.05,.37))
  n=G.mul(G.new('Math',(G.add(G.mul(disp,29.4),G.mul(phase,.52)),),'SINE').outputs[0],v)
  amp=G.add(G.mul(h1,.624),G.mul(n,.796))
  height=G.add(height,amp)
 bump=G.new('Bump');bump.inputs['Distance'].default_value=.0063;bump.inputs['Strength'].default_value=.87
 L(t,height,bump.inputs['Height']);L(t,old,bump.inputs['Normal']);L(t,bump.outputs[0],bs.inputs['Normal'])
def add(s):
 coll=bpy.data.collections.new('清湖 · 天鹅与水波');s.collection.children.link(coll)
 roots=[make(s,dark,coll)for dark in (False,True)]
 trails(roots)
