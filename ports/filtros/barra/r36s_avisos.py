#!/usr/bin/env python3
# Barra de volumen y brillo encima de cualquier juego, en una capa aparte de la pantalla. (R36S_AVISOS)
import ctypes as C, base64, errno, fcntl, glob, mmap, os, socket, struct, threading, time, zlib
A = C.CDLL('libasound.so.2')
V = C.c_void_p
for n, a in (('snd_mixer_open', [V, C.c_int]), ('snd_mixer_attach', [V, C.c_char_p]), ('snd_mixer_selem_register', [V, V, V]), ('snd_mixer_load', [V]),
             ('snd_mixer_first_elem', [V]), ('snd_mixer_elem_next', [V]), ('snd_mixer_selem_get_name', [V]), ('snd_mixer_wait', [V, C.c_int]), ('snd_mixer_handle_events', [V]),
             ('snd_mixer_selem_get_playback_volume_range', [V, V, V]), ('snd_mixer_selem_get_playback_volume', [V, C.c_int, V]), ('snd_mixer_selem_has_playback_volume', [V]), ('snd_mixer_close', [V])):
    f = getattr(A, n); f.argtypes = a
A.snd_mixer_first_elem.restype = A.snd_mixer_elem_next.restype = V
A.snd_mixer_selem_get_name.restype = C.c_char_p
S = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

def aviso(t):
    try:
        S.sendto(b'SHOW_MSG ' + t.encode(), ('127.0.0.1', 55355))
    except OSError:
        pass

def abrir():
    m = V()
    if A.snd_mixer_open(C.byref(m), 0) < 0:
        return None, None
    if A.snd_mixer_attach(m, b'hw:0') < 0 or A.snd_mixer_selem_register(m, None, None) < 0 or A.snd_mixer_load(m) < 0:
        A.snd_mixer_close(m)
        return None, None
    e = A.snd_mixer_first_elem(m)
    while e:
        if A.snd_mixer_selem_get_name(e) in (b'Playback', b'Master') and A.snd_mixer_selem_has_playback_volume(e):
            return m, e
        e = A.snd_mixer_elem_next(e)
    A.snd_mixer_close(m)
    return None, None

def volumen(e):
    a, b, v = C.c_long(), C.c_long(), C.c_long()
    A.snd_mixer_selem_get_playback_volume_range(e, C.byref(a), C.byref(b))
    A.snd_mixer_selem_get_playback_volume(e, 0, C.byref(v))
    return int(round((v.value - a.value) * 100.0 / max(1, b.value - a.value)))

def num(f):
    try:
        with open(f) as x:
            return int(x.read())
    except (OSError, ValueError):
        return None


# ---------------------------------------------------------------- la barra
W, H, ARRIBA, ALTO = 64, 196, 8, 176
IMG = zlib.decompress(base64.b64decode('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'))
LOG = os.environ.get('BARRA_LOG', '/roms/tools/R36S/barra_log.txt')
libc = C.CDLL(None, use_errno=True)

def cuadro(cual, pct):
    # La parte de abajo sale de la imagen llena y la de arriba de la vacia
    n = W * H * 4
    vacia, llena = IMG[cual * 2 * n:][:n], IMG[(cual * 2 + 1) * n:][:n]
    corte = (ARRIBA + ALTO - int(round(ALTO * max(0, min(100, pct)) / 100.0))) * W * 4
    return vacia[:corte] + llena[corte:]

