// pixel core of the free renderer: in-between frames from motion vectors, particles in HDR, film LUT.   gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC -o px.so px.c -lm
#include <math.h>
#include <string.h>
#include <stdlib.h>
#define CL(x,a,b) ((x)<(a)?(a):(x)>(b)?(b):(x))
// 0) Cycles averages vectors over the pixel: on silhouettes they are a mix of two surfaces. take the vector of the nearest clean pixel of the same surface
void clean(int w,int h,const float*z,const float*v,int nc,float*o){ unsigned char*e=calloc(w*h,1); memcpy(o,v,4*(size_t)nc*w*h);
  #pragma omp parallel for
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){ float d=z[y*w+x]; for(int j=-1;j<2;j++)for(int i=-1;i<2;i++){ int X=CL(x+i,0,w-1),Y=CL(y+j,0,h-1); if(fabsf(z[Y*w+X]-d)>fminf(d,z[Y*w+X])*.05f+.03f)e[y*w+x]=1; } }
  #pragma omp parallel for
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){ int i=y*w+x; if(!e[i])continue; float d=z[i],tol=d*.08f+.05f; int b=-1,bd=99; for(int q=-4;q<5;q++)for(int p=-4;p<5;p++){ int X=x+p,Y=y+q; if(X<0||Y<0||X>=w||Y>=h)continue; int j=Y*w+X,r=p*p+q*q; if(!e[j]&&fabsf(z[j]-d)<tol&&r<bd){bd=r;b=j;} } if(b>=0)for(int k=0;k<nc;k++)o[nc*i+k]=v[nc*b+k]; }
  free(e); }
// 1) carry the motion field of keyframe S to time s: every pixel moves by s*v, nearest surface wins. out f = (vx, vy) * dir, z = depth, n = weight
void field(int w,int h,const float*z,const float*v,float s,float dir,float*F,float*Z,float*N){
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){ int i=y*w+x; float d=z[i],vx=v[2*i],vy=v[2*i+1],tol=d*.04f+.02f,rx=0,ry=0,ux=0,uy=0;
    // growing surface: the step to the right / lower neighbour of the same surface is filled, so nothing near the lens falls apart into blocks
    if(x+1<w&&fabsf(z[i+1]-d)<tol){ rx=v[2*i+2]-vx; ry=v[2*i+3]-vy; } if(y+1<h&&fabsf(z[i+w]-d)<tol){ ux=v[2*(i+w)]-vx; uy=v[2*(i+w)+1]-vy; }
    float e=fmaxf(hypotf(1+s*rx,s*ry),hypotf(s*ux,1+s*uy)); int n=e>1.2f?(int)ceilf(e):1; if(n>14){n=1;rx=ry=ux=uy=0;}
    for(int q=0;q<n;q++)for(int p=0;p<n;p++){ float fu=(float)p/n,fv=(float)q/n,Vx=vx+fu*rx+fv*ux,Vy=vy+fu*ry+fv*uy,qx=x+fu+s*Vx,qy=y+fv+s*Vy; int x0=(int)floorf(qx),y0=(int)floorf(qy);
    for(int b=0;b<2;b++)for(int a=0;a<2;a++){ int X=x0+a,Y=y0+b; if(X<0||Y<0||X>=w||Y>=h)continue; float wx=1-fabsf(qx-X),wy=1-fabsf(qy-Y),k=wx*wy; if(k<.02f)continue; int j=Y*w+X;
      if(N[j]<=0||d<Z[j]*.97f-.01f){ F[2*j]=dir*Vx*k; F[2*j+1]=dir*Vy*k; Z[j]=d; N[j]=k; }
      else if(d<Z[j]*1.03f+.01f){ F[2*j]+=dir*Vx*k; F[2*j+1]+=dir*Vy*k; N[j]+=k; if(d<Z[j])Z[j]=d; } } } } }
