# Genera fuente.json/.bin y escenas.zip (dibujos originales). Necesita: Pillow
import os
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image,ImageDraw,ImageFont
import json,math,random,zipfile,sys
O=os.path.join(RAIZ,'ports/filtros/')
# --- fuente: Outfit para las letras latinas y Noto Sans CJK (paquete fonts-noto-cjk) solo con los signos que se usan
sys.path[:0]=[O,os.path.join(RAIZ,'ports/usb_pc')]; sys.dont_write_bytecode=True
from textos import T,IDIOMAS
from usb_pc import TX
NOTO='/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc'; CARA={'ja':0,'zh':2}
ids=[i for i,_ in IDIOMAS]; LAT=[chr(q) for q in range(32,127)]+list('áéíóúñÁÉÍÓÚÑ¿¡ãõçâêôàüÃÕÇÂÊÔèëîïûùœÀÈÉÎŒ')
def de(l,claves=None): return sorted({q for k,v in list(T.items())+list(TX.items()) if claves is None or k in claves for q in v[ids.index(l)] if ord(q)>0x2e00})
ALTO=1000; im=Image.new('L',(512,ALTO),0); d=ImageDraw.Draw(im); J={}; x=y=0
def poner(k,letras,F,al,bl):
    global x,y
    g=J.setdefault(k,{})
    for ch in letras:
        w=math.ceil(F.getlength(ch))+2
        if x+w>511: x=0; y+=al+1
        d.text((x+1,y+bl),ch,font=F,fill=255,anchor='ls'); g[ch]=[x,y,w,al,round(F.getlength(ch)*(1.5 if ch==' ' else 1),2)]; x+=w+1
for k,f,s in (('t','SemiBold',26),('g','SemiBold',18),('p','Medium',14)):
    F=ImageFont.truetype(os.path.join(RAIZ,f'arte/fuentes/Outfit-{f}.ttf'),s); al=int(s*1.4); bl=F.getmetrics()[0]
    tit=('centro','config','idioma') if k=='t' else None
    poner(k,sorted({q for c in tit for v in T[c] for q in v if ord(q)<0x2e00}|{'?',' ','.'}) if tit else LAT,F,al,bl)
    for l in ('zh','ja'):
        N=ImageFont.truetype(NOTO,round(s*.95),index=CARA[l])
        if not tit: poner(k,[q for q in dict(IDIOMAS)[l] if q not in J[k]],N,al,bl)   # los nombres de los idiomas se ven siempre
        poner(k+'_'+l,de(l,tit),N,al,bl)
    x=0; y+=al+1
