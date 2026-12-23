"""Write the review records of the monitor and the desk cables. Photo ids are in the shared library."""
import json,re
from pathlib import Path
O=Path(__file__).resolve().parents[2]
SRC=[['Dell M780 17 inch CRT, RecycledGoods','https://recycledgoods.com/dell-m780-17-crt-svga-color-monitor-1600-x-1200-26dp/'],['Dell M770, CRT Database','https://crtdatabase.com/crts/dell/dell-m770'],['IEC 60320 C14 inlet drawing, Mouser','https://www.mouser.com/catalog/specsheets/KC-300198.pdf']]
def part(id,group,label,q,checks,photos,views,variant,feat,**k):
 f={}
 for a in feat:f[a if type(a)==str else a[0]]='modeled' if type(a)==str else {'adapted':a[1]}
 return dict(id=id,group=group,label=label,question=q,checks=checks,views=photos+views,counterpart=dict(variant=variant,source='Library photos '+', '.join(photos),photos=photos,features=f),**k)
def wear(finish,scan,marks,parts,n):return dict(finish=finish,scan=scan,wear=dict(clean=f'Clean/maps/{n}_BaseColor.png',marks=[dict(what=a,where=b) for a,b in marks]),parts=parts)
def write(d,asset,exports,original,renders,parts,mats,cov,fast):
 im={}
 for p in parts:
  for v in p['views']:im[v]=dict(file=f'proof/{renders[v]}.png',role='render',label='Model '+v[2:]) if v[:2]=='r_' else dict(file=original,role='original',label='Original SR2') if v=='original' else dict(library=v,role='photo')
 for v,f in renders.items():im.setdefault(v,dict(file=f'proof/{f}.png',role='render',label='Model '+v[2:]))
 (O/d/'review.json').write_text(json.dumps(dict(asset=asset,exports=exports,sources=SRC,images=im,parts=parts,materials=mats,coverage=cov,fasteners=fast),indent=1,ensure_ascii=False),encoding='utf8')