void norm(int n,float*F,float*N){ for(int i=0;i<n;i++) if(N[i]>0){ F[2*i]/=N[i]; F[2*i+1]/=N[i]; } }
// cracks in a surface that grows on screen: opposite neighbours are both nearer and belong together
void crack(int w,int h,float*F,float*Z,float*N){ float*z=malloc(4*w*h),*f=malloc(8*w*h); for(int it=0;it<3;it++){ memcpy(z,Z,4*w*h); memcpy(f,F,8*w*h); int ch=0;
    #pragma omp parallel for reduction(+:ch)
    for(int y=1;y<h-1;y++)for(int x=1;x<w-1;x++){ int i=y*w+x; float d=N[i]>0?z[i]:1e9f; static const int o[4][2]={{1,0},{0,1},{1,1},{1,-1}}; float best=1e9; int bi=-1,bj=-1; for(int k=0;k<4;k++){ int a=i+o[k][0]+o[k][1]*w,b=i-o[k][0]-o[k][1]*w; if(N[a]<=0||N[b]<=0)continue; float m=fmaxf(z[a],z[b]); if(m<d*.95f-.02f&&fabsf(z[a]-z[b])<m*.06f+.03f&&m<best){best=m;bi=a;bj=b;} }
      if(bi>=0){ F[2*i]=.5f*(f[2*bi]+f[2*bj]);F[2*i+1]=.5f*(f[2*bi+1]+f[2*bj+1]);Z[i]=.5f*(z[bi]+z[bj]);N[i]=.01f;ch++; } } if(!ch)break; } free(z);free(f); }
// holes: take the farthest known neighbour (what was hidden is background), grow until closed
void fill(int w,int h,float*F,float*Z,float*N){ char*m=malloc(w*h); for(int it=0;it<64;it++){ int left=0; for(int i=0;i<w*h;i++)m[i]=N[i]>0;
    for(int y=0;y<h;y++)for(int x=0;x<w;x++){ int i=y*w+x; if(m[i])continue; int b=-1; for(int d=0;d<8;d++){ int X=x+"\0\1\2\0\2\0\1\2"[d]-1,Y=y+"\0\0\0\1\1\2\2\2"[d]-1; if(X<0||Y<0||X>=w||Y>=h)continue; int j=Y*w+X; if(m[j]&&(b<0||Z[j]>Z[b]))b=j; }
      if(b>=0){ F[2*i]=F[2*b];F[2*i+1]=F[2*b+1];Z[i]=Z[b];N[i]=1e-3f; } else left=1; } if(!left)break; } free(m); }
static inline float cu(float x){ x=fabsf(x); return x<1?(1.5f*x-2.5f)*x*x+1:x<2?((-.5f*x+2.5f)*x-4)*x+2:0; }
static void samp(int w,int h,const float*c,float x,float y,float*o){ int x0=(int)floorf(x),y0=(int)floorf(y); float fx=x-x0,fy=y-y0,wx[4],wy[4]; for(int k=0;k<4;k++){wx[k]=cu(fx+1-k);wy[k]=cu(fy+1-k);} float s[3]={0,0,0},mn[3]={1e9,1e9,1e9},mx[3]={-1e9,-1e9,-1e9};
  for(int b=0;b<4;b++){ int Y=CL(y0-1+b,0,h-1); for(int a=0;a<4;a++){ int X=CL(x0-1+a,0,w-1); const float*p=c+3*(Y*w+X); float k=wx[a]*wy[b]; for(int q=0;q<3;q++){ s[q]+=k*p[q]; if(a>0&&a<3&&b>0&&b<3){ if(p[q]<mn[q])mn[q]=p[q]; if(p[q]>mx[q])mx[q]=p[q]; } } } }
  for(int q=0;q<3;q++){ float r=(mx[q]-mn[q])*.12f; o[q]=CL(s[q],mn[q]-r,mx[q]+r); if(o[q]<0)o[q]=0; } }
