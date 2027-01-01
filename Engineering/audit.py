from compare import *
from planes import *
from collections import Counter
import csv
# Independent net requirements keyed by physical pin number.
for r,signals in {
'U1':{1:'V33',7:'RST',8:'GND',9:'V33',10:'SET',11:'PAGE',12:'CAL',16:'TONE',17:'LIGHT',23:'GND',24:'V33',31:'GPS_TX',34:'DIO',35:'GND',36:'V33',37:'CLK',42:'SCL',43:'SDA',44:'BOOT',47:'GND',48:'V33'},
'U2':{2:'GPS_TX',3:'GND',4:'V33',5:'V33',12:'GND'},
'U3':{1:'SCL',2:'V33',4:'V33',5:'GND',9:'GND',10:'CAP',11:'GND',13:'V33',16:'SDA'},
'U4':{1:'GND',2:'GND',3:'GND',5:'V33',6:'GND',7:'GND',8:'V33',12:'V33',13:'SCL',14:'SDA'},
'U5':{1:'V5',2:'GND',3:'V5',5:'V33'},
'J1':dict(enumerate('GND VBUS CC1 CC2 VBUS GND GND GND GND GND'.split(),1)),
'J2':dict(enumerate('V33 DIO CLK GND RST'.split(),1)),
'DS1':dict(enumerate('GND V33 SCL SDA'.split(),1)),
'F1':{1:'VBUS',2:'V5'}}.items():
 assert {i:n for (a,i),n in actual.items() if a==r and n}==signals,r
for r,names in {'R4':['CC1','GND'],'R5':['CC2','GND'],'D2':['V5','GND'],'D3':['CC1','GND'],'D4':['CC2','GND'],'C19':['V33','GND'],'C4':['GND','V33'],'C5':['GND','V33']}.items():
 assert set(names)=={actual[r,1],actual[r,2]}
assert parts['C19'][0]=='4u7' and parts['C4'][0]=='10n' and parts['C5'][0]=='1u'
print('PASS independent pin expectations, VDD3, VDDA, VBUS path, CC1/CC2 pull-downs and transient devices')
def load(name):
 with open(name,encoding='utf-8-sig') as f:return list(csv.DictReader(f))
bom=load('JLC_BOM.csv');placement=load('CPL.csv');meta=json.load(open('meta.json'))
assert Counter(r for row in bom for r in row['Designator'].split(','))==Counter(parts.keys())
for row in placement:
 ref=row['Designator']
 assert float(row['Mid X'])==parts[ref][1] and abs(86-float(row['Mid Y'])-parts[ref][2])<.001 and row['Layer']=='Top'
 assert int(row['Rotation'])==meta[ref][2]
print('PASS BOM multiplicity, top side, position, design angles (vendor library rotations not tested)')
for side in ['top','bottom']:
 assert norm([(o.x,86-o.y,o.aperture.w,o.aperture.h) for o in s[side,'mask'].objects])==norm([(x,y,w+.08,h+.08) for r,i,n,x,y,w,h,d in pads if d or side=='top'])
assert len(s['mechanical','outline'].objects)==4
print('PASS mask apertures, outline segment count')

