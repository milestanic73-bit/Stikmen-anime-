// pixel core of the free renderer: in-between frames from motion vectors, particles in HDR, film LUT.   gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC -o px.so px.c -lm
#include <math.h>
#include <string.h>
#include <stdlib.h>
static inline float hyp(float a,float b){ return sqrtf(a*a+b*b); }
#define hypotf hyp
#define CL(x,a,b) ((x)<(a)?(a):(x)>(b)?(b):(x))
// two things can be at nearly the same distance (a bumper half a metre above the road seen from the air, an arm before the chest, two legs passing): there the motion tells them apart
static inline float apart(float ax,float ay,float bx,float by){ float p=ax*ax+ay*ay,q=bx*bx+by*by; return hypotf(ax-bx,ay-by)/(1.6f+.08f*sqrtf(p>q?p:q)); }
// 0) Cycles averages vectors over the pixel: on silhouettes they are a mix of two surfaces. take the vector of the nearest clean pixel of the same surface
#define FAR_(a,b) (fabsf((a)-(b))>fminf(a,b)*.05f+.03f)
void clean(int w,int h,float*z0,const float*v,int nc,float*o){ unsigned char*e=calloc(w*h,1); float*z=malloc(4L*w*h); memcpy(z,z0,4L*w*h); memcpy(o,v,4*(size_t)nc*w*h);
  // the depth of an edge is dithered (every sample hits one side or the other): a pixel whose own surface lies on one side of it only and is outnumbered goes with the others. a line has its own kind on both sides and stays
  for(int it=0;it<2;it++){ memcpy(z,z0,4L*w*h);
  #pragma omp parallel for schedule(static)
  for(int y=2;y<h-2;y++)for(int x=2;x<w-2;x++){ int i=y*w+x,n=0,n3=0; float d=z[i],tol=d*.05f+.03f,mx=0,my=0; if(!(FAR_(d,z[i-1])||FAR_(d,z[i+1])||FAR_(d,z[i-w])||FAR_(d,z[i+w])))continue; for(int q=-2;q<3;q++)for(int p=-2;p<3;p++)if((p||q)&&fabsf(z[i+q*w+p]-d)<tol){ n++;mx+=p;my+=q; if(abs(p)<2&&abs(q)<2)n3++; } if(n3>3||(n>0&&mx*mx+my*my<.36f*n*n))continue; float s[8]; int k=0; for(int q=-1;q<2;q++)for(int p=-1;p<2;p++)if(p||q){ float u=z[i+q*w+p]; int a=k++; while(a>0&&s[a-1]>u){s[a]=s[a-1];a--;} s[a]=u; } z0[i]=s[n3?(fabsf(s[1]-d)<tol?6:1):4]; } }
  // a gap one pixel wide between two parts of the same thing is dashes in the depth: it goes with the thing
  memcpy(z,z0,4L*w*h);
  #pragma omp parallel for schedule(static)
  for(int y=1;y<h-1;y++)for(int x=1;x<w-1;x++){ int i=y*w+x; static const int g[4][2]={{0,1},{1,0},{1,1},{1,-1}}; for(int k=0;k<4;k++){ int s=g[k][0]+g[k][1]*w; float p=z[i-s],q=z[i+s],m=fmaxf(p,q); if(m<z[i]*.93f-.03f&&fabsf(p-q)<m*.03f+.02f){ z0[i]=.5f*(p+q); break; } } }
  memcpy(z,z0,4L*w*h);
  { unsigned char*a=calloc(w*h,1);   // e: closer than five pixels to an edge of the depth
  #pragma omp parallel for schedule(static)
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){ int i=y*w+x; if(!((x&&FAR_(z[i],z[i-1]))||(x+1<w&&FAR_(z[i],z[i+1]))||(y&&FAR_(z[i],z[i-w]))||(y+1<h&&FAR_(z[i],z[i+w]))))continue; float r=0; /* both sides move alike: nothing to repair */ for(int p=-3;p<4;p++)for(int k=0;k<2;k++){ int X=CL(x+(k?0:p),0,w-1),Y=CL(y+(k?p:0),0,h-1),j=Y*w+X; for(int c=0;c<nc;c++)r=fmaxf(r,fabsf(v[nc*j+c]-v[nc*i+c])); } if(r>1.5f) for(int p=-4;p<5;p++)if(x+p>=0&&x+p<w)a[i+p]=1; }
  #pragma omp parallel for schedule(static)
  for(int y=0;y<h;y++)for(int x=0;x<w;x++)for(int q=-4;q<5;q++)if(y+q>=0&&y+q<h&&a[(y+q)*w+x]){e[y*w+x]=1;break;}
  free(a); }
  // the pixel filter and the blur of the lens mix the motion of both sides some pixels deep, and a mixed vector always lies between the two motions. what a surface really does is read on clean ground of its own near by (a thin thing has none: there it is the vector farthest from the motion of the other side). a pixel that says something else takes the vector of the nearest one that does not
  static short O[700][3]; static int nO=0; if(!nO){ for(int q=-12;q<13;q++)for(int p=-12;p<13;p++){ int r=p*p+q*q; if(r>145)continue; int k=nO++; while(k>0&&O[k-1][2]>r){memcpy(O[k],O[k-1],6);k--;} O[k][0]=p;O[k][1]=q;O[k][2]=r; } }
  #pragma omp parallel for schedule(dynamic,8)
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){ int i=y*w+x; if(!e[i])continue; float d=z[i];
    for(int go=0;go<2;go++){ float tol=d*.08f+.05f,s[4]={0,0,0,0},u[4]={0,0,0,0}; int n=0,m=0,k3=0,b3=-1,b=-1; for(int k=0;k<nO&&(k<113||b<0);k++){ int X=x+O[k][0],Y=y+O[k][1]; if(X<0||Y<0||X>=w||Y>=h)continue; int j=Y*w+X; if(fabsf(z[j]-d)<tol){ if(b<0&&!e[j])b=j; if(k<113){ n++; k3+=O[k][2]<9; for(int q=0;q<nc;q++)s[q]+=v[nc*j+q]; } } else if(k<113){ m++; if(b3<0)b3=j; for(int q=0;q<nc;q++)u[q]+=v[nc*j+q]; } }
      if(!go&&k3<5&&b3>=0){ d=z0[i]=z[b3]; continue; } /* hardly any of its kind around: a depth between two surfaces, it goes with its neighbour */
      if(!m||!n)break;
      for(int c=0;c<nc;c+=2){ float px,py,gx=u[c]/m,gy=u[c+1]/m; if(b>=0){px=v[nc*b+c];py=v[nc*b+c+1];} else { gx-=s[c]/n;gy-=s[c+1]/n; float g=hypotf(gx,gy)+1e-6f,best=1e9f; int a=i; if(g>=1)for(int k=0;k<113;k++){ int X=x+O[k][0],Y=y+O[k][1]; if(X<0||Y<0||X>=w||Y>=h)continue; int j=Y*w+X; if(fabsf(z[j]-d)>=tol)continue; float q=(v[nc*j+c]*gx+v[nc*j+c+1]*gy)/g+.05f*g*sqrtf(O[k][2]); if(q<best){best=q;a=j;} } px=v[nc*a+c];py=v[nc*a+c+1]; gx=u[c]/m;gy=u[c+1]/m; }
        float lim=.1f*hypotf(gx-px,gy-py)+.8f; int a=-1; for(int k=0;k<113;k++){ int X=x+O[k][0],Y=y+O[k][1]; if(X<0||Y<0||X>=w||Y>=h)continue; int j=Y*w+X; if(fabsf(z[j]-d)<tol&&hypotf(v[nc*j+c]-px,v[nc*j+c+1]-py)<lim){a=j;break;} }
        if(a>=0){o[nc*i+c]=v[nc*a+c];o[nc*i+c+1]=v[nc*a+c+1];} else {o[nc*i+c]=px;o[nc*i+c+1]=py;} } break; } }
  free(e);free(z); }
