from pathlib import Path
import shutil,zipfile,hashlib,csv
base=Path('..')
factory=base/'PCBA'
old=Path('../../ReturnV2_1')
def read(p):return p.read_text(encoding='utf-8-sig')
def write(p,s):p.write_text(s,encoding='utf-8-sig')
a=read(old/'PCBA/工厂装配要求.txt')
a=a[:a.index('本版顶面')]+'''请按 5 片制板、其中 2 片装配核算。只询价与工程预审，请勿投产、采购、加入付款流程。请列明后焊、支撑、钢网、换料、损耗和运费，以及能减免的费用。
本版板面 RETURN V3。仅使用同包文件。主 BOM 为 Return_V3_24_BOM.csv，24 项，顶面 43 位。U2 改为带天线的 L86-M33，U3 改为 MMC5983MA，J2 为 C492404 直针。D3、D4 须为双向器件。请核查 U3 和 U4 的焊盘、钢网与零度定义，BZ1 为 C255333，焊盘为 6 × 3 mm，中心间隔 12 mm。请核对开孔方向、板边和按键间距。检查 VBUS、3.3 V 与 GND。
''' +a[a.index('一、PCB'):]
a=a.replace('V2.1 四层','V3 双层').replace('FR-4 四层','FR-4 双层').replace('GTL / G1 地 / G2 3.3 V / GBL','GTL / GBL').replace('83 个','67 个').replace('L80-R','L86-M33').replace('C91552 或等尺寸工艺辅料','（与屏匹配，厂配）').replace('J2 必须','J2 C492404 必须').replace('侧孔向左','声孔朝空旷方向')
write(factory/'工厂装配要求.txt',a.replace('再安排生产','本次仅预审，任何生产均须另行授权'))
for p in [factory/'Assembly_extra.csv',Path('Assembly_extra.csv'),Path('fab.py')]:
 write(p,read(p).replace('C91552','factory match to DS1'))
assert read(factory/'JLC_BOM.csv')==read(factory/'Return_V3_24_BOM.csv')
codes='C967633 C5248080 C14663 C15849 C318884 C57112 C19702 C21190 C19171392 C82942 C7507406 C25804 C4190 C2892418 C492404 C404329 C5339865 C909689 C23186 C255333 C19666 C19224 C22962 C8734'.split()
bom=list(csv.DictReader(read(factory/'Return_V3_24_BOM.csv').splitlines()))
assert len(bom)==len(codes)==24 and {r['编号'] for r in bom}==set(codes)
assert sum(int(r['Quantity']) for r in bom)==43
assert Path('Gerber.zip').read_bytes()==(factory/'Gerber.zip').read_bytes()
assert Path('CPL.csv').read_bytes()==(factory/'CPL.csv').read_bytes()
rfq=Path('../../ReturnV3_Factory_RFQ.zip')
with zipfile.ZipFile(rfq,'w',8) as z:
 for f in sorted(factory.iterdir()):
  if f.name!='JLC_BOM.csv':z.write(f,'PCBA/'+f.name)
with zipfile.ZipFile(rfq) as z:assert z.testzip()==None and len(z.namelist())==6;print(z.namelist())
print(hashlib.sha256(rfq.read_bytes()).hexdigest())
r=read(old/'README.md')
guide='''# 原点返回定位器 V3

**状态为全料试算通过，待工厂工程审核和样机验证。** 只使用带 RETURN V3 丝印的双层板及本目录程序。旧版罗盘驱动、PCB、坐标和物料表不能混用。首次运行需重新校准并设置原点。

## 一　交付和费用

计划由工厂制作 5 片 PCB，其中 2 片装齐、焊好。目标为无需另买板上元件、无需自行焊接。仍需使用外部稳压 5 V USB-C 电源和 ST-Link 下载器、连接线。没有内置电池、充电电路、外壳。Type-C 仅供电。尚未下单、付款、实测或确认工厂承接全部工序。

2026-12-30 嘉立创国内 SMT 系统按 2 套试算，24 行主料全部显示现货，43 个装配位，邮寄、订货、未匹配、不贴均为 0。价格与库存随时变化，未锁定。5 片 54 × 86 mm、FR-4 双层、1.6 mm、1 oz、绿油白字、过孔盖油，网页 40 元（含 10 元品质赔付费）。两套主料 226.61 元，加工估算 401.42 元，SMT 合计 628.03 元，显示 4 天。两项合计 668.03 元。下单助手若能使用页面提示的 10 元优惠则约 658.03 元。此数不保证已包含后焊、模组附料、绝缘支撑或最终运费。

- [顶底铜层交互图](Hardware/Layers.html) · [红蓝图](Hardware/Layers.png) · [装配图](PCBA/Assembly.svg)
- [原理图](Hardware/Return.kicad_sch) · [电气连接图](Hardware/Schematic.svg) · [PCB](Hardware/Return.kicad_pcb) · [测试结果](TEST.txt)
- [制板文件](PCBA/Gerber.zip) · [唯一主 BOM](PCBA/Return_V3_24_BOM.csv) · [坐标](PCBA/CPL.csv) · [装配要求](PCBA/工厂装配要求.txt) · [附加工序](PCBA/Assembly_extra.csv)

**投产前**须取得工厂对双层 CAM、金属化槽、极性和零度、LGA 与 LCC 钢网、USB 外壳脚、DS1 整屏后焊与绝缘固定、J2 直针及附料的确认。附料表内条件性屏幕排针由厂方按来料匹配，不属于 24 行主料。缺料、要求客供、只焊排针、缺屏或改型号时暂停。核实表面处理和最终费用后再决定是否下单。

'''
guide+=r[r.index('## 二'):r.index('## 五')].replace('V2.1','V3')
guide+='''## 五　验证范围

U2 为 [移远 L86-M33](https://quectel.com/content/uploads/2021/03/Quectel_L86_Hardware_Design_V1.3.pdf)，9600 8N1，集成天线。正面朝天，避开金属外壳。在天线馈点附近双面留空，保留底层大面积地。U3 为 [MEMSIC MMC5983MA](https://www.memsic.com/Public/Uploads/uploadfile/files/20220119/MMC5983MADatasheetRevA.pdf)，0x30 地址，读取高 16 位偏移二进制，按板顶为 X、左为 Y 转换。BZ1 使用 [GSC1230YB-3V4000](https://datasheet.lcsc.com/datasheet/pdf/68f17b5b556e4f7ccca2df8aa1cd7426.pdf?productCode=C255333) 的推荐焊盘。

KiCad 自定义符号引脚为被动类型。工厂 Gerber 由独立脚本生成，生产参考丝印和实际铺铜见红蓝图。重新导出前须重铺铜并比对。已做脚本几何和网络检查、Gerber 回读、Keil 构建、ARM 模拟。未完成原生 KiCad ERC/DRC、实际 CAM、焊接及通电。模拟替代了外设寄存器、存储和串口输入，不能证明实板定位、磁方位正负与精度、动态供电、温升、USB 静电保护、屏幕或真实烧录可用。首次务必做四方向实测，未确认前勿依赖本机导航。
'''
write(base/'README.md',guide)
with (base/'TEST.txt').open('a',encoding='utf8') as f:
 f.write('PASS 24 distinct factory codes match observed SMT list; 43 placements. Stock is time dependent.\n')
 assert (base/'Software/Objects/Return.bin').read_bytes()==(base/'Software/Return.bin').read_bytes()
 f.write('PASS uVision and command line BIN identical, SHA256 '+hashlib.sha256((base/'Software/Return.bin').read_bytes()).hexdigest()+'\n')

