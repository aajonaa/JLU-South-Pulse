"""Create straight‑alpha graphics separately, so the edit works with Blender's built-in sequencer."""
from pathlib import Path
import cv2 as cv,numpy as np
cv.setNumThreads(2)
ROOT=Path('deliver/Blender/Media')
BEAUTY=ROOT/'Plates'
ART=ROOT/'Graphics'
def initialize():
 for p in (BEAUTY,ART):p.mkdir(parents=True,exist_ok=True)
def write(p,y,comp=1):
 tmp=p.with_name('~'+p.name)
 if not cv.imwrite(str(tmp),y,[cv.IMWRITE_PNG_COMPRESSION,comp]):raise OSError(str(tmp))
 tmp.replace(p)
def build(plate,i,paint):
 if not BEAUTY.exists() or not ART.exists():initialize()
 name=f'f{i:04d}.png'
 write(BEAUTY/name,plate)
 graphics(i,paint,ART)
def graphics(i,paint,folder):
 name=f'f{i:04d}.png'
 h,w=2160,3840
 black=paint(np.zeros((h,w,3),np.uint8),i)
 white=paint(np.full((h,w,3),255,np.uint8),i)
 diff=cv.subtract(white,black)
 inv=255-diff[:,:,1]
 if int(inv.max())==0:
  return
 # Only the falloff, type and page elements are separated here. Every generated beam stays in the beauty pass.
 rgba=np.empty((h,w,4),np.uint8)
 for j in range(0,h,270):
  ix=slice(j,j+270);a=inv[ix];src=black[ix]
  rgba[ix,:,:3]=np.uint8(np.clip(src.astype('f')*255./np.maximum(a[:,:,None],1)+.5,0,255))
  rgba[ix,:,3]=a
 write(folder/name,rgba,2)
