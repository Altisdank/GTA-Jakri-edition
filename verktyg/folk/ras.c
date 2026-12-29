#include <math.h>
// tri raster: scr verts (x,y,z bigger nearer), attr: uv(2) nrm(3); tex W x W x3 uint8
void ras(int n,const int*F,const float*V,const float*UV,const float*N,const unsigned char*T,int TW,int w,int h,float*Z,unsigned char*O,const float*L,int mode,const unsigned char*vc){
 for(int i=0;i<n;i++){const int*t=F+3*i;const float*a=V+3*t[0],*b=V+3*t[1],*c=V+3*t[2];float d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]);
  if(d>=0&&!(mode&4))continue; if(fabsf(d)<1e-9)continue;
  int x0=fmaxf(0,floorf(fminf(a[0],fminf(b[0],c[0])))),x1=fminf(w-1,ceilf(fmaxf(a[0],fmaxf(b[0],c[0])))),y0=fmaxf(0,floorf(fminf(a[1],fminf(b[1],c[1])))),y1=fminf(h-1,ceilf(fmaxf(a[1],fmaxf(b[1],c[1]))));
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float u=((x-a[0])*(c[1]-a[1])-(c[0]-a[0])*(y-a[1]))/d,v=((b[0]-a[0])*(y-a[1])-(x-a[0])*(b[1]-a[1]))/d,q=1-u-v;if(u<0||v<0||q<0)continue;
   float z=q*a[2]+u*b[2]+v*c[2];int k=y*w+x;if(z<=Z[k])continue;Z[k]=z;
   float n3[3],l=0;for(int j=0;j<3;j++){n3[j]=q*N[3*t[0]+j]+u*N[3*t[1]+j]+v*N[3*t[2]+j];l+=n3[j]*n3[j];}l=sqrtf(l)+1e-9;float s=0;for(int j=0;j<3;j++)s+=n3[j]/l*L[j];
   float sh=(mode&2)?1:0.62f+0.22f*n3[1]/l+0.55f*fmaxf(0,s);
   if(d>0)sh*=.3;
   float col[3]={200,200,200};
   if(mode&1){float tu=(q*UV[2*t[0]]+u*UV[2*t[1]]+v*UV[2*t[2]])*TW-.5f,tv=(q*UV[2*t[0]+1]+u*UV[2*t[1]+1]+v*UV[2*t[2]+1])*TW-.5f;tu=fmaxf(0,fminf(TW-1.01f,tu));tv=fmaxf(0,fminf(TW-1.01f,tv));int iu=tu,iv=tv;float fu=tu-iu,fv=tv-iv;const unsigned char*p=T+3*(iv*TW+iu);for(int j=0;j<3;j++)col[j]=(p[j]*(1-fu)+p[3+j]*fu)*(1-fv)+(p[3*TW+j]*(1-fu)+p[3*TW+3+j]*fu)*fv;}
   else if(vc)for(int j=0;j<3;j++)col[j]=vc[3*t[0]+j]*q+vc[3*t[1]+j]*u+vc[3*t[2]+j]*v;
   for(int j=0;j<3;j++){float r=col[j]*sh;O[3*k+j]=r>255?255:r;}
  }}
}