// a step of the motion much greater than beside it: there one thing ends and another begins, even at the same distance. between pixel x,y and its neighbour X,Y = 1,0 or 0,1
#define DV(a,b) hypotf(v[2*(a)]-v[2*(b)],v[2*(a)+1]-v[2*(b)+1])
static inline int cut(int w,int h,const float*v,int x,int y,int X,int Y){ int i=y*w+x,s=Y*w+X,n=X?x:y,m=X?w:h; float g=DV(i,i+s); if(g<1.5f)return 0; float l=n>=4?DV(i-3*s,i-4*s):0,r=n+5<m?DV(i+4*s,i+5*s):0; return g>1.2f+2.5f*fmaxf(l,r); }
// such an edge without a step in the depth (clean() does the others): the vectors on it are a mix of both sides. a pixel there takes the vector of the clean ground near by whose depth (and motion) fits it best
#define FAR2(a,b) (fabsf((a)-(b))>fminf(a,b)*.085f+.05f)
void rims(int w,int h,const float*z,float*v){ unsigned char*a=calloc(w*h,1),*e=calloc(w*h,1); float*o=malloc(8L*w*h); memcpy(o,v,8L*w*h);
  #pragma omp parallel for schedule(static)
  for(int y=1;y<h-2;y++)for(int x=1;x<w-2;x++){ int i=y*w+x; for(int k=0;k<2;k++){ int s=k?w:1; if(cut(w,h,v,x,y,!k,k)&&!FAR2(z[i-s],z[i])&&!FAR2(z[i],z[i+s])&&!FAR2(z[i+s],z[i+2*s])){a[i]|=1<<k;} } }
  #pragma omp parallel for schedule(static)
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){ int i=y*w+x; for(int p=-2;p<2&&!e[i];p++){ if(x+p>=0&&x+p<w&&(a[i+p]&1))e[i]=1; if(y+p>=0&&y+p<h&&(a[i+p*w]&2))e[i]=1; } }
  #pragma omp parallel for schedule(dynamic,8)
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){ int i=y*w+x; if(!e[i])continue; float d=z[i],tol=d*.05f+.03f,best=1e9f,g=1; int b=-1; for(int q=-6;q<7;q++)for(int p=-6;p<7;p++){ int X=x+p,Y=y+q; if(p*p+q*q>37||X<0||Y<0||X>=w||Y>=h)continue; int j=Y*w+X; if(!e[j])g=fmaxf(g,DV(i,j)); }
    for(int q=-6;q<7;q++)for(int p=-6;p<7;p++){ int X=x+p,Y=y+q; if(p*p+q*q>37||X<0||Y<0||X>=w||Y>=h)continue; int j=Y*w+X; if(e[j]||fabsf(z[j]-d)>tol)continue; float c=fabsf(z[j]-d)/tol*4+DV(i,j)/g+.06f*sqrtf(p*p+q*q); if(c<best){best=c;b=j;} } if(b>=0){o[2*i]=v[2*b];o[2*i+1]=v[2*b+1];} }
  memcpy(v,o,8L*w*h); free(a);free(e);free(o); }
