#!/usr/bin/env python3
# Centro de Filtros: elige como se ve cada consola en RetroArch, con vista previa real.
import time
INICIO = time.time()
import ctypes as C, glob, json, os, re, shutil, sys, zipfile
import zlib
import xml.etree.ElementTree as ET
from motor import Filtro, NoSePuede, leer_preset, png
from tema import CASA, estilo, opciones_es
from textos import IDIOMAS, T
AQUI = os.path.dirname(os.path.abspath(__file__))
ROMS = os.environ.get('PRUEBA_ROMS', '/roms:/roms2').split(':')
PRUEBA = 'PRUEBA_CASA' in os.environ
AJUSTES = os.path.join(AQUI, 'ajustes.json')
try:
    VERSION = 'v' + open(os.path.join(AQUI, 'VERSION')).read().strip()
except OSError:
    VERSION = ''
MARCAS = ('FILTROS_R36S', 'PANTALLA_GB_R36S')

def h(*t): return [tuple(int(x[i:i + 2], 16) / 255.0 for i in (0, 2, 4)) for x in t]
PALETAS = [None,   # de oscuro a claro
    h('000000', '555555', 'AAAAAA', 'FFFFFF'), h('0F380F', '306230', '8BAC0F', '9BBC0F'), h('1E3A1E', '3F6B3F', '86A86B', 'C8D8A0'), h('1B1D18', '565B4C', '9BA08B', 'C9CDB8'),
    h('00301F', '006B4F', '00A884', '2FE0B0'), h('2B1E17', '7A5C46', 'C9A882', 'FFF4DC'), h('1C0E00', '6E3B00', 'D08000', 'FFC040'), h('08182E', '2B5580', '7FB2D9', 'E8F6FF'),
    h('140000', '5C0808', 'B81818', 'FF4A3A'), h('180C2C', '53357F', 'A07CCB', 'F0E2FF'), h('3A1026', '8C3A63', 'E08BB0', 'FFE4EE'), h('E6E6E6', '9C9C9C', '4C4C4C', '101010')]
FUERZAS = (0.35, 0.6, 0.85)
GBN = ['Gambatte', 'mGBA', 'SameBoy', 'DoubleCherryGB', 'TGB Dual', 'VBA-M', 'Gearboy']
SEGA = ['Genesis Plus GX', 'Genesis Plus GX Wide', 'Genesis Plus GX EX', 'PicoDrive', 'Gearsystem', 'SMS Plus GX']
ARC = ['FinalBurn Neo', 'FB Alpha 2012', 'MAME 2003-Plus', 'MAME 2003 (0.78)', 'MAME']
TV = ([0, 7, 8, 6, 9, 10], [0, 1, 5, 6, 7])
def LCD(*c): return (list(c), [0, 4, 3, 2, 1])
# clave, nombre, carpetas, ancho, alto, tipo, (colores, efectos), nucleos
SISTEMAS = [
    ('gb', 'Game Boy', ['gb'], 160, 144, 'gb', (list(range(13)), [0, 1, 2, 3]), GBN),
    ('gbc', 'Game Boy Color', ['gbc'], 160, 144, 'lcd', LCD(0, 2, 4, 6, 9), GBN),
    ('gba', 'Game Boy Advance', ['gba'], 240, 160, 'lcd', LCD(0, 3, 4, 6, 9), ['mGBA', 'gpSP', 'VBA Next', 'VBA-M']),
    ('nes', 'NES / Famicom', ['nes', 'famicom', 'fds'], 256, 240, 'tv', TV, ['Nestopia', 'FCEUmm', 'FCEUmmod', 'QuickNES', 'Mesen']),
    ('snes', 'Super Nintendo', ['snes', 'sfc', 'snes-hacks', 'satellaview', 'sufami'], 256, 224, 'tv', TV, ['Snes9x', 'Snes9x 2010', 'Snes9x 2005', 'Snes9x 2005 Plus', 'Snes9x 2002', 'ChimeraSNES', 'Beetle Supafaust', 'bsnes']),
    ('md', 'Mega Drive / Genesis', ['megadrive', 'genesis', 'segacd', 'sega32x'], 320, 224, 'tv', TV, SEGA),
    ('neo', 'Neo Geo', ['neogeo', 'neogeocd'], 320, 224, 'tv', TV, ARC + ['Geolith', 'NeoCD']),
    ('arc', 'Arcade', ['arcade', 'fbneo', 'cps1', 'cps2', 'cps3', 'mame', 'mame2003', 'mame2000', 'hbmame'], 384, 224, 'arcade', TV, ARC + ['FB Alpha 2016', 'FB Alpha', 'MAME 2000', 'MAME 2010', 'MAME 2015', 'MAME 2016', 'HBNeo']),
    ('gg', 'Game Gear', ['gamegear'], 160, 144, 'lcd', LCD(0, 5, 2, 6, 9), SEGA),
    ('ms', 'Master System', ['mastersystem'], 256, 192, 'tv', TV, SEGA),
    ('psx', 'PlayStation', ['psx'], 320, 240, 'tv', TV, ['PCSX-ReARMed', 'SwanStation', 'DuckStation', 'Beetle PSX']),
    ('pce', 'PC Engine', ['pcengine', 'pcenginecd', 'turbografx', 'turbografxcd', 'supergrafx'], 256, 224, 'tv', TV, ['Beetle PCE Fast', 'Beetle PCE', 'Beetle SuperGrafx']),
    ('ngpc', 'Neo Geo Pocket Color', ['ngpc', 'ngp'], 160, 152, 'lcd', LCD(0, 5, 2, 6, 9), ['Beetle NeoPop', 'RACE']),
    ('wsc', 'WonderSwan Color', ['wonderswancolor', 'wonderswan'], 224, 144, 'lcd', LCD(0, 5, 2, 6, 9), ['Beetle WonderSwan']),
    ('lynx', 'Atari Lynx', ['atarilynx'], 160, 102, 'lcd', LCD(0, 5, 2, 6, 9), ['Handy', 'Beetle Lynx']),
]

# icono de cada consola en iconos.bin (4 por fila, 160x98), en este orden; el ultimo es Configuracion
ICONOS = [x[0] for x in SISTEMAS] + ['cfg']

def vertical(s, n):   # la ultima escena de arcade es de un juego vertical; llega acostada, como los de verdad
    return s[5] == 'arcade' and n == 2

def medida(s, n):
    return (288, 224) if vertical(s, n) else (s[3], s[4])

