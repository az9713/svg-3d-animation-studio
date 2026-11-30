"""Actual triangle BVH plus double-precision solid-angle containment.

Unlike epsilon-stepped single-ray parity, winding does not miss the exit of a
grazing sub-micrometre chord. Only closed consistently oriented solids qualify.
"""
import math
import numpy as np
from mathutils.bvhtree import BVHTree as NativeBVH

class SurfaceTree:
 def __init__(self,vertices,polygons,all_triangles=False):
  self.bvh=NativeBVH.FromPolygons(vertices,polygons,all_triangles=all_triangles)
  verts=np.asarray([tuple(v)for v in vertices],dtype=np.float64)
  tris=[tuple(p)for p in polygons]if all_triangles else [(p[0],p[j],p[j+1])for p in polygons for j in range(1,len(p)-1)]
  self.triangles=verts[np.asarray(tris,dtype=np.int32)]
 @classmethod
 def FromPolygons(cls,vertices,polygons,all_triangles=False):return cls(vertices,polygons,all_triangles)
 def overlap(self,other):return self.bvh.overlap(other.bvh if isinstance(other,SurfaceTree)else other)
 def ray_cast(self,*args):return self.bvh.ray_cast(*args)
 def find_nearest(self,*args):return self.bvh.find_nearest(*args)
 def winding_number(self,point):
  q=self.triangles-np.asarray(tuple(point),dtype=np.float64);a,b,c=q[:,0],q[:,1],q[:,2];la=np.linalg.norm(a,axis=1);lb=np.linalg.norm(b,axis=1);lc=np.linalg.norm(c,axis=1)
  numerator=np.einsum('ij,ij->i',a,np.cross(b,c));denominator=la*lb*lc+np.einsum('ij,ij->i',a,b)*lc+np.einsum('ij,ij->i',b,c)*la+np.einsum('ij,ij->i',c,a)*lb
  return float(np.sum(2*np.arctan2(numerator,denominator),dtype=np.float64)/(4*math.pi))
 def contains(self,point):
  near=self.find_nearest(point)
  if near[0]is not None and near[3]<.000002:return False
  return abs(self.winding_number(point))>.5
