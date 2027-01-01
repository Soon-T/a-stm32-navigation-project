from check import *
import sexpdata,glob
from gerbonara import LayerStack
for f in glob.glob('*.kicad*'):assert sexpdata.loads(open(f).read())
s=LayerStack.open('Gerber.zip')
def norm(a):return sorted(tuple(round(x,5) for x in p) for p in a)
for l,side in enumerate(['top','bottom']):
 rect=[];line=[];via=[]
 for a in s[side,'copper'].objects:
  if type(a).__name__=='Region':continue
  if hasattr(a,'x1'):line.append((a.x1,86-a.y1,a.x2,86-a.y2,a.aperture.diameter))
  elif hasattr(a.aperture,'w'):rect.append((a.x,86-a.y,a.aperture.w,a.aperture.h))
  else:via.append((a.x,86-a.y,a.aperture.diameter))
 assert norm(rect)==norm([(x,y,w,h) for _,_,_,x,y,w,h,d in pads if d or not l])
 assert norm(line)==norm([(*a,*b,w) for n,k,a,b,w in tracks if k==l])
 assert norm(via)==norm([(x,y,.6) for n,x,y in vias])
assert norm([(a.x,86-a.y,a.aperture.diameter) for d in s.drill_layers for a in d.objects if not hasattr(a,"x1")])==norm([(x,y,d) for _,_,_,x,y,w,h,d in pads if d and d!=.5]+[(x,y,.3) for n,x,y in vias])
print('PASS Gerber and drills match source geometry')
for a in s['top','silk'].objects:
 for b in s['top','mask'].objects:
  assert abs(a.x-b.x)>(a.aperture.w+b.aperture.w)/2 or abs(a.y-b.y)>(a.aperture.h+b.aperture.h)/2,(a,b)
print('PASS silkscreen vs mask')
