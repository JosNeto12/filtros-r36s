# Genera la pantalla de inicio y el menu de encendido. Necesita: cairocffi, fonttools
import os
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def cargar_fuentes():
    # cairo solo ve fuentes instaladas: se dejan copias con nombre propio en ~/.fonts
    from fontTools.ttLib import TTFont
    import subprocess
    os.makedirs(os.path.expanduser('~/.fonts'),exist_ok=True)
    for n in ('Medium','SemiBold'):
        f=TTFont(os.path.join(RAIZ,f'arte/fuentes/Outfit-{n}.ttf'))
        for i in (1,4,6,16): f['name'].setName('OutfitR'+n,i,3,1,0x409); f['name'].setName('OutfitR'+n,i,1,0,0)
        f['name'].setName('Regular',2,3,1,0x409); f['name'].setName('Regular',17,3,1,0x409); f['OS/2'].usWeightClass=400
        f.save(os.path.expanduser(f'~/.fonts/OR{n}.ttf'))
    subprocess.call(['fc-cache','-f'])
cargar_fuentes()
import cairocffi as c, math, zlib, zipfile, struct, gzip
P=math.pi; CJK={}; LENG='es'
def red(x,X,Y,w,h,r):
    x.new_sub_path(); x.arc(X+w-r,Y+r,r,-P/2,0); x.arc(X+w-r,Y+h-r,r,0,P/2); x.arc(X+r,Y+h-r,r,P/2,P); x.arc(X+r,Y+r,r,P,1.5*P); x.close_path()
def esquircle(x,cx,cy,a,n=5):
    for i in range(241):
        t=i*2*P/240; u,v=math.cos(t),math.sin(t); p=(cx+a*math.copysign(abs(u)**(2/n),u),cy+a*math.copysign(abs(v)**(2/n),v)); (x.line_to if i else x.move_to)(*p)
    x.close_path()
def lin(x0,y0,x1,y1,*st):
    g=c.LinearGradient(x0,y0,x1,y1)
    for s in st: g.add_color_stop_rgba(*s)
    return g
def txt(x,s,cx,y,tam,fam='Outfit SemiBold',al='c'):
    x.select_font_face(CJK[LENG],c.FONT_SLANT_NORMAL,c.FONT_WEIGHT_BOLD if 'Semi' in fam else c.FONT_WEIGHT_NORMAL) if LENG in CJK else x.select_font_face('OutfitRSemiBold' if 'Semi' in fam else 'OutfitRMedium'); x.set_font_size(tam); e=x.text_extents(s); x.move_to(cx-e[4]/2 if al=='c' else cx,y); x.show_text(s); x.new_path()
# ---------- pantalla de inicio
s=c.ImageSurface(c.FORMAT_RGB24,640,480); x=c.Context(s)
x.set_source(lin(0,0,0,480,(0,.055,.07,.15,1),(1,.02,.025,.06,1))); x.paint()
for cx,cy,r,col in ((210,170,260,(.25,.45,1)),(450,250,250,(.65,.3,1))):
    g=c.RadialGradient(cx,cy,0,cx,cy,r); g.add_color_stop_rgba(0,*col,.30); g.add_color_stop_rgba(1,*col,0); x.set_source(g); x.paint()
cx,cy,a=320,190,82
for k in range(14): esquircle(x,cx,cy+10,a+14-k); x.set_source_rgba(0,0,0,.028); x.fill()
esquircle(x,cx,cy,a); x.set_source(lin(cx-a,cy-a,cx+a,cy+a,(0,.36,.72,1,1),(.5,.36,.45,.98,1),(1,.62,.28,.93,1))); x.fill()
x.save(); esquircle(x,cx,cy,a); x.clip()
# pantallita: mitad pixeles, mitad lineas de televisor
X,Y,w,h=cx-50,cy-42,100,84
red(x,X-7,Y-7,w+14,h+14,20); x.set_source_rgba(1,1,1,.28); x.fill()
x.save(); red(x,X,Y,w,h,14); x.clip(); x.set_source_rgb(.07,.08,.2); x.paint()
x.set_antialias(c.ANTIALIAS_NONE)
tono=[(.42,.86,1),(.98,.98,1),(1,.72,.36),(1,.42,.6)]
paso=12.5
def monte(i): return [5,4,3,2,3,4,3,4][i]
for i in range(8):
    for j in range(7):
        q=tono[0] if j<monte(i) else tono[3] if j<5 else tono[2]
        if j<monte(i): q=(.24+.05*j,.5+.06*j,.95)
        if (i,j) in ((6,1),(5,1),(6,0),(5,0)): q=(1,.93,.6)
        x.set_source_rgb(*q); x.rectangle(X+i*paso,Y+j*12,paso,12); x.fill()
