import subprocess,time,sys,os
A=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(os.path.dirname(A),'ports/filtros/barra'))
import r36s_avisos as R
def estado():
    t=open('/sys/kernel/debug/dri/0/state').read(); r=[]
    for b in t.split('plane[')[1:]:
        l=b.split('\n'); r.append([l[0]]+[x.strip() for x in l[1:12] if x.strip().split('=')[0] in('fb','crtc-pos','zpos','normalized-zpos','allocated by')])
    return r
b=R.Barra(); print('sin nadie:',b.mostrar(0,50))
j=subprocess.Popen([os.path.join(A,'juego'),'retroarch1','9']); time.sleep(2)
t=time.time(); print('mostrar',b.mostrar(0,50),'%.0f ms'%((time.time()-t)*1e3)); [print('  ',e) for e in estado()]
t=time.time(); ok=[b.mostrar(i//20%2,i*2) for i in range(40)]; print('40 cambios',all(ok),'%.1f ms c/u'%((time.time()-t)*25)); print('fb',b.fb)
time.sleep(.5); b.ocultar(); [print('  oculta',e) for e in estado()]
print('otra vez',b.mostrar(1,80)); print('fds abiertos a la pantalla:',[os.readlink('/proc/self/fd/'+f) for f in os.listdir('/proc/self/fd') if os.path.islink('/proc/self/fd/'+f) and 'dri' in os.readlink('/proc/self/fd/'+f)])
j.wait()   # el juego se cierra con la barra visible
j=subprocess.Popen([os.path.join(A,'juego'),'menu2','3']); time.sleep(1); b.ocultar(); [print('  tras cerrar',e) for e in estado()]
print('segundo programa',b.mostrar(0,10)); time.sleep(.2); b.ocultar(); j.wait(); print('quejas',*b.quejas,sep='\n  ')
