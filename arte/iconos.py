# Iconos de todas las consolas: dibujos propios y genericos, sin marcas ni logotipos. Necesita: cairosvg, Pillow
# python3 arte/iconos.py            -> ports/filtros/iconos.bin (los de la app)
# python3 arte/iconos.py <carpeta>  -> un PNG de 228x140 por sistema, con el nombre que usa ArkOS
import cairosvg,io,re
from PIL import Image
w='#fff'
def r(x,y,a,b,q=0,f=w,e=''): return f'<rect x="{x}" y="{y}" width="{a}" height="{b}" rx="{q}" fill="{f}" {e}/>'
def c(x,y,q,f=w,e=''): return f'<circle cx="{x}" cy="{y}" r="{q}" fill="{f}" {e}/>'
def p(d,f=w,e=''): return f'<path d="{d}" fill="{f}" {e}/>'
def ln(d,s,k=w): return f'<path d="{d}" fill="none" stroke="{k}" stroke-width="{s}" stroke-linecap="round" stroke-linejoin="round"/>'
def dp(x,y,s,f='K'): return r(x-s,y-s/3,2*s,2*s/3,s/6,f)+r(x-s/3,y-s,2*s/3,2*s,s/6,f)
I={
'gb':(('#7C93F2','#3F55C4'),r(-14,-22,28,44,4)+r(-10,-18,20,16,2,'K')+dp(-6,8,4.5)+c(5,10,2.5,'K')+c(9.5,6,2.5,'K')),
'gbc':(('#B08AF5','#7440CF'),r(-14,-22,28,44,8)+r(-10,-17,20,15,2,'K')+r(-8,-15,5.4,11,1,'#FF7A7A')+r(-2.7,-15,5.4,11,1,'#FFD35C')+r(2.6,-15,5.4,11,1,'#6BE39A')+dp(-6,8,4.5)+c(5,10,2.5,'K')+c(9.5,6,2.5,'K')),
'gba':(('#5CB8F5','#1F6FD0'),r(-31,-15,62,30,13)+r(-14,-10,28,20,2.5,'K')+dp(-22,0,5)+c(20,3,2.8,'K')+c(25.5,-2,2.8,'K')),
'snes':(('#A79BE0','#5E50A8'),r(-31,-13,62,26,13)+dp(-19,0,6.5)+c(19,-6,3,'#5B7CFF')+c(19,6,3,'#FFC53D')+c(13,0,3,'#3CC47C')+c(25,0,3,'#FF5A5F')+ln('M-5 3L-2 -1M2 3L5 -1',2.6,'K')),
'nes':(('#F27A7A','#C4323F'),r(-31,-13,62,26,3)+dp(-20,0,6.5)+r(-9,3,6,3,1.5,'K')+r(-1,3,6,3,1.5,'K')+c(14,2,4,'K')+c(24,2,4,'K')),
'megadrive':(('#5B6785','#262E47'),p('M-31 14C-34 -6 -22 -15 -10 -13Q0 -11 10 -13C22 -15 34 -6 31 14C30 19 21 19 17 11Q0 7 -17 11C-21 19 -30 19 -31 14Z')+dp(-18,-1,6)+c(10,2,3.2,'K')+c(17.5,-1,3.2,'K')+c(25,-3,3.2,'K')),
'gamegear':(('#4CC9CF','#14808C'),r(-31,-18,62,36,9)+r(-15,-13,30,23,3,'K')+p('M-9 5L-3 -4L1 1L5 -7L10 5Z','#fff','opacity=".9"')+dp(-23,0,5)+c(20.5,4,2.8,'K')+c(25.5,-1,2.8,'K')),
'fds':(('#F5B94A','#C77A12'),r(-19,-22,38,44,4)+r(-10,-22,20,13,1.5,'K')+r(2,-20,4.5,9,1)+r(-13,0,26,16,2,'K')+ln('M-8 5H8M-8 11H3',2.4)),
'psx':(('#9AA6BF','#56617E'),c(0,0,22)+c(0,0,7.5,'K')+c(0,0,3)+ln('M-14 -9A17 17 0 0 1 -5 -15.5M14 9A17 17 0 0 1 5 15.5',2.6,'K')),
'n64':(('#5FD08C','#1D8A4E'),p('M-10.5 -25H10.5L25 -10.5V10.5L10.5 25H-10.5L-25 10.5V-10.5Z')+c(0,0,19,'K')+c(3.5,-3.5,14)+c(3.5,-3.5,9.5,'none','stroke="K" stroke-width="2.4"')+c(3.5,-3.5,4,'none','stroke="K" stroke-width="2.4"')),
'nds':(('#8FA0B8','#46546E'),r(-20,-23,40,22,4)+r(-20,1,40,22,4)+r(-10,-19,20,14,1.5,'K')+r(-10,5,20,14,1.5,'K')+dp(-15,12,3.2)+c(15,9,2,'K')+c(15,15,2,'K')+r(-12,-2,24,4,2)),
'pico-8':(('#FF8FB8','#D83A78'),''.join(r(-17.5+5*x,-17.5+5*y,5.3,5.3,0,w,"shape-rendering=\"crispEdges\"") for y,l in enumerate(('...#...','...#...','#######','.#####.','..###..','.##.##.','.#...#.')) for x,q in enumerate(l) if q=='#')),
'ports':(('#46CDB4','#128070'),ln('M0 -20V6M-10 -3L0 7L10 -3M-21 7V13Q-21 19 -15 19H15Q21 19 21 13V7',5.5)),
'opciones':(('#8E97A8','#4B5365'),ln('M-22 -13H22M-22 0H22M-22 13H22',4)+''.join(c(x,y,6.5)+c(x,y,2.8,'K') for x,y in((9,-13),(-9,0),(13,13)))),
'joyas-ocultas':(('#4FDB9A','#0F8A5A'),p('M-14 -18H14L25 -5L0 21L-25 -5Z')+ln('M-25 -5H25M-14 -18L-9 -5L0 21L9 -5L14 -18M-9 -5L0 -18L9 -5',2.2,'K')),
'rpg-y-aventura':(('#F7C95B','#B8780F'),'<g transform="rotate(45)">'+p('M-4 9V-20L0 -28L4 -20V9Z')+r(-12,9,24,5,2.5)+r(-3,14,6,10,2)+c(0,26,4)+r(-.9,-19,1.8,27,.9,'K')+'</g>'),
'puzzles':(('#B58BFF','#6A38D6'),r(-21,-18,13,13,3)+r(-6.5,-18,13,13,3,w,'opacity=".75"')+r(-6.5,-3.5,13,13,3)+r(8,-3.5,13,13,3)+r(-21,11,42,5,2.5,w,'opacity=".55"')),
'pokemon':(('#8EDB5B','#3B9130'),c(0,-3,16)+p('M-15 -7Q-18 -18 -15 -25Q-7 -23 -3 -17ZM15 -7Q18 -18 15 -25Q7 -23 3 -17Z')+r(-8.5,-8,5,8,2.5,'K')+r(3.5,-8,5,8,2.5,'K')+''.join(p(f'M{x-6} 25Q{x-5} {t+9} {x+k} {t}Q{x+6} {t+10} {x+6} 25Z',f,'stroke="K" stroke-width="1.8"') for x,t,k,f in ((-27,6,-5,'#D8F5C2'),(27,6,5,'#D8F5C2'),(-9,5,-3,'#D8F5C2'),(9,5,3,'#D8F5C2'),(-18,1,-4,w),(18,1,4,w),(0,8,1,w)))),
'carreras':(('#FF7A5C','#D22B36'),ln('M-19 -21V22',4)+r(-15,-20,36,26,2)+''.join(r(-15+9*x,-20+6.5*y,9,6.5,0,'K') for x in range(4) for y in range(4) if (x+y)%2)),
'plataformas':(('#6FD0F7','#2285CE'),r(-28,10,20,9,3)+r(-6,1,17,9,3)+r(13,-7,17,9,3)+ln('M22 -8V-23',2.8)+p('M22 -23L10 -18.5L22 -14Z')+c(-18,1,5.5)),
'accion':(('#FFA24A','#E0561B'),p('M6 -24L-16 4H-2L-6 24L16 -5H2Z')),
'en-espanol':(('#5F8DFF','#2B4FD0'),p('M-18 -20H18Q26 -20 26 -12V6Q26 14 18 14H-2L-13 23V14H-18Q-26 14 -26 6V-12Q-26 -20 -18 -20Z')+ln('M-6 8V-6L6 8V-6',4,'K')+ln('M-6 -12Q-3 -15.5 0 -12.8T6 -13.5',2.8,'K')),
}
def tile(n,W,H,rad=None):
    (a,b),g=I[n]; rad=rad or H*.2; s=H/66
    v=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient><linearGradient id="h" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".55"/><stop offset=".5" stop-color="#fff" stop-opacity=".08"/><stop offset="1" stop-color="#fff" stop-opacity=".2"/></linearGradient></defs>
    <rect width="{W}" height="{H}" rx="{rad}" fill="url(#g)"/><rect x="1.5" y="1.5" width="{W-3}" height="{H-3}" rx="{rad-1.5}" fill="none" stroke="url(#h)" stroke-width="3"/><g transform="translate({W/2} {H/2}) scale({s*.98})">{g.replace('"K"','"'+b+'"')}</g></svg>'''
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=v.encode()))).convert('RGBA')
# --- los demas sistemas
F_='font-family="OutfitRSemiBold" text-anchor="middle"'
def tx(t,x,y,s,f=w): return f'<text x="{x}" y="{y+s*.35:.1f}" font-size="{s}" fill="{f}" {F_}>{t.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")}</text>'
def g(s,t): return f'<g transform="{t}">{s}</g>'
R_,Y_,G_,B_='#FF5A5F','#FFC53D','#3CC47C','#5B7CFF'
def tec(t,s=11,franja=''):   # computadora de teclado
    return p('M-27 -15H27Q31 -15 31 -11V13Q31 17 27 17H-27Q-31 17 -31 13V-11Q-31 -15 -27 -15Z')+tx(t,0,-7.5,s,'K')+franja+''.join(r(-26+6.7*x,0+4.7*y,5.2,3.4,1,'K') for x in range(8) for y in range(2))+r(-15,9.8,30,3.4,1,'K')
def mon(t,s=15,b=1):         # monitor
    return r(-25,-22,50,34,5)+r(-20,-17,40,24,2.5,'K')+tx(t,0,-5,s)+(r(-7,12,14,5,0)+r(-17,16,34,5,2.5) if b else '')
def disco(t='',s=11,m=''):
    return c(0,0,22)+c(0,0,6.5,'K')+c(0,0,2.6)+ln('M-14 -9A17 17 0 0 1 -5 -15.5',2.6,'K')+(r(-1,8,28,17,5,w,'stroke="K" stroke-width="2.6"')+tx(t,13,16.5,s,'K') if t else '')+m
def cart(t='',s=13,m=''):
    return p('M-19 -22H19Q22 -22 22 -19V18H15V23H-15V18H-22V-19Q-22 -22 -19 -22Z')+r(-15.5,-16,31,24,2.5,'K')+(tx(t,0,-4,s) if t else '')+m+''.join(r(-11+5*i,18.5,2.4,4.5,0,'K') for i in range(5))
def cab(m):                  # mueble de arcade
    return p('M-15 -25H13Q16 -25 16 -22L18 -1L23 6L18 9V25H-18V-22Q-18 -25 -15 -25Z')+r(-12,-18,24,17,2,'K')+r(-13,3,29,3.6,1.8,'K')+g(m,'translate(0 -9.5)')
def pal(t='',s=11,col=('K','K','K')):  # palanca y botones
    return r(-31,2,62,20,6)+ln('M-17 4V-13',4.5)+c(-17,-17,7)+c(4,9,3.8,col[0])+c(14,7.5,3.8,col[1])+c(24,9,3.8,col[2])+(tx(t,12,-10,s) if t else '')
def man(bot,m='',q=5,sel=1): # control rectangular
    return r(-31,-14,62,28,q)+dp(-20,0,6.5)+(r(-9,3,6,3,1.5,'K')+r(-1,3,6,3,1.5,'K') if sel else '')+bot+m
def hor(m='',q=8,bot='',an=62,al=32): # portatil horizontal
    return r(-an/2,-al/2,an,al,q)+r(-14,-al/2+5,28,al-10,2.5,'K')+dp(-an/2+8.5,0,5)+(bot or c(an/2-11.5,3,2.8,'K')+c(an/2-6,-2,2.8,'K'))+m
def ver(m='',q=4,bot='',al=46):
    return r(-14.5,-al/2,29,al,q)+r(-10.5,-al/2+4,21,17,2,'K')+(bot or dp(-6,al/2-13,4.5)+c(5,al/2-11,2.5,'K')+c(9.5,al/2-15,2.5,'K'))+m
def nota(x,y,k='K',s=1): return g(ln('M-3 5V-7L6 -9V3',2.4,k)+c(-5.4,5,3,k)+c(3.6,3,3,k),f'translate({x} {y}) scale({s})')
def tecl(x,y,s=3.6,n=4,k='K'): return ''.join(r(x+s*1.35*i,y+s*1.35*j,s,s,s*.3,k) for i in range(3) for j in range(n))
def chip(t,s=14): return r(-17,-17,34,34,4)+''.join(r(-13+7.3*i,-23,3.6,46,1.6) for i in range(4))+''.join(r(-23,-13+7.3*i,46,3.6,1.6) for i in range(4))+r(-12,-12,24,24,3,'K')+tx(t,0,0,s)
def dial(m): return p('M-27 -20H27Q31 -20 31 -16V12Q31 16 27 16H-10L-18 24V16H-27Q-31 16 -31 12V-16Q-31 -20 -27 -20Z')+m
def pix(rows,s,f=w): 
    W=len(rows[0]); H=len(rows); return ''.join(r(-W*s/2+s*x,-H*s/2+s*y,s+.3,s+.3,0,f,'shape-rendering="crispEdges"') for y,l in enumerate(rows) for x,q in enumerate(l) if q=='#')
gen=I['megadrive'][1]; snes=I['snes'][1]
D={}
def S(k,nom,desc,cols,gl): D[k]=(nom,desc); I[k]=(cols,gl)
# --- arcade
S('arcade','Arcade','Las maquinitas de la esquina, sin gastar fichas.',('#FF6FA0','#C2255C'),cab(p('M0 -7L2 -2.2L7 -2L3.2 1.2L4.5 6L0 3.3L-4.5 6L-3.2 1.2L-7 -2L-2 -2.2Z')))
S('cps1','Capcom System I','Las primeras grandes peleas de barrio.',('#5AA9FF','#1D5FC2'),cab(tx('1',0,0,16)))
S('cps2','Capcom System II','Peleas y acción en su mejor momento.',('#FFB04D','#D2691A'),cab(tx('2',0,0,16)))
S('cps3','Capcom System III','Pocos juegos, y casi todos de culto.',('#B07CFF','#6930C3'),cab(tx('3',0,0,16)))
S('fbneo','FinalBurn Neo','Miles de juegos de arcade en un solo lugar.',('#FF8A5C','#CF3D1E'),cab(p('M0 -7.5Q6 -2 5.5 2.5Q5 7 0 7Q-5 7 -5.5 2.5Q-5.6 -.5 -2.8 -3Q-2.6 -.8 -1 -.3Q-1.6 -4.5 0 -7.5Z')))
S('hbmame','Homebrew MAME','Arcade hecho por aficionados.',('#59D08F','#1C8650'),cab(p('M0 -7L8 0H5V6.5H1.6V2H-1.6V6.5H-5V0H-8Z')))
S('mame2000','MAME 2000','Arcade clásico, liviano y rápido.',('#6FB7F2','#2A6FB8'),pal('2000',14))
S('mame2003','MAME 2003','El punto justo entre catálogo y velocidad.',('#5CCFC0','#187F74'),pal('2003',14))
S('mame','MAME 2010','Más arcade, para juegos más nuevos.',('#9D8CF5','#5342C0'),pal('2010',14))
S('atomiswave','Atomiswave','Arcade de los dos mil.',('#FF7C7C','#B8263C'),cab(ln('M-9 1Q-6 -6 -3 1T3 1T9 1',2.8)))
S('naomi','Naomi','Los salones de juego de finales de los noventa.',('#FFA057','#D4551B'),c(0,0,23)+c(0,0,17,'K')+c(0,0,6)+ln('M-17 -3H17M0 4V18',5))
S('neogeo','Neo Geo','El arcade de lujo, en tu mano.',('#F2C14E','#A8740B'),pal('',11,(R_,Y_,G_))+c(-4,11,3.8,B_))
S('neogeocd','Neo Geo CD','El mismo arcade, ahora en disco.',('#E0B95A','#8C630F'),disco(m=c(-13,17,4.6,R_)+c(-1,21,4.6,Y_)+c(11,19,4.6,G_)+c(20,11,4.6,B_)))
S('daphne','Daphne','Películas que se juegan, desde un disco láser.',('#7FD3E8','#2486A3'),c(0,0,24)+c(0,0,20,'none','stroke="K" stroke-width="1.6"')+c(0,0,12,'K')+p('M-4 -7L8 0L-4 7Z'))
S('alg','Laser Games','Pistola en mano y buenos reflejos.',('#D59A6A','#8A4B1F'),c(0,0,17,'none','stroke="#fff" stroke-width="4.5"')+ln('M0 -25V-9M0 9V25M-25 0H-9M9 0H25',4.5)+c(0,0,3.2))
S('openbor','OpenBOR','Peleas callejeras hechas por la comunidad.',('#FF6B5E','#A81C2C'),p('M0 -25L6 -13L18 -19L15 -7L28 -4L18 4L25 15L12 13L9 25L0 15L-9 25L-12 13L-25 15L-18 4L-28 -4L-15 -7L-18 -19L-6 -13Z')+tx('VS',0,0,16,'K'))
# --- atari
S('atari2600','Atari 2600','Un botón, una palanca y mucha imaginación.',('#E58B4A','#93431A'),r(-19,6,38,18,5)+ln('M0 8V-14',6)+c(0,-17,6.5)+r(-7,3,14,6,3)+c(-12,13,3.4,'K'))
S('atari5200','Atari 5200','El hermano mayor, con teclado en el control.',('#6BA8E5','#28589A'),r(-13,-10,26,34,5)+ln('M0 -10V-19',5)+c(0,-20,5.5)+tecl(-7,-3,3.7,4))
S('atari7800','Atari 7800','La última defensa de Atari en los ochenta.',('#A0A8BA','#4A546C'),r(-9,-6,18,30,5)+ln('M0 -4V-17',5.5)+c(0,-19,6)+r(-13.5,2,4,10,2)+r(9.5,2,4,10,2)+ln('M-4 12H4M-4 17H4',2.2,'K'))
S('atarijaguar','Atari Jaguar','Sesenta y cuatro bits y mucha ambición.',('#E8574F','#7E1420'),p('M-28 -14Q0 -20 28 -14Q33 2 25 20Q19 24 13 16H-13Q-19 24 -25 20Q-33 2 -28 -14Z')+dp(-18,-3,6)+c(13,1,3,'K')+c(19.5,-3,3,'K')+c(25,-7.5,3,'K')+tecl(-6.5,-1,3.4,3))
S('atarilynx','Atari Lynx','La primera portátil a color.',('#FFB259','#B9610F'),hor(q=11,bot=c(20,-7,2.7,'K')+c(26,-7,2.7,'K')+c(20,7,2.7,'K')+c(26,7,2.7,'K'),al=34)+p('M-8 6L-3 -4L1 2L4 -3L9 6Z'))
S('atarist','Atari ST','Dieciséis bits con alma de músico.',('#8FB4C9','#3F6880'),tec('ST',12))
S('atari800','Atari 800','Computadora de día, consola de noche.',('#C9A27A','#7B5230'),tec('800',12))
S('atarixegs','Atari XE','Una computadora disfrazada de consola.',('#8FCFA8','#33805A'),tec('XE',12))
# --- computadoras
S('amiga','Amiga','Gráficos y música adelantados a su tiempo.',('#FF8F6B','#C63F2B'),tec('AMIGA',10.5))
S('amigacd32','Amiga CD32','La Amiga que quiso ser consola.',('#F0705A','#94241F'),disco('32'))
S('amstradcpc','Amstrad CPC','Ocho bits de mucho color.',('#6FCB7A','#22803A'),tec('CPC',11.5,r(20,-11.5,3,7,1,R_)+r(23.4,-11.5,3,7,1,G_)))
S('gx4000','Amstrad GX4000','Corta vida, buenos coleccionistas.',('#7FA6F0','#3455A8'),man(c(12,2,4.2,'K')+c(23,-1,4.2,'K'),sel=0,q=13)+tx('GX',-1,0,9.5,'K'))
S('apple2','Apple II','Donde muchos vieron su primer programa.',('#9BD07A','#477F2B'),mon('II',17))
S('vmac','Macintosh','Pantalla pequeña y grandes ideas.',('#C9CDB6','#777C5E'),r(-18,-25,36,46,5)+r(-13,-20,26,20,2.5,'K')+ln('M-7 -14H7M-7 -10H3',2.4)+ln('M3 9H12',3,'K')+r(-14,21,28,4,1.5))
S('bbcmicro','BBC Micro','La computadora de las escuelas británicas.',('#F2C75C','#A87A12'),tec('MICRO',10.5))
S('c16','Commodore 16','La pequeña de la familia.',('#8C95AE','#454E68'),tec('16',12.5))
S('c64','Commodore 64','La computadora más vendida de su época.',('#8E86E8','#42389E'),tec('64',12.5))
S('c128','Commodore 128','Todo lo de la 64, y un poco más.',('#B7A98F','#6E5F43'),tec('128',12.5))
S('vic20','VIC-20','La primera para mucha gente.',('#F0A070','#A64E22'),tec('20',12.5))
S('msx','MSX','Un estándar japonés lleno de clásicos.',('#5FA3F5','#1C4FAE'),tec('MSX',11.5))
S('msx2','MSX2','Más color y mejores juegos.',('#F0687A','#A01F3C'),tec('MSX2',11))
S('zx81','ZX81','Un kilobyte de memoria y muchas ganas.',('#7D8596','#343B4C'),tec('81',12.5))
S('zxspectrum','ZX Spectrum','Teclas de goma y miles de juegos.',('#5E6A86','#232B42'),tec('ZX',12,''.join(p(f'M{14+4*i} -3L{18+4*i} -15H{22+4*i-.6}L{18+4*i-.6} -3Z',k) for i,k in enumerate((R_,Y_,G_)))))
S('x1','Sharp X1','Televisor y computadora en uno.',('#F07FA8','#A22A5E'),mon('X1',16))
S('x68000','Sharp X68000','El arcade en casa, si vivías en Japón.',('#8792AD','#333D58'),r(-21,-24,18,46,3)+r(3,-24,18,46,3)+r(-17,-19,10,3,1.5,'K')+r(-17,-13,10,3,1.5,'K')+r(7,-19,10,12,1.5,'K')+c(-12,14,2.6,'K')+c(12,14,2.6,'K')+r(-4,-16,8,5,0))
S('pc98','PC-98','La PC de Japón, con arte inconfundible.',('#C39BE8','#6B3CA0'),mon('98',17))
S('pcfx','PC-FX','Anime interactivo en disco.',('#B4BCCB','#5E6880'),r(-13,-25,26,48,4)+c(0,-10,9,'K')+c(0,-10,3)+tx('FX',0,11,11,'K'))
S('msdos','MS-DOS','Disquetes, comandos y grandes aventuras.',('#6E7B99','#1F2740'),r(-29,-21,58,42,5)+r(-29,-21,58,9,4,'K','opacity=".35"')+tx('C:\\>_',-1,5,17,'K'))
S('ti99','TI-99','La de Texas Instruments.',('#A8A8B4','#50505E'),tec('99',12.5))
S('dragon32','Dragon 32','La computadora galesa.',('#E86A5A','#8C1F28'),tec('D32',12))
S('coco3','Color Computer 3','A colores, como su nombre lo dice.',('#6FD39A','#1F7F50'),tec('CoCo',11))
I['coco']=I.pop('coco3'); D['coco']=D.pop('coco3')
S('thomson','Thomson','La computadora de las escuelas francesas.',('#7C9BF2','#2F49A8'),tec('TO',12))
S('e128','Enterprise 128','Llegó tarde, pero con estilo.',('#6CC7C0','#1E7A78'),tec('E128',11))
S('tvc','Videoton TVC','La computadora húngara.',('#D99B8A','#8A4334'),tec('TVC',11.5))
S('palm','Palm','La agenda que también jugaba.',('#8FC1B5','#386F64'),r(-15,-24,30,48,5)+r(-11,-20,22,28,2,'K')+c(-8,15,2.6,'K')+c(8,15,2.6,'K')+r(-3.5,13,7,4,2,'K')+ln('M22 -20V14L22 20',3.4))
S('bbk','BBK','Diccionarios electrónicos con juegos.',('#79B6E0','#2B6A9A'),r(-29,-20,58,40,5)+r(-24,-15,48,16,2,'K')+''.join(r(-24+6.9*x,5+5*y,5.2,3.6,1,'K') for x in range(7) for y in range(2)))
# --- cartuchos y consolas
S('odyssey2','Odyssey²','Una consola con teclado.',('#E0B070','#8A5A1E'),tec('O²',12.5))
S('videopac','Videopac','La versión europea de la Odyssey².',('#D8C27A','#857022'),tec('G7000',10.5))
S('channelf','Channel F','La primera en usar cartuchos.',('#D79A5B','#824A17'),r(-6,-4,12,28,4)+p('M-15 -19L0 -25L15 -19L9 -5H-9Z')+ln('M-2 5V17M2.5 5V17',1.8,'K'))
S('astrocade','Astrocade','Una rareza de los setenta.',('#C78AE0','#6E2F8E'),c(0,-11,12)+c(0,-11,6.5,'K')+c(0,-15,1.8)+p('M-8 -2H8L5 24H-5Z')+r(5,4,7,5,2.5))
S('colecovision','ColecoVision','El arcade en casa, versión 1982.',('#6E8FD8','#2A438E'),r(-14,-25,28,50,6)+c(0,-14,8,'K')+c(0,-14,3.6)+tecl(-7.2,0,3.9,4))
S('intellivision','Intellivision','El rival con disco en lugar de palanca.',('#CFA25E','#7C5118'),r(-14,-25,28,50,6)+tecl(-7.2,-19,3.9,4)+c(0,13,8.5,'K')+c(0,13,5))
S('vectrex','Vectrex','Líneas de luz en su propia pantalla.',('#5F6F8F','#161D33'),r(-19,-25,38,48,5)+r(-14,-20,28,31,2,'K')+ln('M0 -14L7 3L0 -1L-7 3Z',2.4)+c(-10,17,2.2,'K')+c(10,17,2.2,'K'))
S('scv','Super Cassette Vision','Una japonesa casi olvidada.',('#EE9A5E','#A5501A'),cart('SCV',13))
S('mastersystem','Master System','Los ocho bits que reinaron en Brasil.',('#F2606A','#A3172E'),man(c(12,1,5,'K')+c(24,1,5,'K'),sel=0,q=4))
S('sg-1000','SG-1000','El primer paso de Sega.',('#7FB0E8','#2C5F9E'),man(r(9,-5,7,11,2,'K')+r(20,-5,7,11,2,'K'),sel=0,q=9)+c(-20,0,8.5,'K')+c(-20,0,4.2))
S('genesis','Genesis','Dieciséis bits con mucha velocidad.',('#5C6172','#1C1E2B'),gen.replace('"K"/>','"K"/>',1)+r(-7,2,14,3,1.5,R_))
S('msumd','Mega Drive MSU','Tus clásicos, con música de CD.',('#5D7699','#253A5C'),g(gen,'translate(0 6) scale(.86)')+nota(18,-17,w,.95))
S('segacd','Sega CD','Video, voces y mucha ambición.',('#6C8FD6','#22387E'),disco('CD',12))
S('sega32x','Sega 32X','Un empujón de 32 bits.',('#77809A','#2B3148'),cart('32X',13))
S('saturn','Saturn','Peleas, naves y joyas de Japón.',('#8E9BD8','#37408C'),c(0,0,15)+g('<ellipse cx="0" cy="0" rx="29" ry="8.5" fill="none" stroke="#fff" stroke-width="4"/>','rotate(-18)')+g(p('M-15.6 -1A15.5 15.5 0 0 1 15.6 -1Q9 -7 0 -7T-15.6 -1Z'),'rotate(-18)')+g(ln('M-15 5.6Q0 11.5 15 5.6',1.8,'K'),'rotate(-18)'))
S('dreamcast','Dreamcast','La última de Sega, y una de las más queridas.',('#FF9B5E','#D1521A'),p('M-24 -17Q0 -24 24 -17Q32 -4 27 14Q22 22 16 15L10 10H-10L-16 15Q-22 22 -27 14Q-32 -4 -24 -17Z')+r(-7.5,-15,15,11,2,'K')+dp(-18,1,5)+c(-18,-10,3.4,'K')+c(13,0,2.5,'K')+c(18,5,2.5,'K')+c(18,-5,2.5,'K')+c(23,0,2.5,'K'))
S('vmu','VMU','La tarjeta de memoria que también es portátil.',('#F2A46C','#B0541C'),p('M-14 -25H14Q17 -25 17 -21V20Q17 25 12 25H-12Q-17 25 -17 20V-21Q-17 -25 -14 -25Z')+r(-11,-14,22,17,2,'K')+dp(-7.5,13,4.5)+c(4,15,2.6,'K')+c(10,11,2.6,'K')+r(-8,-21,16,2.6,1.3,'K'))
S('pico','Sega Pico','Cuentos que se tocan con un lápiz.',('#FFC457','#D98412'),p('M0 -14Q-12 -22 -28 -18V14Q-12 10 0 18Q12 10 28 14V-18Q12 -22 0 -14Z')+ln('M0 -13V16',2.2,'K')+ln('M-22 -9Q-14 -11 -6 -7M-22 -2Q-14 -4 -6 0',2.2,'K')+ln('M9 6L20 -11',4.4,'K')+c(8,8,1.6,'K'))
S('pcengine','PC Engine','Pequeña por fuera, enorme en naves.',('#FF8C6E','#C7432C'),man(c(13,3,4,'K')+c(23.5,3,4,'K')+r(10,-9,6,3,1.5,'K')+r(20.5,-9,6,3,1.5,'K'),q=6))
S('pcenginecd','PC Engine CD','Animación y música que asombraban en 1988.',('#FF9E7A','#B84327'),disco('PC',12))
def tarj(t,s): return p('M-18 -24H11L18 -17V20Q18 24 14 24H-14Q-18 24 -18 20Z')+r(-13,-17,26,20,2,'K')+tx(t,0,-7,s)+''.join(r(-12+4.4*i,10,2.4,10,.8,'K') for i in range(6))
S('tg16','TurboGrafx-16','Tarjetas delgadas y mucha acción.',('#F5A04A','#B3540F'),tarj('16',14))
S('tg-cd','TurboGrafx-CD','El primer lector de discos para consola.',('#E8924A','#963F0E'),disco('16',12))
S('supergrafx','SuperGrafx','Pocos juegos, todos para coleccionistas.',('#8A93A8','#3A4257'),tarj('SG',13))
S('famicom','Famicom','Donde nació todo, en rojo y blanco.',('#E9675F','#96202B'),r(-31,-14,62,28,4)+r(-31,-14,62,5,2.5,'K','opacity=".35"')+dp(-20,2,6)+c(13,4,4.2,'K')+c(24,4,4.2,'K')+ln('M-8 1H4M-8 5H4M-8 9H4',1.8,'K'))
S('sfc','Super Famicom','Los 16 bits, tal como salieron en Japón.',('#8FA3C8','#46587E'),r(-24,-17,16,8,4,w,'opacity=".6"')+r(8,-17,16,8,4,w,'opacity=".6"')+snes.replace('M-5 3L-2 -1M2 3L5 -1','M-5 1H-1M2 1H6'))
S('sufami','SuFami Turbo','Dos cartuchos pequeños sobre uno grande.',('#83B8D6','#33708F'),r(-26,2,52,22,4)+r(-21,-22,18,27,3)+r(3,-22,18,27,3)+r(-17.5,-18,11,13,1.5,'K')+r(6.5,-18,11,13,1.5,'K')+r(-18,12,36,5,2.5,'K'))
S('satellaview','Satellaview','Juegos que llegaban por satélite.',('#A08CE6','#4B369E'),g(p('M-19 -13A21 21 0 0 0 17 15Z')+ln('M-1 1L10 -10',3.4)+c(11,-11,4),'translate(-3 -2)')+ln('M13 -22A15 15 0 0 1 25 -10M14 -15A8 8 0 0 1 19 -9',3)+r(-12,17,20,6,2))
S('snesmsu1','SNES MSU-1','Los clásicos, con sonido de disco.',('#8F85D0','#443684'),g(snes,'translate(0 7) scale(.9)')+nota(17,-15,w,1))
S('snes-hacks','SNES Hacks','Versiones hechas por fans, con ideas nuevas.',('#7C70C4','#362B70'),g(snes,'translate(0 7) scale(.9)')+g(p('M-3 -11H3V7L0 12L-3 7Z')+r(-3,-15,6,3,1),'translate(17 -13) rotate(40) scale(.85)'))
S('n64dd','64DD','El disco que casi nadie vio.',('#55B98A','#166644'),r(-21,-22,42,44,5)+r(-12,-22,24,13,1.5,'K')+r(3,-20,5,9,1)+tx('64',0,7,18,'K'))
S('gc','GameCube','Un cubo con grandes juegos.',('#8D7FE0','#40319A'),p('M-24 -17Q0 -24 24 -17Q32 -4 27 14Q22 22 16 14L10 9H-10L-16 14Q-22 22 -27 14Q-32 -4 -24 -17Z')+c(-18,-6,5.4,'K')+dp(-10,5,4)+c(17,-5,5.4,'K')+c(10,1,2.4,'K')+r(23.5,-9,3.4,8,1.7,'K')+r(12,-14.5,9,3.2,1.6,'K'))
S('wii','Wii','Levántate y juega.',('#7CC8EE','#2C86B8'),g(r(-8,-26,16,52,5)+dp(0,-17,4.6)+c(0,-6,3.8,'K')+c(0,8,2.6,'K')+c(0,15.5,2.6,'K')+c(-3.5,1.5,1.2,'K')+c(3.5,1.5,1.2,'K'),'rotate(18)')+ln('M20 -16A13 13 0 0 1 26 -5M-20 16A13 13 0 0 1 -26 5',3))
S('ps2','PlayStation 2','El catálogo más grande de todos.',('#6E8BE0','#1F2F86'),disco('2',13))
S('3do','3DO','La consola multimedia de los noventa.',('#F2B84E','#B46A0E'),p('M0 -24L21 -12V12L0 24L-21 12V-12Z')+ln('M-20 -11.5L0 0L20 -11.5M0 0V23',2.8,'K'))
# --- portatiles
S('advision','Adventure Vision','Un espejo que giraba y luces rojas.',('#D0605A','#701A22'),p('M-24 -20H24L29 20Q29 24 25 24H-25Q-29 24 -29 20Z')+r(-19,-14,38,18,2,'K')+''.join(c(x,y,1.9,R_) for x,y in ((-12,-8),(-7,-5),(-2,-8),(4,-3),(9,-7),(13,-2)))+c(-17,14,4,'K')+''.join(c(3+7*i,14,2.6,'K') for i in range(3)))
S('gameandwatch','Game & Watch','Un juego, una pantalla y un reloj.',('#C8A85A','#75581A'),r(-31,-18,62,36,5)+r(-16,-13,32,26,2,'K')+c(0,0,9.5,'none','stroke="#fff" stroke-width="2.6"')+ln('M0 -5V0L4 2.5',2.4)+c(-23.5,5,4.2,'K')+c(23.5,5,4.2,'K'))
S('megaduck','Mega Duck','La portátil con nombre de pato.',('#F7D154','#BF8A0C'),c(-2,-11,10)+p('M-24 0Q-18 7 -8 2Q4 -3 18 0Q27 3 24 13Q20 23 4 23H-4Q-20 22 -24 0Z')+p('M6 -13L17 -11Q18 -6 7 -6Z')+c(1,-13,1.9,'K'))
S('microvision','Microvision','La primera portátil con cartuchos.',('#8FA0A8','#3E4E57'),r(-15,-25,30,50,4)+r(-9,-20,18,15,1.5,'K')+tecl(-7.5,0,3.7,3)+c(0,19,4,'K'))
S('ngp','Neo Geo Pocket','Peleas de bolsillo, en gris.',('#A3ACBE','#4B556C'),hor(q=6,bot=c(20,3,2.9,'K')+c(26,0,2.9,'K'),al=36).replace(dp(-22.5,0,5),c(-22.5,0,6,'K')+c(-22.5,0,3)))
S('ngpc','Neo Geo Pocket Color','La mejor palanca en una portátil.',('#5FB6E8','#1B629C'),hor(q=6,bot=c(20,3,2.9,'K')+c(26,0,2.9,'K'),al=36).replace(dp(-22.5,0,5),c(-22.5,0,6,'K')+c(-22.5,0,3))+r(-11.5,-10,7,20,1,R_)+r(-3.5,-10,7,20,1,Y_)+r(4.5,-10,7,20,1,G_))
def cruz4(x,y,s=5): return c(x,y-s,2.3,'K')+c(x,y+s,2.3,'K')+c(x-s,y,2.3,'K')+c(x+s,y,2.3,'K')
ws=r(-31,-18,62,36,6)+r(-13,-13,30,26,2,'K')+cruz4(-22,-6,4.4)+c(-24.5,10,2.1,'K')+c(-19,12,2.1,'K')+c(23.5,8,2.7,'K')+c(23.5,0,2.7,'K')
S('wonderswan','WonderSwan','Se juega acostada o de pie.',('#8CB0C8','#3B6078'),ws)
S('wonderswancolor','WonderSwan Color','La portátil japonesa de los RPG.',('#C07BE0','#66299A'),ws+r(-9,-9,6.6,18,1,R_)+r(-1.3,-9,6.6,18,1,Y_)+r(6.4,-9,6.6,18,1,B_))
S('supervision','Watara Supervision','La alternativa barata de los noventa.',('#9AB48A','#4A6A38'),g(r(-14,-23,28,24,4)+r(-9.5,-18.5,19,15,2,'K'),'rotate(-9)')+r(-15,3,30,21,4)+dp(-7,12.5,4.4)+c(5,15,2.6,'K')+c(10,10.5,2.6,'K'))
S('pokemonmini','Pokémon Mini','La consola de cartuchos más pequeña.',('#F7D65A','#C48C10'),r(-13,-19,26,38,10)+r(-8.5,-13,17,13,2,'K')+dp(-5.5,8.5,3.8)+c(5.5,8.5,2.7,'K'))
S('psp','PSP','La portátil que quería ser consola.',('#77839C','#262E44'),r(-31,-14.5,62,29,13)+r(-17,-10.5,34,21,1.5,'K')+dp(-24,-2,4.4)+cruz4(24,-2,3.6)+c(-22,7,2.3,'K'))
S('pspminis','PSP Minis','Juegos pequeños para ratos cortos.',('#6FB9C9','#1F6A7C'),r(-31,-14.5,62,29,13)+r(-17,-10.5,34,21,1.5,'K')+dp(-24,0,4.4)+cruz4(24,0,3.6)+''.join(r(-11+12*i,-7+7.6*j,10,6,1.2) for i in range(2) for j in range(2)))
S('3ds','Nintendo 3DS','Profundidad sin lentes.',('#F0787A','#A62334'),r(-24,-23,48,22,4)+r(-20,1,40,22,4)+r(-17,-19.5,34,15,1.5,'K')+tx('3D',0,-12,12)+r(-9,5,18,13,1.5,'K')+c(-14.5,10,2.8,'K')+c(14.5,9,1.9,'K')+c(14.5,14.5,1.9,'K')+r(-13,-2,26,4,2))
S('virtualboy','Virtual Boy','En rojo y negro, y en tres dimensiones.',('#E0404A','#5E0A16'),p('M-28 -20H28Q31 -20 30 -14L27 3Q26 6 22 6H8L0 -1L-8 6H-22Q-26 6 -27 3L-30 -14Q-31 -20 -28 -20Z')+c(-14,-8,6.5,'K')+c(14,-8,6.5,'K')+ln('M0 4V13M0 13L-13 23M0 13L13 23',4.4))
S('sgb','Super Game Boy','Tu Game Boy en la tele, con marco.',('#8AA0F0','#3E4FB0'),r(-30,-21,60,38,5)+r(-25,-16.5,50,29,2,'K')+r(-11,-13,22,22,2)+r(-7.5,-9.5,15,15,1,'K')+r(-14,18,28,5,2.5))
S('arduboy','Arduboy','Del tamaño de una tarjeta de crédito.',('#7E8AA6','#2C3550'),r(-15,-25,30,50,4)+r(-11,-20,22,16,1.5,'K')+pix(('.....','.#.#.','.....','#...#','.###.'),2.2).replace('<rect','<rect transform="translate(0 -12)"')+dp(-6,10,4.4)+c(4.5,13,2.6,'K')+c(9.5,8,2.6,'K'))
S('piece','P/ECE','Una rareza japonesa para programar.',('#8FC4E8','#3576A6'),ver(tx('P',0,-10.5,14)))
S('j2me','Celulares Java','Los juegos del teléfono de antes.',('#78C48A','#25733E'),r(-13,-25,26,50,6)+r(-9,-19,18,17,1.5,'K')+tecl(-7.2,3,3.8,4)+r(-4,-23,8,1.8,.9,'K'))
S('spmp8000','SPMP8000','Juegos de reproductores chinos.',('#A6B07A','#58622A'),chip('80'))
# --- motores y otros
S('native32','Native 32','Juegos hechos para el chip.',('#7DB4B0','#2B6663'),chip('32'))
S('uzebox','Uzebox','Una consola que puedes armar tú.',('#5DBB73','#1B6B34'),chip('U',16))
S('vircon32','Vircon32','Una consola inventada, de 32 bits.',('#F08A5A','#A53F1B'),man(c(13,0,3.6,'K')+c(22,0,3.6,'K')+c(17.5,-6,3.2,'K')+c(17.5,6,3.2,'K'),q=14,sel=0)+tx('32',-2,0,10,'K'))
S('gametank','GameTank','Ocho bits nuevos, hechos a mano.',('#A5B45C','#56661A'),cart(m=r(-11,-3,22,8,3)+r(-6,-8.5,11,6,2)+ln('M5 -6H13',2.4)))
S('wasm4','WASM-4','Una consola que vive en 64 kilobytes.',('#9CD67A','#3E8428'),cart('4',17))
S('lowresnx','LowRes NX','Programa tus propios juegos en BASIC.',('#FF9A8A','#B83C4A'),pix(('#.#.#.#','.......','#.###.#','...#...','#.###.#','.......','#.#.#.#'),6))
S('tic80','TIC-80','Juegos diminutos, hechos en casa.',('#6FA8E0','#28508C'),pix(('.######.','########','##.##.##','########','##.##.##','###..###','########','.######.'),5.4))
S('puzzlescript','PuzzleScript','Empuja cajas y piensa dos veces.',('#8A7CF0','#3E2FA0'),r(-26,-9,20,20,3)+ln('M-21 -4L-11 6M-11 -4L-21 6',2.6,'K')+ln('M0 1H16M10 -6L17 1L10 8',4.4)+r(20,-13,7,28,2)+r(-28,15,56,5,2.5,w,'opacity=".6"'))
S('makecode','MakeCode Arcade','Juegos hechos con bloques.',('#5CC9A8','#167A60'),r(-26,-20,30,12,4)+r(-18,-5,40,12,4)+r(-18,10,26,12,4)+c(-18,-14,2.6,'K')+c(-10,1,2.6,'K')+c(-10,16,2.6,'K'))
S('love2d','LÖVE','Juegos independientes hechos con cariño.',('#FF85B5','#C62B74'),p('M0 22Q-26 4 -25 -9Q-24 -21 -12 -21Q-4 -21 0 -13Q4 -21 12 -21Q24 -21 25 -9Q26 4 0 22Z'))
S('solarus','Solarus','Aventuras de acción creadas por fans.',('#FFC24A','#CF7A0C'),c(0,0,11.5)+''.join(g(p('M-3.6 -15.5H3.6L0 -25Z'),f'rotate({45*i})') for i in range(8)))
S('easyrpg','EasyRPG','RPG hechos por gente como tú.',('#5FC08A','#1B7046'),p('M0 -24L21 -17V-1Q21 16 0 25Q-21 16 -21 -1V-17Z')+p('M0 -17L14 -12.4V-1Q14 11 0 17.5Z','K'))
S('cavestory','Cave Story','Una joya hecha por una sola persona.',('#7A90B8','#26365C'),p('M-30 22V2Q-26 -24 0 -24T30 2V22H15V8Q15 -8 0 -8T-15 8V22Z')+c(0,9,5)+ln('M0 -1V-3M9 5L11 3.5M-9 5L-11 3.5',2.2)+r(-4,17,8,5,1.5))
S('doom','Doom','Pasillos, demonios y escopeta.',('#D9583A','#5F1210'),p('M-21 -4Q-21 -24 0 -24T21 -4V12L13 24H-13L-21 12Z')+p('M-15 -5Q0 -11 15 -5V5Q0 0 -15 5Z','K')+ln('M-6 12V18M0 12V18M6 12V18',2.4,'K'))
S('wolf','Wolfenstein','El abuelo de los juegos en primera persona.',('#7F95B8','#2F4470'),''.join(r(-29+20*x+(-10 if y%2 else 0)+(10 if (y%2 and x==0) else 0),-22+11.4*y,(8.4 if (y%2 and x==0) else 18.4 if not (y%2 and x==3) else 8.4),9.8,1.4) for y in range(4) for x in range(4 if y%2 else 3)))
S('scummvm','ScummVM','Aventuras gráficas de señalar y pensar.',('#8FC75A','#3D7A17'),p('M-13 -24L15 3H3L10 19L3 23L-4 7L-13 15Z')+r(12,-22,17,5,2.5,w,'opacity=".6"')+r(17,-13,12,5,2.5,w,'opacity=".6"'))
S('onscripter','ONScripter','Novelas visuales.',('#F29BC4','#A83C78'),dial(ln('M-22 -11H22M-22 -3H22M-22 5H4',3.4,'K')))
S('krkr2','KiriKiri','Más novelas visuales, de Japón.',('#E27F98','#8E2446'),dial(p('M0 10Q-13 1 -12.5 -5.5Q-12 -11.5 -6 -11.5Q-2 -11.5 0 -7.5Q2 -11.5 6 -11.5Q12 -11.5 12.5 -5.5Q13 1 0 10Z','K')))
S('pymo','PyMO','Novelas visuales de bolsillo.',('#A79BF0','#4C3DA8'),dial(tx('...',0,-6,26,'K')))
S('flash','Flash','Los juegos del navegador de antes.',('#F0655A','#8E1A1A'),r(-28,-21,56,42,5)+r(-28,-21,56,9,4,'K','opacity=".35"')+c(-22.5,-16.5,1.8)+c(-17,-16.5,1.8)+p('M-7 -6L11 4.5L-7 15Z','K'))
S('vhs','Películas','Tus videos, en la consola.',('#8C9AB8','#36425F'),r(-29,-18,58,36,4)+r(-20,-10,40,17,3,'K')+c(-11,-1.5,5.6)+c(11,-1.5,5.6)+c(-11,-1.5,2,'K')+c(11,-1.5,2,'K')+r(-5,-6,10,9,1)+r(-12,11,24,3,1.5,'K'))
S('retroarch','RetroArch','El motor de casi todas tus consolas.',('#7A86A8','#2A3352'),p('M0 -23L27 -9L0 5L-27 -9Z')+ln('M-24 1L0 13.5L24 1M-24 10L0 22.5L24 10',4))
# --- listas del menu
S('auto-favorites','Favoritos','Los que siempre quieres tener a mano.',('#FFC94D','#D98A10'),p('M0 -24L7.2 -8.2L24.5 -6.4L11.6 5.2L15.2 22L0 13.3L-15.2 22L-11.6 5.2L-24.5 -6.4L-7.2 -8.2Z'))
S('auto-lastplayed','Últimos jugados','Sigue donde te quedaste.',('#62B5F5','#2066B8'),c(0,0,20,'none','stroke="#fff" stroke-width="5"')+ln('M0 -11V1L8 6',4.6))
S('auto-allgames','Todos los juegos','Tu colección completa.',('#A48DF5','#5B3BC4'),''.join(r(-24+17*x,-16+17.5*y,14,14.5,3.5) for x in range(3) for y in range(2)))
S('custom-collections','Colecciones','Tus listas, a tu manera.',('#5CD0B0','#178068'),p('M-26 -18H-9L-4 -12H24Q28 -12 28 -8V16Q28 20 24 20H-24Q-28 20 -28 16V-16Q-28 -18 -26 -18Z')+r(-28,-5,56,2.6,0,'K'))
S('auto-at2players','Dos jugadores','Para jugar acompañado.',('#FF8F7A','#C63C46'),c(-11,-10,8.5)+c(12,-10,8.5)+p('M-27 19Q-27 2 -11 2T5 19Z')+p('M9 19Q9 9 4 4.5Q8 2 12 2Q28 2 28 19Z'))
S('auto-neverplayed','Sin jugar','Todavía te esperan.',('#8FC2E0','#3A7298'),r(-23,-22,46,44,8)+tx('?',0,0,34,'K'))
if __name__=='__main__':
    import os,sys,zlib
    if len(sys.argv)>1:
        for k in I: tile(k,228,140).save(os.path.join(sys.argv[1],k+'.png'))
        print(len(I),'iconos'); sys.exit()
    APP=['gb','gbc','gba','nes','snes','megadrive','neogeo','arcade','gamegear','mastersystem','psx','pcengine','ngpc','wonderswancolor','atarilynx','opciones']   # mismo orden que SISTEMAS
    f=(len(APP)+3)//4; h=Image.new('RGBA',(640,98*f))
    for i,k in enumerate(APP): h.paste(tile(k,158,96),(i%4*160+1,i//4*98+1))
    q=bytearray(h.tobytes())
    for i in range(0,len(q),4):   # color multiplicado por la transparencia, para que el borde no salga oscuro
        for j in range(3): q[i+j]=q[i+j]*q[i+3]//255
    open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'ports/filtros/iconos.bin'),'wb').write(zlib.compress(bytes(q),9))
