from check import *
import uuid,csv,os
ids={r:str(uuid.uuid5(uuid.NAMESPACE_DNS,"ReturnV3."+r)) for r in parts}
fps={}
os.makedirs("Return.pretty",exist_ok=True)
open('fp-lib-table','w').write('(fp_lib_table (lib (name "Return")(type "KiCad")(uri "${KIPRJMOD}/Return.pretty")(options "")(descr "On-board footprints")))')
meta=json.load(open("meta.json"))
nets=['']+sorted(set(p[2] for p in pads)-{''})
f=open('Return.kicad_pcb','w')
def out(s):print(s,file=f)
out('(kicad_pcb (version 20221018) (generator pcbnew) (general (thickness 1.6)) (paper "A4") (layers (0 "F.Cu" signal)(31 "B.Cu" signal)(35 "F.Paste" user "F.Paste")(37 "F.SilkS" user "F.Silkscreen")(39 "F.Mask" user)(38 "B.Mask" user)(44 "Edge.Cuts" user)(49 "F.Fab" user))')
for k,n in enumerate(nets):out(f'(net {k} "{n}")')
def at(x,y):return f'{80+x:.4f} {70+y:.4f}'
out(f'(gr_rect (start {at(0,0)}) (end {at(54,86)}) (layer "Edge.Cuts") (width 0.05) (fill none))')
bom=csv.writer(open('Pins.csv','w',newline=''))
bom.writerow(['Ref','Part','Package','PinOrder'])
for r,(v,x,y,ns) in parts.items():
 ps=[p for p in pads if p[0]==r]
 pkg=meta[r][1]
 bom.writerow([r,v,pkg,' '.join(n or '-' for n in ns)])
 fps[r]="Return:"+pkg+"_"+r
 out(f'(footprint "{fps[r]}" (layer "F.Cu") (at {at(x,y)}) (path "/{ids[r]}")')
 mod=[f'(footprint "{pkg}_{r}" (version 20221018) (generator pcbnew) (layer "F.Cu") (fp_text reference "REF**" (at 0 -2)(layer "F.SilkS") hide (effects(font(size 0.7 0.7)(thickness 0.12))))(fp_text value "{pkg}_{r}" (at 0 0)(layer "F.Fab") hide (effects(font(size 0.6 0.6)(thickness 0.1))))']
 dy=1.7 if ps[0][-1] else 0
 if r=='J4':dy=-1.7
 if r.startswith('SW'):dy=3.9
 if r=='J6':dy=1.8
 if r=='J1':dy=1.65
 dx=0 if r=='J4' else (ps[-1][3]-x)/2 if ps[0][-1] else 0
 hide=' hide'
 out(f'(fp_text reference "{r}" (at {dx} {dy}) (layer "F.SilkS"){hide} (effects(font(size 0.75 0.75)(thickness 0.13))))(fp_text value "{v}" (at 0 0)(layer "F.Fab") hide (effects(font(size 0.6 0.6)(thickness 0.1))))')
 if r=='U1':out('(fp_circle (center -4.5 -3.75)(end -4.25 -3.75)(layer "F.SilkS")(width 0.12)(fill solid))')
 for _,i,n,xx,yy,a,b,h in ps:
  typ='thru_hole' if h else 'smd'
  layers=f'(drill {h})(layers "*.Cu" "*.Mask")' if h else '(layers "F.Cu" "F.Paste" "F.Mask")'
  if h==.5:layers=layers.replace('(drill 0.5)','(drill oval 0.5 1.2)')
  mod.append(f'(pad "{i}" {typ} rect (at {xx-x:.4f} {yy-y:.4f})(size {a} {b}){layers})')
  out(f'(pad "{i}" {typ} rect (at {xx-x:.4f} {yy-y:.4f})(size {a} {b}){layers}(net {nets.index(n)} "{n}"))')
 open('Return.pretty/'+pkg+'_'+r+'.kicad_mod','w').write(''.join(mod)+')')
 out(')')
for n,l,a,b,w in tracks:
 layer=['F.Cu','B.Cu'][l]
 out(f'(segment(start {at(*a)})(end {at(*b)})(width {w})(layer "{layer}")(net {nets.index(n)}))')
