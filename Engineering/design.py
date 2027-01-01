import numpy as np,math,itertools,json
from collections import defaultdict
W,H=54,86
parts={};pads=[];nets=defaultdict(list);meta={}
def add(r,v,c,pkg,x,y,ns,xy,size,h=0,rot=0):
 parts[r]=(v,x,y,ns);meta[r]=[c,pkg,rot]
 for i,(n,(dx,dy)) in enumerate(zip(ns,xy)):
  a,b=size[i] if isinstance(size,list) else size
  hole=h[i] if isinstance(h,list) else h
  t=(r,i+1,n,x+dx,y+dy,a,b,hole)
  pads.append(t)
  if n:nets[n].append(t)
 assert len(ns)==len(xy)
def chip(r,v,x,y,a,b,rot=0):
 c={'10n':'C57112','100n':'C14663','1u':'C15849','10u':'C19702','4u7':'C19666','220n':'C21120','10k':'C25804','2k2':'C4190','5k1':'C23186','220R':'C22962','1k':'C21190','YLED0603YG':'C19171392'}[v]
 dx,dy= {0:(.8,0),90:(0,-.8),180:(-.8,0),270:(0,.8)}[rot]
 add(r,v,c,'0603',x,y,[a,b],[(-dx,-dy),(dx,dy)],(.92,.92),0,rot)
G='GND';V='V33';P='VBUS'
u=['']*48
for n,ids in [(V,[1,9,24,36,48]),(G,[8,23,35,47]),('RST',[7]),('SET',[10]),('PAGE',[11]),('CAL',[12]),('TONE',[16]),('LIGHT',[17]),('GPS_TX',[31]),('DIO',[34]),('CLK',[37]),('SCL',[42]),('SDA',[43]),('BOOT',[44])]:
 for i in ids:u[i-1]=n
def ring(rad,count):
 ps=[]
 for k in range(4):
  for i in range(count):
   x,y=-rad,(i-(count-1)/2)*.5
   for _ in range(k):x,y=y,-x
   ps.append((x,y))
 return ps
add('U1','STM32F103C8T6','C8734','LQFP48',41,45,u,ring(4.25,12),[(1.5,.28) if i//12%2==0 else (.28,1.5) for i in range(48)])
for i,(x,y,rot) in enumerate([(38,38.5,180),(47.5,42.5,270),(43.5,51.5,0),(34.5,46,270),(32.5,46,270)]):
 chip('C'+str(i+1),'1u' if i==4 else '10n' if i==3 else '100n',x,y,G,V,rot)
chip('C6','100n',34.5,43,G,'RST',270)
chip('R1','10k',40,37,G,'BOOT',270)
for i in range(2):chip('R'+str(i+2),'2k2',42+2*i,37,V,['SDA','SCL'][i],270)
add('U2','L86-M33','C909689','LCC12',16,16,['','GPS_TX',G,V,V,'','','','','','',G],[(7.75,6.35-2.54*i) for i in range(6)]+[(-7.75,-6.35+2.54*i) for i in range(6)],(2.5,1))
for i,y in enumerate([12,14.2,16.4]):chip('C'+str(7+i),['100n','100n','10u'][i],32.75,y,V,G)
add('U3','MMC5983MA','C404329','LGA16',47,6,['SCL',V,'',V,G,'','','',G,'CAP',G,'',V,'','','SDA'],[(-x,-y) for x,y in ring(1.275,4)],[(.45,.30) if i//4%2==0 else (.30,.45) for i in range(16)],0,180)
chip('C10','10u',43.25,5.0,'CAP',G,180)
chip('C11','10u',43.25,7.6,'CAP',G,180)
chip('C12','1u',50,6,V,G,270)
chip('C13','100n',44.5,10.5,V,G)
add('U4','LSM6DS3TR-C','C967633','LGA14',43,23,[G,G,G,'',V,G,G,V,'','','',V,'SCL','SDA'],[(-1.16,y) for y in [-.75,-.25,.25,.75]]+[(x,.91) for x in [-.5,0,.5]]+[(1.16,y) for y in [.75,.25,-.25,-.75]]+[(x,-.91) for x in [.5,0,-.5]],[(.55,.25)]*4+[(.25,.55)]*3+[(.55,.25)]*4+[(.25,.55)]*3)
chip('C14','100n',42,25.75,V,G)
chip('C15','100n',46,23,G,V,270)
add('U5','ME6211C33M5G-N','C82942','SOT23-5',40,79,['V5',G,'V5','',V],[(-1.15,-.95),(-1.15,0),(-1.15,.95),(1.15,.95),(1.15,-.95)],(1.05,.6))
chip('C16','4u7',36.5,79,'V5',G,270)
chip('C17','10u',43.5,79,V,G,270)
chip('C18','100n',45.5,79,V,G,270)
add('J1','TYPE-C 6PIN','C7507406','USB6',27,82.5,[G,P,'CC1','CC2',P,G]+[G]*4,[(x,-3.4) for x in [-2.75,-1.52,-.5,.5,1.52,2.75]]+[(x,y) for y in [-2.9,.9] for x in [-4.32,4.32]],[(a,1.2) for a in [.9,.8,.7,.7,.8,.9]]+[(1,1.7)]*4,[0]*6+[.5]*4)
chip('R4','5k1',25.5,74.75,'CC1',G,90)
chip('R5','5k1',28.5,74.75,'CC2',G,90)
add('J2','PZ254V-11-05P','C492404','HDR5',43,32,[V,'DIO','CLK',G,'RST'],[(i*2.54,0) for i in range(-2,3)],(1.65,1.65),1.05)
add('DS1','HS96L03W2C03','C5248080','OLED4',16,50,[G,V,'SCL','SDA'],[(i*2.54,-11.9) for i in [-1.5,-.5,.5,1.5]],(1.7,1.7),1.1)
for i,n in enumerate(['SET','PAGE','CAL']):
 add('SW'+str(i+1),'TS-1187A-B-A-B','C318884','SMD4',9+18*i,70,[n,n,G,G],[(x,y) for y in [-1.875,1.875] for x in [-3,3]],(1,.75))
chip('R6','220R',38,52,'TONE','SOUND')
add('BZ1','GSC1230YB-3V4000','C255333','PIEZO12',46.75,59.75,['SOUND',G],[(0,-6),(0,6)],(6,3))
chip('R7','1k',35,53,'LIGHT','LED',270)
chip('D1','YLED0603YG',35,57,'LED',G,270)
chip('C19','4u7',38,36.75,G,V,180)
add('F1','K1206L035/16YR','C2892418','1206',33.125,77,[P,'V5'],[(-1.5,0),(1.5,0)],(1.35,1.9))
add('D2','SMF6.0CA','C5339865','SOD123FL',35,74.5,[G,'V5'],[(-1.65,0),(1.65,0)],(1.25,1.45))
add('D3','PESD5V0S1BA,115','C19224','SOD323',24.25,77,['CC1',G],[(1.1,0),(-1.1,0)],(.9,.85),0,180)
add('D4','PESD5V0S1BA,115','C19224','SOD323',28.75,77,['CC2',G],[(-1.1,0),(1.1,0)],(.9,.85))
json.dump(meta,open('meta.json','w'))






