# Colores del tema de EmulationStation que este puesto
import os, re
import xml.etree.ElementTree as ET
CASA = os.environ.get('PRUEBA_CASA', '/home/ark')
def color_es(t):
    t = (t or '').strip().lstrip('#')
    if not re.match(r'^([0-9A-Fa-f]{6}|[0-9A-Fa-f]{8})$', t):
        return None
    v = [int(t[i:i + 2], 16) / 255.0 for i in range(0, len(t), 2)]
    return tuple(v if len(v) == 4 else v + [1.0])

def brillo(c):
    l = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in c[:3]]
    return .2126 * l[0] + .7152 * l[1] + .0722 * l[2]

def legible(c, fondo, minimo):
    a, b = sorted((brillo(c), brillo(fondo)))
    if (b + .05) / (a + .05) >= minimo:
        return c
    return (.04, .06, .1, 1) if brillo(fondo) > .18 else (1, 1, 1, 1)

def opciones_es():
    o = {}
    for f in ('/etc/emulationstation/es_settings.cfg', CASA + '/.emulationstation/es_settings.cfg'):
        try:
            txt = re.sub(r'<[?]xml.*?[?]>', '', open(f, encoding='utf-8', errors='replace').read())
            for e in ET.fromstring('<r>' + txt + '</r>').iter('string'):
                o[e.get('name')] = e.get('value') or ''
        except (OSError, ET.ParseError):
            pass
    return o

def leer_tema():
    # Recorre el tema puesto (con sus modos: claro, oscuro...) y saca los colores de su menu
    o = opciones_es()
    base = [d for d in os.environ.get('PRUEBA_TEMAS', '/roms/themes:/roms2/themes:/etc/emulationstation/themes:' + CASA + '/.emulationstation/themes').split(':')]
    raiz = next((os.path.join(d, o['ThemeSet']) for d in base if o.get('ThemeSet') and os.path.isdir(os.path.join(d, o['ThemeSet']))), None)
    if not raiz:
        return {}
    ini = next((f for f in (os.path.join(raiz, 'gb', 'theme.xml'), os.path.join(raiz, 'theme.xml')) if os.path.isfile(f)), None)
    var, men, visto = {'system.theme': 'gb', 'system.name': 'gb', 'system.fullName': 'Game Boy'}, {}, set()
    def pon(t):
        for _ in range(4):
            n = re.sub(r'[$][{]([^}]+)[}]', lambda m: var.get(m.group(1), ''), t or '')
            if n == t:
                break
            t = n
        return t or ''
    def elegido(sub, archivo):
        for k in ('subset.gb.' + sub, 'subset.' + sub) + (('ThemeColorSet',) if sub == 'colorset' else ()):
            if o.get(k):
                return o[k]
        return archivo
    def archivo(f, prof=0):
        f = os.path.normpath(f)
        if prof > 12 or f in visto or not os.path.isfile(f):
            return
        visto.add(f)
        r = ET.parse(f).getroot()
        primero = {}
        for e in r.iter('include'):
            if e.get('subset'):
                primero.setdefault(e.get('subset'), []).append(e.get('name'))
        for e in r:
            if e.tag == 'variables':
                for x in e:
                    var[x.tag] = pon(x.text)
            elif e.tag == 'include':
                sub = e.get('subset')
                if sub:
                    q = elegido(sub, None)
                    if e.get('name') != (q if q in primero[sub] else primero[sub][0]):
                        continue
                ruta = pon(e.text).strip()
                if ruta:
                    archivo(os.path.join(CASA, ruta[2:]) if ruta.startswith('~/') else os.path.join(os.path.dirname(f), ruta), prof + 1)
            elif e.tag == 'view' and 'menu' in re.split(r'[\s,]+', e.get('name') or ''):
                for x in e:
                    for n in re.split(r'[\s,]+', x.get('name') or ''):
                        for y in x:
                            c = color_es(pon(y.text))
                            if c:
                                men[n + '.' + y.tag] = c
    archivo(ini)
    return men

def estilo():
    try:
        m = leer_tema()
    except Exception as e:
        print('tema:', e)
        m = {}
    d = {'fondo': (.05, .08, .16, .93), 'texto': (.96, .97, 1, 1), 'suave': (.72, .78, .88, 1), 'barra': (.38, .47, .96, 1), 'elegido': (1, 1, 1, 1)}
    if m.get('menubg.color') and m.get('menutext.color'):
        d['fondo'] = m['menubg.color']
        d['texto'] = m['menutext.color']
        d['suave'] = m.get('menutextsmall.color') or m.get('menufooter.color') or d['texto']
        d['barra'] = m.get('menutext.selectorColor') or d['texto']
        d['elegido'] = m.get('menutext.selectedColor') or d['fondo'][:3] + (1,)
    d['fondo'] = d['fondo'][:3] + (max(.93, d['fondo'][3]),)
    d['barra'] = d['barra'][:3] + (max(.6, d['barra'][3]),)
    d['texto'] = legible(d['texto'], d['fondo'], 4)
    d['suave'] = legible(d['suave'], d['fondo'], 4)
    d['elegido'] = legible(d['elegido'], d['barra'], 3.5)
    claro = brillo(d['fondo']) > .3
    d['bien'] = (.05, .45, .2, 1) if claro else (.45, .9, .6, 1)
    d['ojo'] = (.62, .33, 0, 1) if claro else (1, .8, .3, 1)
    return d

