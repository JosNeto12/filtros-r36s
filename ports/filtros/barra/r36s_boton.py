# Boton de encendido: toque corto = reposo; mantenerlo 2 segundos = menu Reposo / Apagar / Cancelar. (R36S_AVISOS)
# Toma el boton en exclusiva. Si este programa se cierra, el sistema lo recupera y todo queda como antes.
import errno, fcntl, glob, json, os, re, select, signal, struct, subprocess, time, zipfile
import xml.etree.ElementTree as ET
AQUI = os.path.dirname(os.path.abspath(__file__))
MENU = [f for f in (os.path.join(AQUI, 'menu.zip'), '/usr/local/share/r36s/menu.zip') if os.path.exists(f)][:1]
CW, CH, SW, SH = 440, 264, 640, 480
OSCURO = struct.pack('4B', 0, 0, 0, 133)
PARADO = '/run/r36s_parado'
SEGUNDOS, POWER, EV = 2.0, 116, 'llHHi'

def teclas(d):
    try:
        t = open('/sys/class/input/%s/device/capabilities/key' % d).read().split()
    except OSError:
        return set()
    return {i * 64 + b for i, w in enumerate(reversed(t)) for b in range(64) if int(w, 16) >> b & 1}

def aparatos():
    # (boton de encendido, controles)
    r = {os.path.basename(p): teclas(os.path.basename(p)) for p in glob.glob('/sys/class/input/event*')}
    solo = [d for d, t in r.items() if POWER in t and not t - {POWER, 142, 143}]
    return solo, [(d, t) for d, t in r.items() if any(0x120 <= k < 0x140 or 0x220 <= k < 0x224 for k in t)], [d for d, t in r.items() if POWER in t]

def abrir(d, tomar):
    f = os.open('/dev/input/' + d, os.O_RDONLY | os.O_NONBLOCK)
    if tomar:
        try:
            fcntl.ioctl(f, 0x40044590, 1)
        except OSError:
            os.close(f)
            raise
    return f

def leer(f):
    try:
        b = os.read(f, 24 * 64)
    except BlockingIOError:
        return []
    return [struct.unpack_from(EV, b, i)[2:] for i in range(0, len(b) - 23, 24)]

