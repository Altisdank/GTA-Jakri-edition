#include <math.h>
#include <stdlib.h>
// tri raster: scr n*3 (x,y,1/w), uv n*2, nor n*3(world), tex WxWx3 u8; out float rgb, zbuf
void ras(int nt,const int*f,const float*s,const float*uv,const float*nr,const unsigned char*tex,int TW,int w,int h,float*out,float*zb,int mode){
 for(int t=0;t<nt;t++){const int*q=f+3*t;const float*a=s+3*q[0],*b=s+3*q[1],*c=s+3*q[2];
  float d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]); if(d>=-1e-9f)continue; 
  int x0=floorf(fminf(a[0],fminf(b[0],c[0]))),x1=ceilf(fmaxf(a[0],fmaxf(b[0],c[0]))),y0=floorf(fminf(a[1],fminf(b[1],c[1]))),y1=ceilf(fmaxf(a[1],fmaxf(b[1],c[1])));
  if(x0<0)x0=0;if(y0<0)y0=0;if(x1>w-1)x1=w-1;if(y1>h-1)y1=h-1;
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float X=x+.5f,Y=y+.5f;
   float u=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d,v=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d,k=1-u-v; if(u<0||v<0||k<0)continue;
   float iz=k*a[2]+u*b[2]+v*c[2]; int p=y*w+x; if(iz<=zb[p])continue; zb[p]=iz; float ka=k*a[2]/iz,kb=u*b[2]/iz,kc=v*c[2]/iz;
   float n[3];for(int i=0;i<3;i++)n[i]=ka*nr[3*q[0]+i]+kb*nr[3*q[1]+i]+kc*nr[3*q[2]+i]; float l=sqrtf(n[0]*n[0]+n[1]*n[1]+n[2]*n[2])+1e-9f;for(int i=0;i<3;i++)n[i]/=l;
   float U=(ka*uv[2*q[0]]+kb*uv[2*q[1]]+kc*uv[2*q[2]])*TW-.5f,V=(ka*uv[2*q[0]+1]+kb*uv[2*q[1]+1]+kc*uv[2*q[2]+1])*TW-.5f;
   float sun=n[0]*.45f+n[1]*.6f+n[2]*.66f; if(sun<0)sun=0; float L=mode==2?1:.62f+.12f*n[1]+.62f*sun;
   for(int i=0;i<3;i++){float col=175;if(mode!=1){int xi=floorf(U),yi=floorf(V);float fx=U-xi,fy=V-yi;if(xi<0)xi=0;if(yi<0)yi=0;if(xi>TW-2)xi=TW-2;if(yi>TW-2)yi=TW-2;const unsigned char*T=tex+(yi*TW+xi)*3+i;col=(T[0]*(1-fx)+T[3]*fx)*(1-fy)+(T[TW*3]*(1-fx)+T[TW*3+3]*fx)*fy;}
    float g=powf(col/255,2.2f)*L; out[p*3+i]=powf(g<1?g:1,1/2.2f)*255;}
  }}}
