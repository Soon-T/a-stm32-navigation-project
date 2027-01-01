from check import *
from shapely.ops import unary_union
from shapely import set_precision
def ground():
 cuts=[box(13,13,19,19),box(45.35,4.35,48.65,7.65)]
 cuts.extend(o.buffer(.221,quad_segs=12) for n,l,o,r in objs if l&2 and n!='GND')
 shape=box(.5,.5,53.5,85.5).difference(unary_union(cuts))
 # Remove necks under 0.18 mm and isolated copper.
 inner=shape.buffer(-.095)
 main=max(getattr(inner,'geoms',[inner]),key=lambda z:z.area)
 g=set_precision(main.buffer(.094).simplify(.002),.0001)
 assert g.is_valid and g.geom_type=='Polygon'
 assert g.contains(box(1,1,31,31).difference(box(12.9,12.9,19.1,19.1)).difference(unary_union([z for z in cuts[2:]]).buffer(.22))) or g.intersection(box(1,1,31,31)).area>848
 return g
if __name__=='__main__':print(ground().area)

