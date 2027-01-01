from pathlib import Path
p=Path('../Software/main.c')
s=p.read_text().replace('RETURN V2 TEST','RETURN V2.1 TEST').replace('int mag=rd(13,0,b,6);','int mag=rd(13,9,b,1)&&b[0]==0x15&&rd(13,0,b,6);')
p.write_text(s)
p=Path('../Software/system_test.py')
s=p.read_text().replace('a,r,ptr,n=[u.reg_read(z) for z in regs]','''a,r,ptr,n=[u.reg_read(z) for z in regs]
 if a==offline:
  u.reg_write(regs[0],0)
  u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
  return''').replace('b={(13,6)','b={(13,9):bytes([0x15]),(13,6)').replace('mx,my=1000,0','offline=0\nmx,my=1000,0').replace('capture(\'navigation\')',"""capture('navigation')
offline=13
step(600)
assert not val('magok')
offline=106
step(500)
assert not val('imuok') and val('magok')
offline=0
step(100)
assert val('imuok') and val('magok')
print('PASS simulated compass and IMU disconnect / recovery')""")
p.write_text(s)

