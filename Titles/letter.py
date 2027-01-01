"""Rebuild a range of title cards as straight-alpha PNGs, without re-rendering Cycles or changing original files."""
from pathlib import Path
import sys,os,json,types,numpy as np,cv2 as cv
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
import layers, titles
cv.setNumThreads(2)
dictionary=json.loads(Path('文案.json').read_text(encoding='utf-8-sig'))
original=titles.type_mask
def lookup(s,*a,**kw):
 return original(dictionary.get(s,s),*a,**kw)
titles.type_mask=lookup
refs={}
def read(name):
 f=Path('refs')/name
 x=cv.imread(str(f),cv.IMREAD_UNCHANGED)
 if x is None:raise FileNotFoundError(f)
 return x
def paint(im,i):
 t=i/24
 if 1.35<t<3.6 and 'stone'not in refs:refs['stone']=read('stone.png')
 if 9.99<t<12.62 and 'ding'not in refs:refs['ding']=read('ding.png')
 titles.opening(im,t,refs)
 titles.labels(im,i,t)
 titles.construction(im,t,i,refs)
 if 22.32<t<25.43:titles.botany(im,t,i,read('specimen/f%04d.png'%i))
 titles.finish(im,t,i)
 titles.credits(im,i,t)
 if t>=57.56:im=cv.convertScaleAbs(im,alpha=titles.between(t,57.958,57.56))
 return im
if __name__=='__main__':
 if not sys.argv[1:]:
  print('例如  python letter.py 0:82 1364')
  sys.exit(0)
 short=sys.argv[1]=='short'
 target=ROOT/'Revised'
 if short:
  import shorttext
  target=target/'Opening'
 target.mkdir(exist_ok=True,parents=True)
 for a in sys.argv[2:]if short else sys.argv[1:]:
  span=list(map(int,a.split(':')))
  assert 1<=len(span)<=2 and 0<=span[0]<=span[-1]<=1391
  if short:assert span[-1]<=449
  for i in range(span[0],span[-1]+1):
   layers.graphics(i,shorttext.title if short and i>=401 else paint,target)
   p=target/f'f{i:04d}.png'
   if p.is_file():print(p.name,flush=True)
   else:print(i,'当前时间没有字幕')