static float zs(int w,int h,const float*z,float x,float y){ int X=CL((int)(x+.5f),0,w-1),Y=CL((int)(y+.5f),0,h-1); return z[Y*w+X]; }
static float zok(int w,int h,const float*z,float x,float y,float d){ if(x<-1||y<-1||x>w||y>h)return 0; float b=1e9,near=0,tol=d*.05f+.03f; int x0=(int)floorf(x),y0=(int)floorf(y); for(int j=-1;j<3;j++)for(int i=-1;i<3;i++){ float q=z[CL(y0+j,0,h-1)*w+CL(x0+i,0,w-1)]; if(q<d-2*tol)near=1; if(i>=0&&i<2&&j>=0&&j<2){ float e=fabsf(q-d); if(e<b)b=e; } } float r=b/tol; r=r<1?1:r<2?2-r:0; return near?r*.004f:r; }
// 2) colour of the in-between frame at time t on a W x H output grid (this is also the upscale: cubic, no ringing)
// where one key frame's picture ends it fades out instead of stopping at a line
static inline float rim(int w,int h,float x,float y){ float d=fminf(fminf(x,y),fminf(w-1-x,h-1-y))/30.f; d=CL(d,0,1); return d*d*(3-2*d)+.004f; }
void between(int w,int h,const float*cA,const float*zA,const float*cB,const float*zB,const float*F,const float*Z,float t,int W,int H,float*out,float*zo,float gain){
  float sx=(float)w/W,sy=(float)h/H;
  #pragma omp parallel for schedule(static)
  for(int Y=0;Y<H;Y++)for(int X=0;X<W;X++){ float x=(X+.5f)*sx-.5f,y=(Y+.5f)*sy-.5f; int x0=CL((int)floorf(x),0,w-2),y0=CL((int)floorf(y),0,h-2); float fx=CL(x-x0,0,1),fy=CL(y-y0,0,1); int nx=(int)(x+.5f),ny=(int)(y+.5f); nx=CL(nx,0,w-1);ny=CL(ny,0,h-1); float d=Z[ny*w+nx],vx=0,vy=0,s=0;
    for(int b=0;b<2;b++)for(int a=0;a<2;a++){ int j=(y0+b)*w+x0+a; float k=(a?fx:1-fx)*(b?fy:1-fy)+1e-4f; if(fabsf(Z[j]-d)>d*.05f+.03f)k*=1e-3f; vx+=F[2*j]*k; vy+=F[2*j+1]*k; s+=k; } vx/=s;vy/=s;
    float ax=x-t*vx,ay=y-t*vy,bx=x+(1-t)*vx,by=y+(1-t)*vy,ka=zok(w,h,zA,ax,ay,d)*(1-t),kb=zok(w,h,zB,bx,by,d)*t; ka*=rim(w,h,ax,ay);kb*=rim(w,h,bx,by); if(ka+kb<1e-6f){ka=1-t;kb=t;} float a[3],b[3]; if(ka>0)samp(w,h,cA,ax,ay,a); else a[0]=a[1]=a[2]=0; if(kb>0)samp(w,h,cB,bx,by,b); else b[0]=b[1]=b[2]=0;
    float*o=out+3*(Y*W+X); for(int q=0;q<3;q++)o[q]+=gain*(ka*a[q]+kb*b[q])/(ka+kb); if(zo)zo[Y*W+X]=d; } }
// 3) temporal denoise: neighbour keyframe seen from this one (v = this -> neighbour), clamped to the local colour range
void steady(int w,int h,const float*c,const float*z,const float*v,const float*cn,const float*zn,float k,float*acc,float*wa){
  #pragma omp parallel for schedule(static)
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){ int i=y*w+x; float X=x+v[2*i],Y=y+v[2*i+1]; float g=zok(w,h,zn,X,Y,z[i])*k; if(X<0||Y<0||X>w-1||Y>h-1)g=0; if(g<=0)continue; float o[3]; samp(w,h,cn,X,Y,o); for(int q=0;q<3;q++){ float m=0,s=0; int n=0; for(int b=-2;b<3;b++)for(int a=-2;a<3;a++){ int A=x+a,B=y+b; if(A<0||B<0||A>=w||B>=h)continue; float p=c[3*(B*w+A)+q]; m+=p;s+=p*p;n++; } m/=n; s=sqrtf(fmaxf(0,s/n-m*m)); o[q]=CL(o[q],m-1.6f*s-.02f*m,m+1.6f*s+.02f*m); acc[3*i+q]+=o[q]*g; } wa[i]+=g; } }
// 4) particles. streaks: n x (x0 y0 x1 y1 r0 r1 r g b z soft)  additive capsules, hidden behind the depth buffer
void streaks(int W,int H,float*im,const float*zb,int n,const float*p){
  #pragma omp parallel
  { 
  #pragma omp for schedule(static,1)
  for(int band=0;band<16;band++){ int Y0=H*band/16,Y1=H*(band+1)/16; for(int i=0;i<n;i++){ const float*q=p+11*i; float r=fmaxf(q[4],q[5]),so=q[10],R=r*(1+so)+1; int y0=(int)floorf(fminf(q[1],q[3])-R),y1=(int)ceilf(fmaxf(q[1],q[3])+R),x0=(int)floorf(fminf(q[0],q[2])-R),x1=(int)ceilf(fmaxf(q[0],q[2])+R); y0=CL(y0,Y0,Y1);y1=CL(y1,Y0-1,Y1-1);x0=CL(x0,0,W);x1=CL(x1,-1,W-1); float dx=q[2]-q[0],dy=q[3]-q[1],l2=dx*dx+dy*dy+1e-9f;
      for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){ int j=y*W+x; if(zb&&zb[j]<q[9])continue; float u=((x+.5f-q[0])*dx+(y+.5f-q[1])*dy)/l2; u=CL(u,0,1); float ex=x+.5f-q[0]-u*dx,ey=y+.5f-q[1]-u*dy,d=sqrtf(ex*ex+ey*ey),rr=q[4]+(q[5]-q[4])*u,a; if(so<=0){ a=rr+.5f-d; a=CL(a,0,1); if(rr<.5f)a=CL(1-d,0,1)*rr*2; } else { a=d/(rr*(1+so)+1e-6f); a=a<1?(1-a*a)*(1-a*a):0; } if(a<=0)continue; float*o=im+3*j; o[0]+=q[6]*a;o[1]+=q[7]*a;o[2]+=q[8]*a; } } } } }
