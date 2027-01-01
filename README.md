# 原点返回定位器 V3（f）

**状态为全料试算通过，待工厂工程审核和样机验证。** 只使用带 RETURN V3 丝印的双层板及本目录程序。旧版罗盘驱动、PCB、坐标和物料表不能混用。首次运行需重新校准并设置原点。

## 一　交付和费用

计划由工厂制作 5 片 PCB，其中 2 片装齐、焊好。目标为无需另买板上元件、无需自行焊接。仍需使用外部稳压 5 V USB-C 电源和 ST-Link 下载器、连接线。没有内置电池、充电电路、外壳。Type-C 仅供电。尚未下单、付款、实测或确认工厂承接全部工序。

2026-12-30 嘉立创国内 SMT 系统按 2 套试算，24 行主料全部显示现货，43 个装配位，邮寄、订货、未匹配、不贴均为 0。价格与库存随时变化，未锁定。5 片 54 × 86 mm、FR-4 双层、1.6 mm、1 oz、绿油白字、过孔盖油，网页 40 元（含 10 元品质赔付费）。两套主料 226.61 元，加工估算 401.42 元，SMT 合计 628.03 元，显示 4 天。两项合计 668.03 元。下单助手若能使用页面提示的 10 元优惠则约 658.03 元。此数不保证已包含后焊、模组附料、绝缘支撑或最终运费。

* [顶底铜层交互图](Hardware/Layers.html) · [红蓝图](Hardware/Layers.png) · [装配图](PCBA/Assembly.svg)
* [原理图](Hardware/Return.kicad_sch) · [电气连接图](Hardware/Schematic.svg) · [PCB](Hardware/Return.kicad_pcb) · [测试结果](TEST.txt)
* [制板文件](PCBA/Gerber.zip) · [唯一主 BOM](PCBA/Return_V3_24_BOM.csv) · [坐标](PCBA/CPL.csv) · [装配要求](PCBA/工厂装配要求.txt) · [附加工序](PCBA/Assembly_extra.csv)

**投产前**须取得工厂对双层 CAM、金属化槽、极性和零度、LGA 与 LCC 钢网、USB 外壳脚、DS1 整屏后焊与绝缘固定、J2 直针及附料的确认。附料表内条件性屏幕排针由厂方按来料匹配，不属于 24 行主料。缺料、要求客供、只焊排针、缺屏或改型号时暂停。核实表面处理和最终费用后再决定是否下单。

## 二　到货、上电和下载

1. 检查屏幕、天线、按键、J2 排针都已装上。断电检查 3.3 V 和 GND 之间无持续短路。首次用有限流能力的 5 V USB 电源。J2 左起第 1 脚与第 4 脚间应约为 3.3 V。有明显过热或电压异常立即断电。出厂空白芯片不会显示导航界面。
2. 断电接 ST-Link。把板子正面朝自己、USB-C 朝下，J2 从左到右如下。只连接一个目标板。接好后通过 USB-C 给板子独立供电。

|J2|接到下载器|
|-|-|
|1 V|仅接标为目标板电压检测输入的 VTref。下载器上若是 3.3 V 电源输出就留空，禁止并联供电|
|2 D|SWDIO|
|3 C|SWCLK|
|4 G|GND，共地|
|5 R|NRST，探针没有该脚时可先留空|

3. 在 Windows 中完整解压，双击 [Software/flash.cmd](Software/flash.cmd)。脚本编译、下载、校验、复位，会覆盖目标板现有程序。看到 Flash and verify completed. 才表示工具报告成功。该链路未连接实板验证。若失败，检查探针驱动、接线、供电和占用探针的其他程序。
4. [Return.uvprojx](Software/Return.uvprojx) 可用 µVision 打开，Arm Compiler 6.21，STM32F1xx\_DFP 2.4.1。脚本调用本机 Keil 编译器和 STM32CubeProgrammer，路径分别在 build.cmd 和 flash.cmd 中。也可用 STM32CubeProgrammer 的 SWD 模式手动下载并校验 [Return.hex](Software/Return.hex)。若用 µVision 下载，先将 Debug 和 Utilities 切到 ST-Link / SWD，核对 Flash 算法。

## 三　整板自检

按住中键 PAGE 接通电源，直到出现 RETURN V3 TEST 后松开。[自检模拟画面](Software/diagnostic.svg)

* IMU ID OK 表示读到 LSM6DS3TR-C 预期 ID。MAG XY 两个数字应随水平转动变化。仅有总线应答不足以确认航向准确。
* RX INDEX 应随串口数据变化，达到 511 后循环。GPS NO FIX 时到室外开阔处让天线朝天，等待 GPS FIX。室内无定位不一定代表硬件损坏。
* 分别按左、中、右，KEYS 应为 1、2、4，松开为 0。按住左键亮灯，按住右键短测蜂鸣。松开按键后断电重启退出。
* 黑屏时先确认正常烧录与 3.3 V，再核对 DS1 供电极性、焊点、SSD1315 地址和屏幕初始化兼容性。不要自行接 5 V 给屏幕。

## 四　首次导航

正常开机水平静置 2 秒，GPS 所在板顶为前方。远离铁桌、磁扣、喇叭和手机。

1. 主页面按右键 CAL，水平慢转两圈。SPAN 两项均大于 200 后再按 CAL 保存，PAGE 取消。
2. PAGE 依次切换导航、坐标与 UTC、真北修正。用已知真北参考，在修正页左键加 1°、右键减 1°、中键保存。朝东、南、西时应接近 90°、180°、270°。若顺时针转动时读数反向，暂停使用并复核传感器安装方向。
3. 等 GPS OK 且坐标稳定，在主页面长按左键 SET 约 1.2 秒存原点。再次长按会覆盖。保存时勿断电。原点和校准保存在 0x0800FC00，整片擦除会丢失。
4. 走远至少 15 米再返回。M 为直线距离，BRG 为真北方位角，箭头为相对设备的八方向。进入 10 米范围亮灯并鸣响，达到 15 米解除。该阈值不是精度承诺。定位失效停止指引，静止约 30 秒降低亮度和刷新频率。
5. 建议在 50、100、200 米处记录三轮误差、报警距离、断电恢复与信号中断表现。按道路安全通行，设备不提供避障或路线规划。测试时保留备用导航。

## 五　验证范围

U2 为 [移远 L86-M33](https://quectel.com/content/uploads/2021/03/Quectel_L86_Hardware_Design_V1.3.pdf)，9600 8N1，集成天线。正面朝天，避开金属外壳。在天线馈点附近双面留空，保留底层大面积地。U3 为 [MEMSIC MMC5983MA](https://www.memsic.com/Public/Uploads/uploadfile/files/20220119/MMC5983MADatasheetRevA.pdf)，0x30 地址，读取高 16 位偏移二进制，按板顶为 X、左为 Y 转换。BZ1 使用 [GSC1230YB-3V4000](https://datasheet.lcsc.com/datasheet/pdf/68f17b5b556e4f7ccca2df8aa1cd7426.pdf?productCode=C255333) 的推荐焊盘。

KiCad 自定义符号引脚为被动类型。工厂 Gerber 由独立脚本生成，生产参考丝印和实际铺铜见红蓝图。重新导出前须重铺铜并比对。已做脚本几何和网络检查、Gerber 回读、Keil 构建、ARM 模拟。未完成原生 KiCad ERC/DRC、实际 CAM、焊接及通电。模拟替代了外设寄存器、存储和串口输入，不能证明实板定位、磁方位正负与精度、动态供电、温升、USB 静电保护、屏幕或真实烧录可用。首次务必做四方向实测，未确认前勿依赖本机导航。

