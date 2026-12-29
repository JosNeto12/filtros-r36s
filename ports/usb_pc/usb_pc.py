# La consola como memoria USB para la PC. Lo inicia "Conectar a la PC.sh"; al salir, fin.sh deja todo como estaba.
import ctypes as C, fcntl, glob, os, subprocess, sys, time
T = os.environ.get('USB_T', '/dev/shm/usb_pc')
ROMS = os.environ.get('USB_ROMS', '/roms')
G = os.environ.get('USB_G', '/sys/kernel/config/usb_gadget/r36s')
PRUEBA = 'USB_PRUEBA' in os.environ

def log(t):
    with open(os.path.join(T, 'log.txt'), 'a') as f:
        f.write('%s %s\n' % (time.strftime('%T'), t))

def leer(f):
    try:
        return open(f).read().strip()
    except OSError:
        return ''

def poner(f, v):
    with open(f, 'w') as x:
        x.write(v)

class Fallo(Exception):
    pass

def montajes(punto):
    # (dispositivo, [puntos de montaje]) de la particion de juegos, incluidos los enlazados como /opt/system/Tools
    l = [x.split() for x in open('/proc/self/mountinfo')]
    m = [x for x in l if x[4] == punto]
    if not m:
        raise Fallo('no encuentro ' + punto)
    m = m[-1]
    dev = m[m.index('-') + 2]
    if not dev.startswith('/dev/') or dev == '/dev/root':
        raise Fallo('origen raro: ' + dev)
    if [x for x in l if x[4] == '/' and x[2] == m[2]]:
        raise Fallo('esa es la particion del sistema')
    return os.path.realpath(dev), [x[4] for x in l if x[2] == m[2]]

def usan(destinos, dev):
    # Procesos que todavia tienen abierto algo de la particion
    r = {}
    for p in glob.glob('/proc/[0-9]*'):
        try:
            for f in [p + '/cwd', p + '/exe'] + glob.glob(p + '/fd/*'):
                try:
                    q = os.readlink(f)
                except OSError:
                    continue
                if q == dev or any(q == d or q.startswith(d + '/') for d in destinos):
                    r[int(p[6:])] = leer(p + '/comm')
        except OSError:
            pass
    r.pop(os.getpid(), None)
    return r

def soltar(dev, dest):
    os.sync()
    fin = time.time() + 12
    for d in reversed(dest):
        while subprocess.call(['umount', d], stderr=subprocess.DEVNULL):
            if time.time() > fin:
                raise Fallo('en uso por ' + (', '.join(sorted(set(usan(dest, '').values()))) or '?'))
            time.sleep(.5)
        log('suelto ' + d)
    while True:   # nadie debe tenerla abierta antes de compartirla: dos duenos a la vez la dañan
        q = usan([], dev)
        if not q and not any(x.split()[0] == dev for x in open('/proc/mounts')):
            return
        if time.time() > fin + 10:
            raise Fallo('sigue abierta por ' + ', '.join(q.values()))
        time.sleep(.3)

def compartir(dev):
    if not os.path.isdir('/sys/kernel/config/usb_gadget'):
        subprocess.call(['mount', '-t', 'configfs', 'none', '/sys/kernel/config'])
    udc = os.listdir('/sys/class/udc') if os.path.isdir('/sys/class/udc') else []
    if not udc or not os.path.isdir('/sys/kernel/config/usb_gadget'):
        raise Fallo('este sistema no trae el modo memoria USB')
    # El puerto en modo "aparato": asi la consola no manda corriente hacia la PC
    with open(os.path.join(T, 'otg'), 'w') as o:
        for f in glob.glob('/sys/devices/platform/*/*usb2-phy*/otg_mode'):
            v = leer(f)
            try:
                poner(f, 'peripheral')
                o.write('%s %s\n' % (f, v))
                log('otg %s -> %s' % (v, leer(f)))
            except OSError as e:
                log('otg: %s' % e)
    for d in ('', '/strings/0x409', '/configs/c.1', '/configs/c.1/strings/0x409', '/functions/mass_storage.0'):
        os.makedirs(G + d, exist_ok=True)
    for f, v in (('idVendor', '0x1d6b'), ('idProduct', '0x0104'), ('bcdUSB', '0x0200'), ('strings/0x409/manufacturer', 'R36S'), ('strings/0x409/product', 'Consola R36S'), ('strings/0x409/serialnumber', 'R36S0001'),
                 ('configs/c.1/strings/0x409/configuration', 'Juegos'), ('configs/c.1/MaxPower', '100'), ('functions/mass_storage.0/stall', '0'),
                 ('functions/mass_storage.0/lun.0/removable', '1'), ('functions/mass_storage.0/lun.0/ro', '0'), ('functions/mass_storage.0/lun.0/file', dev)):
        poner(os.path.join(G, f), v)
    os.symlink(G + '/functions/mass_storage.0', G + '/configs/c.1/mass_storage.0')
    poner(G + '/UDC', udc[0])
    log('compartido %s en %s' % (dev, udc[0]))
    return '/sys/class/udc/%s/state' % udc[0]

