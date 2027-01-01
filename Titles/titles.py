"""Live captions, tracked survey labels and typography. Master coordinate system is 3840 × 2160."""
from pathlib import Path
from functools import lru_cache
import math,json
import cv2 as cv
import numpy as np
from PIL import ImageFont,ImageDraw,Image
from optics import D,project
from math import sin,cos
cv.setNumThreads(2)
W,H=3840,2160
INK='#fbfcfc'; GOLD='#ffcf70'; LIGHT='#ffe098'; NAVY='#050a13'; PALE='#f4f3ef'
def eq(t):return min(1,max(0,t))
def smooth(t):
 v=eq(t);return v*v*(3-2*v)
def between(t,a,b):return smooth((t-a)/(b-a))
def gate(t,start,a,b,end):
 if t<start or t>=end:return 0.
 return between(t,start,a)*between(t,end,b)
def out(t):return 1-(1-eq(t))**3
def bgr(color):
 if isinstance(color,str):return tuple(int(color[i:i+2],16)for i in(5,3,1))
 return color
def I(v):return np.int32(round(v))
def point(a):return tuple(round(float(v))for v in a)
root=Path('C:/Windows/Fonts')
@lru_cache(67)
def font(size,weight=700,family='Sans'):
 n={'Sans':'NotoSansSC-VF.ttf','Serif':'NotoSerifSC-VF.ttf','Display':'bahnschrift.ttf','Latin':'segoeui.ttf'}
 p=root/n[family]
 if not p.is_file():p=Path('fonts')/n[family]
 f=ImageFont.truetype(str(p),size)
 if family in ('Sans','Serif'):f.set_variation_by_axes([weight])
 if family=='Display':f.set_variation_by_axes([weight,100])
 return f
@lru_cache(152)
def type_mask(s,size,weight=700,family='Sans',spacing=0):
 f=font(size,weight,family)
 b=f.getbbox(s)
 image=Image.new('L',(max(1,round(f.getlength(s)+spacing*len(s)+size*.5+10)),round(size*2.1)))
 pen=ImageDraw.Draw(image)
 x=int(size*.145+3)
 if spacing:
  for letter in s:
   pen.text((round(x),size*1.36),letter,255,font=f,anchor='ls')
   x+=f.getlength(letter)+spacing
 else:pen.text((x,size*1.36),s,255,font=f,anchor='ls')
 rect=image.getbbox()
 if not rect:return np.zeros((size,round(f.getlength(s))),np.uint8)
 return np.array(image.crop(rect))
def blit(dst,top,x,y,alpha=1.,mask=None):
 if alpha<=.0005:return
 x=int(round(x));y=int(round(y))
 h,w=(mask.shape[:2] if mask is not None else top.shape[:2])
 a=max(0,-x);b=max(0,-y);c=min(w,dst.shape[1]-x);d=min(h,dst.shape[0]-y)
 if a>=c or b>=d:return
 view=dst[y+b:y+d,x+a:x+c]
 if isinstance(top,np.ndarray):source=top[b:d,a:c]
 else:source=np.asarray(bgr(top),np.float32)[None,None,:]
 if mask is None:
  if alpha>=.999:view[:]=source
  elif isinstance(top,np.ndarray):cv.addWeighted(view,1-alpha,source,alpha,0,dst=view)
  else:view[:]=np.clip(view*(1-alpha)+source*alpha+.5,0,255).astype('u1')
 else:
  m=mask[b:d,a:c,None].astype(np.float32)*(alpha/255.)
  view[:]=np.clip(view*(1-m)+source*m+.5,0,255).astype('u1')
def text(im,s,x,y,size,weight=700,col=INK,alpha=1.,family='Sans',align='l',spacing=0,shadow=True):
 m=type_mask(s,size,weight,family,spacing);h,w=m.shape
 if align=='m':x-=w/2
 if align=='r':x-=w
 y-=h/2
 if alpha>.001:
  if shadow:
   ex=int(round(size*.103));delta=int(.038*size)
   g=cv.copyMakeBorder(m,ex,ex,ex,ex,cv.BORDER_CONSTANT,value=0)
   blit(im,'#02040b',x-ex+delta*.35,y-ex+delta,alpha*.712,cv.GaussianBlur(g,(0,0),max(1.,.055*size)))
  blit(im,col,x,y,alpha,m)
 return w
