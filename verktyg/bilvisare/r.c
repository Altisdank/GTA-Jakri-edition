#include <math.h>
// v: n*3 view-space (x,y,z>0 depth), f focal px; out z, id, b1,b2 (perspective-correct)
void ras(const float*v,const int*t,int nt,int w,int h,float f,float*z,int*id,float*b){
 for(int i=0;i<nt;i++){const float*A=v+3*t[i*3],*B=v+3*t[i*3+1],*C=v+3*t[i*3+2]; if(A[2]<.05||B[2]<.05||C[2]<.05)continue;
  float x0=w*.5f+f*A[0]/A[2],y0=h*.5f-f*A[1]/A[2],x1=w*.5f+f*B[0]/B[2],y1=h*.5f-f*B[1]/B[2],x2=w*.5f+f*C[0]/C[2],y2=h*.5f-f*C[1]/C[2];
  float d=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0); if(fabsf(d)<1e-6f)continue;
  int a=(int)fmaxf(0,floorf(fminf(x0,fminf(x1,x2)))),e=(int)fminf(w-1,ceilf(fmaxf(x0,fmaxf(x1,x2)))),c=(int)fmaxf(0,floorf(fminf(y0,fminf(y1,y2)))),g=(int)fminf(h-1,ceilf(fmaxf(y0,fmaxf(y1,y2))));
  for(int y=c;y<=g;y++)for(int x=a;x<=e;x++){float px=x+.5f,py=y+.5f,u=((px-x0)*(y2-y0)-(x2-x0)*(py-y0))/d,q=((x1-x0)*(py-y0)-(px-x0)*(y1-y0))/d,s=1-u-q; if(u<-1e-5f||q<-1e-5f||s<-1e-5f)continue;
   float iz=s/A[2]+u/B[2]+q/C[2],zz=1/iz; int k=y*w+x; if(zz<z[k]){z[k]=zz;id[k]=i;b[k*2]=u/B[2]*zz;b[k*2+1]=q/C[2]*zz;}}}}
