from verify import *
from shapely.geometry import Polygon
from shapely.ops import unary_union
from pour import ground
regs=[a for a in s['bottom','copper'].objects if type(a).__name__=='Region']
assert regs[0].polarity_dark and not any(r.polarity_dark for r in regs[1:])
pl=Polygon([(x,86-y) for x,y in regs[0].outline], [[(x,86-y) for x,y in r.outline] for r in regs[1:]])
assert pl.is_valid and pl.symmetric_difference(ground()).area<1e-5
gnd=unary_union([pl]+[a for n,l,a,r in objs if l&2 and n=='GND'])
for n,l,a,r in objs:
 if l&2 and n!='GND':assert pl.distance(a)>.20,(n,r,pl.distance(a))
 assert Point(16,16).distance(a)>3
assert Point(16,16).distance(pl)>2.9
assert pl.intersection(box(1,1,31,31)).area>848
print('PASS bottom copper readback, return path, GNSS keepout and 30 mm ground area',round(pl.intersection(box(1,1,31,31)).area,2))
assert norm([(a.x1,86-a.y1,a.x2,86-a.y2,a.aperture.diameter) for d in s.drill_layers for a in d.objects if hasattr(a,'x1')])==norm([(x,y+.35,x,y-.35,.5) for _,_,_,x,y,w,h,d in pads if d==.5])
assert norm([(a.x,86-a.y,a.aperture.w,a.aperture.h) for a in s['top','paste'].objects])==norm([(x,y,round(w*.97,4),round(h*.97,4)) for r,i,n,x,y,w,h,d in pads if not d])
print('PASS slots and paste')