// what stands still in the world moves on the picture as the camera's path and its depth say, exactly, however thin it is. R: that motion for every pixel, v: the traced vectors. where the traced ones of a surface agree with R, or lie between R of this surface and R of the one next to it (mixed at the rim), the surface stands still and takes R
void still(int w,int h,const float*z,const float*v,const float*R,float*o){ unsigned char*s=calloc(w*h,1);
  #pragma omp parallel for schedule(dynamic,16)
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){ int i=y*w+x; float d=z[i],rx=R[2*i],ry=R[2*i+1],ux=v[2*i]-rx,uy=v[2*i+1]-ry,lim=.015f*hypotf(rx,ry)+.5f,tol=d*.05f+.03f; if(hypotf(ux,uy)<lim){s[i]=2;continue;}
    for(int q=-4;q<5&&!s[i];q++)for(int p=-4;p<5;p++){ int X=x+p,Y=y+q; if(X<0||Y<0||X>=w||Y>=h)continue; int j=Y*w+X; if(fabsf(z[j]-d)<tol)continue; float gx=R[2*j]-rx,gy=R[2*j+1]-ry,g=gx*gx+gy*gy; if(g<1)continue; float k=CL((ux*gx+uy*gy)/g,0,1); if(hypotf(ux-k*gx,uy-k*gy)<lim+.04f*sqrtf(g)){s[i]=1;break;} } }
  // a rim between the two only counts when its own surface stands still further in: a man who walks beside the camera moves by something between the ground at his distance and the hills behind him, and his outline would stay behind
  { unsigned char*g=malloc(w*h); memcpy(g,s,w*h); float C[16][2]; for(int a=0;a<16;a++){C[a][0]=cosf(a*.3926991f);C[a][1]=sinf(a*.3926991f);}
  #pragma omp parallel for schedule(dynamic,16)
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){ int i=y*w+x,m=0,f=0; if(g[i]!=1)continue; float tol=z[i]*.05f+.03f; for(int r=1;r<42&&m+f<6;r+=r<16?1:4)for(int a=0;a<16;a++){ int X=x+(int)lroundf(r*C[a][0]),Y=y+(int)lroundf(r*C[a][1]); if(X<0||Y<0||X>=w||Y>=h)continue; int j=Y*w+X; if(fabsf(z[j]-z[i])>=tol)continue; m+=g[j]==0; f+=g[j]==2; } if(m+f>5&&m>f)s[i]=0; }
  free(g); }
  #pragma omp parallel for schedule(dynamic,16)
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){ int i=y*w+x,n=0,k=0; float tol=z[i]*.05f+.03f; for(int q=-5;q<6;q++)for(int p=-5;p<6;p++){ int X=x+p,Y=y+q; if(p*p+q*q>30||X<0||Y<0||X>=w||Y>=h)continue; int j=Y*w+X; if(fabsf(z[j]-z[i])>=tol)continue; n++; k+=s[j]>0; } if(k<.65f*n)continue; if(!s[i]&&apart(v[2*i],v[2*i+1],R[2*i],R[2*i+1])>2&&x&&y&&x<w-1&&y<h-1){ int g=0; for(int q=-1;q<2;q++)for(int p=-1;p<2;p++){ int j=i+q*w+p; g+=hypotf(v[2*j]-v[2*i],v[2*j+1]-v[2*i+1])<1; } if(g>4)continue; } o[2*i]=R[2*i];o[2*i+1]=R[2*i+1]; }
  free(s); }
