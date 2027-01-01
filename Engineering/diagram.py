from check import *
from pathlib import Path
from sexpdata import loads
def many(seq,k):return [a for a in seq if type(a)==list and str(a[0])==k]
sch=loads(Path('Return.kicad_sch').read_text())
pinmap={s[1].split(':')[1]:[many(z,'name')[0][1] for b in many(s,'symbol') for z in many(b,'pin')] for s in many(many(sch,'lib_symbols')[0],'symbol')}
f=open('../Hardware/Schematic.svg','w',encoding='utf8')
def out(s):print(s,file=f)
def tx(x,y,s,size=15,c='#1d4050'):
 out(f'<text x="{x}" y="{y}" fill="{c}" font-size="{size}">{s}</text>')
def line(x,y,w):out(f'<path d="M{x} {y}h{w}" stroke="#609193" stroke-width="1.7"/>')
def net(x,y,n):tx(x,y,n or 'NC',15,'#b54025' if n in ('V33','VBUS') else '#007975' if n else '#aab6bc')
out('<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1660" font-family="Arial, Microsoft YaHei"><rect width="1600" height="1660" fill="#f5f9fa"/>')
tx(35,46,'RETURN   /   V3      原点返回定位器电气连接',28)
tx(35,83,'同名网络相连     •     V33 为 3.3 V     •     VBUS 为 5 V 输入，V5 为保险丝后端     •     NC 悬空     •     以脚号为准，图中不表示实物方向',17)
for x,refs in [(35,['U1']),(362,['U2','U3','U4']),(690,['J1','U5','J2','DS1','SW1','SW2','SW3'])]:
 y=110
 for r in refs:
  v,_,_,ns=parts[r]
  out(f'<rect x="{x}" y="{y}" width="300" height="{50+len(ns)*24}" fill="white" stroke="#b7caca"/>')
  tx(x+12,y+25,r+'   '+v,17)
  for i,n in enumerate(ns):
   yy=y+51+24*i
   tx(x+12,yy,i+1);tx(x+53,yy,pinmap[r][i]);line(x+131,yy-4,49);net(x+200,yy,n)
  y+=61+len(ns)*24
tx(1050,139,'阻容、保护及声光输出    /    左 1 脚，右 2 脚',20)
for j,(r,(v,x,y,ns)) in enumerate((r,t) for r,t in parts.items() if len(t[3])==2):
 y=185+j*42
 tx(1050,y,r);tx(1103,y,v,11);net(1210,y,ns[0]);net(1450,y,ns[1])
 shape='h42v-10v20m8 0v-20v10h42' if r[0]=='C' else 'h25v-6h42v12h-42v-6m42 0h25' if r[0]=='R' else 'h92'
 out(f'<path d="M1312 {y-5}{shape}" fill="none" stroke="#284451" stroke-width="1.8"/>')
tx(1050,1600,'DS1 厂内后焊，显示面向上。D1 的 1 脚为阳极。')
out('</svg>');f.close()

