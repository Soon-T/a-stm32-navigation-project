from verify import *
from pathlib import Path
import pymupdf as pdf
def layer(seq,color):
 out=[]
 for a in seq:
  c=color if a.polarity_dark else '#101b2b'
  if type(a).__name__=='Region':
   pts=' '.join(f'{x},{86-y}' for x,y in a.outline)
   out.append(f'<polygon points="{pts}" fill="{c}"/>')
   continue
  p=a.aperture
  if hasattr(a,'x1'):out.append(f'<line x1="{a.x1}" y1="{86-a.y1}" x2="{a.x2}" y2="{86-a.y2}" stroke="{c}" stroke-width="{p.diameter}" stroke-linecap="round"/>')
  elif hasattr(p,'w'):out.append(f'<rect x="{a.x-p.w/2}" y="{86-a.y-p.h/2}" width="{p.w}" height="{p.h}" fill="{c}"/>')
  else:out.append(f'<circle cx="{a.x}" cy="{86-a.y}" r="{p.diameter/2}" fill="{c}"/>')
 return ''.join(out)
traces=[layer(s[l,'copper'].objects,c) for l,c in zip(['top','bottom'],['#ff5660','#459aff'])]
silk=layer(s['top','silk'].objects,'#e4f1ff')
hole=layer([a for d in s.drill_layers for a in d.objects],'#040b18')
edge=layer(s['mechanical','outline'].objects,'#d2def0')
bg='<rect width="54" height="86" fill="#101b2b"/>'
def board(k):
 return bg+(''.join(traces[i] for i in [1,0])+silk if k==2 else traces[k])+hole+edge
def svg(w,h,t):return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w*9}" height="{h*9}" viewBox="0 0 {w} {h}">{t}</svg>'
def tx(x,y,v,c='#263b52',k=2):return f'<text x="{x}" y="{y}" font-family="Arial" font-size="{k}" fill="{c}">{v}</text>'
def panel(k,x,y,scale):return f'<g transform="translate({x},{y}) scale({scale})">'+board(k)+'</g>'
pic='<rect width="185" height="110" fill="#eef2f7"/>'+tx(5,6,'RETURN   /   V3      +      54 x 86 mm       /       GERBER',k=3)
for i,l in enumerate(['01   TOP  /  GTL','02   BOTTOM  /  GBL','03   OVERLAY']):
 x=5+i*60
 pic+=tx(x,12,l)+panel(i,x,15,1)
pic+=tx(5,106,'Top view    /    2 copper layers    /    67 vias    /    4 plated slots    /    43 placements',k=1.85)
p=Path('../Hardware')
v=svg(185,110,pic)
(p/'Layers.svg').write_text(v,encoding='utf8')
pdf.open(stream=v.encode(),filetype='svg')[0].get_pixmap().save(str(p/'Layers.png'))
html="""<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>原点返回定位器 V3 · 铜层</title>
<style>body{font:16px 'Microsoft YaHei',sans-serif;color:#20344b;background:#edf3f9;margin:30px auto;max-width:1000px}header{position:sticky;top:0;background:#edf3f9;padding:8px}h2{margin:4px}button{background:white;border:1px solid #bccadb;border-radius:8px;margin:3px;padding:9px;cursor:pointer}button.active{background:#1a405f;color:white}main{overflow:auto;max-height:74vh;background:#cbd6e1;padding:8px}svg{display:block;margin:auto;width:440px;height:auto}p{padding:0 10px;line-height:1.7}</style>
<header><h2>原点返回定位器　V3</h2><p>54 × 86 mm　·　双层板　·　从元件面向下看　·　数据来自 Gerber.zip</p>"""
for i,label in enumerate(['L1 红 · 顶层','L2 蓝 · 底层','红蓝叠加']):
 html+=f'<button onclick="pick({i})">{label}</button>'
html+='<input aria-label="缩放" type="range" min="250" max="1750" value="440" oninput="document.querySelector(\'svg\').style.width=this.value+\'px\'"></header><main>'
html+=svg(54,86,''.join(f'<g id="v{k}">{board(k)}</g>' for k in range(3)))
html+='''</main><p>红蓝线在画面上交叉时，铜箔之间仍有绝缘层。蓝色大面积铜箔为底层地。深色为无铜或钻孔。叠加图另显示顶层白色丝印。滑动滑块可放大。</p>
<script>function pick(n){for(let j=0;j<3;j++){document.getElementById('v'+j).style.display=j===n?'inline':'none';document.querySelectorAll('button')[j].classList.toggle('active',j===n)}}pick(2)</script></html>'''
(p/'Layers.html').write_text(html,encoding='utf8')
