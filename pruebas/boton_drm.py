# Boton y control falsos (uinput), juego falso en la pantalla DRM, y se revisa cada camino
import sys,os,time,threading,struct,fcntl,subprocess
A=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(os.path.dirname(A),'ports/filtros/barra')); os.chdir('/run')
import r36s_avisos as R, r36s_boton as B
def crear(nombre,teclas):
    f=os.open('/dev/uinput',os.O_WRONLY|os.O_NONBLOCK); fcntl.ioctl(f,0x40045564,1)
    for k in teclas: fcntl.ioctl(f,0x40045565,k)
    os.write(f,struct.pack('80sHHHHI',nombre,3,1,1,1,0)+bytes(4*64*4)); fcntl.ioctl(f,0x5501); return f
def ev(f,k,v): os.write(f,struct.pack('llHHi',0,0,1,k,v)+struct.pack('llHHi',0,0,0,0,0))
def toque(f,k,t=.08): ev(f,k,1); time.sleep(t); ev(f,k,0); time.sleep(.25)
pw=crear(b'rk8xx_pwrkey',[116]); pad=crear(b'GO-Super Gamepad',[0x130,0x131,0x133,0x134,0x220,0x221,0x222,0x223,0x2c3]); time.sleep(1)
print('aparatos',[(a if isinstance(a,str) else a[0]) for x in B.aparatos()[:2] for a in x])
otro={d:B.abrir(d,False) for d in B.aparatos()[0]+[d for d,_ in B.aparatos()[1]]}   # hace de ogage / del juego
def visto(): return {d:sum(1 for e in B.leer(f) if e[0]==1) for d,f in otro.items()}
j=subprocess.Popen([os.path.join(A,'juego'),'retroarch',sys.argv[1] if len(sys.argv)>1 else '40']); time.sleep(1.5)
def est(): return open('/proc/%d/stat'%j.pid).read().split(')')[1].split()[0]
def capa():
    t=open('/sys/kernel/debug/dri/0/state').read(); return [x.strip() for b in t.split('plane[')[2:] for x in b.split('\n') if 'crtc-pos' in x and '=0x0' not in x]
hecho=[]; b=R.Barra()
threading.Thread(target=B.atender,args=(b,lambda:hecho.append('reposo'),lambda:hecho.append('apagar')),daemon=True).start(); time.sleep(1); visto()
def paso(n): print('%-34s hecho=%s juego=%s capa=%s ven=%s'%(n,hecho,est(),capa(),visto())); hecho.clear()
toque(pw,116); paso('toque corto')
ev(pw,116,1); time.sleep(1.7); paso('1.7 s'); time.sleep(.6); paso('2.3 s: menu'); ev(pw,116,0)
print('barra con menu abierto ->',b.mostrar(0,50),capa())
toque(pad,0x221); toque(pad,0x130); time.sleep(.3); paso('derecha y B: cancelar')
def largo(): ev(pw,116,1); time.sleep(2.4); ev(pw,116,0); time.sleep(.1)
largo(); toque(pad,0x131); time.sleep(.3); paso('A en Reposo')
largo(); toque(pw,116); time.sleep(.3); paso('otro toque: cancelar')
toque(pad,0x133); paso('tras cerrar, el juego recibe X')
print('barra normal',b.mostrar(0,50),capa()); time.sleep(.2); b.ocultar()
ev(pad,0x2c3,1); toque(pw,116); ev(pad,0x2c3,0); paso('FN + toque')
largo(); toque(pad,0x221); toque(pad,0x131); time.sleep(.4); paso('Apagar + A')
print('quejas',*b.quejas,sep='\n  '); j.kill()