m=lambda i:f'crt-m780-{i:02d}'
beige=['Plastic004','Plastic018B','Plastic013B'];dust=[('grey dust','ledges and pores'),('film','broad patches'),('pale scuffs','edges')]
P=[
 part('case','Case','Case and bezel','Do the outline, shoulders, parting line and yellowing match the photos?',['part','surface'],[m(7),m(11),m(15)],['original','r_front','r_rear','r_left'],'Dell M780 17 inch CRT case, 1999',['bowed front bezel','parting line behind the bezel','ribbed shoulder','box shaped rear housing',('Dell name','Ultor brand, chosen by the user')]),
 part('screen','Front','Picture tube glass','Does the glass look like a dark, switched off tube with dust and prints?',['part','surface'],[m(7),m(10)],['r_face','r_corner'],'17 inch shadow mask tube, dark glass, switched off',['nearly flat curved glass','folded recess corners','dark gap round the glass','smoky reflections']),
 part('controls','Front','Menu buttons','Do all five buttons and their symbols match the close-up, with no symbol cut off?',['control','print'],[m(9),'crt-r11-m780'],['r_controls','r_face'],'Dell M780 four piece menu button row',['round menu button','split minus and plus button','round enter button','raised symbols','brightness and contrast marks'],artwork={'menu, brightness, contrast and enter marks':m(9),'minus and plus':m(9)},seat=dict(raised='art/seat.json')),
 part('power','Front','Power button and light','Is the power symbol whole, and is the light beside it?',['control','print'],[m(9),'crt-r11-m780'],['r_power','r_face'],'Dell M780 round power button with green light',['large round button','raised power symbol','small light beside it','ring gap round the button'],artwork={'power':'power'},seat=dict(raised='art/seat.json')),
 part('logo','Front','ULTOR name','Is the name printed flat on the case, front and back?',['print'],[m(9),m(13)],['original','r_foot','r_rear'],'Printed maker name under the glass and on the back',['grey printed letters under the glass','larger name on the back','flat ink with no raised edge',('Dell name','Ultor brand, chosen by the user')],artwork={'ULTOR':{'design':'SR2's own Ultor logo, chosen by the user'}},seat=dict(flat='printed into the color map')),
 part('vents','Vents','Top, back and side vents','Do the holes and ribs match the photos in size and spacing?',['part','surface'],[m(12),m(13),'crt-r8-m780'],['r_vents','r_top','r_back'],'Dell M780 square hole vent grids between ribs',['rows of square holes','plain ribbed centre panel','ribs carried over the shoulder','dark inside behind the holes']),
 part('label','Back','Rating label','Is the label flat, readable and worn like the real one?',['print','surface'],[m(14),m(13)],['r_label','r_rear'],'Dell M780 silver rating label, August 1999',['certification marks','barcode','serial number','printed columns and rules',('Dell company lines','Ultor brand, chosen by the user')],artwork={'certification marks, barcode and text':m(14),'ULTOR lines':{'design':'SR2's own Ultor logo, chosen by the user'}},seat=dict(flat='printed into the color map')),
 part('serial','Back','Serial sticker','Is the sticker flat and worn at its edges?',['print','surface'],[m(16),m(15)],['r_serial','r_left'],'Dell M780 white serial number strip',['typewriter style number','rounded white strip','dirty edges'],artwork={'serial number':m(16)},seat=dict(flat='printed into the color map')),
 part('inlet','Back','Power inlet','Does the socket have both cut corners, the rim and three pins like the photo?',['port'],['qcpsu2','crt-r9-m780'],['r_socket','r_leads','r_tub'],'IEC 60320 C14 inlet without screw ears',['two cut corners beside the earth pin','black pebbled rim','deep cavity','three flat pins, earth lowest'],socket=dict(measured='art/sockets.json')),
 part('boot','Back','Video cable exit','Does the cable leave through a ribbed boot?',['continuity'],[m(17),m(15)],['r_leads','r_tub'],'Dell M780 captive video cable strain relief',['collar against the case','ribs that let it bend','same beige as the cable']),
 part('sidescrew','Back','Side slot screws','Are the screws down inside the side slots?',['fastener','part'],[m(11),m(17)],['r_slot'],'Brass coloured case screw inside a tapered side slot',['tapered finger shaped slot','square end','recessed screw with a cross drive'],fastener=dict(type='screw',head='pan',drive='Phillips',finish='yellow zinc')),
 part('underside','Underside','Underside and shield plate','Do the slot rows and the steel plate match the photo?',['part','surface'],[m(17),m(19)],['r_under','r_tray'],'Dell M780 underside with steel shield plate',['steel plate with two stamped ribs','five hooks for the base','rows of slots at both sides and the back','two round feet sockets near the front']),
 part('stand','Base','Tilt base','Do the disc, ribs and rubber feet match?',['part','surface'],[m(18),m(19),m(7)],['original','r_under','r_foot'],'Dell M780 round tilt base',['round disc with a dished top','rings and spokes underneath','six screw bosses','three round rubber feet','stepped slots and springs round the latch','moulded part number and material mark']),
]
W=[('yellowing','whole case, stronger on top'),('grime','seams and recesses'),('dark scuffs','edges that get knocked')]
M=dict(
 Bezel=wear('textured',beige,[('yellowing','top and sides of the bezel'),('dust and grime','along the glass'),('finger polish','round the buttons'),('peeled tag ghost','upper left corner')],['case','controls','power','logo'],'Bezel'),
 Cowl=wear('textured',beige,[('yellowing','top of the case'),('dust','vent bars and the ledge under the ribs'),('dark scuffs','sides'),('grime','parting line'),('worn label edges','rating label')],['case','vents','label','serial'],'Cowl'),
 Stand=wear('textured',beige,[('yellowing','top of the disc'),('scuffs','rim'),('dust','round the neck')],['stand','underside'],'Stand'),
 Screen=wear('smooth',['Fingerprints002','SurfaceImperfections013','Scratches005'],[('dust film','whole glass, heavier along the bottom'),('fingerprints','near the buttons'),('wipe streaks','middle'),('fine scratches','scattered')],['screen'],'Screen'),
 Putty=wear('textured',['Plastic004'],W,['controls','power','boot','inlet'],'Putty'),
 Carbon=wear('textured',['Plastic004'],dust,['inlet'],'Carbon'),Ink=wear('textured',['Plastic004'],dust,['vents'],'Ink'),File=wear('textured',['Plastic004'],dust,['stand'],'File'),
 Signal=wear('textured',['Plastic004'],[('fading','front of the lens'),('dust film','round the lens'),('fine scratches','lens')],['power'],'Signal'),
 Trim=wear('metal',['Metal041A'],[('tarnish','shield plate'),('rust specks','low spots of the plate'),('scratches','round the hooks')],['underside','inlet'],'Trim'),
 Brass=wear('metal',['Metal048C'],[('dull patches','screw head'),('dust','drive recess'),('scratches','tool faces')],['sidescrew'],'Brass'))
C={'materials and aging':['case'],'labels and print':['label','serial','logo'],'seams and panel gaps':['case'],'vents and grilles':['vents'],'hinges and latches':['underside'],'feet and casters':['stand'],'cables and strain relief':['boot'],'welds':{'absent':'moulded plastic case, and the shield plate is one stamped sheet'},'screens and lights':['screen','power'],'back':['case','vents'],'underside':['underside']}
write('Monitor/R1','SR2 office monitor',['game/Monitor_LOD0.glb'],'../../TubeFront.png',{'r_'+v:v+'_soft_wear0' for v in 'front face rear back left top under controls power corner vents label slot serial tub leads foot socket tray'.split()},P,M,C,['sidescrew'])
Q=[
 part('cords','Cables','Three desk cables','Do the cables hang and lie like real, heavy cords?',['continuity','surface'],[m(8),m(12),m(7)],['original','r_desk','r_floorcord','r_bay'],'SVT and SJT mains cords and a UL 2919 video cable',['round jacket with printed type line','loose bends with no kinks','spare length lying on the floor','two beige cords and one black cord'],),
 part('jacket','Cables','Printed cable jacket','Is the type line printed flat along the jacket?',['print'],['crt7',m(8)],['r_floorcord'],'SVT 60C 3/C 18AWG printed mains jacket',['small repeating type line','flat ink','worn away in places'],artwork={'cable type line':'crt7'},seat=dict(flat='printed into the color map')),
 part('vga','Plugs','Video plug','Does the plug match the photo and sit in the PC port?',['part','fastener'],[m(12),'crt-r7-m780','qcvga0'],['r_vgaport','r_pcback'],'Blue moulded DE-15 video plug with thumb screws',['blue hood','two ribbed thumb screws','steel shell inside the socket','ribbed strain relief'],fastener=dict(type='thumbscrew',head='knurled barrel',drive='slotted',finish='blue plastic over steel')),
 part('c13','Plugs','Power plugs at the PC and monitor','Do both plugs sit fully in their sockets?',['part'],['crt7','qcpsu2'],['r_iecport','r_monback'],'IEC 60320 C13 moulded connector',['nose with two cut corners inside the socket','wide shoulders against the rim','grip ribs on both sides','ribbed strain relief']),
 part('mains','Plugs','Wall plugs','Do both plugs sit flat against the outlet?',['part'],['ward-cord0','ward-cord1',m(8)],['r_wall','r_plug'],'NEMA 5-15P moulded plug',['rounded moulded body','two flat blades and a round earth pin','cord leaves downward','grip ribs']),
 part('outlet','Outlet','Wall outlet','Do the plate, slots and screw match the photo?',['part','fastener'],['ward-socketextra0','ward-socket0'],['original','r_wall','r_plug'],'NEMA 5-15R duplex receptacle with single gang plate',['plate with rounded edges','two sets of slots','round earth holes','plate screw'],fastener=dict(type='screw',head='oval',drive='slotted',finish='painted steel')),
 part('ferrite','Cables','Ferrite core','Is the moulded lump on the video cable?',['part'],[m(13),m(17)],['r_desk','r_under'],'Moulded ferrite suppressor on a video cable',['round moulded barrel','necked ends','same beige as the cable']),
]
cord=[('grime','undersides and floor lengths'),('yellowing','upper lengths'),('worn print','where the cord rubs')]
N={**{f'Cord{i}':wear('textured',['Plastic013B','Plastic004'],cord,['cords','jacket'],f'Cord{i}') for i in (1,)},
 'Plate':wear('smooth',['Plastic004'],[('yellowing','whole plate'),('hand grime','round the slots'),('scuffs','plate edges')],['outlet'],'Plate'),
 'Ink':wear('textured',['Plastic004'],dust,['outlet'],'Ink'),'Carbon':wear('textured',['Plastic004'],dust,['c13','mains'],'Carbon'),
 'Putty':wear('textured',['Plastic004'],W,['c13','mains','ferrite'],'Putty'),
 'Indigo':wear('textured',['Plastic004'],[('fading','outer faces'),('dust film','recesses'),('fine scratches','thumb screws')],['vga'],'Indigo'),
 'Trim':wear('metal',['Metal041A'],[('tarnish','shell'),('rust specks','low spots'),('scratches','tool faces')],['vga','outlet'],'Trim'),
 'Brass':wear('metal',['Metal048C'],[('dull patches','blades'),('dust','behind the blades'),('scratches','plug path')],['mains'],'Brass')}
write('Leads/R1','SR2 office desk cables',['game/Leads1_LOD0.glb'],'../../OG_DeskPC.png',{**{'r_'+v:v+'1_soft_wear0' for v in 'bay desk wall plug pcback vgaport iecport monback floorcord'.split()},'r_under':'../../../Monitor/R1/proof/tray_soft_wear0'},Q,N,
 {'materials and aging':['cords'],'labels and print':['jacket'],'seams and panel gaps':{'absent':'moulded one piece plugs'},'vents and grilles':{'absent':'cables have none'},'hinges and latches':{'absent':'cables have none'},'feet and casters':{'absent':'cables have none'},'cables and strain relief':['cords','c13'],'welds':{'absent':'moulded plastic'},'screens and lights':{'absent':'cables have none'},'back':['vga','c13'],'underside':['cords']},['vga','outlet'])
# PC tower: record how its marks sit and which openings are measured
f=O/'Dimension/R2/review.json';r=json.loads(f.read_text(encoding='utf8'))
for p in r['parts']:
 if 'print' in p['checks']:p['seat']=dict(flat='printed into the color map')
 if p['id']=='inlet':p['socket']=dict(measured='art/sockets.json')
 if p['id']=='voltage':p['socket']=dict(none='a slide switch behind a window, nothing plugs into it')
f.write_text(json.dumps(r,indent=1,ensure_ascii=False),encoding='utf8')