x.set_antialias(c.ANTIALIAS_DEFAULT)
x.move_to(X+w*.66,Y); x.line_to(X+w,Y); x.line_to(X+w,Y+h); x.line_to(X+w*.34,Y+h); x.close_path(); x.save(); x.clip()
for j in range(0,84,6): x.set_source_rgba(0,0,.05,.5); x.rectangle(X,Y+j+3,w,3); x.fill()
x.restore(); x.set_line_width(3); x.set_source_rgb(1,1,1); x.move_to(X+w*.66,Y-2); x.line_to(X+w*.34,Y+h+2); x.stroke(); x.restore()
x.set_source(lin(0,cy-a,0,cy,(0,1,1,1,.34),(1,1,1,1,0))); x.arc(cx,cy-a*1.5,a*1.75,0,7); x.fill(); x.restore()
esquircle(x,cx,cy,a-1); x.set_line_width(2); x.set_source(lin(cx-a,cy-a,cx+a,cy+a,(0,1,1,1,.85),(.45,1,1,1,.1),(1,1,1,1,.5))); x.stroke()
x.set_source_rgb(1,1,1); txt(x,'Filtros R36S',320,334,34)
bgrx=bytes(s.get_data())
rgb=bytearray(640*480*3); rgb[0::3]=bgrx[2::4]; rgb[1::3]=bgrx[1::4]; rgb[2::3]=bgrx[0::4]
D=os.path.join(RAIZ,'ports/filtros/'); open(D+'inicio.bin','wb').write(zlib.compress(bytes(rgb),9))
fb=bytearray(bgrx); fb[3::4]=b'\xff'*(640*480); open(D+'inicio.fb.gz','wb').write(gzip.compress(bytes(fb),9,mtime=0))
# ---------- menu del boton
CW,CH=440,264
T={'es':('¿Qué hacemos?','Reposo','Apagar','Cancelar','A  aceptar      B  cancelar','Apagando...'),'en':('What now?','Sleep','Power off','Cancel','A  select      B  cancel','Shutting down...'),'pt':('O que fazer?','Repouso','Desligar','Cancelar','A  aceitar      B  cancelar','Desligando...'),
 'fr':('Que faire ?','Veille','Éteindre','Annuler','A  valider      B  annuler','Extinction...'),'zh':('要做什么？','待机','关机','取消','A  确定      B  取消','正在关机...'),'ja':('どうしますか？','スリープ','電源オフ','キャンセル','A  決定      B  キャンセル','電源を切っています...')}
CJK={'zh':'Noto Sans CJK SC','ja':'Noto Sans CJK JP'}; LENG='es'
def ico(x,k):
    x.set_line_width(5); x.set_line_cap(c.LINE_CAP_ROUND)
    if k==0:
        x.push_group(); x.arc(0,0,17,0,7); x.fill(); x.set_operator(c.OPERATOR_CLEAR); x.arc(9,-7,14.5,0,7); x.fill(); x.set_operator(c.OPERATOR_OVER); x.pop_group_to_source(); x.paint()
    elif k==1: x.arc(0,1,16,-P/2+.62,1.5*P-.62); x.stroke(); x.move_to(0,-18); x.line_to(0,-3); x.stroke()
    else: x.move_to(-11,-11); x.line_to(11,11); x.move_to(11,-11); x.line_to(-11,11); x.stroke()
z=zipfile.ZipFile(os.path.join(RAIZ,'ports/filtros/barra/menu.zip'),'w',zipfile.ZIP_DEFLATED,compresslevel=9)
VEL=.52
for l,t in T.items():
    LENG=l
    for sel in range(4):
        s=c.ImageSurface(c.FORMAT_ARGB32,CW,CH); x=c.Context(s); x.set_source_rgba(0,0,0,VEL); x.paint()
        red(x,8,8,CW-16,CH-16,38); x.set_source_rgba(.12,.125,.16,.95); x.fill()
        red(x,9,9,CW-18,CH-18,37); x.set_line_width(1.5); x.set_source(lin(0,8,CW,CH,(0,1,1,1,.45),(.5,1,1,1,.06),(1,1,1,1,.25))); x.stroke()
        x.set_source_rgb(1,1,1)
        if sel==3:
            x.save(); x.translate(CW/2,104); x.arc(0,0,42,0,7); x.set_source_rgb(1,.27,.23); x.fill(); x.set_source_rgb(1,1,1); ico(x,1); x.restore(); x.set_source_rgb(1,1,1); txt(x,t[5],CW/2,188,24)
        else:
            txt(x,t[0],CW/2,54,24)
            for k in range(3):
                X=CW/2+(k-1)*128; act=k==sel
                x.save(); x.translate(X,120)
                if act: x.arc(0,0,46,0,7); x.set_line_width(3); x.set_source_rgba(1,1,1,.95); x.stroke()
                x.arc(0,0,39,0,7); x.set_source_rgba(*(((.35,.38,1,1),(1,.27,.23,1),(.95,.95,.97,1))[k] if act else (1,1,1,.16))); x.fill()
                x.set_source_rgb(*((.15,.15,.2) if act and k==2 else (1,1,1))); ico(x,k); x.restore()
                x.set_source_rgba(1,1,1,1 if act else .62); txt(x,t[1+k],X,194,19)
            x.set_source_rgba(1,1,1,.55); txt(x,t[4],CW/2,232,15,'Outfit Medium')
        z.writestr('%s%d'%(l,sel),bytes(s.get_data()))
z.close()