// a pixel at the rim of something shows both sides. counted as background it stays behind when the thing moves on fast and draws a ghost of its outline: for the pictures in between it takes the colour of clean ground beside it
void unmix(int w,int h,const float*c,const float*z,const float*vn,const float*vp,float*o){ float*m=calloc(w*h,4); memcpy(o,c,12L*w*h);
  #pragma omp parallel for schedule(static)
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){ int i=y*w+x; float d=z[i]*.95f-.03f,r=0; for(int q=-3;q<4;q++)for(int p=-3;p<4;p++){ int X=x+p,Y=y+q; if(X<0||Y<0||X>=w||Y>=h)continue; int j=Y*w+X; if(z[j]<z[i]*.996f){ float a=hypotf(vn[2*i]-vn[2*j],vn[2*i+1]-vn[2*j+1]),b=hypotf(vp[2*i]-vp[2*j],vp[2*i+1]-vp[2*j+1]),g=fmaxf(a,b); if(z[j]<d)r=fmaxf(r,fmaxf(g,.01f)); else if(g>5+.1f*hypotf(vn[2*i],vn[2*i+1]))r=fmaxf(r,g); } } m[i]=r; }
  #pragma omp parallel for schedule(static)
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){ int i=y*w+x; float k=CL((m[i]-6)/8,0,1); if(k<=0)continue; float tol=z[i]*.08f+.05f; int b=-1,bd=65; for(int q=-8;q<9;q++)for(int p=-8;p<9;p++){ int X=x+p,Y=y+q,r=p*p+q*q; if(r>=bd||X<0||Y<0||X>=w||Y>=h)continue; int j=Y*w+X; if(m[j]<=0&&fabsf(z[j]-z[i])<tol&&apart(vn[2*j],vn[2*j+1],vn[2*i],vn[2*i+1])<2){bd=r;b=j;} } if(b>=0)for(int q=0;q<3;q++)o[3*i+q]+=(c[3*b+q]-c[3*i+q])*k; }
  free(m); }