def rect(im,x,y,w,h,col,alpha=1.,radius=0):
 if alpha<.001 or w<1 or h<1:return
 w,h=round(w),round(h);m=np.full((h,w),255,np.uint8)
 if radius:
  v=min(int(radius),int(min(w,h)*.5))
  for i in (0,w-v):
   for j in (0,h-v):
    m[j:j+v,i:i+v]=0
    cv.circle(m,(v if not i else i-1,v if not j else j-1),v,255,-1,cv.LINE_AA)
 blit(im,col,x,y,alpha,m)
def darken(im,power,y0=.545,y1=1.,side=False):
 if power<.001:return
 a=round(H*y0);b=round(H*y1)
 ramp=np.linspace(0,1.,b-a,dtype=np.float32);ramp=ramp*ramp*(3.-2*ramp)
 if side:
  x=np.clip(np.linspace(1.38,-.48,im.shape[1],dtype=np.float32),.163,1.)
  m=1.-ramp[:,None,None]*x[None,:,None]*power
 else:m=1.-ramp[:,None,None]*power
 im[a:b]=np.uint8(im[a:b]*m+.5)
def line(im,a,b,col=INK,w=3,k=1.):
 x=min(round(a[0]),round(b[0]))-w-3;y=min(round(a[1]),round(b[1]))-w-3
 m=np.zeros((round(abs(a[1]-b[1]))+2*w+8,round(abs(a[0]-b[0]))+2*w+8),np.uint8)
 cv.line(m,point(np.array(a)-(x,y)),point(np.array(b)-(x,y)),255,w,cv.LINE_AA)
 blit(im,col,x,y,k,m)
def dot(im,p,col=GOLD,r=12,k=1.):
 x,y=point(p);m=np.zeros((r*2+6,)*2,np.uint8)
 cv.circle(m,(r+3,r+3),r,255,-1,cv.LINE_AA)
 blit(im,col,x-r-3,y-r-3,k,m)
def flag(im,p,delta,title,k=1.,progress=1.,size=61,left=False):
 if k<.001:return
 p=np.array(p);target=p+np.array(delta);track=out(progress)
 middle=p+(delta[0]*(.42 if left else .39),delta[1])
 if track<=.55:
  end=p+(middle-p)*track/.55
  line(im,p,end,'#e8edf1',3,k)
 else:
  end=middle+(target-middle)*(track-.55)/.45
  line(im,p,middle,'#e8edf1',3,k);line(im,middle,end,'#e8edf1',3,k)
 dot(im,p,NAVY,17,k);dot(im,p,GOLD,12,k);dot(im,p,'#fff2d3',5,k)
 q=k*eq((track-.53)*2.3)
 if q<.001:return
 width=type_mask(title,size,750).shape[1]+size*.82
 x=target[0]-width if left else target[0];y=target[1]
 rect(im,x,y-size*.825,width,size*1.65,'#030913',q*.817,9)
 text(im,title,x+width*.5,y,size,750,INK,q,align='m')
def stamp(im,photo,desc,k):
 if k<.001 or photo is None:return
 w,h=806,454;x=3035-167+round((1-k)*129);y=156
 rect(im,x-6,y-5,w+14,h+111,'#05090e',k*.81,4)
 frame=cv.resize(photo,(w,h),interpolation=cv.INTER_AREA)
 blit(im,frame,x,y,k)
 line(im,(x,y+h+1),(x+126,y+h+1),GOLD,4,k)
 text(im,desc,x+29,y+h+52,43,645,'#f8f7ed',k,shadow=False)
def opening(im,t,pics):
 k=gate(t,-.29,-.08,3.106,3.466)
 if k>0:
  darken(im,k*.843,.527)
  shift=round((1-k)*40)
  text(im,'从这块校名石出发',188,1621+shift,66,696,LIGHT,k,spacing=3)
  text(im,'我用 Blender 重建了吉大南区',181,1826+shift,159,886,INK,k)
 if 1.37<t<3.54:stamp(im,pics.get('stone'),'校名石   /   前卫南区',gate(t,1.48,1.828,3.224,3.529))
@lru_cache(1)
def keydata():
 return {r[0]:r[1:]for r in json.loads(Path('plan/scan.json').read_text())['state']}
def roll(t,s,e):
 x=eq((t-s)/(e-s));return (1-(1-x)**2.42)
