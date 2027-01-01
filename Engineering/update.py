from pathlib import Path
exec(Path('init.py').read_text(encoding='utf8').split("edit('design")[0])
original=edit
def edit(f,*args):original(f,*([(args[0],args[1])] if isinstance(args[0],str) else args))
edit('base.py',""" for r,i,n,x,y,w,h,d in pads:""",""" if l:
  from pour import ground
  g=ground()
  for i,ring in enumerate([g.exterior,*g.interiors]):
   a.tool('C,0.150')
   a.s.extend(['%LPC*%' if i else '%LPD*%','G36*'])
   for j,v in enumerate(ring.coords):a.s.append(xy(*v)+('D01*' if j else 'D02*'))
   a.s.append('G37*')
  a.s.append('%LPD*%')
 for r,i,n,x,y,w,h,d in pads:""")
edit('verify.py',"""  if hasattr(a,'x1')""","""  if type(a).__name__=='Region':continue
  if hasattr(a,'x1')""")
edit('check.py',"""  idx=[i for i,o in enumerate(objs) if o[1]==3 and o[0]==n]""","""  from pour import ground
  g=ground()
  idx=[i for i,o in enumerate(objs) if o[1]==3 and o[0]==n and g.contains(o[2].centroid.buffer(.10))]""")
edit('pour.py',""" for n,l,o,r in objs:
  if n=='GND' and l==3 and not g.contains(o.centroid.buffer(.12)):print('island',o.centroid)""",""" assert g.is_valid and g.geom_type=='Polygon'""")
edit('../Software/main.c',('0x321085','0x331085'),('RETURN V2.1 TEST','RETURN V3 TEST'),('wr(13,11,1);wr(13,9,0x15);','''// MEMSIC MMC5983MA. 7-bit I2C address 0x30. Automatic set/reset, 50 Hz.
 wr(0x30,0x0A,0x80);wait(30);
 wr(0x30,0x09,0x20);wr(0x30,0x0A,0);wr(0x30,0x0B,0x0C);'''),('!rd(13,6,b,1)||!(b[0]&1)||(b[0]&2)||!rd(13,0,b,6)','!rd(0x30,0x2F,b,1)||b[0]!=0x30||!rd(0x30,8,b,1)||!(b[0]&1)||!rd(0x30,0,b,6)'),('int x=(int16_t)(b[0]|b[1]<<8),y=(int16_t)(b[2]|b[3]<<8);','int x=mag16(b),y=mag16(b+2);'),('static void sensors(void){','static int mag16(const uint8_t *p){return ((int)p[0]<<8)+p[1]-32768;}\nstatic void sensors(void){'),('rd(13,9,b,1)&&b[0]==0x15&&rd(13,0,b,6)','rd(0x30,0x2F,b,1)&&b[0]==0x30&&rd(0x30,0,b,6)'),('num(42,2,le(b),0);num(84,2,le(b+2),0)','num(42,2,mag16(b),0);num(84,2,mag16(b+2),0)'))
edit('../Software/io.h',('0x321085','0x331085'))
edit('../Software/system_test.py',("(13,9):bytes([0x15]),(13,6):bytes([1]),(13,0):struct.pack('<hhh',mx,my,0)","(48,47):bytes([0x30]),(48,8):bytes([1]),(48,0):struct.pack('>HHH',mx+32768,my+32768,32768)"),('offline=13','offline=48'))

