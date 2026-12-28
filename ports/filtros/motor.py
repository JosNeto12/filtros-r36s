# Dibuja filtros de RetroArch (.glslp) para la vista previa: varios pases, texturas, parametros.
import ctypes as C, os, re, struct, time, zlib

def leer_preset(f, prof=0):
    # Devuelve {clave: valor} con las rutas ya completas
    d, base = {}, os.path.dirname(f)
    txt = open(f, encoding='utf-8', errors='replace').read()
    m = re.search(r'^\s*#reference\s+"?([^"\n]+)"?', txt, re.M)
    if m and prof < 8:
        d = leer_preset(os.path.normpath(os.path.join(base, m.group(1).strip())), prof + 1)
    for l in txt.splitlines():
        l = l.strip()
        if not l or l[0] in '#/' or '=' not in l:
            continue
        k, v = l.split('=', 1)
        v = v.strip()
        if v.startswith('"'):
            v = v[1:].split('"')[0]
        else:
            v = re.split(r'\s+(?:#|//)', v)[0].strip()
        d[k.strip()] = v
    for k in list(d):
        if re.match(r'^shader\d+$', k) or k in [t.strip() for t in d.get('textures', '').split(';') if t.strip()]:
            d[k] = os.path.normpath(os.path.join(base, d[k].replace('\\', '/')))
    return d

def si(v):
    return str(v).lower() in ('true', '1')

class NoSePuede(Exception):
    pass

