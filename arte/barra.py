# Imprime el texto IMG que va dentro de r36s_avisos.py. Necesita: cairocffi
# Genera las 4 imagenes (volumen/brillo, vacia/llena) en BGRA premultiplicado
import cairocffi as c, math, zlib, base64
W,H=64,196
def pild(x,X,Y,w,h,r):
    x.new_sub_path(); x.arc(X+w-r,Y+r,r,-math.pi/2,0); x.arc(X+w-r,Y+h-r,r,0,math.pi/2); x.arc(X+r,Y+h-r,r,math.pi/2,math.pi); x.arc(X+r,Y+r,r,math.pi,1.5*math.pi); x.close_path()
def altavoz(x):
    x.translate(32,164); x.move_to(-10,-3.5); x.line_to(-6,-3.5); x.line_to(-1,-8); x.line_to(-1,8); x.line_to(-6,3.5); x.line_to(-10,3.5); x.close_path(); x.set_line_join(c.LINE_JOIN_ROUND); x.set_line_width(1.6); x.fill_preserve(); x.stroke()
    x.set_line_width(2); x.set_line_cap(c.LINE_CAP_ROUND)
    for r in (5,9.5): x.new_sub_path(); x.arc(0.5,0,r,-.85,.85); x.stroke()
def sol(x):
    x.translate(32,164); x.arc(0,0,4.6,0,7); x.fill(); x.set_line_width(2.2); x.set_line_cap(c.LINE_CAP_ROUND)
    for k in range(8): a=k*math.pi/4; x.move_to(8*math.cos(a),8*math.sin(a)); x.line_to(10*math.cos(a),10*math.sin(a)); x.stroke()
out=b''
for ico in (altavoz,sol):
    for lleno in (0,1):
        s=c.ImageSurface(c.FORMAT_ARGB32,W,H); x=c.Context(s)
        for k in range(8): pild(x,12-k,8-k+1,40+2*k,176+2*k,20+k); x.set_source_rgba(0,0,0,.028); x.fill()
        pild(x,12,8,40,176,20); x.set_operator(c.OPERATOR_SOURCE); x.set_source_rgba(*((1,1,1,.96) if lleno else (.13,.13,.15,.74))); x.fill()
        x.set_operator(c.OPERATOR_OVER); x.set_source_rgba(*((.28,.28,.32,1) if lleno else (1,1,1,.95))); x.save(); ico(x); x.restore()
        assert s.get_stride()==W*4; out+=bytes(s.get_data())
print(base64.b64encode(zlib.compress(out,9)).decode())
