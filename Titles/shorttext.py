import cv2 as cv, numpy as np
from titles import text,line,blit,GOLD,type_mask,between
def edge(x):return 1.-(1.-min(1.,max(0.,x)))**3
def title(x,i):
 a=between(i,404,417);k=between(i,408,420)
 # The type travels a few pixels out of the moving image, then comes to rest.
 h=1007+round(99*(1-edge((i-404)/16)))
 label='吉林大学  前卫南区'
 m=type_mask(label,217,695,'Serif',15)
 left=1920-m.shape[1]//2;top=h-m.shape[0]//2
 b=cv.copyMakeBorder(m,60,60,60,60,cv.BORDER_CONSTANT,value=0)
 blit(x,'#030710',left-60,top-45,.71*a,cv.GaussianBlur(b,(0,0),17.))
 text(x,label,1920,h,217,695,'#fff7e9',a,'Serif','m',15,False)
 if a>0:
  u=np.arange(m.shape[1],dtype='f')[None,:]/m.shape[1]
  y=np.arange(m.shape[0],dtype='f')[:,None]/m.shape[1]
  sweep=(i-404)/18.*1.4-.21
  weight=np.uint8(np.exp(-162*(u-y*.18-sweep)**2)*m+.5)
  blit(x,'#ffd181',left,top,.936*a,weight)
 v=1275+round(62*(1.-edge((i-408)/15)))
 size=round(352*edge((i-409)/15))
 text(x,'从校名石出发',1920,v,80,637,'#ffd594',k,'Sans','m',20)
 line(x,(1570,v),(1570-size,v),GOLD,3,k*.965)
 line(x,(2270,v),(2270+size,v),GOLD,3,k*.965)
 alpha=.77*between(i,403,414)
 text(x,'© OpenStreetMap contributors   ·   EOxCloudless by EOX  /  CC BY 4.0',3698,2022,36,510,'#f4f4f2',alpha,align='r')
 text(x,'Contains modified Copernicus Sentinel data 2016',3698,2076,32,485,'#f4f4f2',alpha,align='r')
 fade=between(i,449,440)
 return x if i<=440 else cv.convertScaleAbs(x,alpha=fade)