def tamanos(s, n=0):
    w, al = s[3], s[4]
    if s[5] == 'arcade':   # cada juego tiene su forma: RetroArch usa la que indica el emulador
        return [('t5', 0, (140, 0, 360, 480) if vertical(s, n) else (0, 0, 640, 480)), ('t4', 0, (0, 0, 640, 480))]
    k = min(640 // w, 480 // al)
    r = [('t1', k, w * k, al * k)]
    if s[5] != 'tv':
        a = int(round(480.0 * w / al))
        r.append(('t2', 0, a, 480) if a <= 640 else ('t3', 0, 640, int(round(640.0 * al / w))))
    r.append(('t4', 0, 640, 480))
    q = []
    for t in r:
        if t[2:] not in [x[2:] for x in q]:
            q.append(t)
    return [(n, k, ((640 - a) // 2, (480 - b) // 2, a, b)) for n, k, a, b in q] if len(q) > 1 else [('t4', 0, (0, 0, 640, 480))]

def base(s):   # color, efecto, intensidad, sombra/suavizado, tamano, filtro externo
    t = len(tamanos(s)) - 1
    return [1 if s[0] == 'gb' else 0, 0, 1, 0, t if s[5] == 'tv' else 0 if s[5] == 'arcade' else (1 if s[0] in ('gba', 'wsc', 'lynx') and t > 1 else 0), '']

def valido(s, a):
    lim = (len(s[6][0]), len(s[6][1]), 3, 2, len(tamanos(s)))
    return isinstance(a, list) and len(a) == 6 and all(isinstance(v, int) and 0 <= v < lim[i] for i, v in enumerate(a[:5])) and isinstance(a[5], str)

def filtro(s, a):
    t = open(os.path.join(AQUI, 'propio.glsl')).read()
    pal = PALETAS[a[0]] if s[5] == 'gb' else None
    v = {'COLOR': (1 if pal else 0) if s[5] == 'gb' else s[6][0][a[0]], 'EFECTO': s[6][1][a[1]], 'FUERZA': '%.3f' % FUERZAS[a[2]],
         'SOMBRA': a[3] if s[5] == 'gb' else 0, 'SUAVE': 0 if s[5] == 'gb' else a[3]}
    for i in range(4):
        v['T%d' % i] = ', '.join('%.5f' % x for x in (pal or PALETAS[1])[i])
    for k, x in v.items():
        t = t.replace('__%s__' % k, str(x))
    return t

# ---------------------------------------------------------------- archivos de RetroArch
def ras():
    return [b for b in (os.path.join(CASA, '.config', r) for r in ('retroarch', 'retroarch32')) if os.path.isdir(b)]

def cfg(b, clave, si_no=''):
    try:
        m = re.search(r'^%s\s*=\s*"([^"]*)"' % clave, open(os.path.join(b, 'retroarch.cfg'), errors='replace').read(), re.M)
        return m.group(1) if m else si_no
    except OSError:
        return si_no

def ruta(t):
    return os.path.join(CASA, t[2:]) if t.startswith('~/') else t

ES = []
def sistemas_es():   # [(carpeta, emuladores)]
    if not ES:
        try:
            t = re.sub(r'<!--.*?-->', '', open(os.environ.get('PRUEBA_ES', '/etc/emulationstation/es_systems.cfg'), errors='replace').read(), flags=re.S)
        except OSError:
            t = ''
        for e in re.findall(r'<system>(.*?)</system>', t, re.S):
            m = re.search(r'<path>\s*(.*?)/?\s*</path>', e, re.S)
            if m:
                ES.append((os.path.basename(m.group(1)), re.findall(r'<core>\s*(.*?)\s*</core>', e)))
        ES.append(('', []))
    return ES

def nucleos(s, b):
    # Los conocidos, mas los que la consola tenga puestos para ese sistema.
    # Se lee como texto porque algunos es_systems.cfg de ArkOS no son XML valido.
    n = list(s[7])
    if ARC[0] in n:   # hay muchas variantes: se suman las que ya se hayan usado (RetroArch les crea carpeta)
        try:
            for d in sorted(os.listdir(ruta(cfg(b, 'rgui_config_directory') or os.path.join(b, 'config')))):
                if d not in n and re.search(r'mame|fb ?neo|fb ?alpha|final ?burn', d, re.I):
                    n.append(d)
        except OSError:
            pass
    for carpeta, cs in sistemas_es():
        if carpeta in s[2]:
            for c in cs:
                try:
                    k = re.search(r'^corename\s*=\s*"([^"]+)"', open(os.path.join(b, 'cores', c + '_libretro.info'), errors='replace').read(), re.M)
                except OSError:
                    continue
                if k and k.group(1) not in n:
                    n.append(k.group(1))
    return n

def nuestro(f):
    try:
        t = open(f, errors='replace').read(400)
        return any(m in t for m in MARCAS)
    except OSError:
        return False

def escribir(f, txt):
    if os.path.exists(f) and not nuestro(f) and not os.path.exists(f + '.antes'):
        shutil.copy2(f, f + '.antes')
    with open(f + '.tmp', 'w') as x:
        x.write(txt)
    os.replace(f + '.tmp', f)

def archivos(s, b):
    d = ruta(cfg(b, 'rgui_config_directory') or os.path.join(b, 'config'))
    return [(os.path.join(d, n), c) for n in nucleos(s, b) for c in s[2]]

def guardar(s, a):
    # Sin coordenadas fijas: cada version de RetroArch las centra distinto. Con estas opciones centra el solo.
    n = tamanos(s)[a[4]][0]
    lugar = ''.join('%s = "%s"\n' % kv for kv in (('aspect_ratio_index', {'t4': 0, 't5': 22}.get(n, 21)), ('video_scale_integer', 'true' if n == 't1' else 'false'), ('video_scale_integer_axis', 0),
        ('video_scale_integer_scaling', 0), ('video_scale_integer_overscale', 'false'), ('video_viewport_bias_x', '0.500000'), ('video_viewport_bias_y', '0.500000')) + ((('video_allow_rotate', 'true'),) if s[5] == 'arcade' else ()))
    for b in ras():
        if a[5]:
            d = externo(a[5])
            pre = '\n'.join('%s = "%s"' % kv for kv in d.items())
        else:
            sh = os.path.join(b, 'shaders', 'filtros_r36s_%s.glsl' % s[0])
            os.makedirs(os.path.dirname(sh), exist_ok=True)
            escribir(sh, filtro(s, a))
            pre = 'shaders = "1"\nshader0 = "%s"\nfilter_linear0 = "true"\nwrap_mode0 = "clamp_to_edge"' % sh
        for d, c in archivos(s, b):
            os.makedirs(d, exist_ok=True)
            escribir(os.path.join(d, c + '.glslp'), '# FILTROS_R36S\n%s\n' % pre)
            escribir(os.path.join(d, c + '.cfg'), '# FILTROS_R36S\n%svideo_shader_enable = "true"\n' % lugar)

def quitar(s):
    for b in ras():
        fs = [os.path.join(b, 'shaders', 'filtros_r36s_%s.glsl' % s[0])] + ([os.path.join(b, 'shaders', 'pantalla_gb_r36s.glsl')] if s[0] == 'gb' else [])
        for d, c in archivos(s, b):
            fs += [os.path.join(d, c + '.glslp'), os.path.join(d, c + '.cfg')]
        for f in fs:
            if nuestro(f):
                os.remove(f)
                if os.path.exists(f + '.antes'):
                    os.replace(f + '.antes', f)

def externo(f):
    return {'shaders': '1', 'shader0': f, 'filter_linear0': 'false'} if f.endswith('.glsl') else leer_preset(f)

def piezas(presets):
    # Los .glsl que usa cada .glslp. Se recuerda para no volver a leer cientos de archivos en cada visita.
    f = os.path.join(AQUI, 'piezas.json')
    try:
        antes = json.load(open(f))
    except (OSError, ValueError):
        antes = {}
    ya = {}
    for p in presets:
        try:
            e = os.stat(p)
            m = [int(e.st_mtime), e.st_size]
            if p in antes and antes[p][0] == m:
                ya[p] = antes[p]
                continue
            t = open(p, errors='replace').read()
            base = os.path.dirname(p)
            ya[p] = [m, [os.path.normpath(os.path.join(base, x.replace('\\', '/'))) for x in re.findall(r'^\s*shader\d+\s*=\s*"?([^"\r\n]+?)"?\s*$', t, re.M)]]
        except OSError:
            pass
    if ya != antes:
        try:
            with open(f + '.tmp', 'w') as x:
                json.dump(ya, x)
            os.replace(f + '.tmp', f)
        except OSError:
            pass
    return {os.path.realpath(x) for v in ya.values() for x in v[1]}

def buscar():
    # Todos los filtros instalados, por carpeta. Se revisa cada vez, asi aparecen los que se agreguen.
    # Devuelve (filtros, cuantos hay en formatos que no sirven aqui)
    dirs = [(os.path.join(AQUI, 'extra'), 'extra')]
    for b in ras():
        dirs += [(ruta(cfg(b, 'video_shader_dir') or os.path.join(b, 'shaders')), ''), (os.path.join(b, 'shaders'), '')]
    dirs.append(('/usr/share/libretro/shaders', ''))
    vis, r, sueltos, otros, hechas = set(), {}, [], set(), set()
    for d, g in dirs:
        d = os.path.realpath(d)
        if d in hechas:
            continue
        hechas.add(d)
        for p, sub, fs in os.walk(d):
            sub.sort()
            rel = os.path.relpath(p, d).replace('\\', '/')
            for f in sorted(fs, key=str.lower):
                e = f.lower().rsplit('.', 1)[-1]
                if e not in ('glslp', 'glsl', 'slangp', 'cgp') or f.startswith(('filtros_r36s', 'pantalla_gb_r36s', 'retroarch.')):
                    continue
                k = re.sub(r'^shaders_glsl/', '', os.path.join('' if rel == '.' else rel, f))
                if e in ('slangp', 'cgp'):
                    otros.add(k)
                elif k not in vis:
                    vis.add(k)
                    if e == 'glsl':
                        sueltos.append((k, os.path.join(p, f), g))
                        continue
                    c = k.split('/')[0] if '/' in k else (g and '@extra' or '/')
                    r.setdefault(c, []).append((k.split('/', 1)[-1], os.path.join(p, f)))
    if sueltos:   # un .glsl que ningun .glslp usa es un filtro por si solo; los demas son piezas
        usa = piezas([x for v in r.values() for _, x in v])
        for k, x, g in sueltos:
            # lo que esta en una subcarpeta shaders/ de una coleccion son piezas, aunque nadie las use
            if os.path.realpath(x) not in usa and not (k.split('/')[0] in r and re.search(r'/(shaders|resources)/', k)):
                r.setdefault('@extra' if g else '@sueltos', []).append((k, x))
    return r, len(otros)

def nombre(f):
    # El filtro que hay dentro de un preset que guardo RetroArch
    t = open(f, errors='replace').read()
    m = re.search(r'^\s*#reference\s+"?([^"\r\n]+)', t, re.M) or re.search(r'^\s*shader0\s*=\s*"?([^"\r\n]+)', t, re.M)
    return os.path.splitext(os.path.basename(m.group(1).strip().replace('\\', '/')))[0] if m else None

def previo(s):
    # El filtro que ya usaba esta consola, puesto desde RetroArch: (nombre, archivo). Mismo orden de prioridad que RetroArch.
    for b in ras():
        if cfg(b, 'video_shader_enable', 'true') != 'true':
            continue
        d = ruta(cfg(b, 'rgui_config_directory') or os.path.join(b, 'config'))
        ns = nucleos(s, b)
        for f in [os.path.join(d, n, c + '.glslp') for n in ns for c in s[2]] + [os.path.join(d, n, n + '.glslp') for n in ns] + [os.path.join(d, 'global.glslp')]:
            try:
                if os.path.isfile(f) and not nuestro(f) and nombre(f):
                    return nombre(f), f
            except OSError:
                pass
    return None

def por_juego(s):
    # Cuantos juegos tienen su propio filtro: RetroArch les da prioridad sobre el de la consola
    js, n = set(), set()
    for r in ROMS:
        for c in s[2]:
            try:
                js |= {os.path.splitext(f)[0] for f in os.listdir(os.path.join(r, c))}
            except OSError:
                pass
    for b in ras():
        for d, _ in archivos(s, b):
            try:
                n |= {f[:-6] for f in os.listdir(d) if f.endswith('.glslp') and f[:-6] in js and f[:-6] not in s[2]}
            except OSError:
                pass
    return len(n)

def con_juegos(s):
    for r in ROMS:
        for c in s[2]:
            try:
                for f in os.scandir(os.path.join(r, c)):
                    if f.is_file() and not f.name.lower().endswith(('.xml', '.txt', '.old', '.tmp', '.srm', '.state', '.jpg', '.png', '.nv', '.sav', '.cfg')):
                        return True
            except OSError:
                pass
    return False

# ---------------------------------------------------------------- pantalla
class Superficie(C.Structure):
    _fields_ = [('flags', C.c_uint32), ('format', C.c_void_p), ('w', C.c_int), ('h', C.c_int), ('pitch', C.c_int), ('pixels', C.c_void_p)]

class Pantalla:
    def __init__(s):
        s.S = S = C.CDLL('libSDL2-2.0.so.0')
        for n in ('SDL_CreateWindow', 'SDL_GL_CreateContext', 'SDL_GL_GetProcAddress', 'SDL_JoystickOpen', 'SDL_ConvertSurfaceFormat'):
            getattr(S, n).restype = C.c_void_p
        S.SDL_GetError.restype = S.SDL_JoystickNameForIndex.restype = C.c_char_p
        S.SDL_GL_CreateContext.argtypes = S.SDL_GL_SwapWindow.argtypes = S.SDL_DestroyWindow.argtypes = [C.c_void_p]
        S.SDL_GL_GetProcAddress.argtypes = [C.c_char_p]
        if S.SDL_Init(0x20 | 0x200) != 0:
            raise RuntimeError('SDL: ' + S.SDL_GetError().decode())
        s.ctx = None
        for ver in (3, 2):   # OpenGL ES 3 si se puede; si no, 2
            for k, v in ((21, 4), (17, ver), (18, 0), (5, 1)):
                S.SDL_GL_SetAttribute(k, v)
            s.w = S.SDL_CreateWindow(b'Filtros', 0, 0, 640, 480, 2 | (0 if PRUEBA else 0x1001))
            s.ctx = S.SDL_GL_CreateContext(s.w) if s.w else None
            if s.ctx:
                break
            if s.w:
                S.SDL_DestroyWindow(s.w)
        if not s.ctx:
            raise RuntimeError('Pantalla: ' + S.SDL_GetError().decode())
        S.SDL_ShowCursor(0)
        an, al = C.c_int(), C.c_int()
        S.SDL_GL_GetDrawableSize(C.c_void_p(s.w), C.byref(an), C.byref(al))
        s.an, s.al = an.value or 640, al.value or 480
        s.fn = {}
        s.ui = s.programa('attribute vec4 a; attribute vec4 c; varying vec2 t; varying vec4 k; void main(){ gl_Position=vec4(a.x/320.0-1.0,1.0-a.y/240.0,0.0,1.0); t=a.zw; k=c; }',
                          'precision mediump float; varying vec2 t; varying vec4 k; uniform sampler2D T; void main(){ gl_FragColor=vec4(k.rgb,k.a*(t.x<0.0?1.0:texture2D(T,t).a)); }', ('a', 'c'))
        s.ui_img = s.programa('attribute vec4 a; attribute vec4 c; varying vec2 t; void main(){ gl_Position=vec4(a.x/320.0-1.0,1.0-a.y/240.0,0.0,1.0+c.a*0.0); t=a.zw; }',
                              'precision mediump float; varying vec2 t; uniform sampler2D T; void main(){ gl_FragColor=vec4(texture2D(T,t).rgb,1.0); }', ('a', 'c'))
        s.ui_ico = s.programa('attribute vec4 a; attribute vec4 c; varying vec2 t; varying float k; void main(){ gl_Position=vec4(a.x/320.0-1.0,1.0-a.y/240.0,0.0,1.0); t=a.zw; k=c.a; }',
                              'precision mediump float; varying vec2 t; varying float k; uniform sampler2D T; void main(){ gl_FragColor=texture2D(T,t)*k; }', ('a', 'c'))
        s.fuente = json.load(open(os.path.join(AQUI, 'fuente.json')))
        s.latina, s.t_ico = dict(s.fuente), None
        s.tf = s.textura(open(os.path.join(AQUI, 'fuente.bin'), 'rb').read(), 512, s.fuente['alto'], 0x1906, 0x2601)
        s.zip, s.tex = zipfile.ZipFile(os.path.join(AQUI, 'escenas.zip')), {}
    def idioma(s, i):   # suma las letras de ese idioma (chino y japones)
        for k in ('t', 'g', 'p'):
            s.fuente[k] = dict(s.latina[k], **s.latina.get(k + '_' + i, {}))
    def icono(s, k, x, y, w, al, op=1):
        if not s.t_ico:
            s.t_ico = s.textura(zlib.decompress(open(os.path.join(AQUI, 'iconos.bin'), 'rb').read()), 640, 98 * ((len(ICONOS) + 3) // 4), 0x1908, 0x2601)
        n, f = ICONOS.index(k), (len(ICONOS) + 3) // 4
        u, v, m, q = n % 4 / 4.0, n // 4 / float(f), .5 / 640, .5 / (98 * f)
        s.caja(x, y, w, al, (1, 1, 1, op), (u + m, v + q, u + .25 - m, v + 1.0 / f - q))
    def gl(s, n, *a):
        f = s.fn.get(n)
        if f is None:
            d = s.S.SDL_GL_GetProcAddress(n.encode())
            if not d:
                raise RuntimeError('Falta ' + n)
            f = s.fn[n] = C.CFUNCTYPE(C.c_int)(d)
            f.argtypes = None
        return f(*a)
    def programa(s, v, f, at=()):
        p = s.gl('glCreateProgram')
        for tipo, src in ((0x8B31, v), (0x8B30, f)):
            o = s.gl('glCreateShader', tipo)
            b = C.c_char_p(src.encode('ascii', 'replace'))
            s.gl('glShaderSource', o, 1, C.byref(b), None)
            s.gl('glCompileShader', o)
            ok = C.c_int()
            s.gl('glGetShaderiv', o, 0x8B81, C.byref(ok))
            if not ok.value:
                m = C.create_string_buffer(2000)
                s.gl('glGetShaderInfoLog', o, 2000, None, m)
                s.gl('glDeleteProgram', p)
                raise NoSePuede('GLSL: ' + m.value.decode(errors='replace')[:300])
            s.gl('glAttachShader', p, o)
            s.gl('glDeleteShader', o)
        for i, n in enumerate(at):
            s.gl('glBindAttribLocation', p, i, n.encode())
        s.gl('glLinkProgram', p)
        ok = C.c_int()
        s.gl('glGetProgramiv', p, 0x8B82, C.byref(ok))
        if not ok.value:
            s.gl('glDeleteProgram', p)
            raise NoSePuede('GLSL: no enlaza')
        return p
    def textura(s, d, w, al, fmt, filtro, wrap=''):
        t = C.c_uint()
        s.gl('glGenTextures', 1, C.byref(t))
        s.gl('glBindTexture', 0xDE1, t)
        s.gl('glPixelStorei', 0xCF5, 1)
        s.gl('glTexImage2D', 0xDE1, 0, fmt, w, al, 0, fmt, 0x1401, d)
        q = {'repeat': 0x2901, 'mirrored_repeat': 0x8370}.get(wrap, 0x812F)
        for k, v in ((0x2801, filtro), (0x2800, filtro), (0x2802, q), (0x2803, q)):
            s.gl('glTexParameteri', 0xDE1, k, v)
        return t
    def imagen(s, f):
        if not os.path.isfile(f):
            raise NoSePuede('falta ' + os.path.basename(f))
        try:
            I = C.CDLL('libSDL2_image-2.0.so.0')
        except OSError:
            return png(f)
        I.IMG_Load.restype = C.c_void_p
        p = I.IMG_Load(f.encode())
        if not p:
            raise NoSePuede('imagen')
        q = s.S.SDL_ConvertSurfaceFormat(C.c_void_p(p), C.c_uint32(0x16762004), 0)
        s.S.SDL_FreeSurface(C.c_void_p(p))
        if not q:
            raise NoSePuede('imagen')
        x = C.cast(q, C.POINTER(Superficie)).contents
        d = b''.join(C.string_at(x.pixels + y * x.pitch, x.w * 4) for y in range(x.h))
        r = (x.w, x.h, d)
        s.S.SDL_FreeSurface(C.c_void_p(q))
        return r
    def escena(s, sis, n):
        k = '%s_%d' % (sis[0], n)
        if k not in s.tex:
            s.tex[k] = s.textura(s.zip.read(k), medida(sis, n)[0], medida(sis, n)[1], 0x1907, 0x2601)
        return s.tex[k]
    def dibujar(s, datos, comp, modo):
        paso = comp * 2
        arr = (C.c_float * len(datos))(*datos)
        b = C.addressof(arr)
        for i in (0, 1):
            s.gl('glEnableVertexAttribArray', i)
            s.gl('glVertexAttribPointer', i, comp, 0x1406, 0, paso * 4, C.c_void_p(b + i * comp * 4))
        s.gl('glDrawArrays', modo, 0, len(datos) // paso)
        for i in (0, 1):
            s.gl('glDisableVertexAttribArray', i)
    def caja(s, x, y, w, al, c, uv=(-1, -1, -1, -1)):
        u0, v0, u1, v1 = uv
        for px, py, u, v in ((x, y, u0, v0), (x + w, y, u1, v0), (x, y + al, u0, v1), (x + w, y, u1, v0), (x + w, y + al, u1, v1), (x, y + al, u0, v1)):
            s.lote += [px, py, u, v] + list(c)
    def redonda(s, x, y, w, al, r, c):
        s.caja(x + r, y, w - 2 * r, al, c)
        s.caja(x, y + r, r, al - 2 * r, c)
        s.caja(x + w - r, y + r, r, al - 2 * r, c)
        d, H = s.fuente['disco'], float(s.fuente['alto'])
        u, v, t = d[0] / 512.0, d[1] / H, d[2]
        mu, mv = t / 2 / 512.0, t / 2 / H
        for i, (px, py) in enumerate(((x, y), (x + w - r, y), (x, y + al - r), (x + w - r, y + al - r))):
            a, b = u + mu * (i % 2), v + mv * (i // 2)
            s.caja(px, py, r, r, c, (a, b, a + mu, b + mv))
    def ancho(s, t, tam):
        g = s.fuente[tam]
        return sum(g.get(ch, g['?'])[4] for ch in t)
    def cabe(s, t, tam, w):
        while s.ancho(t, tam) > w and len(t) > 4:
            t = t[:-4] + '...'
        return t
    def teclas(s, y, t, c, w=596):   # la linea de abajo: junta los espacios si no cabe
        n = 4
        while s.ancho(t, 'p') > w and n > 2:
            n -= 1
            t = re.sub('  +', ' ' * n, t)
        s.texto(320, y, s.cabe(t, 'p', w), 'p', c, 'c')
    def texto(s, x, y, t, tam, c, al='i'):
        g, H = s.fuente[tam], float(s.fuente['alto'])
        x -= {'i': 0, 'c': s.ancho(t, tam) / 2.0, 'd': s.ancho(t, tam)}[al]
        for ch in t:
            u, v, w, a, av = g.get(ch, g['?'])
            if w:
                s.caja(round(x), y, w, a, c, (u / 512.0, v / H, (u + w) / 512.0, (v + a) / H))
            x += av
    def volcar(s, tex=None, prog=None):
        s.gl('glViewport', 0, 0, s.an, s.al)
        s.gl('glEnable', 0xBE2)
        s.gl('glBlendFunc', 1 if prog == s.ui_ico else 0x302, 0x303)
        s.gl('glUseProgram', prog or s.ui)
        s.gl('glActiveTexture', 0x84C0)
        s.gl('glUniform1i', s.gl('glGetUniformLocation', prog or s.ui, b'T'), 0)
        s.gl('glBindTexture', 0xDE1, tex or s.tf)
        s.dibujar(s.lote, 4, 4)

def mandos(S):
    m = {}
    for i in range(S.SDL_NumJoysticks()):
        S.SDL_JoystickOpen(i)
        nom = (S.SDL_JoystickNameForIndex(i) or b'').decode(errors='replace')
        for f in (CASA + '/.emulationstation/es_input.cfg', '/etc/emulationstation/es_input.cfg'):
            try:
                for c in ET.parse(f).getroot().iter('inputConfig'):
                    if c.get('deviceName') == nom:
                        for e in c.iter('input'):
                            m.setdefault((e.get('type'), int(e.get('id')), int(e.get('value')) if e.get('type') != 'button' else 1), e.get('name'))
            except (OSError, ET.ParseError, ValueError, TypeError):
                pass
    return m or {('button', i, 1): n for i, n in enumerate(('b', 'a', 'x', 'y', 'leftshoulder', 'rightshoulder', 'lefttrigger', 'righttrigger', 'up', 'down', 'left', 'right', 'select', 'start'))}

TECLAS = {82: 'up', 81: 'down', 80: 'left', 79: 'right', 40: 'a', 41: 'b', 22: 'start', 27: 'x', 28: 'y', 76: 'select', 20: 'l1', 26: 'r1'}
NOM = {'leftanalogup': 'up', 'leftanalogdown': 'down', 'leftanalogleft': 'left', 'leftanalogright': 'right', 'leftshoulder': 'l1', 'rightshoulder': 'r1', 'pageup': 'l1', 'pagedown': 'r1', 'lefttrigger': 'l1', 'righttrigger': 'r1'}

class App:
    def inicio(s, avance):
        # Pantalla de inicio: sale antes de cargar lo pesado
        P = s.P
        if avance == 0:
            s.t_ini = P.textura(zlib.decompress(open(os.path.join(AQUI, 'inicio.bin'), 'rb').read()), 640, 480, 0x1907, 0x2601)
        P.gl('glBindFramebuffer', 0x8D40, 0)
        P.gl('glViewport', 0, 0, P.an, P.al)
        P.lote = []
        P.caja(0, 0, 640, 480, (1, 1, 1, 1), (0, 0, 1, 1))
        P.volcar(s.t_ini, P.ui_img)
        P.lote = []
        P.redonda(230, 368, 180, 6, 3, (1, 1, 1, .2))
        if avance:
            P.redonda(230, 368, 180 * avance, 6, 3, (1, 1, 1, .95))
        P.texto(320, 444, VERSION, 'p', (1, 1, 1, .55), 'c')
        P.volcar()
        if PRUEBA and avance == .6 and 'PRUEBA_INICIO' in os.environ:
            buf = C.create_string_buffer(P.an * P.al * 4)
            P.gl('glReadPixels', 0, 0, P.an, P.al, 0x1908, 0x1401, buf)
            open(os.environ['PRUEBA_INICIO'], 'wb').write(buf.raw)
        P.S.SDL_GL_SwapWindow(P.w)
        if avance == 1:
            P.gl('glDeleteTextures', 1, C.byref(s.t_ini))
    def __init__(s):
        s.P = Pantalla()
        s.inicio(0)
        s.reloj = [time.time() - INICIO]
        s.hay = [x for x in SISTEMAS if con_juegos(x)] or SISTEMAS[:7]
        s.inicio(.35)
        s.leer()
        s.sis = SISTEMAS if s.todas else s.hay
        s.E = estilo()
        s.i = next((k for k, x in enumerate(s.sis) if x[0] == s.ultimo), 0)
        s.fila, s.esc, s.panel, s.aviso, s.lista = 0, 0, True, '', None
        s.vista, s.pos, s.cf, s.idi, s.seguro, s.sale = 'inicio', s.i, 0, None, 0, False
        s.antes, s.cuando, s.sube = s.pos, 0, s.fila_arriba()   # para el movimiento
        s.f = s.clave = None
        s.error = s.ms = None
        s.espera = 0
        s.malos = set()
        s.testigo = os.path.join(AQUI, 'probando.txt')
        if os.path.exists(s.testigo):   # la vez pasada un filtro dejo trabada la app
            s.malos.add(open(s.testigo).read())
            os.remove(s.testigo)
        s.corrige = False
        for b in ras():
            try:
                s.corrige |= bool(re.search(r'gambatte_gbc_color_correction\s*=\s*"(GBC only|always)"', open(os.path.join(b, 'retroarch-core-options.cfg'), errors='replace').read()))
            except OSError:
                pass
        s.inicio(.6)
        s.P.idioma(s.id)
        s.inicio(1)
        print('segundos: logo %.1f, listo %.1f' % (s.reloj[0], time.time() - INICIO))
    # --- ajustes
    def leer(s):
        d = {}
        try:
            d = json.load(open(AJUSTES))
        except (OSError, ValueError):
            pass
        le = (opciones_es().get('Language') or 'es')[:2]
        s.id = d.get('idioma') if d.get('idioma') in [x[0] for x in IDIOMAS] else (le if le in [x[0] for x in IDIOMAS] else 'es')
        s.todas = bool(d.get('todas'))
        s.ultimo, s.vistos = d.get('ultimo', 'gb'), d.get('vistos') if d.get('v', 0) > 2 else None
        s.g = {x[0]: d['s'][x[0]] for x in SISTEMAS if valido(x, (d.get('s') or {}).get(x[0]))}
        viejo = os.path.join(os.path.dirname(AQUI), 'pantalla_gb', 'ajustes.json')
        if 's' not in d and os.path.exists(viejo):   # viene de "Pantalla Game Boy"
            try:
                a = json.load(open(viejo)) + ['']
                if valido(SISTEMAS[0], a):
                    s.g['gb'] = a
            except (OSError, ValueError, TypeError):
                pass
        if s.g and d.get('v', 0) < 2:   # lo guardado antes salia corrido a un lado
            for x in SISTEMAS:
                if x[0] in s.g:
                    try:
                        guardar(x, s.g[x[0]])
                    except (OSError, ValueError):
                        pass
        s.a = {x[0]: list(s.g.get(x[0]) or base(x)) for x in SISTEMAS}
        s.mirados, s.previos, s.dejado = {}, {}, set()
    def antes_de(s, S):   # el filtro que ya tenia una consola
        if S[0] not in s.previos:
            s.previos[S[0]] = previo(S)
        return s.previos[S[0]]
    def info(s):   # (filtro que ya tenia, juegos con filtro propio)
        k = s.S[0]
        if k not in s.mirados:
            s.mirados[k] = (s.antes_de(s.S), por_juego(s.S))
        return s.mirados[k]
    @property
    def ya(s):   # se esta mostrando el filtro que ya tenia, sin tocarlo
        return None if s.S[0] in s.g or s.S[0] in s.dejado else s.info()[0]
    def anotar(s):
        with open(AJUSTES + '.tmp', 'w') as f:
            json.dump({'v': 3, 'todas': s.todas, 'idioma': s.id, 'ultimo': s.S[0], 's': s.g, 'vistos': s.vistos}, f)
        os.replace(AJUSTES + '.tmp', AJUSTES)
        os.sync()
    @property
    def S(s): return s.sis[s.i]
    @property
    def A(s): return s.a[s.S[0]]
    def t(s, k): return T[k][[x[0] for x in IDIOMAS].index(s.id)]
    # --- filtro que se esta viendo
    def cargar(s):
        a = s.A
        ext = s.lista['ver'] if s.lista and s.lista.get('ver') else a[5] or (s.ya and s.ya[1]) or ''
        k = ext or (s.S[0],) + tuple(a[:4])
        t = tamanos(s.S, s.esc)[a[4]][2]
        k = (k, t, s.S[0], vertical(s.S, s.esc))
        if k == s.clave:
            return
        s.clave = k
        if s.f:
            s.f.soltar()
        s.f = s.error = s.ms = None
        if ext in s.malos:
            s.error = s.t('traba')
            return
        try:
            if ext:
                if not os.path.isfile(ext):
                    s.error = s.t('falta')
                    return
                with open(s.testigo, 'w') as f:
                    f.write(ext)
                    f.flush(); os.fsync(f.fileno())
            s.f = Filtro(s.P, externo(ext)) if ext else Filtro(s.P, texto=filtro(s.S, a))
            s.f.giro = vertical(s.S, s.esc)
            s.ms = s.f.medir(*s.donde())
        except (NoSePuede, OSError, ValueError, KeyError, ZeroDivisionError) as e:
            if os.environ.get('PRUEBA_DETALLE'):
                print('ERR', ext, str(e)[:160].replace('\n', ' '))
            s.f, s.error = None, s.t('falta' if str(e).startswith('falta ') or isinstance(e, OSError) else 'error')
        if ext and os.path.exists(s.testigo):
            os.remove(s.testigo)
    def donde(s):
        x, y, w, al = tamanos(s.S, s.esc)[s.A[4]][2]
        ex, ey = s.P.an / 640.0, s.P.al / 480.0
        return (s.P.escena(s.S, s.esc),) + medida(s.S, s.esc) + (int(x * ex), int(s.P.al - (y + al) * ey), int(w * ex), int(al * ey))
    # --- dibujo
    def filas(s):
        a, S = s.A, s.S
        if s.ya:
            return [('filtro', s.ya[0])]
        r = [('filtro', s.t('propio') if not a[5] else os.path.splitext(os.path.basename(a[5]))[0])]
        if not a[5]:
            r += [('color', s.t('%s%d' % (('p', a[0]) if S[5] == 'gb' and a[0] else ('c', S[6][0][a[0]])))), ('efecto', s.t('e%d' % S[6][1][a[1]])), ('fuerza', s.t('f%d' % a[2])),
                  ('sombra' if S[5] == 'gb' else 'suave', s.t('si' if a[3] else 'no'))]
        n, k, t = tamanos(S)[a[4]]
        return r + [('tam', s.t(n) + (' (%dx)' % k if k else ''))]
    def estado(s):
        if s.error:
            return s.t('nopre') % s.error, s.E['ojo']
        if s.f and s.ms is not None:
            n = len(s.f.pases)
            t = s.t('ms') % ('%.1f' % s.ms) + (' (%s)' % (s.t('pases') % n if n > 1 else s.t('pase')) if s.A[5] or s.ya or (s.lista and s.lista.get('ver')) else '')
            return (t + ' - ' + s.t('lento'), s.E['ojo']) if s.ms > 9 else (t, s.E['suave'])
        return s.t('cargando'), s.E['suave']
    def pintar(s):
        P, E, F = s.P, s.E, C.c_float
        if s.vista != 'editar':
            return s.p_centro() if s.vista == 'inicio' else s.p_config()
        P.gl('glBindFramebuffer', 0x8D40, 0)
        P.gl('glViewport', 0, 0, P.an, P.al)
        P.gl('glClearColor', F(0), F(0), F(0), F(1)); P.gl('glClear', 0x4000)
        if s.f:
            s.f.dibujar(*(s.donde() + (1,)))
        if not s.panel:
            return
        P.lote = []
        P.redonda(14, 8, 612, 36, 14, E['fondo'])
        w = P.ancho(s.S[1], 'g')
        P.texto(320 + 24, 13, s.S[1], 'g', E['texto'], 'c')
        if len(s.sis) > 1 and not s.lista:
            P.texto(30, 16, '< L1', 'p', E['suave']); P.texto(610, 16, 'R1 >', 'p', E['suave'], 'd')
        (s.p_lista if s.lista else s.p_ajustes)()
        P.volcar()
        P.lote = []
        P.icono(s.S[0], 320 - w / 2.0 - 24, 13, 42, 26)
        P.volcar(P.t_ico, P.ui_ico)
    # --- menu principal
    COL, AN, AL, X0, Y0, PX, PY = 4, 134, 82, 31, 64, 148, 118
    def fila_arriba(s):   # primera fila que se ve (caben 3)
        n = (len(s.sis) + s.COL) // s.COL   # con Configuracion
        f = s.pos // s.COL
        v = getattr(s, 'arriba', 0)
        s.arriba = max(0, min(n - 3, f if f < v else f - 2 if f > v + 2 else v))
        return s.arriba
    def pendientes(s):
        return [x for x in SISTEMAS if s.a[x[0]] != (s.g.get(x[0]) or base(x))]
    def resumen(s, S):   # que filtro tiene esa consola, y si esta guardado
        a, g = s.a[S[0]], s.g.get(S[0])
        if a != (g or base(S)):
            return s.t('pend'), 'ojo'
        if g and g[5]:
            return os.path.splitext(os.path.basename(g[5]))[0], 'bien'
        if g:
            c = s.t('p%d' % g[0]) if S[5] == 'gb' and g[0] else s.t('c%d' % S[6][0][g[0]])
            return c + (' + ' + s.t('e%d' % S[6][1][g[1]]) if g[1] else ''), 'bien'
        p = s.antes_de(S)
        return (p[0], 'bien') if p else (s.t('sinf'), 'suave')
    def fondo(s):
        P, F, c = s.P, C.c_float, s.E['fondo']
        P.gl('glBindFramebuffer', 0x8D40, 0); P.gl('glViewport', 0, 0, P.an, P.al)
        P.gl('glClearColor', F(c[0]), F(c[1]), F(c[2]), F(1)); P.gl('glClear', 0x4000)
        P.lote = []
    def p_centro(s):
        P, E, n = s.P, s.E, len(s.sis) + 1
        q = min(1, (time.time() - s.cuando) / .14)
        q = 1 if PRUEBA else q * (2 - q)   # sale rapido y frena
        s.mueve = q < 1
        s.sube = s.arriba if q == 1 else s.sube + (s.arriba - s.sube) * q
        s.fondo()
        lugar = []
        for i in range(n):
            z = 1 + .09 * (q if i == s.pos else 1 - q if i == s.antes else 0)
            y = s.Y0 + (i // s.COL - s.sube) * s.PY
            if -s.PY < y < 440:
                lugar.append((i == s.pos, i, s.X0 + i % s.COL * s.PX - s.AN * (z - 1) / 2, y - s.AL * (z - 1) / 2, s.AN * z, s.AL * z))
        lugar.sort()
        for act, i, x, y, w, al in lugar:
            if act:
                P.redonda(x - 5, y - 5, w + 10, al + 10, 21, E['texto'][:3] + (q,)); P.redonda(x - 2, y - 2, w + 4, al + 4, 18, E['fondo'][:3] + (1,))
        P.volcar()
        P.lote = []
        for act, i, x, y, w, al in lugar:
            P.icono(ICONOS[-1] if i == n - 1 else s.sis[i][0], x, y, w, al)
        P.volcar(P.t_ico, P.ui_ico)
        P.lote = []
        for act, i, x, y, w, al in lugar:
            S = s.sis[i] if i < n - 1 else None
            P.texto(x + w / 2, y + al + (7 if act else 3), P.cabe(S[1] if S else s.t('config'), 'p', 144), 'p', E['texto'] if act else E['suave'], 'c')
            if S and S[0] in s.g:
                P.redonda(x + w - 13, y - 3, 16, 16, 8, E['fondo'][:3] + (1,)); P.redonda(x + w - 11, y - 1, 12, 12, 6, E['bien'])
        for y, al in ((0, 52), (422, 58)):   # tapa lo que se asoma al bajar
            P.caja(0, y, 640, al, E['fondo'][:3] + (1,))
        P.texto(31, 12, s.t('centro'), 't', E['texto'])
        P.texto(609, 22, '%d / %d' % (s.pos + 1, n), 'p', E['suave'], 'd')
        if s.aviso:
            t, c = s.aviso, E['ojo']
        elif s.pos == n - 1:
            t, c = s.t('configd'), E['suave']
        else:
            t, c = s.resumen(s.sis[s.pos])
            t, c = s.sis[s.pos][1] + ':  ' + t, E[c]
        P.texto(320, 426, P.cabe(t, 'p', 590), 'p', c, 'c')
        P.teclas(450, s.t('pieini'), E['suave'])
        P.volcar()
    def b_centro(s, b):
        n, C_, p = len(s.sis) + 1, s.COL, s.pos
        if b != 'b':
            s.sale, s.aviso = False, ''
        if b in ('left', 'right'):
            p = (p + (1 if b == 'right' else -1)) % n
        elif b in ('l1', 'r1'):
            p = max(0, min(n - 1, p + (12 if b == 'r1' else -12)))
        elif b == 'up':
            p = p - C_ if p >= C_ else p
        elif b == 'down':
            p = min(p + C_, n - 1) if p // C_ < (n - 1) // C_ else p
        elif b == 'start' or (b == 'a' and p == n - 1):
            s.vista, s.cf, s.idi, s.seguro = 'config', 0, None, 0
        elif b == 'a':
            s.i, s.fila, s.vista, s.lista, s.panel = p, 0, 'editar', None, True
        elif b == 'b':
            if s.pendientes() and not s.sale:
                s.sale, s.aviso = True, s.t('salir')
                return True
            return False
        if p != s.pos:
            s.antes, s.pos, s.cuando = s.pos, p, time.time()
            s.fila_arriba()
        return True
    # --- configuracion
    def p_config(s):
        P, E = s.P, s.E
        s.fondo()
        P.texto(31, 12, s.t('config') if s.idi is None else s.t('idioma'), 't', E['texto'])
        if s.idi is None:
            fs = [(s.t('idioma'), dict(IDIOMAS)[s.id]), (s.t('cons'), s.t('cons1' if s.todas else 'cons0')),
                  (s.t('borrar'), {0: str(len(s.g)), 1: s.t('seguro'), 2: s.t('hecho')}[s.seguro]), (s.t('version'), VERSION)]
            sel = s.cf
        else:
            fs, sel = [(n, '*' if k == s.id else '') for k, n in IDIOMAS], s.idi
        al = 46
        P.redonda(31, 66, 578, al * len(fs) + 12, 20, E['texto'][:3] + (.07,))
        for i, (n, v) in enumerate(fs):
            y, act = 72 + i * al, i == sel
            if act:
                P.redonda(37, y, 566, al, 15, E['barra'])
            elif i and i - 1 != sel:
                P.caja(57, y, 526, 1, E['texto'][:3] + (.10,))
            c = E['elegido'] if act else E['texto']
            P.texto(57, y + 11, P.cabe(n, 'g', 330), 'g', c)
            if v == '*':
                P.redonda(564, y + 16, 14, 14, 7, c)
            else:
                fl = '  >' if s.idi is None and i == 0 else ''
                P.texto(583, y + 11, P.cabe(v, 'g', 240) + fl, 'g', c if act else E['suave'], 'd')
        P.teclas(450, s.t('piecfg' if s.idi is None else 'pieidi'), E['suave'])
        P.volcar()
    def b_config(s, b):
        if s.idi is not None:
            if b in ('up', 'down'):
                s.idi = (s.idi + (1 if b == 'down' else -1)) % len(IDIOMAS)
            elif b in ('a', 'start', 'right'):
                s.id, s.idi = IDIOMAS[s.idi][0], None
                s.P.idioma(s.id)
                s.clave = None   # los avisos de la vista previa cambian de idioma
                s.anotar()
            elif b in ('b', 'left'):
                s.idi = None
            return True
        if b in ('up', 'down'):
            s.cf, s.seguro = (s.cf + (1 if b == 'down' else -1)) % 4, 0
        elif b in ('a', 'left', 'right') and s.cf == 1:
            k = s.S[0]
            s.todas = not s.todas
            s.sis = SISTEMAS if s.todas else s.hay
            s.i = next((n for n, x in enumerate(s.sis) if x[0] == k), 0)
            s.anotar()
        elif b in ('a', 'right') and s.cf == 0:
            s.idi = [x[0] for x in IDIOMAS].index(s.id)
        elif b == 'a' and s.cf == 2:
            if s.seguro == 1:
                for x in SISTEMAS:
                    quitar(x)
                    s.a[x[0]] = base(x)
                s.g, s.mirados, s.previos, s.dejado, s.clave, s.seguro = {}, {}, {}, set(), None, 2
                s.anotar()
            else:
                s.seguro = 1
        elif b in ('b', 'start'):
            s.vista, s.pos, s.antes = 'inicio', len(s.sis), len(s.sis)
            s.fila_arriba()
        return True
    def p_ajustes(s):
        P, E, a, fs = s.P, s.E, s.A, s.filas()
        y0 = 470 - len(fs) * 27 - 50
        P.redonda(14, y0, 612, 470 - y0, 18, E['fondo'])
        for i, (n, v) in enumerate(fs):
            y = y0 + 7 + i * 27
            act = i == s.fila
            if act:
                P.redonda(24, y, 592, 27, 10, E['barra'])
            c = E['elegido'] if act else E['texto']
            if n == 'fuerza' and a[1] == 0:
                c = c[:3] + (.4,)
            P.texto(40, y + 1, s.t(n), 'g', c)
            P.texto(415, y + 1, P.cabe(v, 'g', 320), 'g', c, 'c')
            if act:
                P.texto(232, y + 1, '<', 'g', c); P.texto(588, y + 1, '>', 'g', c)
            if n == 'color' and s.S[5] == 'gb' and PALETAS[a[0]]:
                P.caja(128, y + 4, 84, 19, c[:3] + (.55,))
                for j, t in enumerate(PALETAS[a[0]]):
                    P.caja(130 + j * 20, y + 6, 20, 15, tuple(t) + (1,))
        g = s.g.get(s.S[0])
        ok = s.aviso or g == a
        av = s.aviso or (s.t('guardado') if g == a else s.t('nada') if not g and a == base(s.S) else s.t('sin'))
        if not s.aviso and s.S[0] == 'gbc' and s.corrige and not a[5] and s.S[6][0][a[0]] in (2, 4):
            av, ok = s.t('corrige'), False
        if not s.aviso and s.ya:
            av, ok = s.t('previo'), True
        elif g == a and s.info()[1]:
            av = s.t('guardado') + '. ' + s.t('porjuego') % s.info()[1]
        P.texto(34, 427, P.cabe(av, 'p', 330), 'p', E['bien'] if ok else E['ojo'])
        t, c = s.estado()
        P.texto(606, 427, P.cabe(t, 'p', 570 - P.ancho(P.cabe(av, 'p', 330), 'p')), 'p', c, 'd')
        P.teclas(447, s.t('pie'), E['suave'], 590)
    def p_lista(s):
        P, E, L = s.P, s.E, s.lista
        P.redonda(14, 224, 612, 246, 18, E['fondo'])
        P.texto(34, 230, P.cabe(L['titulo'], 'p', 480), 'p', E['suave'])
        P.texto(606, 230, VERSION, 'p', E['suave'], 'd')
        n = len(L['items'])
        ini = max(0, min(L['pos'] - 3, n - 7))
        for j, it in enumerate(L['items'][ini:ini + 7]):
            y, act = 250 + j * 25, ini + j == L['pos']
            if act:
                P.redonda(24, y, 580, 25, 9, E['barra'])
            c = E['elegido'] if act else E['texto']
            P.texto(38, y, P.cabe(it[0], 'g', 400), 'g', c)
            P.texto(594, y + 3, it[2], 'p', c, 'd')
        if n > 7:
            P.redonda(610, 252, 6, 170, 3, E['suave'][:3] + (.25,))
            t = max(18, 170 * 7 // n)
            P.redonda(610, 252 + int((170 - t) * L['pos'] / (n - 1.0)), 6, t, 3, E['barra'])
        if L.get('ver'):
            t, c = s.estado()
            P.texto(34, 427, P.cabe(t, 'p', 570), 'p', c)
        elif s.otros:
            P.texto(34, 427, P.cabe(s.t('otros') % s.otros, 'p', 570), 'p', E['suave'])
        P.teclas(447, s.t('pielista'), E['suave'], 590)
    # --- lista de filtros
    def abrir(s, cat=None):
        if cat is None:
            s.todo, s.otros = buscar()
            rutas = sorted({r for v in s.todo.values() for _, r in v})
            if s.vistos is None:
                s.vistos = rutas
            s.nuevos = set(rutas) - set(s.vistos)
            s.vistos = rutas
            s.anotar()
            it = [(s.t('propio'), '', '')]
            if s.nuevos:
                it.append((s.t('nuevos'), '@nuevos', str(len(s.nuevos))))
            for c in sorted(s.todo, key=lambda c: (c != '@extra', c in ('/', '@sueltos'), c.lower())):
                it.append(({'@extra': s.t('extra'), '@sueltos': s.t('sueltos')}.get(c, c), c, str(len(s.todo[c]))))
            s.lista = {'nivel': 0, 'items': it, 'pos': next((k for k, x in enumerate(it) if x[1] == getattr(s, 'cat', None)), 0), 'titulo': s.t('hay') % len(rutas) if rutas else s.t('cero')}
        else:
            s.cat = cat
            fs = [(n, r) for v in s.todo.values() for n, r in v if r in s.nuevos] if cat == '@nuevos' else s.todo[cat]
            it = [(os.path.splitext(n)[0], r, s.t('nuevo') if r in s.nuevos else '') for n, r in fs]
            p = next((k for k, x in enumerate(it) if x[1] == s.A[5]), 0)
            s.lista = {'nivel': 1, 'items': it, 'pos': p, 'titulo': s.lista['items'][s.lista['pos']][0] + ' (%d)' % len(it), 'ver': it[p][1]}
    def boton(s, b):
        if s.vista != 'editar':
            return s.b_centro(b) if s.vista == 'inicio' else s.b_config(b)
        s.aviso = ''
        a = s.A
        if b == 'x':
            s.panel = not s.panel
            return True
        if b == 'y':
            s.esc = (s.esc + 1) % 3
            return True
        if s.lista:
            L = s.lista
            n = len(L['items'])
            if b in ('up', 'down', 'l1', 'r1'):
                d = {'up': -1, 'down': 1, 'l1': -7, 'r1': 7}[b]
                L['pos'] = (L['pos'] + d) % n if abs(d) == 1 else max(0, min(n - 1, L['pos'] + d))
                if L['nivel']:
                    L['ver'] = L['items'][L['pos']][1]
            elif b in ('b', 'left'):
                s.lista = None
                if L['nivel']:
                    s.abrir()
            elif b in ('a', 'start', 'right'):
                it = L['items'][L['pos']]
                if L['nivel']:
                    a[5], s.lista = it[1], None
                    s.dejado.add(s.S[0])
                elif it[1]:
                    s.abrir(it[1])
                else:
                    a[5], s.lista = '', None
                    s.dejado.add(s.S[0])
            s.fila = 0 if not s.lista else s.fila
            return True
        if b == 'b':
            s.vista, s.pos, s.antes = 'inicio', s.i, s.i
            s.fila_arriba()
            return True
        if b in ('l1', 'r1'):
            s.i = (s.i + (1 if b == 'r1' else -1)) % len(s.sis)
        elif b in ('up', 'down'):
            s.fila += 1 if b == 'down' else -1
        elif b == 'start' and s.ya:
            s.aviso = s.t('previo')
        elif b == 'start':
            try:
                guardar(s.S, a)
                s.g[s.S[0]] = list(a)
                s.aviso = s.t('okg')
            except (OSError, ValueError) as e:
                s.aviso = str(e)[:60]
            s.anotar()
        elif b == 'select':
            quitar(s.S)
            s.g.pop(s.S[0], None)
            s.a[s.S[0]] = base(s.S)
            s.anotar()
            s.mirados.pop(s.S[0], None)
            s.previos.pop(s.S[0], None)
            s.dejado.discard(s.S[0])
            s.aviso = s.t('vuelve') % s.ya[0] if s.ya else s.t('okq')
        elif b in ('left', 'right', 'a'):
            n, d = s.filas()[s.fila][0], -1 if b == 'left' else 1
            if n == 'filtro':
                s.abrir()
            else:
                j = {'color': 0, 'efecto': 1, 'fuerza': 2, 'sombra': 3, 'suave': 3, 'tam': 4}[n]
                m = (len(s.S[6][0]), len(s.S[6][1]), 3, 2, len(tamanos(s.S)))[j]
                a[j] = (a[j] + d) % m
        s.fila %= len(s.filas())
        return True
    def correr(s):
        P, S = s.P, s.P.S
        mapa, eje, ev = mandos(S), {}, (C.c_uint8 * 64)()
        guion = os.environ.get('PRUEBA_GUION', '').split()
        pint, sig = True, 0
        while True:
            if pint:
                ext = s.vista == 'editar' and (s.A[5] or s.ya or (s.lista and s.lista.get('ver')))
                if s.vista != 'editar':
                    sig = 0
                elif ext and not guion and not PRUEBA:   # no cargar cada filtro mientras se pasa rapido por la lista
                    sig = time.time() + .3
                else:
                    s.cargar()
                    sig = 0
                s.pintar()
                if guion and guion[0].startswith('foto:'):
                    buf = C.create_string_buffer(P.an * P.al * 4)
                    P.gl('glReadPixels', 0, 0, P.an, P.al, 0x1908, 0x1401, buf)
                    open(guion.pop(0)[5:], 'wb').write(buf.raw)
                S.SDL_GL_SwapWindow(P.w)
                pint = s.vista == 'inicio' and s.mueve
            b = None
            if guion:
                b = guion.pop(0)
            elif 'PRUEBA_GUION' in os.environ:
                return
            elif S.SDL_WaitEventTimeout(C.byref(ev), 1 if pint else 100 if sig else 1000):
                r = bytes(ev)
                t = int.from_bytes(r[:4], 'little')
                if t == 0x100:
                    return
                if t == 0x300:
                    b = TECLAS.get(int.from_bytes(r[16:20], 'little'))
                elif t == 0x603:
                    b = mapa.get(('button', r[12], 1))
                elif t == 0x602 and r[13]:
                    b = mapa.get(('hat', r[12], r[13]))
                elif t == 0x600:
                    v = int.from_bytes(r[16:18], 'little', signed=True)
                    d = 0 if abs(v) < 16000 else (1 if v > 0 else -1)
                    if d != eje.get(r[12], 0):
                        eje[r[12]] = d
                        b = mapa.get(('axis', r[12], d)) if d else None
            b = NOM.get(b, b)
            if b:
                if not s.boton(b):
                    s.anotar()
                    return
                pint = True
            elif sig and time.time() >= sig:
                sig = 0
                s.cargar()
                s.pintar()
                S.SDL_GL_SwapWindow(P.w)

if __name__ == '__main__':
    try:
        App().correr()
    except Exception as e:
        import traceback
        with open(os.path.join(AQUI, 'error.txt'), 'w') as f:
            f.write(traceback.format_exc())
        print(e)
        sys.exit(1)