def metric(im,amount,unit,x,y,k):
 w=text(im,f'{amount:,}',x,y+(18 if amount>=1000 else 0),232,700,GOLD,k,family='Display',spacing=3)
 text(im,unit,x+w+29,y+43,83,735,INK,k)
def labels(im,i,t):
 alpha=gate(t,4.651,4.885,6.083,6.294)
 if alpha>0:
  r,r2,zh,zt,zb,k,*_=keydata()[i]
  (p,q),z=project(i,[[*D(.15,-.4)[:2],zb+k*55.3],[-476.,-204.,zh+.27]],'scan')
  flag(im,p,(-429,-205),'鼎新楼',alpha,eq((t-4.651)/.31),61,True)
  flag(im,q,(331,-211),'清湖',alpha,eq((t-4.787)/.32),61,False)
 alpha=gate(t,3.656,3.89,6.259,6.577)
 if alpha>0:
  darken(im,.867*alpha,.54,side=True)
  dy=round((1-alpha)*42)
  text(im,'楼群、水系和林荫道，逐层展开',189,1607+dy,68,694,'#fffaf4',alpha)
  metric(im,round(84*roll(t,3.775,4.489)),'组建筑模型',185,1817+dy,alpha)
  metric(im,round(5283*roll(t,3.856,4.996)),'处乔木点位',1058,1817+dy,alpha)
 alpha=gate(t,6.574,6.81,8.858,9.146)
 if alpha>0:
  darken(im,.783*alpha,.57,side=True)
  dy=round((1-alpha)*42)
  text(im,'基础场景网格，未展开树木实例',185,1597+dy,66,680,'#fffaf4',alpha)
  metric(im,round(5981141*roll(t,6.786,7.827)),'个顶点',184,1814+dy,alpha)
def credits(im,i,t):
 a=gate(t,3.682,4.11,9.28,9.86)
 b=gate(t,18.28,18.75,34.64,35.22)
 c=gate(t,39.61,40.14,52.83,53.22)+gate(t,55.39,55.75,57.51,57.96)
 k=max(a,b,c)*(.694 if t>=55.2 else 1.)
 if k>.001:
  if a:
   text(im,'© OpenStreetMap contributors',3680,2065,37,500,'#fefefe',k*.73,align='r')
  else:
   text(im,'© OpenStreetMap contributors   ·   EOxCloudless by EOX  /  CC BY 4.0',3698,2034,33,512,'#fafafa',k*.834,align='r')
   text(im,'Contains modified Copernicus Sentinel data 2016',3698,2086,31,493,'#fefefe',k*.743,align='r')
def endcard(im,t,i):
 k=gate(t,55.229,55.81,57.62,58.03)
 if not k:return
 darken(im,.71*k,.531)
 d=round((1-k)*83)
 text(im,'吉林大学  前卫南区',1920,1727+d,142,638,'#fff5df',k,'Serif','m',11)
 text(im,'吉林  ·  长春',1920,1920+d,59,556,GOLD,k,'Serif','m',16)
 line(im,(1641,1924+d),(1641-k*207,1924+d),GOLD,2,k*.855)
 line(im,(2199,1924+d),(2199+k*207,1924+d),GOLD,2,k*.855)
@lru_cache(1)
def lamp_frames():return sorted(r[0]for r in json.loads(Path('plan/lit.json').read_text()))
def finish(im,t,i):
 a=gate(t,50.239,50.588,52.606,52.906)
 if a>0:
  import bisect
  darken(im,.76*a,.60,side=True)
  metric(im,bisect.bisect_right(lamp_frames(),i),'盏路灯亮起',188,1835+(1-a)*49,a)
 endcard(im,t,i)

@lru_cache(1)
def courses():
 return json.loads(Path('plan/sections.json').read_text())