// 1) carry the motion field of keyframe S to time s: every pixel moves by s*v, nearest surface wins. out f = (vx, vy) * dir, z = depth, n = weight
void field(int w,int h,const float*z,const float*v,float s,float dir,float*F,float*Z,float*N){
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){ int i=y*w+x; float d=z[i],vx=v[2*i],vy=v[2*i+1],tol=d*.04f+.02f,rx=0,ry=0,ux=0,uy=0;
    // growing surface: the step to the right / lower neighbour of the same surface is filled, so nothing near the lens falls apart into blocks
    if(x+1<w&&fabsf(z[i+1]-d)<tol&&!cut(w,h,v,x,y,1,0)){ rx=v[2*i+2]-vx; ry=v[2*i+3]-vy; } if(y+1<h&&fabsf(z[i+w]-d)<tol&&!cut(w,h,v,x,y,0,1)){ ux=v[2*(i+w)]-vx; uy=v[2*(i+w)+1]-vy; }
    float e=fmaxf(hypotf(1+s*rx,s*ry),hypotf(s*ux,1+s*uy)); int n=e>1.2f?(int)ceilf(e):1; if(n>14){n=1;rx=ry=ux=uy=0;}
    for(int q=0;q<n;q++)for(int p=0;p<n;p++){ float fu=(float)p/n,fv=(float)q/n,Vx=vx+fu*rx+fv*ux,Vy=vy+fu*ry+fv*uy,qx=x+fu+s*Vx,qy=y+fv+s*Vy; int x0=(int)floorf(qx),y0=(int)floorf(qy);
    for(int b=0;b<2;b++)for(int a=0;a<2;a++){ int X=x0+a,Y=y0+b; if(X<0||Y<0||X>=w||Y>=h)continue; float wx=1-fabsf(qx-X),wy=1-fabsf(qy-Y),k=wx*wy; if(k<.02f)continue; int j=Y*w+X;
      if(N[j]<=0||d<Z[j]*.97f-.01f){ F[2*j]=dir*Vx*k; F[2*j+1]=dir*Vy*k; Z[j]=d; N[j]=k; }
      else if(d<Z[j]*1.03f+.01f&&apart(dir*Vx,dir*Vy,F[2*j]/N[j],F[2*j+1]/N[j])>1){ if(d<Z[j]){ F[2*j]=dir*Vx*k; F[2*j+1]=dir*Vy*k; Z[j]=d; N[j]=k; } }
      else if(d<Z[j]*1.03f+.01f){ F[2*j]+=dir*Vx*k; F[2*j+1]+=dir*Vy*k; N[j]+=k; if(d<Z[j])Z[j]=d; } } } } }
void norm(int n,float*F,float*N){ for(int i=0;i<n;i++) if(N[i]>0){ F[2*i]/=N[i]; F[2*i+1]/=N[i]; } }
// cracks in a surface that grows on screen: opposite neighbours are both nearer and belong together
void crack(int w,int h,float*F,float*Z,float*N){ float*z=malloc(4*w*h),*f=malloc(8*w*h); for(int it=0;it<3;it++){ memcpy(z,Z,4*w*h); memcpy(f,F,8*w*h); int ch=0;
    #pragma omp parallel for reduction(+:ch)
    for(int y=1;y<h-1;y++)for(int x=1;x<w-1;x++){ int i=y*w+x; float d=N[i]>0?z[i]:1e9f; static const int o[4][2]={{1,0},{0,1},{1,1},{1,-1}}; float best=1e9; int bi=-1,bj=-1; for(int k=0;k<4;k++){ int a=i+o[k][0]+o[k][1]*w,b=i-o[k][0]-o[k][1]*w; if(N[a]<=0||N[b]<=0)continue; float m=fmaxf(z[a],z[b]); if(m<d*.95f-.02f&&fabsf(z[a]-z[b])<m*.06f+.03f&&m<best){best=m;bi=a;bj=b;} }
      if(bi>=0){ F[2*i]=.5f*(f[2*bi]+f[2*bj]);F[2*i+1]=.5f*(f[2*bi+1]+f[2*bj+1]);Z[i]=.5f*(z[bi]+z[bj]);N[i]=.01f;ch++; } } if(!ch)break; } free(z);free(f); }
// single pixels that flew off a rim: fewer than five of the 25 around are of their surface, so they join the surface most of them belong to (a rod or a line has five and more)
void specks(int w,int h,float*F,float*Z){ float*z=malloc(4L*w*h),*f=malloc(8L*w*h); memcpy(z,Z,4L*w*h); memcpy(f,F,8L*w*h);
  #pragma omp parallel for schedule(static)
  for(int y=2;y<h-2;y++)for(int x=2;x<w-2;x++){ int i=y*w+x,n=0; float d=z[i],tol=d*.06f+.03f; for(int q=-2;q<3;q++)for(int p=-2;p<3;p++)n+=fabsf(z[i+q*w+p]-d)<tol; if(n>4)continue; float s[25]; int k=0; for(int q=-2;q<3;q++)for(int p=-2;p<3;p++){ float v=z[i+q*w+p]; int a=k++; while(a>0&&s[a-1]>v){s[a]=s[a-1];a--;} s[a]=v; } float m=s[12],mt=m*.06f+.03f; int b=-1,bd=99; for(int q=-2;q<3;q++)for(int p=-2;p<3;p++){ int j=i+q*w+p,r=p*p+q*q; if(r&&r<bd&&fabsf(z[j]-m)<mt){bd=r;b=j;} } if(b>=0){Z[i]=z[b];F[2*i]=f[2*b];F[2*i+1]=f[2*b+1];} }
  free(z);free(f); }