for n,x,y in vias:out(f'(via(at {at(x,y)})(size 0.6)(drill 0.3)(layers "F.Cu" "B.Cu")(net {nets.index(n)}))')
for n,l in [('GND','B.Cu')]:
 right=129.25 if n=='GND' else 128.55
 out(f'(zone (net {nets.index(n)}) (net_name "{n}")(layer "{l}")(hatch edge 0.5)(connect_pads yes(clearance 0.22))(min_thickness 0.15)(fill yes(thermal_gap 0.3)(thermal_bridge_width 0.3))(polygon(pts(xy 80.5 70.5)(xy 133.5 70.5)(xy 133.5 155.5)(xy 80.5 155.5)))(polygon(pts(xy 125.35 74.35)(xy 125.35 77.65)(xy 128.65 77.65)(xy 128.65 74.35)))(polygon(pts(xy 93 83)(xy 93 89)(xy 99 89)(xy 99 83))))')
out(')');f.close()
# Schematic, custom embedded symbols with direct net labels
uid=lambda:str(uuid.uuid4())
root=uid()
f=open('Return.kicad_sch','w')
out(f'(kicad_sch (version 20211123)(generator eeschema)(uuid {root})(paper "A2")(lib_symbols')
pins='VBAT PC13 PC14 PC15 PD0 PD1 NRST VSSA VDDA PA0 PA1 PA2 PA3 PA4 PA5 PA6 PA7 PB0 PB1 PB2 PB10 PB11 VSS1 VDD1 PB12 PB13 PB14 PB15 PA8 PA9 PA10 PA11 PA12 PA13 VSS2 VDD2 PA14 PA15 PB3 PB4 PB5 PB6 PB7 BOOT0 PB8 PB9 VSS3 VDD3'.split()
eff='(effects(font(size 1.27 1.27)))'
inst=[];paths=[]
for j,(r,(v,x,y,ns)) in enumerate(parts.items()):
 ident=ids[r];
 
 h=2.54*(len(ns)+1);x,y=(73.66,30.48) if not j else (152.4+(j-1)%6*73.66,30.48+(j-1)//6*57.15)
 if r in ['D2','F1']:x,y=(73.66,300.99 if r=='D2' else 336.55)
 if r in ['D3','D4']:x,y=(73.66,220.98 if r=='D3' else 265.43)
 out(f'(symbol "Return:{r}" (pin_names(offset 1.016))(in_bom yes)(on_board yes)(property "Reference" "{r}" (id 0)(at 0 5.08 0){eff})(property "Value" "{v}" (id 1)(at 0 2.54 0){eff})(symbol "{r}_0_1"(rectangle(start -12.7 0)(end 12.7 {-h})(stroke(width 0.254)(type default)(color 0 0 0 0))(fill(type background))))(symbol "{r}_1_1"')
 a=f'(symbol(lib_id "Return:{r}")(at {x} {y} 0)(unit 1)(in_bom yes)(on_board yes)(uuid {ident})(property "Reference" "{r}" (id 0)(at {x} {y-5.08} 0){eff})(property "Value" "{v}" (id 1)(at {x} {y-2.54} 0){eff})'
 a+=f'(property "Footprint" "{fps[r]}" (id 2)(at {x} {y} 0)(effects(font(size 1 1))hide))'
 for i,n in enumerate(ns,1):
  name=pins[i-1] if not j else {'U2':'RX TX GND VCC BCKP PPS FORCE_ON AADET_N NC RESET EX_ANT GND','U3':'SCL VDD NC CS SDO NC NC NC GND CAP GND NC VDDIO NC INT SDA','U4':'SA0 SDx SCx INT1 VDDIO GND GND VDD INT2 NC NC CS SCL SDA','U5':'VIN VSS CE NC VOUT','J1':'B12 B9 A5 B5 A9 A12 SH1 SH2 SH3 SH4','D1':'A K'}.get(r,' '.join(map(str,range(1,10)))).split()[i-1]
  out(f'(pin passive line (at -17.78 {-2.54*i:.2f} 0)(length 5.08)(name "{name}" {eff})(number "{i}" {eff}))')
  a+=f'(pin "{i}" (uuid {uid()}))'
  p=f'{x-17.78:.2f} {y+2.54*i:.2f}'
  inst.append(f'(label "{n}" (at {p} 180)(effects(font(size 1.27 1.27))(justify right bottom))(uuid {uid()}))' if n else f'(no_connect(at {p})(uuid {uid()}))')
 out('))');inst.append(a+')')
 paths.append(f'(path "/{ident}" (reference "{r}")(unit 1)(value "{v}")(footprint "{fps[r]}"))')
out(')');out('\n'.join(inst));out('(sheet_instances(path "/"(page "1")))(symbol_instances'+' '.join(paths)+'))');f.close()