def construction(im,t,i,pics):
 a=gate(t,10.08,10.32,12.177,12.474)
 if a>0:
  darken(im,.781*a,.595,side=True)
  dy=round((1-a)*34)
  text(im,'Python   /   参数化建模',188,1671+dy,62,675,LIGHT,a)
  text(im,'立柱、铺楼板，逐层装窗',182,1839+dy,114,843,INK,a)
  p=gate(t,10.095,10.253,12.034,12.341)
  if p>0:
   row=next(r for r in reversed(courses())if t>=r['begin']-.012)
   k=row['id']
   h=row['low']+(row['high']-row['low'])*between(t,row['begin'],row['begin']+row['span']*.9)
   if k>8:h=min(h,41.29)
   anchor=project(i,D(-39.65,-25.4,h+.528))[0]
   label='第 '+str(k+1)+' 层'if k<9 else '封顶'
   flag(im,anchor,(-189,-142),label,p,eq((t-10.095)/.20),62,True)
 if 10<t<12.62:stamp(im,pics.get('ding'),'鼎新楼   /   完成效果',gate(t,10.15,10.377,12.23,12.511))
 a=gate(t,12.455,12.748,14.292,14.643)
 if a:
  darken(im,.762*a,.58)
  dy=round((1-a)*27)
  text(im,'PBR   /   砖墙材质',188,1671+dy,62,687,LIGHT,a)
  text(im,'还原鼎新楼的红砖立面',182,1839+dy,114,849,INK,a)
  mats=tiles()
  for j,(cap,image)in enumerate(mats):
   u=round(2657+260*j)
   v=round(1630+(1-a)*70+82*(1-out((t-12.485-j*.052)/.34)))
   k=gate(t,12.475+.042*j,12.664+.042*j,14.28,14.59)
   rect(im,u-5,v-5,237,237,'#080a11',.643*k,8)
   blit(im,image,u,v,k)
   text(im,cap,u+113,v+275,46,749,INK,k,align='m')
@lru_cache(1)
def tiles():
 return [(txt,cv.resize(cv.imread('scenes/brick_'+src+'.jpg'),(227,227),interpolation=cv.INTER_AREA))for txt,src in [('基色','Diffuse'),('法线','nor_gl'),('粗糙度','Rough'),('高度','Displacement')]]
@lru_cache(1)
def isolate_elm():
 # Local falloff behind the turntable. Keep the stadium and the top of the trees visible.
 v,u=np.mgrid[-245:792,-212:718].astype('f')
 r=((u-227.)/306.)**2+((v-303.)/413.)**2
 v=np.clip(1.053*np.exp(-.864*r**1.49)-.053,0.,1.)
 return np.uint8(193.5*v+.5)
def shade_elm(im,render,x,y,k):
 blit(im,'#04111f',x-212,y-245,k,isolate_elm())
 h=round(461.*render.shape[0]/render.shape[1])
 # Filter in premultiplied space to avoid dark pixels where the small leaves turn.
 a=render[:,:,3:4].astype('f')/255.
 small=cv.resize(np.concatenate((render[:,:,:3]*a,a),axis=2),(461,h),interpolation=cv.INTER_AREA)
 matte=small[:,:,3]
 tree=small[:,:,:3]/np.maximum(small[:,:,3:4],.001)
 a=np.pad(matte,60)
 mask=cv.resize(a,(194,245),interpolation=cv.INTER_AREA)
 gold=cv.GaussianBlur(cv.dilate(mask,cv.getStructuringElement(cv.MORPH_ELLIPSE,(7,7))),(0,0),2.56)
 soft=cv.GaussianBlur(gold,(0,0),5.15)
 edge=cv.resize(gold*.69+soft*.31,(a.shape[1],a.shape[0]),interpolation=cv.INTER_CUBIC)
 edge=np.clip((edge-.089)*1.24,0.,1.)
 r=cv.GaussianBlur(a,(0,0),1.47)
 rim=cv.dilate(r,cv.getStructuringElement(cv.MORPH_ELLIPSE,(7,7)))
 factor=np.clip(rim*.6+edge*.41-r*.595,0.,1.)
 halo=np.clip(75*factor+24*edge+58*np.maximum(rim-r,0.),0.,194.)
 blit(im,'#ffd78d',x-60,y-60,k,np.uint8(halo+.5))
 for j,s in enumerate((1.146,1.26,1.431)):tree[:,:,j]=np.minimum(tree[:,:,j]*s+2,255.)
 blit(im,np.uint8(tree+.48),x,y,k,np.uint8(matte*255.+.5))
def botany(im,t,i,render):
 k=gate(t,22.323,22.64,25.067,25.416)
 if not k:return
 darken(im,.685*k,.56,side=True)
 lift=round((1-k)*56)
 if render is not None:
  x=121+round((k-1)*58);y=1322+lift
  shade_elm(im,render,x,y,k)
 text(im,'几何节点   /   树木实例',635,1674+lift,63,712,LIGHT,k)
 text(im,'从一棵白榆到整条林荫道',631,1836+lift,105,851,INK,k)