TX = {
    'titulo': ('Conectar a la PC', 'Connect to PC', 'Conectar ao PC', 'Connecter au PC', '连接电脑', 'PC に接続'), 'prep': ('Preparando...', 'Getting ready...', 'Preparando...', 'Préparation...', '准备中...', '準備中...'),
    'cable': ('Conecta el cable al puerto OTG', 'Plug the cable into the OTG port', 'Conecte o cabo na porta OTG', 'Branche le câble sur le port OTG', '请将数据线插入 OTG 接口', 'ケーブルを OTG 端子に接続'), 'cable2': ('Usa un cable de datos, no el de solo carga', 'Use a data cable, not a charge-only one', 'Use um cabo de dados, não só de carga', 'Utilise un câble de données, pas seulement de charge', '请使用数据线，不要用仅充电的线', '充電専用ではなくデータ用ケーブルを使用'),
    'si': ('Conectada', 'Connected', 'Conectado', 'Connectée', '已连接', '接続しました'), 'si2': ('En la PC sale como una memoria USB', 'It shows up on the PC as a USB drive', 'No PC aparece como um pendrive', 'Elle apparaît sur le PC comme une clé USB', '电脑上会显示为 U 盘', 'PC では USB メモリとして表示されます'),
    'pie': ('Al terminar, expúlsala en la PC. Vuelve sola al menú.', 'When done, eject it on the PC. The menu comes back.', 'Ao terminar, ejete no PC. O menu volta sozinho.', 'À la fin, éjecte-la sur le PC. Le menu revient tout seul.', '完成后请在电脑上弹出，菜单会自动返回。', '終わったら PC で取り外してください。メニューに戻ります。'), 'b': ('B  salir', 'B  exit', 'B  sair', 'B  quitter', 'B  退出', 'B  終了'),
    'ojo': ('No la expulsaste en la PC', 'You have not ejected it on the PC', 'Você não ejetou no PC', "Tu ne l'as pas éjectée sur le PC", '尚未在电脑上弹出', 'PC で取り外していません'), 'ojo2': ('Podrías perder lo que copiaste. Otra vez B para salir igual.', 'You may lose copied files. Press B again to exit anyway.', 'Pode perder o que copiou. B de novo para sair.', 'Tu pourrais perdre des copies. Encore B pour quitter.', '可能会丢失已复制的文件。再按 B 仍然退出。', 'コピーが失われる恐れがあります。もう一度 B で終了。'),
    'solt': ('La PC ya la soltó', 'The PC has released it', 'O PC já soltou', "Le PC l'a libérée", '电脑已释放', 'PC から外れました'), 'solt2': ('Presiona B para volver al menú', 'Press B to go back to the menu', 'Pressione B para voltar ao menu', 'Appuie sur B pour revenir au menu', '按 B 返回菜单', 'B でメニューに戻ります'),
    'fin': ('Listo, vuelvo al menú...', 'Done, going back to the menu...', 'Pronto, voltando ao menu...', "C'est fait, retour au menu...", '完成，正在返回菜单...', '完了、メニューに戻ります...'), 'mal': ('No se pudo', 'It did not work', 'Não deu certo', "Ça n'a pas marché", '操作失败', '失敗しました'),
}

