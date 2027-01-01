from base import *
from shapely.ops import unary_union
from pathlib import Path
import csv,re
for p,q in zip([(0,0),(54,0),(54,86),(0,86)],[(54,0),(54,86),(0,86),(0,0)]):a.line(p,q,.05)
a.save('GKO')
a=Layer()
for r,i,n,x,y,w,h,d in pads:
 if not d:a.pad(x,y,w*.97,h*.97)
a.save('GTP')
a=Layer()
font=dict(zip('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ',[list(map(int,v.split(','))) for v in re.findall(r'\{([0-9]+(?:,[0-9]+){4})\}',Path('../Software/io.h').read_text())]))
def mark(x,y,s):
 for ch in s:
  if ch!=' ':
   for i,col in enumerate(font[ch]):
    for j in range(7):
     if col>>j&1:a.pad(x+i*.15,y+j*.15,.16,.16)
  x+=.93
for x,y,s in [(4,2,'RETURN V3'),(11,27,'GPS FRONT'),(37.2,29,'V  D  C G  R'),(4,35,'GND 3V  SCL SDA'),(7.6,74,'SET'),(25.3,65,'PAGE'),(43.6,74,'CAL'),(12,81,'USB 5V'),(34,63,'BUZZ'),(34,60,'LED'),(40,44.5,'U1'),(47,25,'U4'),(49,10,'U3'),(42,82,'U5')]:mark(x,y,s)
for x,y in [(36.5,41.25),(24,23.7),(48.7,7.6),(41.35,21.65),(37.7,77.6),(35,58.7),(37.9,33.5)]:
 a.pad(x,y,.4,.4)
a.save('GTO')
holes=defaultdict(list)
for _,_,_,x,y,_,_,d in pads:
 if d:holes[d].append((x,y))
for n,x,y in vias:holes[.3].append((x,y))
s=['M48','METRIC,TZ']+[f'T{k:02d}C{d:.3f}' for k,d in enumerate(holes,1)]+['G90','%']
for k,(d,v) in enumerate(holes.items(),1):
 s.append(f'T{k:02d}')
 for x,y in v:
  if d==.5:s.extend([f'G00X{x:.4f}Y{86-y-.35:.4f}','M15',f'G01X{x:.4f}Y{86-y+.35:.4f}','M16','G05'])
  else:s.append(f'X{x:.4f}Y{86-y:.4f}')
open('Gerber/Return.DRL','w').write('\n'.join(s+['M30','']))
with zipfile.ZipFile('Gerber.zip','w',8) as z:
 for n in os.listdir('Gerber'):z.write('Gerber/'+n,n)
meta=json.load(open('meta.json'))
def table(name,h,rows):
 with open(name+'.csv','w',newline='',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(h);w.writerows(rows)
items=defaultdict(list);cpl=[]
for r,(v,x,y,ns) in parts.items():
 c,pkg,rot=meta[r]
 items[v,pkg,c].append(r);cpl.append([r,f'{x:.3f}',f'{86-y:.3f}','Top',rot])
table('BOM',['Comment','Designator','Footprint','LCSC Part #','Quantity'],[[v,','.join(rs),pkg,c,len(rs)] for (v,pkg,c),rs in items.items()])
table('CPL',['Designator','Mid X','Mid Y','Layer','Rotation'],cpl)
table('Assembly_extra',['Item','Code','Qty','Purpose'],[['2.54-1x4P','factory match to DS1',1,'DS1 interconnect if no pins supplied - factory fit both ends'],['insulating foam spacer','factory supply',1,'support OLED lower edge without stressing glass']])