class Filtro:
    giro = False
    def __init__(s, P, preset=None, texto=None):
        s.P, s.pases, s.luts, s.param, s.fbos = P, [], [], {}, []
        d = preset or {'shaders': '1', 'filter_linear0': 'true'}
        try:
            n = int(float(d.get('shaders', 0)))
        except ValueError:
            n = 0
        if not 1 <= n <= 26:
            raise NoSePuede('shaders')
        try:
            for i in range(n):
                t = texto
                if t is None:
                    fs = d.get('shader%d' % i, '')
                    if not os.path.isfile(fs):
                        raise NoSePuede('falta ' + os.path.basename(fs))
                    t = open(fs, encoding='utf-8', errors='replace').read()
                p = {'tx': d.get('scale_type_x%d' % i, d.get('scale_type%d' % i)), 'ty': d.get('scale_type_y%d' % i, d.get('scale_type%d' % i)),
                     'sx': d.get('scale_x%d' % i, d.get('scale%d' % i, '1')), 'sy': d.get('scale_y%d' % i, d.get('scale%d' % i, '1')),
                     'lin': si(d.get('filter_linear%d' % i, 'false')), 'alias': d.get('alias%d' % i, ''), 'mod': int(float(d.get('frame_count_mod%d' % i) or 0)),
                     'wrap': d.get('wrap_mode%d' % i, ''), 'mip': si(d.get('mipmap_input%d' % i, 'false'))}
                p['prog'], p['atr'], p['uni'] = s.compilar(t)
                s.pases.append(p)
            for t in [x.strip() for x in d.get('textures', '').split(';') if x.strip()]:
                w, h, px = P.imagen(d.get(t, ''))
                s.luts.append((t, P.textura(px, w, h, 0x1908, 0x2601 if si(d.get(t + '_linear', 'false')) else 0x2600, d.get(t + '_wrap_mode', '')), w, h))
            for k in s.param:
                try:
                    s.param[k] = float(d[k])
                except (KeyError, ValueError):
                    pass
        except Exception:
            s.soltar()
            raise
        u = s.pases[-1]
        if u['tx'] or u['ty']:   # el ultimo pase tiene tamano propio: falta copiarlo a la pantalla
            pr, at, un = s.compilar(BASE)
            s.pases.append({'tx': None, 'ty': None, 'sx': '1', 'sy': '1', 'lin': False, 'alias': '', 'mod': 0, 'wrap': '', 'mip': False, 'prog': pr, 'atr': at, 'uni': un})
        s.tam = None
    def compilar(s, t):
        P, ver = s.P, ''
        m = re.search(r'^\s*#version\s+(\d+).*$', t, re.M)
        if m:
            t = t[:m.start()] + t[m.end():]
            v = int(m.group(1))
            ver = '' if v < 130 else ('#version 300 es\n' if v < 330 else '#version 310 es\n')
        for m in re.finditer(r'^\s*#pragma\s+parameter\s+(\w+)\s+"[^"]*"\s*([-+.\deE]+)', t, re.M):
            s.param.setdefault(m.group(1), float(m.group(2)))
        pr = P.programa(ver + '#define VERTEX\n#define PARAMETER_UNIFORM\n' + t, ver + '#define FRAGMENT\n#define PARAMETER_UNIFORM\n' + t)
        at, un = {}, {}
        n, tam, tipo, b = C.c_int(), C.c_int(), C.c_uint(), C.create_string_buffer(200)
        for que, contar, info, donde in ((at, 0x8B89, 'glGetActiveAttrib', 'glGetAttribLocation'), (un, 0x8B86, 'glGetActiveUniform', 'glGetUniformLocation')):
            P.gl('glGetProgramiv', pr, contar, C.byref(n))
            for i in range(n.value):
                P.gl(info, pr, i, 200, None, C.byref(tam), C.byref(tipo), b)
                nom = b.value.decode().split('[')[0]
                que[nom] = P.gl(donde, pr, b.value)
        return pr, at, un
    def preparar(s, w, h, vw, vh):
        if s.tam == (w, h, vw, vh):
            return
        for f, t, _, _ in s.fbos:
            s.P.gl('glDeleteFramebuffers', 1, C.byref(f)); s.P.gl('glDeleteTextures', 1, C.byref(t))
        s.fbos, a, b = [], w, h
        for p in s.pases[:-1]:
            r = []
            for t, e, ant, vp in ((p['tx'], p['sx'], a, vw), (p['ty'], p['sy'], b, vh)):
                e = float(e or 1)
                r.append(max(1, min(2048, int(round(e if t == 'absolute' else e * vp if t == 'viewport' else e * ant)))))
            a, b = r
            t = s.P.textura(None, a, b, 0x1908, 0x2601)
            f = C.c_uint()
            s.P.gl('glGenFramebuffers', 1, C.byref(f)); s.P.gl('glBindFramebuffer', 0x8D40, f)
            s.P.gl('glFramebufferTexture2D', 0x8D40, 0x8CE0, 0xDE1, t, 0)
            if s.P.gl('glCheckFramebufferStatus', 0x8D40) != 0x8CD5:
                raise NoSePuede('fbo')
            s.fbos.append((f, t, a, b))
        s.P.gl('glBindFramebuffer', 0x8D40, 0)
        s.tam = (w, h, vw, vh)
    def dibujar(s, tex, w, h, x, y, vw, vh, cuadro=0):
        P, F = s.P, C.c_float
        s.preparar(w, h, vw, vh)
        P.gl('glDisable', 0xBE2)
        orig = (tex, w, h)
        sal = [orig]
        for i, p in enumerate(s.pases):
            fin = i == len(s.pases) - 1
            if fin:
                P.gl('glBindFramebuffer', 0x8D40, 0); P.gl('glViewport', x, y, vw, vh); ow, oh = vw, vh
            else:
                f, t, ow, oh = s.fbos[i]
                P.gl('glBindFramebuffer', 0x8D40, f); P.gl('glViewport', 0, 0, ow, oh)
                P.gl('glClearColor', F(0), F(0), F(0), F(0)); P.gl('glClear', 0x4000)
            P.gl('glUseProgram', p['prog'])
            un = dict((k[4:] if k.startswith('ruby') else k, v) for k, v in p['uni'].items())
            usa = [0]
            def poner(pref, q, lin=None):
                hay = False
                if pref + 'Texture' in un:
                    P.gl('glActiveTexture', 0x84C0 + usa[0]); P.gl('glBindTexture', 0xDE1, q[0])
                    if lin is not None:
                        for k in (0x2800, 0x2801):
                            P.gl('glTexParameteri', 0xDE1, k, 0x2601 if lin else 0x2600)
                    P.gl('glUniform1i', un[pref + 'Texture'], usa[0]); usa[0] += 1
                for k in ('TextureSize', 'InputSize'):
                    if pref + k in un:
                        P.gl('glUniform2fv', un[pref + k], 1, (F * 2)(q[1], q[2]))
            if 'Texture' not in un:   # algunos le ponen otro nombre: la imagen siempre va en la unidad 0
                P.gl('glActiveTexture', 0x84C0); P.gl('glBindTexture', 0xDE1, sal[-1][0]); usa[0] = 1
                for k in (0x2800, 0x2801):
                    P.gl('glTexParameteri', 0xDE1, k, 0x2601 if p['lin'] else 0x2600)
            poner('', sal[-1], p['lin'])
            poner('Orig', orig)
            for j in range(1, 9):
                poner('PassPrev%d' % j, sal[max(0, len(sal) - j)])
                poner('Prev%d' % j, orig)
            poner('Prev', orig); poner('Feedback', sal[-1])
            for j, a in enumerate(s.pases[:i]):
                poner('Pass%d' % (j + 1), sal[j + 1])
                if a['alias']:
                    poner(a['alias'], sal[j + 1])
            for nom, t, lw, lh in s.luts:
                if nom in p['uni']:
                    P.gl('glActiveTexture', 0x84C0 + usa[0]); P.gl('glBindTexture', 0xDE1, t)
                    P.gl('glUniform1i', p['uni'][nom], usa[0]); usa[0] += 1
            if 'OutputSize' in un:
                P.gl('glUniform2fv', un['OutputSize'], 1, (F * 2)(ow, oh))
            if 'FinalViewportSize' in un:
                P.gl('glUniform2fv', un['FinalViewportSize'], 1, (F * 2)(vw, vh))
            if 'FrameCount' in un:
                P.gl('glUniform1i', un['FrameCount'], cuadro % p['mod'] if p['mod'] else cuadro)
            if 'FrameDirection' in un:
                P.gl('glUniform1i', un['FrameDirection'], 1)
            if 'MVPMatrix' in un:   # la fila 0 de cada imagen es la de arriba; solo la pantalla va al reves
                m = (2, 0, 0, -2, -1, 1) if fin else (2, 0, 0, 2, -1, -1)
                if fin and s.giro:   # juego vertical: la imagen llega acostada y se gira al final, igual que en RetroArch
                    m = (0, 2, 2, 0, -1, -1)
                P.gl('glUniformMatrix4fv', un['MVPMatrix'], 1, 0, (F * 16)(m[0], m[1], 0, 0, m[2], m[3], 0, 0, 0, 0, -1, 0, m[4], m[5], 0, 1))
            for k, v in s.param.items():
                if k in p['uni']:
                    P.gl('glUniform1fv', p['uni'][k], 1, (F * 1)(v))
            cuad = (F * 16)(0, 0, 0, 1, 1, 0, 0, 1, 0, 1, 0, 1, 1, 1, 0, 1)
            blanco = (F * 16)(*([1] * 16))
            for nom, loc in p['atr'].items():
                if loc >= 0:
                    P.gl('glEnableVertexAttribArray', loc)
                    P.gl('glVertexAttribPointer', loc, 4, 0x1406, 0, 0, blanco if nom.upper().endswith('COLOR') else cuad)
            P.gl('glDrawArrays', 5, 0, 4)
            for loc in p['atr'].values():
                if loc >= 0:
                    P.gl('glDisableVertexAttribArray', loc)
            if not fin:
                sal.append((s.fbos[i][1], ow, oh))
        P.gl('glActiveTexture', 0x84C0)
        for k in (0x2800, 0x2801):
            P.gl('glBindTexture', 0xDE1, tex); P.gl('glTexParameteri', 0xDE1, k, 0x2601)
    def medir(s, *a):
        P = s.P
        for _ in range(2):
            s.dibujar(*a)
        P.gl('glFinish')
        t, n = time.time(), 0
        while n < 8 and (n < 2 or time.time() - t < .35):
            s.dibujar(*a); P.gl('glFinish'); n += 1
        return (time.time() - t) * 1000.0 / n
    def soltar(s):
        for p in s.pases:
            s.P.gl('glDeleteProgram', p['prog'])
        for l in s.luts:
            s.P.gl('glDeleteTextures', 1, C.byref(l[1]))
        for f, t, _, _ in s.fbos:
            s.P.gl('glDeleteFramebuffers', 1, C.byref(f)); s.P.gl('glDeleteTextures', 1, C.byref(t))
        s.pases, s.luts, s.fbos = [], [], []

