# Execute the production image, with simulated inputs and Flash storage.
from test import *
data={n:int(v,16) for n,v in re.findall(r'^ +([\w]+) +(0x\w+) +Data ',open('Return.map').read(),re.M)}
u.mem_map(0x40000000,0x30000)
u.mem_map(0xe000e000,0x2000)
def wr(a,v):u.mem_write(a,struct.pack('<I',v))
def val(n):return int.from_bytes(u.mem_read(data[n],1 if n in ('magok','cal','valid') else 4),'little')
def fake_read(u,addr,size,user):
 a,r,ptr,n=[u.reg_read(z) for z in regs]
 if a==offline:
  u.reg_write(regs[0],0)
  u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
  return
 b={(48,47):bytes([0x30]),(48,8):bytes([1]),(48,0):struct.pack('>HHH',mx+32768,my+32768,32768),
    (106,15):bytes([106]),(106,38):struct.pack('<hhhh',0,0,0,16384)[:n]}[a,r]
 assert len(b)==n
 u.mem_write(ptr,b)
 u.reg_write(regs[0],1)
 u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
offline=0
mx,my=1000,0
a=syms['rd']-1
u.hook_add(UC_HOOK_CODE,fake_read,begin=a,end=a)
def ticktime(u,*args):wr(data['ms'],val('ms')+1)
def boot(keys=0):
 global resume,t
 wr(0x40010808,7^keys)
 h=u.hook_add(UC_HOOK_MEM_READ,ticktime,begin=data['ms'],end=data['ms']+3)
 u.reg_write(UC_ARM_REG_SP,sp)
 u.emu_start(reset,0,count=3000000)
 u.hook_del(h)
 resume=u.reg_read(UC_ARM_REG_PC)
 assert u.mem_read(resume-2,2)==b'\x30\xbf',hex(resume)
 t=val('ms')
def gps(lat,status='A'):
 s=f'GNRMC,110010,{status},{lat},N,12000.0000,E,0,0,010126,,,A'
 c=functools.reduce(operator.xor,s.encode())
 ctx=u.context_save()
 for ch in ('$'+s+'*%02X\r\n'%c).encode():
  wr(0x40013800,32);wr(0x40013804,ch);run('uart')
 u.context_restore(ctx)
def step(dt=60,k=0):
 global t
 t+=dt
 wr(data['ms'],t);wr(0x40010808,7^k)
 u.emu_start(resume+1,0,count=3000000)
 assert u.reg_read(UC_ARM_REG_PC)==resume
def press(k,dt=100):
 step(60,k);step(dt,k);step()
def capture(name):
 b=u.mem_read(data['buf'],1024)
 with open(name+'.svg','w') as f:
  print('<svg width="768" height="384" viewBox="0 0 128 64" xmlns="http://www.w3.org/2000/svg"><rect width="128" height="64" fill="#061823"/><path fill="#74eef4" d="',file=f)
  for i,v in enumerate(b):
   for j in range(8):
    if v>>j&1:print(f'M{i%128} {i//128*8+j}h1v1h-1z',file=f)
  print('"/></svg>',file=f)
boot()
assert not val('valid')
press(1,1200)
assert not any(u.mem_read(0x800fc00,4))
press(4)
assert val('cal')
for mx,my in [(1000,0),(0,1000),(-1000,0),(0,-1000),(1000,0)]:step()
press(4)
assert not val('cal') and val('magok')
print('PASS calibrated simulated compass / no fix blocks SET')
gps('3000.0000')
press(1,1200)
assert val('valid') and val('arrived') and not val('err')
boot()
gps('2959.9400')
step(500)
assert val('dist')==111 and val('az')==0 and val('magok') and not val('arrived')
capture('navigation')
offline=48
step(600)
assert not val('magok')
offline=106
step(500)
assert not val('imuok') and val('magok')
offline=0
step(100)
assert val('imuok') and val('magok')
print('PASS simulated compass and IMU disconnect / recovery')
print('PASS simulated UART, SET, reboot, restored origin, north 111 m')
gps('3000.0000')
step(500)
assert not val('arrived') and val('dist')==111
gps('2959.9430')
step(500)
assert 107<=val('dist')<=109 and not val('arrived')
print('PASS isolated 111 m jump rejected, small step smoothed')
gps('3000.0000')
step(500)
gps('3000.0000')
step(500)
assert val('arrived') and u.mem_read(0x40000420,1)==b'\1'
capture('arrival')
step(4000)
assert not val('valid') and not val('arrived') and u.mem_read(0x40000420,1)==b'\0'
capture('lost')
print('PASS arrival PWM enable / timeout clears fix and PWM')

boot(2)
step(400,1)
assert int.from_bytes(u.mem_read(0x40010810,4),'little')==128
step(400,4)
assert u.mem_read(0x40000420,1)==b'\1'
step(400)
assert u.mem_read(0x40000420,1)==b'\0'
capture('diagnostic')
print('PASS diagnostic mode LED / piezo key controls')
