from pathlib import Path
def edit(f,*pairs):
 p=Path(f);s=p.read_text(encoding='utf-8-sig')
 for a,b in pairs:
  assert a in s,a
  s=s.replace(a,b)
 p.write_text(s,encoding='utf8')
edit('design.py',('L80-R','L86-M33'),('C188357','C909689'),('19,16,[','16,16,['),('5.85-2.54','6.35-2.54'),('-6.85+','-6.35+'),('30,y,V,G','32.75,y,V,G'),('QMC5883L','MMC5983MA'),('C976032','C404329'),("V,'','','','SETP',G,'CAP',G,'SETC'","V,G,'','','',G,'CAP',G,''"),('ring(1.25,4)','ring(1.275,4)'),('(.4,.25)','(.45,.30)'),('(.25,.4)','(.30,.45)'),("'220n',44,3,'SETC','SETP'","'10u',43.75,4.5,'CAP',G,180"),("'4u7',42,5.25","'10u',43.75,6"),("'100n',50,6","'1u',50,6"),('C138801','C492404'),('2.54-1x5P','PZ254V-11-05P'),('C72043','C19171392'),('GREEN','YLED0603YG'),('PT-1203-3','GSC1230YB-3V4000'),('C7030396','C255333'),('PESD5V0S1BA-QF','PESD5V0S1BA,115'),('C6357014','C19224'))
edit('route.py',('if n in (G,V):','if n==G:'),('abs(X-19)<7.5','abs(X-16)<9.45'),('abs(Y-16)<8.5','abs(Y-16)<9.45'),('abs(X-19)<6.45','abs(X-16)<6.46'),('abs(Y-16)<8.1','abs(Y-16)<9.45'),('w=.2 if n in (V,G)','w=.26 if n==V else .2 if n==G'),('cost[:,bad]=-1',"""cost[:,bad]=-1
 if n not in (G,V,'GPS_TX'):cost[:,(X<31)&(Y<31)]=-1
 cost[1,(X<31)&(Y<31)]=-1
 if n not in (G,V,'CAP','SCL','SDA'): cost[:,(X>42)&(Y<10)]=-1"""),('cost[1]*1.08','cost[1]*1.65'),('if not np.isfinite(dist[e]):','if not np.isfinite(dist[e]):'))
edit('check.py',('["GND","V33"]','["GND"]'))
edit('audit.py',("8:'SETP',9:'GND',10:'CAP',11:'GND',12:'SETC',","5:'GND',9:'GND',10:'CAP',11:'GND',"))
edit('assembly.py',("'U2':(16,16)","'U2':(18.4,18.4)"),('V2.1','V3'),('L80-R','L86-M33'),('QMC5883L','MMC5983MA'),('PT-1203-3','GSC1230YB-3V4000'),('侧出声孔朝左','核实声孔方向'),('15,15,','17.4,17.4,'))
edit('diagram.py',('V2.1','V3'))
edit('base.py',('V2.1','V3'))
edit('export.py',('ReturnV2','ReturnV3'),('(1 "In1.Cu" power)(2 "In2.Cu" power)',''),('RX TX GND VCC BCKP PPS RSV RSV NC RESET RSV GND','RX TX GND VCC BCKP PPS FORCE_ON AADET_N NC RESET EX_ANT GND'),('SCL VDD NC S1 NC NC NC SETP GND C1 GND SETC VDDIO NC DRDY SDA','SCL VDD NC CS SDO NC NC NC GND CAP GND NC VDDIO NC INT SDA'),("[('GND','In1.Cu'),('V33','In2.Cu')]","[('GND','B.Cu')]"),('(xy 125.45 74.45)(xy 125.45 77.55)(xy {right} 77.55)(xy {right} 74.45)','(xy 125.35 74.35)(xy 125.35 77.65)(xy 128.65 77.65)(xy 128.65 74.35)))(polygon(pts(xy 93 83)(xy 93 89)(xy 99 89)(xy 99 83)'))
