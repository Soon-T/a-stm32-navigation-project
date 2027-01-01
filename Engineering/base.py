from check import *
import os,zipfile
check()
os.makedirs('Gerber',exist_ok=True)
def xy(x,y):return f'X{round(x*1e6)}Y{round((86-y)*1e6)}'
class Layer:
 def __init__(self):self.ds={};self.s=[]
 def tool(self,shape):
  k=self.ds.setdefault(shape,len(self.ds)+10);self.s.append(f'D{k}*')
 def line(self,a,b,w):
  self.tool(f'C,{w:.4f}');self.s.extend([xy(*a)+'D02*',xy(*b)+'D01*'])
 def pad(self,x,y,a,b):
  self.tool(f'R,{a:.4f}X{b:.4f}');self.s.append(xy(x,y)+'D03*')
 def save(self,ext):
  open('Gerber/Return.'+ext,'w').write('\n'.join(['G04 Return V3*','%FSLAX46Y46*%','%MOMM*%','%LPD*%']+[f'%ADD{k}{s}*%' for s,k in self.ds.items()]+['G01*']+self.s+['M02*','']))
for l in range(2):
 a=Layer();m=Layer()
 if l:
  from pour import ground
  g=ground()
  for i,ring in enumerate([g.exterior,*g.interiors]):
   a.tool('C,0.150')
   a.s.extend(['%LPC*%' if i else '%LPD*%','G36*'])
   for j,v in enumerate(ring.coords):a.s.append(xy(*v)+('D01*' if j else 'D02*'))
   a.s.append('G37*')
  a.s.append('%LPD*%')
 for r,i,n,x,y,w,h,d in pads:
  if d or not l:
   a.pad(x,y,w,h);m.pad(x,y,w+.08,h+.08)
 for n,ll,p,q,w in tracks:
  if ll==l:a.line(p,q,w)
 for n,x,y in vias:a.tool('C,0.600');a.s.append(xy(x,y)+'D03*')
 a.save(['GTL','GBL'][l]);m.save(['GTS','GBS'][l])
a=Layer()