def correr():
    sys.path.insert(0, T)
    if not PRUEBA:
        for s in ('r36s_avisos.service', 'emulationstation.service'):
            subprocess.call(['systemctl', 'stop', s])
    dev, dest = montajes(ROMS)
    with open(os.path.join(T, 'montajes'), 'w') as f:
        f.write('\n'.join(dest) + '\n')
    log('juegos en %s: %s' % (dev, dest))
    import filtros as F, re
    from tema import estilo
    P, E, S = F.Pantalla(), estilo(), None   # el tema se lee ahora, antes de soltar la particion
    m = re.search(r'"idioma": "(\w+)"', leer(ROMS + '/ports/filtros/ajustes.json'))
    ids = ['es', 'en', 'pt', 'fr', 'zh', 'ja']
    i = ids.index(m.group(1)) if m and m.group(1) in ids else 0
    P.idioma(ids[i])
    S, mapa, ev, ejes = P.S, F.mandos(P.S), (C.c_uint8 * 64)(), {}
    pw = None
    if not PRUEBA:
        try:   # que el boton de encendido no la duerma a media copia
            import r36s_boton as B
            pw = [B.abrir(d, True) for d in B.aparatos()[0]]
        except Exception as e:
            log('boton: %s' % e)
    def pintar(a, b='', color=None, pie='', pie2=''):
        P.gl('glBindFramebuffer', 0x8D40, 0); P.gl('glViewport', 0, 0, P.an, P.al)
        P.gl('glClearColor', *[C.c_float(x) for x in (E['fondo'][:3] + (1,))]); P.gl('glClear', 0x4000)
        P.lote = []
        c = color or E['texto']
        P.redonda(20, 20, 600, 440, 26, E['suave'][:3] + (.10,))
        P.texto(320, 44, TX['titulo'][i], 'g', E['suave'], 'c')
        # un dibujo sencillo: consola - cable - pantalla
        P.redonda(170, 130, 74, 104, 12, c); P.redonda(180, 140, 54, 44, 5, E['fondo'][:3] + (1,)); P.redonda(186, 196, 14, 14, 7, E['fondo'][:3] + (1,)); P.redonda(214, 196, 14, 14, 7, E['fondo'][:3] + (1,))
        P.redonda(350, 124, 120, 84, 10, c); P.redonda(358, 132, 104, 68, 5, E['fondo'][:3] + (1,)); P.redonda(396, 208, 28, 16, 2, c); P.redonda(374, 222, 72, 10, 5, c)
        for k in range(5):
            P.redonda(256 + k * 18, 176, 10, 10, 5, c[:3] + ((1,) if color else (.35,)))
        P.texto(320, 272, a, 'g', c, 'c'); P.texto(320, 304, P.cabe(b, 'p', 570), 'p', E['texto'], 'c')
        P.texto(320, 380, P.cabe(pie, 'p', 570), 'p', E['suave'], 'c'); P.texto(320, 412, pie2, 'p', E['suave'], 'c')
        P.volcar()
        f = os.environ.get('USB_FOTO')
        if f:
            buf = C.create_string_buffer(P.an * P.al * 4)
            P.gl('glReadPixels', 0, 0, P.an, P.al, 0x1908, 0x1401, buf)
            open('%s_%d' % (f, fotos[0]), 'wb').write(buf.raw); fotos[0] += 1
        S.SDL_GL_SwapWindow(P.w)
    fotos = [0]
    t = lambda k: TX[k][i]
    def boton(ms):
        if not S.SDL_WaitEventTimeout(C.byref(ev), ms):
            return None
        r = bytes(ev); y = int.from_bytes(r[:4], 'little')
        return mapa.get(('button', r[12], 1)) if y == 0x603 else F.TECLAS.get(int.from_bytes(r[16:20], 'little')) if y == 0x300 else 'b' if y == 0x100 else None
    pintar(t('prep'))
    os.chdir('/')
    try:
        soltar(dev, dest)
        estado = compartir(dev)
    except (Fallo, OSError) as e:
        log('FALLO: %s' % e)
        pintar(t('mal'), str(e), E['ojo'])
        time.sleep(1 if PRUEBA else 7)
        return
    lun, visto, antes, aviso = G + '/functions/mass_storage.0/lun.0/file', False, None, 0
    while True:
        st = leer(estado)
        if st == 'configured':
            visto = True
        if visto and not leer(lun):   # la PC la expulso
            log('expulsada desde la PC')
            break
        k = (st == 'configured', time.time() < aviso, visto)
        if k != antes:
            log('estado: ' + st)
            if k[1]:
                pintar(t('ojo'), t('ojo2'), E['ojo'], '', t('b'))
            elif k[0]:
                pintar(t('si'), t('si2'), E['bien'], t('pie'), t('b'))
            elif visto:
                pintar(t('solt'), t('solt2'), None, '', t('b'))
            else:
                pintar(t('cable'), t('cable2'), None, '', t('b'))
            antes = k
        b = boton(300)
        if os.path.exists(T + '/salir'):   # solo para pruebas
            os.remove(T + '/salir'); b = 'b'
        if b == 'b':
            if st != 'configured' or time.time() < aviso:
                log('salida con B (%s)' % st)
                break
            aviso = time.time() + 8
    pintar(t('fin'))

if __name__ == '__main__':
    try:
        correr()
    except Exception as e:
        import traceback
        log('ERROR ' + traceback.format_exc())
        sys.exit(1)
