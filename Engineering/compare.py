from check import *
from sexpdata import loads
from pathlib import Path
def many(o,key):return [i for i in o if type(i)==list and str(i[0])==key]
def one(o,key):return many(o,key)[0]
def pos(o):return tuple(round(x,3) for x in one(o,'at')[1:3])
sch=loads(Path('Return.kicad_sch').read_text())
pcb=loads(Path('Return.kicad_pcb').read_text())
symbols={i[1]:i for i in many(one(sch,'lib_symbols'),'symbol')}
labels={pos(t):t[1] for t in many(sch,'label')}
nc={pos(t) for t in many(sch,'no_connect')}
schem={};actual={};links={}
for z in many(sch,'symbol'):
 props={p[1]:p[2] for p in many(z,'property')}
 r=props['Reference']
 links[r]=(props['Footprint'],'/'+str(one(z,'uuid')[1]))
 x,y=pos(z)
 for body in many(symbols[one(z,'lib_id')[1]],'symbol'):
  for pin in many(body,'pin'):
   a,b=pos(pin)
   p=(round(x+a,3),round(y-b,3))
   net=labels[p] if p not in nc else ''
   schem[r,int(one(pin,'number')[1])]=net
for f in many(pcb,'footprint'):
 r=one(f,'fp_text')[2]
 assert links[r]==(f[1],one(f,'path')[1])
 mod=loads(Path('Return.pretty/'+f[1].split(':')[1]+'.kicad_mod').read_text())
 assert [pos(p) for p in many(mod,'pad')]==[pos(p) for p in many(f,'pad')]
 x,y=pos(f)
 for pad in many(f,'pad'):
  i=int(pad[1]);actual[r,i]=one(pad,'net')[2]
  a,b=pos(pad)
  ref=next(t for t in pads if t[0]==r and t[1]==i)
  assert abs(x+a-80-ref[3])<1e-5 and abs(y+b-70-ref[4])<1e-5
assert actual==schem=={(r,i):n for r,i,n,*_ in pads}
assert len(many(pcb,'segment'))==len(tracks)
assert len(many(pcb,'via'))==len(vias)
print(f'PASS KiCad file comparison: {len(links)} parts, {len(actual)} pads including NC, {len(tracks)} segments and {len(vias)} vias')