class Drm:
    # Usa la conexion a la pantalla que ya tiene abierta el emulador y la suelta en cada paso:
    # si se quedara abierta, el menu no podria volver a dibujar al salir del juego.
    def __init__(s, fd):
        s.fd = fd
    def io(s, nr, fmt, *v):
        b = bytearray(struct.pack(fmt, *v))
        fcntl.ioctl(s.fd, 0xC0006400 | len(b) << 16 | nr, b)
        return struct.unpack(fmt, b)
    def lista(s, nr, fmt, n, i, k):   # listas de identificadores: primero cuantos, luego cuales
        v = [0] * n
        c = s.io(nr, fmt, *v)[i]
        a = (C.c_uint32 * max(1, c))()
        v[k], v[i] = C.addressof(a), c
        s.io(nr, fmt, *v)
        return list(a)[:c]
    def maestro(s):
        try:
            fcntl.ioctl(s.fd, 0x40046411, struct.pack('I', 0))
        except OSError as e:
            return e.errno == errno.EINVAL
        return True
    def crtc(s):
        for i, c in enumerate(s.lista(0xA0, '4Q8I', 12, 5, 1)):
            r = s.io(0xA1, 'Q7I68s', 0, 0, c, 0, 0, 0, 0, 0, b'')
            if r[7]:
                an, al = struct.unpack_from('H', r[8], 4)[0], struct.unpack_from('H', r[8], 14)[0]
                return i, c, an, al
        raise RuntimeError('no hay pantalla encendida')
    def propiedades(s, plano):
        a, b = (C.c_uint32 * 64)(), (C.c_uint64 * 64)()
        n = s.io(0xB9, '2Q4I', C.addressof(a), C.addressof(b), 64, plano, 0xEEEEEEEE, 0)[2]
        r = {}
        for i in range(min(n, 64)):
            v = (C.c_uint64 * 16)()
            p = s.io(0xAA, '2Q2I32s2I', C.addressof(v), 0, a[i], 0, b'', 16, 0)
            r[p[4].split(b'\0')[0].decode().lower()] = (a[i], b[i], p[3], list(v)[:p[5]])
        return r
    def planos(s, i):
        r = []
        for p in s.lista(0xB5, 'Q2I', 3, 1, 0):
            f = (C.c_uint32 * 128)()
            x = s.io(0xB6, '6IQ', p, 0, 0, 0, 0, 128, C.addressof(f))
            r.append((p, x[2], bool(x[3] >> i & 1), 0x34325241 in list(f)[:x[5]]))
        return r
    def poner(s, plano, crtc, fb, x=0, y=0, W=W, H=H):
        s.io(0xB7, '4I2i6I', plano, crtc, fb, 0, x, y, W if fb else 0, H if fb else 0, 0, 0, H << 16 if fb else 0, W << 16 if fb else 0)
    def imagen(s, px, W=W, H=H):
        r = s.io(0xB2, '6IQ', H, W, 32, 0, 0, 0, 0)
        asa, paso, tam = r[4], r[5], r[6]
        try:
            m = mmap.mmap(s.fd, tam, mmap.MAP_SHARED, mmap.PROT_READ | mmap.PROT_WRITE, offset=s.io(0xB3, '2IQ', asa, 0, 0)[2])
            for f in range(H):
                m[f * paso:f * paso + W * 4] = px[f * W * 4:(f + 1) * W * 4]
            m.close()
            return s.io(0xB8, '17I4x4Q', 0, W, H, 0x34325241, 0, asa, 0, 0, 0, paso, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0)[0]
        finally:
            s.io(0xB4, 'I', asa)

def prestar(pid, fd):
    p = libc.syscall(434, pid, 0)            # pidfd_open
    if p < 0:
        raise OSError(C.get_errno(), 'pidfd_open')
    try:
        r = libc.syscall(438, p, fd, 0)      # pidfd_getfd
        if r < 0:
            raise OSError(C.get_errno(), 'pidfd_getfd')
        return r
    finally:
        os.close(p)