// sprites: n x (x y rx ry cos sin r g b alpha z layer add)  tex = L x T x T float (0..1). add=1 light, 0 smoke. painter's order
void sprites(int W,int H,float*im,const float*zb,int n,const float*p,int T,const float*tex,float softz){
  #pragma omp parallel for schedule(static,1)
  for(int band=0;band<16;band++){ int Y0=H*band/16,Y1=H*(band+1)/16; for(int i=0;i<n;i++){ const float*q=p+13*i; float R=fmaxf(q[2],q[3])*1.42f; int y0=CL((int)(q[1]-R),Y0,Y1),y1=CL((int)(q[1]+R)+1,Y0-1,Y1-1),x0=CL((int)(q[0]-R),0,W),x1=CL((int)(q[0]+R)+1,-1,W-1); const float*t=tex+(int)q[11]*T*T;
      for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){ int j=y*W+x; float vis=1; if(zb){ vis=(zb[j]-q[10])/softz+.5f; vis=CL(vis,0,1); if(vis<=0)continue; } float ex=x+.5f-q[0],ey=y+.5f-q[1],u=(ex*q[4]+ey*q[5])/q[2],v=(-ex*q[5]+ey*q[4])/q[3]; if(u<=-1||u>=1||v<=-1||v>=1)continue; float fu=(u*.5f+.5f)*(T-1),fv=(v*.5f+.5f)*(T-1); int a=(int)fu,b=(int)fv; fu-=a;fv-=b; a=CL(a,0,T-2);b=CL(b,0,T-2); float s=(t[b*T+a]*(1-fu)+t[b*T+a+1]*fu)*(1-fv)+(t[(b+1)*T+a]*(1-fu)+t[(b+1)*T+a+1]*fu)*fv; s*=q[9]*vis; if(s<=0)continue; float*o=im+3*j; if(q[12]>0){o[0]+=q[6]*s;o[1]+=q[7]*s;o[2]+=q[8]*s;} else { s=CL(s,0,1); o[0]+=(q[6]-o[0])*s;o[1]+=(q[7]-o[1])*s;o[2]+=(q[8]-o[2])*s; } } } } }
// 5) film look: log2 shaper + 3D LUT (n^3 x 3, blue slowest) -> 8 bit with dither
void film(int npx,const float*im,const float*lut,int n,float lo,float hi,unsigned char*o,const float*dither){
  #pragma omp parallel for schedule(static)
  for(int i=0;i<npx;i++){ float c[3]; int k[3]; for(int q=0;q<3;q++){ float x=fmaxf(im[3*i+q],1e-6f); float u=(log2f(x/.18f)-lo)/(hi-lo)*(n-1); u=CL(u,0,n-1.001f); k[q]=(int)u; c[q]=u-k[q]; }
    for(int q=0;q<3;q++){ float s=0; for(int b=0;b<8;b++){ int r=k[0]+(b&1),g=k[1]+((b>>1)&1),l=k[2]+(b>>2); s+=lut[3*((l*n+g)*n+r)+q]*((b&1)?c[0]:1-c[0])*(((b>>1)&1)?c[1]:1-c[1])*((b>>2)?c[2]:1-c[2]); } s=s*255+dither[(i*7+q*13)&65535]; o[3*i+q]=(unsigned char)CL(s+.5f,0,255); } } }