BASE = '''#if defined(VERTEX)
attribute vec4 VertexCoord; attribute vec4 TexCoord; varying vec2 v; uniform mat4 MVPMatrix;
void main() { gl_Position = MVPMatrix * VertexCoord; v = TexCoord.xy; }
#else
precision mediump float; varying vec2 v; uniform sampler2D Texture; void main() { gl_FragColor = vec4(texture2D(Texture, v).rgb, 1.0); }
#endif
'''

def png(f):
    # Lector de PNG sencillo, por si no esta SDL2_image
    b = open(f, 'rb').read()
    if b[:8] != b'\x89PNG\r\n\x1a\n':
        raise NoSePuede('imagen')
    i, dat, pal, tr = 8, b'', b'', b''
    while i < len(b):
        n, c = struct.unpack('>I4s', b[i:i + 8]); x = b[i + 8:i + 8 + n]; i += 12 + n
        if c == b'IHDR':
            w, h, bits, tipo, _, _, ent = struct.unpack('>IIBBBBB', x)
        elif c == b'PLTE':
            pal = x
        elif c == b'tRNS':
            tr = x
        elif c == b'IDAT':
            dat += x
    if bits != 8 or ent or w * h > 400000:
        raise NoSePuede('imagen')
    can = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[tipo]
    r, an, al, fila, out = zlib.decompress(dat), w * can, 0, bytearray(w * can), bytearray()
    for y in range(h):
        k = r[al]; a = bytearray(r[al + 1:al + 1 + an]); al += 1 + an
        if k == 1:
            for j in range(can, an): a[j] = (a[j] + a[j - can]) & 255
        elif k == 2:
            for j in range(an): a[j] = (a[j] + fila[j]) & 255
        elif k == 3:
            for j in range(an): a[j] = (a[j] + ((a[j - can] if j >= can else 0) + fila[j]) // 2) & 255
        elif k == 4:
            for j in range(an):
                p, q, z = (a[j - can] if j >= can else 0), fila[j], (fila[j - can] if j >= can else 0)
                e = p + q - z; pa, pb, pc = abs(e - p), abs(e - q), abs(e - z)
                a[j] = (a[j] + (p if pa <= pb and pa <= pc else q if pb <= pc else z)) & 255
        fila = a
        for j in range(0, an, can):
            v = a[j:j + can]
            if tipo == 3:
                n = v[0]; out += pal[n * 3:n * 3 + 3] + bytes([tr[n] if n < len(tr) else 255])
            elif can < 3:
                out += bytes([v[0]] * 3 + [v[1] if can == 2 else 255])
            else:
                out += v if can == 4 else v + b'\xff'
    return w, h, bytes(out)