falta={(l,q) for i,l in enumerate(ids) for v in list(T.values())+list(TX.values()) for q in v[i] if q not in J['g'] and q not in J.get('g_'+l,{})}; assert not falta,falta
assert y<ALTO-44,y
D=Image.new('L',(256,256),0); ImageDraw.Draw(D).ellipse((0,0,255,255),fill=255); im.paste(D.resize((40,40),Image.LANCZOS),(470,ALTO-42)); J['disco']=[470,ALTO-42,40]; J['alto']=ALTO
json.dump(J,open(O+'fuente.json','w'),separators=(',',':')); open(O+'fuente.bin','wb').write(im.tobytes()); print('fuente: usado hasta',y,'de',ALTO)
if 'fuente' in sys.argv: sys.exit()
# --- escenas originales
hero=['....RRRR....','...RRRRRR...','..RRRRRRRR..','..HHSSSSHH..','..HSKSSKSH..','..SSSSSSSS..','...SSSSSS...','..BBBBBBBB..','.SBBBBBBBBS.','.SBBYBBYBBS.','..BBBBBBBB..','...BBBBBB...','...BB..BB...','..KKK..KKK..']
bug=['..PP....PP..','...PPPPPP...','..PPPPPPPP..','.PWKPPPPWKP.','.PPPPPPPPPP.','.PMMMMMMMMP.','..PPPPPPPP..','..KK.KK.KK..']
def mez(a,b,t): return tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3))
PAL=dict(cielo=((72,136,248),(176,224,255)),lejos=(120,160,220),monte=(72,120,184),hoja=(40,168,72),hoja2=(120,216,88),tierra=(184,112,56),tierra2=(136,72,40),pasto=(88,200,64),bloque=(240,168,64),bloque2=(176,96,24),nube=(255,255,255))
EST={'gbc':dict(PAL,cielo=((152,208,248),(224,240,248)),n=32),'gba':dict(PAL,cielo=((56,120,232),(200,240,255)),n=32),
 'nes':dict(PAL,cielo=((92,148,252),(92,148,252)),lejos=(60,188,252),monte=(0,120,248),hoja=(0,168,0),hoja2=(184,248,24),tierra=(200,76,12),tierra2=(120,40,0),pasto=(0,168,68),bloque=(252,160,68),bloque2=(172,80,8),plano=1,n=8),
 'snes':dict(PAL,cielo=((64,72,168),(248,184,152)),lejos=(136,112,184),monte=(88,80,152),n=32),
 'md':dict(PAL,cielo=((0,72,180),(108,180,252)),lejos=(72,108,180),monte=(36,72,144),tierra=(180,108,36),tierra2=(108,36,0),bloque=(252,180,36),n=8,trama=1),
 'gg':dict(PAL,cielo=((68,136,238),(170,221,255)),n=16),'ms':dict(PAL,cielo=((85,170,255),(85,170,255)),hoja=(0,170,0),hoja2=(170,255,85),tierra=(170,85,0),tierra2=(85,0,0),pasto=(0,255,85),plano=1,n=4),
 'neo':dict(PAL,cielo=((40,72,184),(136,224,248)),lejos=(112,128,216),monte=(72,72,168),n=32),'arc':dict(PAL,cielo=((24,40,120),(255,152,96)),lejos=(152,88,144),monte=(88,48,112),tierra=(200,128,64),n=32),
 'psx':dict(PAL,cielo=((40,56,120),(240,160,112)),lejos=(104,88,136),monte=(72,64,112),n=32,trama=1),'pce':dict(PAL,cielo=((36,72,180),(144,216,252)),n=8),
 'ngpc':dict(PAL,cielo=((119,187,255),(204,238,255)),n=16),'wsc':dict(PAL,cielo=((102,153,238),(221,238,255)),n=16),'lynx':dict(PAL,cielo=((68,102,204),(153,204,238)),n=16)}
B4=[[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]]
def cerrar(i,e):
    n=e['n']-1; p=i.load()
    for y in range(i.height):
        for x in range(i.width):
            t=((B4[y%4][x%4]+.5)/16-.5) if e.get('trama') else 0
            p[x,y]=tuple(max(0,min(255,round(round(c/255*n+t)*255/n))) for c in p[x,y])
    return i
def grad(d,W,h0,h1,a,b,plano):
    for y in range(h0,h1): d.line((0,y,W,y),fill=mez(a,b,(0 if plano else (y-h0)/max(1,h1-h0))))
def spr(i,x,y,r,q,z=1):
    for b,l in enumerate(r):
        for a,c in enumerate(l):
            if c!='.':
                for u in range(z):
                    for v in range(z):
                        X,Y=x+a*z+u,y+b*z+v
                        if 0<=X<i.width and 0<=Y<i.height: i.putpixel((X,Y),q[c])
