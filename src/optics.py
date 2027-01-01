"""Blender sensor geometry and projections for embedded type, guide dots, and optical effects."""
from math import radians,sin,cos
from pathlib import Path
import json,numpy as np
from functools import lru_cache
ca,sa=cos(.592),sin(.592)
def D(u,v,z=0):return (-686+ca*u-sa*v,238+sa*u+ca*v,z)
def inD(x,y,z=0):return ((x+686)*ca+(y-238)*sa,(y-238)*ca-(x+686)*sa,z)
@lru_cache(None)
def path(tag):
 a=json.loads(Path('plan/track.json'if tag!='scan'else 'plan/scan.json').read_text(encoding='utf-8'))
 return {i:tuple(v) for i,*v in a[tag]}
def mat(row):
 x,y,z,h,d,f,b=row
 h,d,b=map(radians,(h,d,b))
 u=(cos(h),-sin(h),0.)
 v=(sin(h)*sin(d),cos(h)*sin(d),cos(d))
 w=(sin(h)*cos(d),cos(h)*cos(d),-sin(d))
 m=np.array([[cos(b),-sin(b),0],[sin(b),cos(b),0],[0,0,1]])@np.array([u,v,w])
 return np.array((x,y,z)),m,f
def project(i,p,tag='flight',size=(3840,2160)):
 x,r,f=mat(path(tag)[i])
 q=(np.array(p)-x)@r.T
 w,h=size
 z=q[...,2]
 screen=(w*.5,h*.5)+q[...,:2]*np.array([w*f/36,-w*f/36])/z[...,None]
 return screen,z
def vp(i,p,tag='flight',size=(3840,2160)):
 return project(i,p,tag,size)[0]
