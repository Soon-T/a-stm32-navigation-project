from check import *
from pathlib import Path
import csv
meta=json.load(open('meta.json'))
with open('BOM.csv',encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
with open('JLC_BOM.csv','w',newline='',encoding='utf-8-sig') as f:
 c=csv.writer(f);c.writerow(['Comment','Description','Designator','Footprint','LibRef','Pins','Quantity','编号'])
 for row in rows:
  v,rs,pkg,code,num=row.values()
  r=rs.split(',')[0]
  c.writerow([v,{'DS1':'OLED module with pins; factory solder','J2':'vertical SWD header','J1':'USB-C power and 4 shell slots'}.get(r,v),rs,pkg,pkg,len(parts[r][3]),num,code])
with open('CPL.csv',encoding='utf-8-sig') as f:cp=list(csv.DictReader(f))
assert set(parts)==set(t['Designator'] for t in cp)==set(r for item in rows for r in item['Designator'].split(','))
assert sum(int(row['Quantity']) for row in rows)==len(cp)==len(parts)
print('PASS BOM/CPL',len(rows),'lines',len(cp),'sites')
body={'F1':(3.4,1.8),'D2':(3.9,1.9),'D3':(2.7,1.35),'D4':(2.7,1.35),'U1':(7,7),'U2':(18.4,18.4),'U3':(3,3),'U4':(3,2.5),'U5':(1.65,3),'DS1':(27.3,27.8),'BZ1':(12,12),'J1':(8.94,7.15),'J2':(12.7,2.54)}
boxes={}
for r,(v,x,y,ns) in parts.items():
 w,h=body.get(r,(5.1,5.1) if r.startswith('SW') else ((.8,1.6) if meta[r][2]%180 else (1.6,.8)))
 b=box(x-w/2,y-h/2,x+w/2,y+h/2)
 for t,d in boxes.items():assert b.distance(d)>.2,(r,t)
 boxes[r]=b
print('PASS nominal body separation',min((x.distance(y),i,j) for i,x in boxes.items() for j,y in boxes.items() if i!=j))
def out(s):print(s,file=f)
def tx(x,y,s,k=1,c='white',a='middle'):
 out(f'<text x="{x}" y="{y}" font-size="{k}" fill="{c}" text-anchor="{a}" font-family="Arial, Microsoft YaHei, sans-serif">{s}</text>')
def rect(x,y,w,h,c,rad=.1):
 out(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rad}" fill="{c}"/>')
def circle(x,y,rad,c):out(f'<circle cx="{x}" cy="{y}" r="{rad}" fill="{c}"/>')
for mode in ['Assembly','PCB']:
 f=open(mode+'.svg','w',encoding='utf8')
 out('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-3 -6 105 96" width="1260" height="1152">')
 rect(-3,-6,105,96,'#f4f6f8');rect(0,0,54,86,'#0a3f40')
 tx(0,-2,'RETURN   /   V3     •     54 × 86 mm     •     TOP',1.7,'#17384b','start')
 for n,l,p,q,w in sorted(tracks,key=lambda t:-t[1]):
  color=['#30957f','#3682bb'][l]
  out(f'<path d="M{p[0]} {p[1]} L{q[0]} {q[1]}" fill="none" stroke="{color}" stroke-width="{w}" opacity="{1 if mode=="PCB" else .32}"/>')
 for n,x,y in vias:circle(x,y,.3,'#688f80');circle(x,y,.15,'#0d2328')
 for r,i,n,x,y,w,h,d in pads:
  rect(x-w/2,y-h/2,w,h,'#ff9770' if i==1 else '#e2c17b',0)
  if d:circle(x,y,d/2,'#102535')
 for r,b in boxes.items():
  v,x,y,ns=parts[r]
  if mode=='Assembly':
   l,t,e,h=b.bounds
   rect(l,t,e-l,h-t,'#1c282e' if r[0]!='C' else '#90613e')
   if r=='U2':rect(l+.5,t+.5,17.4,17.4,'#d7c7a4');rect(l+2,t+2,12,12,'#c6a964');circle(x,y,1,'#998047')
   if r=='DS1':
    rect(l,t,e-l,h-t,'#184367')
    for i in range(4):circle(12.19+i*2.54,38.1,.68,'#dab87c')
    rect(3.6,41,24.8,15,'#09191f')
    tx(16,47,'128 × 64',1.8,'#72e8ff')
   if r.startswith('SW'):circle(x,y,1.6,'#717e85')
   if r=='J1':rect(l,t,e-l,h-t,'#839099')
   if r=='D1':rect(l,t,e-l,h-t,'#5bee92')
   if r in ['U1','U2','U3','U4','U5','D1','J2']:
    _,_,_,px,py,*_=next(p for p in pads if p[0]==r)
    circle(px,py,.23 if r!='U2' else .55,'#ff7558')
  tx(x,y+.28,r,.67 if r[0] in 'RC' or r in ['U3','U4','U5','D1'] else 1.1)
 for x,t in [(9,'SET'),(27,'PAGE'),(45,'CAL')]:tx(x,75,t,1.15)
 for j,l in enumerate(['V','D','C','G','R']):tx(37.92+j*2.54,29.6,l)
 tx(19,28,'↑ FRONT',1.6)
 tx(58,2,'装配与方向核对',2.65,'#143650','start')
 for i,(key,desc) in enumerate([('U2  /  L86-M33','天线朝上，1 脚在右下'),('U3  /  MMC5983MA','1 脚右下，X 轴朝板顶'),('U4  /  LSM6DS3TR-C','1 脚左上，禁止替换为 MPU6050'),('J2  /  SWD','从左到右 Vref、DIO、CLK、GND、RST'),('U1  /  STM32F103C8T6','1 脚左上，内部 8 MHz'),('DS1  /  HS96L03W2C03','显示面朝上，排针朝 GPS，工厂后焊'),('BZ1  /  GSC1230YB-3V4000','核实声孔方向，勿封堵'),('D1  /  GREEN','上端为阳极，下端为阴极'),('U5  /  ME6211','1 脚左上，3.3 V 输出'),('J1  /  USB-C','开口朝下边，5 V 供电专用')]):
  tx(58,8+i*8,key,1.73,'#126b60','start');tx(58,11+i*8,desc,1.36,'#264050','start')
 out('</svg>');f.close()