// holes: take the farthest known neighbour (what was hidden is background), grow until closed
void fill(int w,int h,float*F,float*Z,float*N){ char*m=malloc(w*h); for(int it=0;it<64;it++){ int left=0; for(int i=0;i<w*h;i++)m[i]=N[i]>0;
    for(int y=0;y<h;y++)for(int x=0;x<w;x++){ int i=y*w+x; if(m[i])continue; int b=-1; for(int d=0;d<8;d++){ int X=x+"\0\1\2\0\2\0\1\2"[d]-1,Y=y+"\0\0\0\1\1\2\2\2"[d]-1; if(X<0||Y<0||X>=w||Y>=h)continue; int j=Y*w+X; if(m[j]&&(b<0||Z[j]>Z[b]))b=j; }
      if(b>=0){ F[2*i]=F[2*b];F[2*i+1]=F[2*b+1];Z[i]=Z[b];N[i]=1e-3f; } else left=1; } if(!left)break; } free(m); }
static inline float cu(float x){ x=fabsf(x); return x<1?(1.5f*x-2.5f)*x*x+1:x<2?((-.5f*x+2.5f)*x-4)*x+2:0; }
static void samp(int w,int h,const float*c,float x,float y,float*o){ int x0=(int)floorf(x),y0=(int)floorf(y); float fx=x-x0,fy=y-y0,wx[4],wy[4]; for(int k=0;k<4;k++){wx[k]=cu(fx+1-k);wy[k]=cu(fy+1-k);} float s[3]={0,0,0},mn[3]={1e9,1e9,1e9},mx[3]={-1e9,-1e9,-1e9};
  for(int b=0;b<4;b++){ int Y=CL(y0-1+b,0,h-1); for(int a=0;a<4;a++){ int X=CL(x0-1+a,0,w-1); const float*p=c+3*(Y*w+X); float k=wx[a]*wy[b]; for(int q=0;q<3;q++){ s[q]+=k*p[q]; if(a>0&&a<3&&b>0&&b<3){ if(p[q]<mn[q])mn[q]=p[q]; if(p[q]>mx[q])mx[q]=p[q]; } } } }
  for(int q=0;q<3;q++){ float r=(mx[q]-mn[q])*.12f; o[q]=CL(s[q],mn[q]-r,mx[q]+r); if(o[q]<0)o[q]=0; } }
static float zs(int w,int h,const float*z,float x,float y){ int X=CL((int)(x+.5f),0,w-1),Y=CL((int)(y+.5f),0,h-1); return z[Y*w+X]; }
static float zok0(int w,int h,const float*z,float x,float y,float d){ if(x<-1||y<-1||x>w||y>h)return 0; float b=1e9,near=0,tol=d*.05f+.03f; int x0=(int)floorf(x),y0=(int)floorf(y); for(int j=-1;j<3;j++)for(int i=-1;i<3;i++){ float q=z[CL(y0+j,0,h-1)*w+CL(x0+i,0,w-1)]; if(q<d-2*tol)near=1; if(i>=0&&i<2&&j>=0&&j<2){ float e=fabsf(q-d); if(e<b)b=e; } } float r=b/tol; r=r<1?1:r<2?2-r:0; return near?r*.004f:r; }
// does the key frame (depth z, vectors v, sg = direction) show at x,y the surface of depth d that moves by vx,vy? 1 yes .. 0 no, next to nearly nothing where something nearer begins
static float zok(int w,int h,const float*z,const float*v,float sg,float x,float y,float d,float vx,float vy){ if(x<-1||y<-1||x>w||y>h)return 0; float b=1e9,near=0,tol=d*.05f+.03f; int x0=(int)floorf(x),y0=(int)floorf(y);
  int K[16],n=0; for(int j=-1;j<3;j++){ int r=CL(y0+j,0,h-1)*w; for(int i=-1;i<3;i++)K[n++]=r+CL(x0+i,0,w-1); }
  for(int j=0;j<16&&!near;j++){ int k=K[j]; float q=z[k]; if(q<d-2*tol||(q<d-.12f*tol&&apart(sg*v[2*k],sg*v[2*k+1],vx,vy)>2.5f))near=1; }
  { static const int o[4]={5,6,9,10}; int s=(x-x0>.5f)+2*(y-y0>.5f); for(int c=0;c<4&&b>=1;c++){ int k=K[o[s^c]]; float e=fabsf(z[k]-d)/tol; if(e<2)e=fmaxf(e,.5f*apart(sg*v[2*k],sg*v[2*k+1],vx,vy)); if(e<b)b=e; } }
  float r=b<1?1:b<2?2-b:0; return near?r*.004f:r; }
