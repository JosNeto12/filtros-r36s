// Juego falso: toma la pantalla y cambia de cuadro sin parar, como RetroArch
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <fcntl.h>
#include <unistd.h>
#include <errno.h>
#include <time.h>
#include <poll.h>
#include <xf86drm.h>
#include <xf86drmMode.h>
#include <drm_fourcc.h>
static int listo; static void fl(int f,unsigned s,unsigned a,unsigned b,void*d){listo=1;}
int main(int c,char**v){int fd=open("/dev/dri/card0",O_RDWR|O_CLOEXEC); if(fd<0){perror("abrir");return 1;} printf("%s maestro=%d\n",v[1],drmIsMaster(fd));
 drmModeRes*r=drmModeGetResources(fd); drmModeConnector*k=0; for(int i=0;i<r->count_connectors;i++){k=drmModeGetConnector(fd,r->connectors[i]); if(k->connection==1&&k->count_modes)break;}
 drmModeModeInfo m=k->modes[0]; for(int i=0;i<k->count_modes;i++) if(k->modes[i].hdisplay==640&&k->modes[i].vdisplay==480) m=k->modes[i];
 unsigned fb[2]; for(int i=0;i<2;i++){struct drm_mode_create_dumb d={.width=m.hdisplay,.height=m.vdisplay,.bpp=32}; drmIoctl(fd,DRM_IOCTL_MODE_CREATE_DUMB,&d); unsigned h[4]={d.handle},p[4]={d.pitch},o[4]={0}; drmModeAddFB2(fd,m.hdisplay,m.vdisplay,DRM_FORMAT_XRGB8888,h,p,o,&fb[i],0);}
 int e=drmModeSetCrtc(fd,r->crtcs[0],fb[0],0,0,&k->connector_id,1,&m); printf("%s modo %dx%d setcrtc=%d\n",v[1],m.hdisplay,m.vdisplay,e); fflush(stdout);
 time_t t0=time(0); int n=0,ocu=0,otro=0; double peor=0; struct timespec a,b; clock_gettime(1,&a);
 while(time(0)-t0<atoi(v[2])){listo=0; int q=drmModePageFlip(fd,r->crtcs[0],fb[n&1],DRM_MODE_PAGE_FLIP_EVENT,0); if(q==-EBUSY){ocu++;usleep(1000);continue;} if(q){otro++;usleep(1000);continue;}
  while(!listo){drmEventContext x={.version=2,.page_flip_handler=fl}; struct pollfd P={fd,POLLIN}; if(poll(&P,1,1000)<=0)break; drmHandleEvent(fd,&x);} n++; clock_gettime(1,&b); double d=(b.tv_sec-a.tv_sec)*1e3+(b.tv_nsec-a.tv_nsec)/1e6; if(d>peor)peor=d; a=b;}
 printf("%s cuadros=%d ocupado=%d otros=%d peor_cuadro=%.1fms\n",v[1],n,ocu,otro,peor); return 0;}