def puesto(f, k):
    b = bytearray(96)
    fcntl.ioctl(f, 0x80604518, b)
    return bool(b[k // 8] >> k % 8 & 1)

def botones(d, t):
    # Que codigo es A y cual es B segun lo que se configuro en el menu de la consola
    orden = [k for k in range(0x120, 0x300) if k in t] + [k for k in range(0x120) if k in t]
    r = {0x131: 'a', 0x130: 'b'}
    try:
        nom = open('/sys/class/input/%s/device/name' % d).read().strip()
        for c in ET.parse(os.environ.get('PRUEBA_INPUT', '/etc/emulationstation/es_input.cfg')).getroot().iter('inputConfig'):
            if c.get('deviceName') == nom:
                q = {orden[int(e.get('id'))]: e.get('name') for e in c.iter('input') if e.get('type') == 'button' and e.get('name') in ('a', 'b', 'left', 'right', 'up', 'down')}
                if 'a' in q.values() and 'b' in q.values():
                    r = q
    except (OSError, ET.ParseError, ValueError, IndexError, TypeError):
        pass
    for k, n in ((0x220, 'left'), (0x221, 'right'), (0x222, 'left'), (0x223, 'right')):
        r[k] = n
    return r

def idioma():
    for f, e in (('/roms/ports/filtros/ajustes.json', r'"idioma": "(es|en|pt|fr|zh|ja)"'), ('/home/ark/.emulationstation/es_settings.cfg', r'name="Language" value="(es|en|pt|fr|zh|ja)')):
        try:
            m = re.search(e, open(f, errors='replace').read())
            if m:
                return m.group(1)
        except OSError:
            pass
    return 'es'

class Menu:
    def __init__(s, barra):
        s.b, s.z = barra, zipfile.ZipFile(MENU[0])
        s.arriba, s.lado = OSCURO * SW * ((SH - CH) // 2), OSCURO * ((SW - CW) // 2)
    def ver(s, n):
        t = s.z.read('%s%d' % (s.idi, n))
        px = s.arriba + b''.join(s.lado + t[i:i + CW * 4] + s.lado for i in range(0, len(t), CW * 4)) + s.arriba
        with s.b.candado:
            return s.b.dibujar(px, SW, SH, lambda al: (0, max(0, (al - SH) // 2)))
    def parar(s):
        # Congela el juego mientras se decide
        s.parado = None
        n = s.b.nombre()
        if s.b.pid and n and not n.startswith('emulationstatio'):
            try:
                with open(PARADO, 'w') as f:
                    f.write(str(s.b.pid))
                os.kill(s.b.pid, signal.SIGSTOP)
                s.parado = s.b.pid
            except OSError:
                pass
    def cerrar(s):
        s.b.ocultar()
        s.b.menu = False
    def preguntar(s, pw):
        """Devuelve reposo, apagar o cancelar; None si no se pudo dibujar"""
        s.idi, sel, r, ejes = idioma(), 0, None, {}
        with s.b.candado:
            s.b.ocultar()
            s.b.menu = True
        ctl = {}
        try:
            if not s.ver(sel):
                return None
            s.parar()
            for d, t in aparatos()[1]:
                try:
                    ctl[abrir(d, True)] = botones(d, t)
                except OSError as e:
                    s.b.anotar('control %s: %s' % (d, e))
            fin = time.time() + 20
            while r is None:
                if time.time() > fin:
                    r = 'cancelar'
                    break
                for f in select.select([pw] + list(ctl), [], [], 1)[0]:
                    for ty, co, v in leer(f):
                        b = None
                        if f == pw:
                            b = 'b' if ty == 1 and co == POWER and v == 1 else None   # otro toque al boton cierra el menu
                        elif ty == 1 and v == 1:
                            b = ctl[f].get(co)
                        elif ty == 3 and co in (0, 16):
                            if co == 0:
                                x = bytearray(24)
                                fcntl.ioctl(f, 0x80184540, x)
                                _, mi, ma = struct.unpack('3i', x[:12])
                                v = (v - (mi + ma) / 2.0) / max(1, (ma - mi) / 2.0)
                                v = 0 if abs(v) < .6 else v
                            v = (v > 0) - (v < 0)
                            if v != ejes.get((f, co), 0):
                                ejes[f, co] = v
                                b = {1: 'right', -1: 'left'}.get(v)
                        if b in ('left', 'up', 'right', 'down'):
                            sel = (sel + (1 if b in ('right', 'down') else -1)) % 3
                            s.ver(sel)
                            fin = time.time() + 20
                        elif b == 'b':
                            r = 'cancelar'
                        elif b == 'a':
                            r = ('reposo', 'apagar', 'cancelar')[sel]
            if r == 'apagar':
                s.ver(3)
            t = time.time() + 1.5   # que el juego no vea la A todavia presionada
            while time.time() < t and any(puesto(f, k) for f, m in ctl.items() for k, n in m.items() if n in 'ab'):
                time.sleep(.03)
            return r
        finally:
            if r != 'apagar':
                s.cerrar()
            seguir()
            for f in ctl:
                try:
                    os.close(f)
                except OSError:
                    pass

def seguir():
    try:
        os.kill(int(open(PARADO).read()), signal.SIGCONT)
    except (OSError, ValueError):
        pass
    try:
        os.remove(PARADO)
    except OSError:
        pass

def correr(guion, plan_b):
    f = '/usr/local/bin/' + guion
    subprocess.call(['/bin/bash', f] if os.path.exists(f) else plan_b, env=dict(os.environ, PATH='/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin', HOME='/home/ark'))

def reposo():
    correr('pause.sh', ['systemctl', 'suspend'])

def apagar():
    # Primero se le pide a RetroArch que cierre, para que guarde la partida
    subprocess.call(['pkill', '-TERM', '-x', 'retroarch|retroarch32'])
    for _ in range(40):
        if subprocess.call(['pgrep', '-x', 'retroarch|retroarch32'], stdout=subprocess.DEVNULL):
            break
        time.sleep(.1)
    os.sync()
    correr('finish.sh', ['systemctl', 'poweroff'])

def suspendido():
    return time.clock_gettime(time.CLOCK_BOOTTIME) - time.monotonic()

def atender(barra, reposo=reposo, apagar=apagar):
    seguir()   # por si quedo un juego congelado de antes
    menu = Menu(barra)
    while True:
        solo, ctl, todos = aparatos()
        if not solo:
            barra.anotar('boton: no hay uno que se pueda tomar solo %s' % todos)
            return
        try:
            pw = abrir(solo[0], True)
        except OSError as e:
            barra.anotar('boton: %s' % e)
            time.sleep(30)
            continue
        barra.anotar('boton de encendido: %s; controles: %s' % (solo[0], [d for d, _ in ctl]))
        try:
            ciclo(menu, pw, ctl, reposo, apagar)
        except OSError as e:
            barra.anotar('boton: %s' % e)
        finally:
            os.close(pw)
        time.sleep(2)

def ciclo(menu, pw, ctl, reposo, apagar):
    antes, volvio, desde = suspendido(), -9.0, None
    while True:
        espera = .5 if desde is None else max(0, desde + SEGUNDOS - time.monotonic())
        hay = select.select([pw], [], [], espera)[0]
        a = suspendido()
        if a - antes > .2:   # acaba de despertar: ese toque era para encender
            volvio, desde = time.monotonic(), None
        antes = a
        for ty, co, v in leer(pw) if hay else []:
            if ty != 1 or co != POWER:
                continue
            if v == 1 and time.monotonic() - volvio > 1.5:
                desde = time.monotonic()
            elif v == 0 and desde is not None:
                corto = time.monotonic() - desde < SEGUNDOS
                desde = None
                if corto:
                    if fn(ctl):
                        apagar()
                    else:
                        reposo()
        if desde is not None and time.monotonic() - desde >= SEGUNDOS:
            desde = None
            r = menu.preguntar(pw)
            leer(pw)
            if r == 'apagar':
                apagar()
            elif r != 'cancelar':
                reposo()

def fn(ctl):
    # FN + encendido apagaba directo: se conserva
    for d, t in ctl:
        if 0x2c3 in t:
            try:
                f = abrir(d, False)
                try:
                    if puesto(f, 0x2c3):
                        return True
                finally:
                    os.close(f)
            except OSError:
                pass
    return False