// 2) colour of the in-between frame at time t on a W x H output grid (this is also the upscale: cubic, no ringing)
// where one key frame's picture ends it fades out instead of stopping at a line
static inline float rim(int w,int h,float x,float y){ float d=fminf(fminf(x,y),fminf(w-1-x,h-1-y))/30.f; d=CL(d,0,1); return d*d*(3-2*d)+.004f; }
// the nearest spot round x,y that shows something at depth d
static int near_(int w,int h,const float*z,const float*v,float sg,float x,float y,float d,float vx,float vy,float*o){ int x0=(int)floorf(x+.5f),y0=(int)floorf(y+.5f),b=0,bd=50; for(int q=-6;q<7;q++)for(int p=-6;p<7;p++){ int X=x0+p,Y=y0+q,r=p*p+q*q; if(r>=bd||X<0||Y<0||X>=w||Y>=h)continue; int k=Y*w+X; if(fabsf(z[k]-d)<d*.08f+.05f&&apart(sg*v[2*k],sg*v[2*k+1],vx,vy)<3){bd=r;b=1;o[0]=X;o[1]=Y;} } return b?bd+1:0; }
// blur: part of the way between the two key frames that passes while this moment is exposed. the picture is smeared along its own motion inside every surface, so three moments a frame make one smooth trail and not three copies
void between(int w,int h,const float*cA,const float*zA,const float*cB,const float*zB,const float*vA,const float*vB,const float*F,const float*Z,float t,int W,int H,float*out,float*zo,float gain,float blur){
  float sx=(float)w/W,sy=(float)h/H;
  #pragma omp parallel for schedule(static)
  for(int Y=0;Y<H;Y++)for(int X=0;X<W;X++){ float x=(X+.5f)*sx-.5f,y=(Y+.5f)*sy-.5f; int x0=CL((int)floorf(x),0,w-2),y0=CL((int)floorf(y),0,h-2); float fx=CL(x-x0,0,1),fy=CL(y-y0,0,1); int nx=(int)(x+.5f),ny=(int)(y+.5f); nx=CL(nx,0,w-1);ny=CL(ny,0,h-1); int nn=ny*w+nx; float d=Z[nn],vx=0,vy=0,s=0;
    for(int b=0;b<2;b++)for(int a=0;a<2;a++){ int j=(y0+b)*w+x0+a; float k=(a?fx:1-fx)*(b?fy:1-fy)+1e-4f; if(fabsf(Z[j]-d)>d*.05f+.03f||apart(F[2*j],F[2*j+1],F[2*nn],F[2*nn+1])>1)k*=1e-3f; vx+=F[2*j]*k; vy+=F[2*j+1]*k; s+=k; } vx/=s;vy/=s;
    float ax=x-t*vx,ay=y-t*vy,bx=x+(1-t)*vx,by=y+(1-t)*vy,ka=zok(w,h,zA,vA,1,ax,ay,d,vx,vy)*(1-t),kb=zok(w,h,zB,vB,-1,bx,by,d,vx,vy)*t; ka*=rim(w,h,ax,ay);kb*=rim(w,h,bx,by); if(ka+kb<1e-6f){ float p[2],q[2]; int na=near_(w,h,zA,vA,1,ax,ay,d,vx,vy,p),nb=near_(w,h,zB,vB,-1,bx,by,d,vx,vy,q); ka=1-t;kb=t; if(na||nb){ if(na){ax=p[0];ay=p[1];ka=(ka+.01f)/na;}else ka=0; if(nb){bx=q[0];by=q[1];kb=(kb+.01f)/nb;}else kb=0; } } float a[3],b[3]; float L=blur>0?hypotf(vx,vy)*blur:0; int K=L>1?(int)fminf(ceilf(L),12):1; a[0]=a[1]=a[2]=b[0]=b[1]=b[2]=0; float sa=0,sb=0; for(int k=0;k<K;k++){ float e=((k+.5f)/K-.5f)*blur,X_=e*vx,Y_=e*vy,c[3],g; if(K==1)X_=Y_=0;
      if(ka>0){ g=2*k+1==K||K==1?1:zok(w,h,zA,vA,1,ax+X_,ay+Y_,d,vx,vy); if(g>0||(k==K/2&&sa<=0)){ g=fmaxf(g,1e-3f); samp(w,h,cA,ax+X_,ay+Y_,c); sa+=g; for(int q=0;q<3;q++)a[q]+=c[q]*g; } }
      if(kb>0){ g=2*k+1==K||K==1?1:zok(w,h,zB,vB,-1,bx+X_,by+Y_,d,vx,vy); if(g>0||(k==K/2&&sb<=0)){ g=fmaxf(g,1e-3f); samp(w,h,cB,bx+X_,by+Y_,c); sb+=g; for(int q=0;q<3;q++)b[q]+=c[q]*g; } } }
    if(sa>0)for(int q=0;q<3;q++)a[q]/=sa; if(sb>0)for(int q=0;q<3;q++)b[q]/=sb; if(sa<=0)ka=0; if(sb<=0)kb=0; if(ka+kb<=0){ka=1;samp(w,h,cA,ax,ay,a);}
    float*o=out+3*(Y*W+X); for(int q=0;q<3;q++)o[q]+=gain*(ka*a[q]+kb*b[q])/(ka+kb); if(zo)zo[Y*W+X]=d; } }
