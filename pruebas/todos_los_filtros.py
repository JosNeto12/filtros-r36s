# Abre todos los filtros que encuentre la app y dice cuantos se pueden ver.
# Uso (en una PC con Linux):
#   mkdir -p casa/.config/retroarch && git clone https://github.com/libretro/glsl-shaders casa/.config/retroarch/shaders
#   PRUEBA_CASA=$PWD/casa xvfb-run -s "-screen 0 640x480x24" python3 pruebas/todos_los_filtros.py
import ctypes as C, os, sys
A = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(A), 'ports/filtros'))
import filtros as F
from motor import Filtro
P = F.Pantalla()
s = [x for x in F.SISTEMAS if x[0] == 'snes'][0]
t = P.escena(s, 0)
todo = sorted({r for v in F.buscar()[0].values() for _, r in v})
bien = 0
for r in todo[:int(os.environ.get('MAXIMO', 0)) or None]:
    try:
        f = Filtro(P, F.externo(r))
        f.dibujar(t, 256, 224, 0, 0, 640, 480, 1)
        b = C.create_string_buffer(640 * 480 * 4)
        P.gl('glReadPixels', 0, 0, 640, 480, 0x1908, 0x1401, b)
        f.soltar()
        if max(max(b.raw[c::44]) for c in range(3)) < 12:
            raise ValueError('sale negro')
        bien += 1
    except Exception as e:
        print('NO ', r, str(e).replace('\n', ' ')[:120])
    while P.gl('glGetError'):
        pass
print('%d de %d' % (bien, len(todo)))