Q=dict(R=(32,168,160),H=(240,240,232),S=(255,200,152),K=(24,16,24),B=(232,120,40),Y=(120,48,16),P=(160,64,184),W=(255,255,255),M=(255,176,224))
def plataformas(W,H,e,rnd):
    i=Image.new('RGB',(W,H)); d=ImageDraw.Draw(i); g=H*2//3; grad(d,W,0,H,*e['cielo'],e.get('plano'))
    for a,b,r in ((.15,.13,13),(.58,.08,16),(.85,.2,11)):
        cx,cy=int(W*a),int(H*b); d.ellipse((cx-r,cy-r//3,cx+r,cy+r//3),fill=e['nube']); d.ellipse((cx-r//2,cy-r*2//3,cx+r//2,cy+r//3),fill=e['nube'])
    for a,b,w,c in ((.1,.42,.3,'lejos'),(.5,.34,.36,'lejos'),(.92,.4,.3,'lejos'),(.3,.5,.22,'monte'),(.74,.48,.26,'monte')):
        x,y,w=int(W*a),int(H*b),int(W*w); d.polygon([(x-w,g),(x,y),(x+w,g)],fill=e[c]); d.polygon([(x-w//6,y+(g-y)//6),(x,y),(x+w//6,y+(g-y)//6)],fill=e['nube'])
    k=16
    for tx in (int(W*.06),int(W*.88)):
        d.rectangle((tx+5,g-20,tx+9,g),fill=e['tierra2']); d.ellipse((tx-6,g-42,tx+20,g-14),fill=e['hoja']); d.ellipse((tx-1,g-40,tx+10,g-28),fill=e['hoja2'])
    def suelo(x0,x1,y0):
        d.rectangle((x0,y0,x1,H),fill=e['tierra']); d.rectangle((x0,y0,x1,y0+5),fill=e['pasto']); d.line((x0,y0,x1,y0),fill=e['hoja2'])
        for a in range(x0,x1,8):
            d.line((a+3,y0+5,a+3,y0+7),fill=e['pasto'])
            for b in range(y0+10,H,8): d.rectangle((a+(b//8%2)*4,b,a+(b//8%2)*4+(3 if a+8<=x1 else 0),b+1),fill=e['tierra2'])
    suelo(0,int(W*.64),g); suelo(int(W*.75),W,g+8)
    bx=int(W*.3)
    for a in range(bx,bx+k*3,k): d.rectangle((a,g-40,a+15,g-25),fill=e['bloque'],outline=e['bloque2']); d.rectangle((a+4,g-36,a+11,g-29),outline=e['bloque2']); d.line((a+1,g-39,a+13,g-39),fill=(255,240,200))
    for a in (bx+4,bx+20,bx+36): d.ellipse((a,g-56,a+8,g-45),fill=(255,216,40),outline=(168,96,0)); d.line((a+4,g-53,a+4,g-48),fill=(255,255,220))
    spr(i,int(W*.18),g-14,hero,Q); spr(i,int(W*.5),g-8,bug,Q); spr(i,int(W*.8),g,bug,Q)
    d.fontmode='1'; F=ImageFont.load_default(size=10)
    for q,c in ((1,(0,0,0)),(0,(255,255,255))): d.text((6+q,2+q),'VIDAS 3',font=F,fill=c); d.text((W-52+q,2+q),'ORO 027',font=F,fill=c)
    return cerrar(i,e)
def pueblo(W,H,e,rnd):
    i=Image.new('RGB',(W,H),mez(e['pasto'],(200,240,140),.3)); d=ImageDraw.Draw(i)
    for a in range(0,W,16):
        for b in range(0,H,16):
            if rnd.random()<.5: d.line((a+3,b+6,a+4,b+4),fill=e['hoja']); d.line((a+6,b+6,a+5,b+4),fill=e['hoja'])
            elif rnd.random()<.25: d.rectangle((a+8,b+8,a+9,b+9),fill=(255,96,120)); d.point((a+8,b+7),fill=(255,240,90))
    c=int(W*.42); d.rectangle((c,0,c+24,H),fill=(224,192,136))
    for a in range(0,H,5): d.point([(c+2+a*7%21,a),(c+3+a*5%19,a+3)],fill=(176,136,88))
    d.rectangle((0,int(H*.02),int(W*.12),int(H*.02)+22),fill=(48,112,216)) if W>200 else 0
    def arbol(x,y): d.ellipse((x-1,y+12,x+16,y+18),fill=mez(e['hoja'],(0,40,0),.5)); d.rectangle((x+6,y+11,x+9,y+16),fill=e['tierra2']); d.ellipse((x,y,x+15,y+13),fill=e['hoja'],outline=mez(e['hoja'],(0,0,0),.5)); d.ellipse((x+3,y+2,x+9,y+6),fill=e['hoja2'])
    for a,b in ((.01,.2),(.1,.03),(.21,.05),(.02,.42),(.88,.02),(.9,.2),(.9,.45),(.12,.5),(.78,.0)): arbol(int(W*a),int(H*b))
    x,y=int(W*.6),int(H*.14); d.rectangle((x,y+18,x+44,y+48),fill=(248,224,176),outline=(88,56,40)); d.polygon([(x-5,y+20),(x+6,y),(x+38,y),(x+49,y+20)],fill=(216,64,56),outline=(104,24,32))
    for a in range(x+8,x+40,6): d.line((a,y+2,a-4,y+18),fill=(160,40,48))
    d.rectangle((x+17,y+30,x+27,y+48),fill=(120,72,40),outline=(64,32,24)); 
    for a in (x+4,x+32): d.rectangle((a,y+27,a+8,y+36),fill=(136,208,255),outline=(64,72,120))
    spr(i,c+5,int(H*.36),hero,Q); spr(i,int(W*.27),int(H*.4),bug,Q)
    h=46; d.rectangle((3,H-h-3,W-4,H-4),fill=(24,32,88),outline=(255,255,255)); d.rectangle((5,H-h-1,W-6,H-6),outline=(128,144,216)); d.fontmode='1'; F=ImageFont.load_default(size=10)
    for k,t in enumerate(('Viajero, la cueva del','norte guarda un secreto.','Quieres entrar?')): d.text((11,H-h+k*13),t,font=F,fill=(255,255,255) if k<2 else (255,232,112))
    return cerrar(i,e)
def carrera(W,H,e,rnd):
    i=Image.new('RGB',(W,H)); d=ImageDraw.Draw(i); hz=int(H*.42); grad(d,W,0,hz,*e['cielo'],e.get('plano'))
    d.ellipse((int(W*.68),int(hz*.3),int(W*.68)+int(H*.14),int(hz*.3)+int(H*.14)),fill=(255,232,152))
    for a in range(0,W,9):
        h=rnd.randint(int(H*.05),int(H*.2)); d.rectangle((a,hz-h,a+8,hz),fill=e['monte'])
        for b in range(hz-h+3,hz-2,5):
            for q in (2,5):
                if rnd.random()<.5: d.rectangle((a+q,b,a+q+1,b+1),fill=(255,224,120))
    for y in range(hz,H):
        t=(y-hz)/(H-hz); z=1/(t+.06); f=int(z*3.2)%2; cx=W/2+(1-t)**2*W*.16; r=W*(.02+.5*t)
        d.line((0,y,W,y),fill=e['pasto'] if f else mez(e['pasto'],(0,60,20),.25)); d.line((cx-r*1.12,y,cx+r*1.12,y),fill=(232,232,232) if f else (216,40,40)); d.line((cx-r,y,cx+r,y),fill=(96,96,104) if f else (88,88,96))
        if f: 
            for q in (-.33,.33): d.line((cx+q*r-r*.02,y,cx+q*r+r*.02,y),fill=(240,240,240))
    def auto(x,y,s,c):
        o=mez(c,(0,0,0),.45); d.ellipse((x-s*.55,y-s*.08,x+s*.55,y+s*.06),fill=(48,48,56)); 
        for q in (-1,1): d.rectangle(sorted((x+q*s*.5,x+q*s*.3))[0:1]+[y-s*.2]+sorted((x+q*s*.5,x+q*s*.3))[1:]+[y+s*.03],fill=(16,16,20))
        d.rectangle((x-s*.5,y-s*.34,x+s*.5,y-s*.07),fill=c,outline=o); d.polygon([(x-s*.36,y-s*.34),(x-s*.26,y-s*.58),(x+s*.26,y-s*.58),(x+s*.36,y-s*.34)],fill=c,outline=o); d.polygon([(x-s*.27,y-s*.36),(x-s*.2,y-s*.53),(x+s*.2,y-s*.53),(x+s*.27,y-s*.36)],fill=(72,104,160))
        for q in (-1,1): a=sorted((x+q*s*.44,x+q*s*.3)); d.rectangle((a[0],y-s*.27,a[1],y-s*.18),fill=(255,72,48))
        d.rectangle((x-s*.13,y-s*.22,x+s*.13,y-s*.13),fill=(240,240,200))
    auto(W*.62,H*.62,W*.09,(56,136,232)); auto(W*.36,H*.7,W*.12,(248,200,48)); auto(W*.52,H*.95,W*.24,(224,40,56))
    d.fontmode='1'; F=ImageFont.load_default(size=10)
    for q,c in ((1,(0,0,0)),(0,(255,255,255))): d.text((6+q,2+q),'2/12',font=F,fill=c); d.text((W-52+q,2+q),'187 KM',font=F,fill=c)
    return cerrar(i,e)
def naves(W,H,e,rnd):
    # Vertical, para arcade
    i=Image.new('RGB',(W,H)); d=ImageDraw.Draw(i); grad(d,W,0,H,(8,8,40),(40,16,72),None)
    for a in range(90): x,y,c=rnd.randrange(W),rnd.randrange(H),rnd.choice((90,150,230)); d.point((x,y),fill=(c,c,min(255,c+25)))
    d.ellipse((130,150,300,320),fill=(56,72,144)); d.ellipse((140,158,300,320),fill=(80,104,184)); d.ellipse((165,185,200,205),fill=(64,84,160)); d.ellipse((190,228,215,242),fill=(64,84,160))
    def nave(x,y,s,c,ar):
        o=mez(c,(0,0,0),.5); l=mez(c,(255,255,255),.5); q=1 if ar else -1
        d.polygon([(x-s,y+q*s*.7),(x-s*.3,y-q*s*.1),(x+s*.3,y-q*s*.1),(x+s,y+q*s*.7),(x,y+q*s*.4)],fill=c,outline=o); d.polygon([(x-s*.28,y+q*s*.6),(x,y-q*s),(x+s*.28,y+q*s*.6)],fill=l,outline=o); d.ellipse((x-3,y-4,x+3,y+4),fill=(72,216,255) if ar else (255,72,64))
    for a in range(5): nave(32+a*40,52+(a%2)*14,13,(200,64,88) if a%2 else (112,176,72),0)
    nave(112,112,24,(168,88,200),0); nave(100,244,17,(232,232,240),1)
    for x,y in ((92,206),(108,206),(92,176),(108,176),(92,146),(108,146)): d.rectangle((x-1,y-5,x+1,y+5),fill=(255,240,96)); d.line((x,y-5,x,y+5),fill=(255,255,255))
    for x,y in ((60,120),(150,150),(180,96),(40,170)): d.ellipse((x-3,y-3,x+3,y+3),fill=(255,120,40)); d.ellipse((x-1,y-1,x+1,y+1),fill=(255,248,200))
    for r,c in ((13,(255,96,32)),(9,(255,184,64)),(5,(255,255,216))): d.ellipse((186-r,62-r,186+r,62+r),fill=c)
    for a in range(5): d.line((100-3+a*1.5,262,100-3+a*1.5,268+a%2*4),fill=(255,160,48))
    d.fontmode='1'; F=ImageFont.load_default(size=10)
    d.text((8,2),'1UP 024680',font=F,fill=(255,255,255)); d.text((132,2),'TOP 098760',font=F,fill=(255,216,72)); d.text((8,H-15),'BOMBAS 3',font=F,fill=(120,255,160))
    return cerrar(i,e)
import ast
src=open(O+'filtros.py').read(); R={}
import re
for m in re.finditer(r"^    \('(\w+)', '([^']+)', \[[^\]]*\], (\d+), (\d+), '(\w+)'",src,re.M): R[m[1]]=(int(m[3]),int(m[4]))
assert len(R)==15,R
z=zipfile.ZipFile(O+'escenas.zip','w',zipfile.ZIP_DEFLATED,compresslevel=9); hoja=Image.new('RGB',(3*400,14*300),(40,40,40)); f=0
for k,(W,H) in R.items():
    if k=='gb':
        for n in range(3):
            g=open(os.path.join(RAIZ,f'arte/escenas_gb/escena{n}.bin'),'rb').read(); z.writestr(f'gb_{n}',bytes(v*85 for v in g for _ in range(3)))
        continue
    for n,fn in enumerate((plataformas,carrera,naves) if k=='arc' else (plataformas,pueblo,carrera)):
        i=fn(*((224,288) if fn is naves else (W,H)),EST[k],random.Random(5)); z.writestr(f'{k}_{n}',(i.transpose(Image.Transpose.ROTATE_270) if fn is naves else i).tobytes()); hoja.paste(i,(n*400,f*300))
    f+=1
z.close(); hoja.save(os.path.join(RAIZ,'arte/hoja.png'))