/* smooths the stair steps on edges of the finished 8-bit picture (after Lottes, FXAA 3.11) */
static inline float bl(int w,int h,const float*l,float x,float y){ int a=(int)floorf(x),b=(int)floorf(y); float u=x-a,v=y-b; int x0=CL(a,0,w-1),x1=CL(a+1,0,w-1),y0=CL(b,0,h-1),y1=CL(b+1,0,h-1); return (l[y0*w+x0]*(1-u)+l[y0*w+x1]*u)*(1-v)+(l[y1*w+x0]*(1-u)+l[y1*w+x1]*u)*v; }
void aa(int w,int h,const unsigned char*in,unsigned char*o,float sub){
  float*l=malloc(4L*w*h); static const float Q[12]={1,1,1,1,1,1.5f,2,2,2,2,4,8};
  #pragma omp parallel for schedule(static)
  for(int i=0;i<w*h;i++) l[i]=(in[3*i]*.299f+in[3*i+1]*.587f+in[3*i+2]*.114f)/255;
  #define LU(X,Y) l[CL(Y,0,h-1)*w+CL(X,0,w-1)]
  #pragma omp parallel for schedule(dynamic,16)
  for(int y=0;y<h;y++) for(int x=0;x<w;x++){ int i=y*w+x; memcpy(o+3*i,in+3*i,3);
    float M=l[i],S=LU(x,y+1),N=LU(x,y-1),E=LU(x+1,y),W=LU(x-1,y),mx=fmaxf(M,fmaxf(fmaxf(S,N),fmaxf(E,W))),mn=fminf(M,fminf(fminf(S,N),fminf(E,W))),r=mx-mn;
    if(r<fmaxf(.05f,mx*.125f)) continue;
    float NW=LU(x-1,y-1),NE=LU(x+1,y-1),SW=LU(x-1,y+1),SE=LU(x+1,y+1);
    int hz=fabsf(NW+SW-2*W)+2*fabsf(N+S-2*M)+fabsf(NE+SE-2*E)>=fabsf(NW+NE-2*N)+2*fabsf(W+E-2*M)+fabsf(SW+SE-2*S);
    float l1=hz?N:W,l2=hz?S:E,a1=fabsf(l1-M),a2=fabsf(l2-M),g=.25f*fmaxf(a1,a2),st=a1>=a2?-1:1,la=.5f*((a1>=a2?l1:l2)+M);
    float px=x+(hz?0:st*.5f),py=y+(hz?st*.5f:0),dx=hz?1:0,dy=hz?0:1,p1=1,p2=1,e1=bl(w,h,l,px-dx,py-dy)-la,e2=bl(w,h,l,px+dx,py+dy)-la; int r1=fabsf(e1)>=g,r2=fabsf(e2)>=g;
    for(int k=1;k<12&&!(r1&&r2);k++){ if(!r1){ p1+=Q[k]; e1=bl(w,h,l,px-dx*p1,py-dy*p1)-la; r1=fabsf(e1)>=g; } if(!r2){ p2+=Q[k]; e2=bl(w,h,l,px+dx*p2,py+dy*p2)-la; r2=fabsf(e2)>=g; } }
    float fo=.5f-fminf(p1,p2)/(p1+p2); if(((p1<p2?e1:e2)<0)==(M<la)) fo=0;
    float s=CL(fabsf((2*(N+S+E+W)+NW+NE+SW+SE)/12-M)/r,0,1); s=(3-2*s)*s*s; s=s*s*sub; fo=fmaxf(fo,s);
    float fx=x+(hz?0:fo*st),fy=y+(hz?fo*st:0); int a=(int)floorf(fx),b=(int)floorf(fy); float u=fx-a,v=fy-b; int x0=CL(a,0,w-1),x1=CL(a+1,0,w-1),y0=CL(b,0,h-1),y1=CL(b+1,0,h-1);
    for(int c=0;c<3;c++) o[3*i+c]=(unsigned char)((in[3*(y0*w+x0)+c]*(1-u)+in[3*(y0*w+x1)+c]*u)*(1-v)+(in[3*(y1*w+x0)+c]*(1-u)+in[3*(y1*w+x1)+c]*u)*v+.5f); }
  free(l); }