class Barra:
    def __init__(s):
        s.pid = s.num = None
        s.plano = s.fb = s.crtc = 0
        s.visible = None
        s.quejas = set()
        s.candado, s.menu = threading.RLock(), False   # el menu del boton usa la misma capa
    def anotar(s, t):
        if t not in s.quejas and len(s.quejas) < 20:
            s.quejas.add(t)
            try:
                with open(LOG, 'a') as f:
                    f.write(t + '\n')
            except OSError:
                pass
    def candidatos(s):
        if s.pid:
            yield s.pid, s.num
        for f in glob.glob('/proc/[0-9]*/fd/*'):
            try:
                if os.readlink(f).startswith('/dev/dri/card'):
                    yield int(f.split('/')[2]), int(f.split('/')[4])
            except OSError:
                pass
    def dueno(s):
        # Que programa esta dibujando ahora mismo en la pantalla
        for pid, num in s.candidatos():
            try:
                if not os.readlink('/proc/%d/fd/%d' % (pid, num)).startswith('/dev/dri/card'):
                    continue
                d = Drm(prestar(pid, num))
            except OSError as e:
                if e.errno in (errno.ENOSYS, errno.EPERM):
                    s.anotar('prestar: %s' % e)
                continue
            if d.maestro():
                if (pid, num) != (s.pid, s.num):
                    s.pid, s.num, s.fb, s.plano = pid, num, 0, 0
                return d
            os.close(d.fd)
        s.pid = None
        return None
    def nombre(s):
        try:
            return open('/proc/%d/comm' % s.pid).read().strip()
        except (OSError, TypeError):
            return ''
    def elegir(s, d):
        i, s.crtc, an, s.al = d.crtc()
        ps = d.planos(i)
        s.anotar('programa=%s pantalla=%dx%d capas=%s' % (s.nombre(), an, s.al, ps))
        for p, fb, va, argb in ps:
            if va and argb and not fb:
                pr = d.propiedades(p)
                s.anotar('capa %d: %s' % (p, {k: v[1:] for k, v in pr.items() if k in ('type', 'zpos', 'alpha', 'pixel blend mode', 'blend_mode')}))
                z = pr.get('zpos')
                if z and not z[2] & 4 and len(z[3]) > 1 and z[1] < z[3][1]:
                    try:
                        d.io(0xBA, 'Q4I', z[3][1], z[0], p, 0xEEEEEEEE, 0)
                    except OSError as e:
                        s.anotar('zpos: %s' % e)
                s.plano = p
                return
        raise RuntimeError('no hay una capa libre')
    def mostrar(s, cual, pct):
        # True si se pudo (o si el menu ya muestra lo suyo)
        with s.candado:
            return s.menu or s.dibujar(cuadro(cual, pct), W, H, lambda al: (6, max(0, al * 42 // 100 - H // 2)), False)
    def dibujar(s, px, w, h, donde, en_menu=True):
        d = None
        try:
            d = s.dueno()
            if not d:
                return False
            if not en_menu and s.nombre().startswith('emulationstatio'):
                return True
            if not s.plano:
                s.elegir(d)
            nuevo = d.imagen(px, w, h)
            try:
                d.poner(s.plano, s.crtc, nuevo, *donde(s.al), W=w, H=h)
            except OSError:
                d.io(0xAF, 'I', nuevo)
                raise
            viejo, s.fb = s.fb, nuevo
            s.visible = time.time()
            if viejo:
                d.io(0xAF, 'I', viejo)
            return True
        except (OSError, RuntimeError, ValueError, struct.error) as e:
            s.anotar('no se pudo dibujar: %s' % e)
            s.plano = 0
            return False
        finally:
            if d:
                os.close(d.fd)
    def ocultar(s):
        with s.candado:
            s.visible = None
            pid = s.pid
            d = s.dueno()
            if not d:
                return
            try:
                if s.pid == pid and s.fb:   # si ya es otro programa, la barra se fue sola con el anterior
                    d.poner(s.plano, s.crtc, 0)
                    d.io(0xAF, 'I', s.fb)
            except OSError as e:
                s.anotar('ocultar: %s' % e)
            finally:
                s.fb = 0
                os.close(d.fd)

class Dato:
    def __init__(s, barra, cual, nombre, v):
        s.barra, s.cual, s.nombre, s.v, s.dicho, s.t = barra, cual, nombre, v, v, 0.0
    def ver(s, v, ahora):
        if v is None:
            return
        s.v = v
        if v != s.dicho and ahora - s.t > 0.05:
            s.t = ahora
            if s.barra.mostrar(s.cual, v):
                s.dicho = v
            elif ahora - s.t0() > 0.9:   # plan B: mensaje de texto de RetroArch
                s.dicho, s.ult = v, ahora
                aviso('%s %d%%' % (s.nombre, v))
    def t0(s):
        return getattr(s, 'ult', 0.0)

def boton(barra):
    try:
        import r36s_boton
        t = threading.Thread(target=r36s_boton.atender, args=(barra,))
        t.daemon = True
        t.start()
    except Exception as e:   # sin menu, el boton sigue como siempre
        barra.anotar('boton: %s' % e)

def main():
    m, e = None, None
    while not e:
        m, e = abrir()
        if not e:
            time.sleep(3)
    luz = (sorted(glob.glob('/sys/class/backlight/*/brightness')) or [''])[0]
    tope = num(luz.replace('brightness', 'max_brightness')) or 255
    pct = lambda: None if num(luz) is None else int(round(num(luz) * 100.0 / tope))
    barra = Barra()
    boton(barra)
    vol, bri = Dato(barra, 0, 'Volumen', volumen(e)), Dato(barra, 1, 'Brillo', pct())
    reloj = lambda: time.clock_gettime(time.CLOCK_BOOTTIME)   # cuenta tambien lo suspendido
    ant, callar = reloj(), 0.0
    while True:
        r = A.snd_mixer_wait(m, 200)
        if r == 0:
            A.snd_mixer_handle_events(m)
            time.sleep(0.04)
        elif r != -110:
            time.sleep(0.2)
        ahora = reloj()
        if barra.visible and not barra.menu and time.time() - barra.visible > 1.3:
            barra.ocultar()
        b = pct()
        if ahora - ant > 2:   # volvio de la suspension
            callar = ahora + 4
        if ahora < callar:    # el sistema restaura solo volumen y brillo: no es el usuario
            vol.v = vol.dicho = volumen(e); bri.v = bri.dicho = b or bri.v
            ant = ahora
            continue
        ant = ahora
        vol.ver(volumen(e), ahora)
        if b:                 # 0 = pantalla apagandose al suspender
            bri.ver(b, ahora)
if __name__ == '__main__':
    main()