// how much nearer a point comes until the next key frame is seen only where both show it. a point that is hidden in one of them goes with its own surface around it
void spread(int w,int h,const float*z,const float*v,float*l,const unsigned char*ok){ static const short D[9]={2,4,7,11,16,23,32,45,64}; float C[16][2]; for(int a=0;a<16;a++){C[a][0]=cosf(a*.3926991f);C[a][1]=sinf(a*.3926991f);}
  #pragma omp parallel for schedule(dynamic,16)
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){ int i=y*w+x,c=0; if(ok[i])continue; float tol=z[i]*.08f+.05f,s=0,n=0; for(int r=0;r<9&&c<5;r++)for(int a=0;a<16;a++){ int X=x+(int)lroundf(D[r]*C[a][0]),Y=y+(int)lroundf(D[r]*C[a][1]); if(X<0||Y<0||X>=w||Y>=h)continue; int j=Y*w+X; if(!ok[j]||fabsf(z[j]-z[i])>tol||apart(v[2*j],v[2*j+1],v[2*i],v[2*i+1])>4)continue; float k=1.f/(D[r]*D[r]); s+=k*l[j]; n+=k; c++; } l[i]=n>0?s/n:0; } }
// 3) temporal denoise: neighbour keyframe seen from this one (v = this -> neighbour), clamped to the local colour range
void steady(int w,int h,const float*c,const float*z,const float*v,const float*cn,const float*zn,float k,float*acc,float*wa){
  #pragma omp parallel for schedule(static)
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){ int i=y*w+x; float X=x+v[2*i],Y=y+v[2*i+1]; float g=zok0(w,h,zn,X,Y,z[i])*k; if(X<0||Y<0||X>w-1||Y>h-1)g=0; if(g<=0)continue; float o[3]; samp(w,h,cn,X,Y,o); for(int q=0;q<3;q++){ float m=0,s=0; int n=0; for(int b=-2;b<3;b++)for(int a=-2;a<3;a++){ int A=x+a,B=y+b; if(A<0||B<0||A>=w||B>=h)continue; float p=c[3*(B*w+A)+q]; m+=p;s+=p*p;n++; } m/=n; s=sqrtf(fmaxf(0,s/n-m*m)); o[q]=CL(o[q],m-1.6f*s-.02f*m,m+1.6f*s+.02f*m); acc[3*i+q]+=o[q]*g; } wa[i]+=g; } }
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
