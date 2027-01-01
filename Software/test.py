import re,struct,functools,operator
from unicorn import *
from unicorn.arm_const import *
syms={n:int(v,16) for n,v in re.findall(r'^ +([\w]+) +(0x\w+) +Thumb Code',open('Return.map').read(),re.M)}
u=Uc(UC_ARCH_ARM,UC_MODE_THUMB|UC_MODE_MCLASS)
base=0x08000000;ram=0x20000000
u.mem_map(base,65536);u.mem_map(ram,20480)
u.mem_write(base,open('Return.bin','rb').read())
sp,reset=struct.unpack('<II',u.mem_read(base,8))
assert sp==ram+20480 and reset==syms['Reset']
u.reg_write(UC_ARM_REG_SP,sp)
u.emu_start(reset,syms['main']-1,count=100000)
assert u.reg_read(UC_ARM_REG_PC)==syms['main']-1
print('PASS Reset to main')
regs=[UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2,UC_ARM_REG_R3]
def run(n,*a):
 u.reg_write(UC_ARM_REG_SP,sp-32);u.reg_write(UC_ARM_REG_LR,base+65535)
 for r,v in zip(regs,a):u.reg_write(r,v&0xffffffff)
 u.emu_start(syms[n],base+65534,count=300000)
 assert u.reg_read(UC_ARM_REG_PC)==base+65534
 return u.reg_read(regs[0])
p=ram+8192
for lat,lon,m,az in [(10000,0,111,0),(0,10000,111,90),(-10000,0,111,180),(0,-10000,111,270),(0,0,0,0),(10000000,10000000,157249,45)]:
 u.mem_write(p,struct.pack('<iiii',0,0,lat,lon))
 d=run('navigate',p,p+8,p+16);a=struct.unpack('<i',u.mem_read(p+16,4))[0]
 assert abs(d-m)<=1 and a==az,(d,a)
print('PASS 6 distance and bearing cases')
for i in range(-360,361):assert run('sector',i)==int((i%360+22.5)/45)%8
for a,b,c in [(0,10,1),(1,14,1),(1,15,0),(0,11,0)]:assert run('arrival',a,b)==c
print('PASS 721 headings / 4 arrival transitions')
for status,lat,rc in [('A','4807.038',1),('V','4807.038',-1),('A','4860.000',-1),('A','9100.000',-1),('A','1234.000',0)]:
 s=f'GNRMC,123519,{status},{lat},S,01131.000,W,0,0,010126,,,A'
 c=functools.reduce(operator.xor,s.encode())^(rc==0)
 u.mem_write(p,('$'+s+'*%02X'%c).encode()+bytes(1))
 assert run('rmc',p,p+128)==rc&0xffffffff
 if rc==1:assert struct.unpack('<ii',u.mem_read(p+128,8))==(-481173000,-115166667)
print('PASS RMC valid, invalid, limits, checksum')
for a,b in [(359,1),(1,359)]:
 u.mem_write(sp-32,struct.pack('<dd',.1,b))
 run('fuse',*struct.unpack('<IIII',struct.pack('<dd',a,0)))
 y=struct.unpack('<d',struct.pack('<II',*[u.reg_read(r) for r in regs[:2]]))[0]
 assert abs(y-a)<1 and abs(y-a)>.1,y
print('PASS circular fusion')
