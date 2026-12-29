// Offline orthographic toy renderer. Nothing here runs in the desktop process.
#include <cmath>
#include <vector>
#include <algorithm>
#include <stdint.h>
using namespace std;
struct V {
 float x,y,z;
 V operator+(V a)const{return {x+a.x,y+a.y,z+a.z};}
 V operator-(V a)const{return {x-a.x,y-a.y,z-a.z};}
 V operator*(float k)const{return {x*k,y*k,z*k};}
 V operator*(V a)const{return {x*a.x,y*a.y,z*a.z};}
 float dot(V a)const{return x*a.x+y*a.y+z*a.z;}
 V unit()const{return *this*(1/sqrtf(dot(*this)+1e-15f));}
};
float sat(float x){return min(1.f,max(0.f,x));}
V mix(V a,V b,float t){return a+(b-a)*t;}
struct Vert{V p,n,c;float gl;V comb;};
struct Pixel{V n,c;float gl;};
static inline float noiseAt(int x,int y){
 uint32_t a=(x*3266489917u)^(y*2246822519u); a^=a>>15; a*=0x2c1b3c6du;a^=a>>16;return (a&65535)/65536.f;
}
extern "C" __declspec(dllexport) void paint(int W,int H,float scale,float cx,float cy,Vert* v,int nv,int *faces,int nf,unsigned char* out){
 vector<float> depth(W*H,-100000);
 vector<Pixel> buf(W*H);
 for(int i=0;i<nv;i++){V&p=v[i].p;p={p.x*scale+cx,cy-p.y*scale,p.z*scale};}
 for(int i=0;i<nf;i++){
  auto &a=v[faces[i*3]], &b=v[faces[i*3+1]], &c=v[faces[i*3+2]];
  V d=b.p-a.p,e=c.p-a.p;
  float det=d.x*e.y-d.y*e.x;
  if(fabs(det)<1e-6)continue;
  float k=1.f/det;
  int x0=max(0,(int)ceilf(min({a.p.x,b.p.x,c.p.x}))),x1=min(W-1,(int)floorf(max({a.p.x,b.p.x,c.p.x})));
  int y0=max(0,(int)ceilf(min({a.p.y,b.p.y,c.p.y}))),y1=min(H-1,(int)floorf(max({a.p.y,b.p.y,c.p.y})));
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
    float X=x-a.p.x,Y=y-a.p.y;
    float u=(X*e.y-Y*e.x)*k,w=(d.x*Y-d.y*X)*k,r=1-u-w;
    if(min({u,w,r})<-1.e-5)continue;
    float z=a.p.z+u*d.z+w*e.z;
    int at=y*W+x;
    if(z<=depth[at])continue;
    depth[at]=z;
    buf[at]={(a.n*r+b.n*u+c.n*w).unit(),a.c*r+b.c*u+c.c*w,a.gl};
  }
 }
 V key=V{-.39f,.81f,.61f}.unit(),rim=V{.82f,.3f,-.60f}.unit(),fill=V{-.9f,-.25f,-.22f}.unit();
 V halfv=(key+V{0,0,1}).unit();
 const int N=36;
 int dx[N],dy[N];
 for(int k=0;k<N;k++){
  float theta=k*2.3999632f,R=(k+2.f)/(N+2);
  dx[k]=int(roundf((2+scale*9.0f*R*R)*cosf(theta)));dy[k]=int(roundf((2+scale*9.0f*R*R)*sinf(theta)));
 }
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  int i=x+y*W;float z=depth[i]; if(z<-9999)continue;
  auto p=buf[i];V n=p.n; if(n.z<-.06f)n=n*-1;
  float occ=0;
  for(int j=0;j<N;j++){
   int ix=x+dx[j],iy=y+dy[j];if(ix<0||iy<0||ix>=W||iy>=H)continue;
   float dz=depth[iy*W+ix]-z;
   if(fabsf(dz)>13.3f*scale)continue;
   V dir={(float)dx[j],(float)-dy[j],dz};float l=sqrtf(dir.dot(dir)+.001f);
   occ+=sat(dir.dot(n)/l-.065f)*sat(1-l/(14.f*scale));
  }
  float ao=1-min(.57f,2.30f*occ/N);
  float kd=sat(n.dot(key)*.65f+.35f),fr=1-sat(n.z);
  float soft=1-sat(n.y+.10f);
  V shade=mix({.68f,.612f,.55f},{1.002f,1.006f,1.004f},kd);
  shade=shade+V{.061f,.053f,.038f}*sat(-n.y-.18f)+V{.01f,.025f,.062f}*sat(n.x*.9f);
  V col=p.c*shade;
  float fuzz=fr*fr*(.040f+.13f*sat(n.y+.5f));
  float back=sat(rim.dot(n)),bounce=sat(fill.dot(n));
  float spec=sat(n.dot(halfv));
  if(p.gl<0){
    col=p.c;
  }else if(p.gl>.8f){
    col=col+V{.29f,.35f,.46f}*(.42f*sat(n.y)+.45f*fr*fr)+V{.28f,.20f,.14f}*sat(-n.y-.3f)+V{.2f,.24f,.28f}*powf(spec,19.f);
  }else{
    col=col+V{1,.89f,.68f}*(back*back*.23f+fuzz)+V{.58f,.78f,1.f}*(bounce*bounce*.18f);
    col=col+V{1,.972f,.88f}*((.010f+.34f*p.gl)*powf(spec,9.f+14*p.gl));
    float grain=(noiseAt(x,y)+noiseAt(x/2,y/2)-1)*(.009f-.008f*p.gl);
    col=col+V{grain,grain,grain};
  }
  if(p.gl>=0)col=col*V{.16f+ao*.84f,.03f+ao*.97f,ao};
  out[4*i+0]=(unsigned char)(sat(col.x)*255+.5f);out[4*i+1]=(unsigned char)(sat(col.y)*255+.5f);out[4*i+2]=(unsigned char)(sat(col.z)*255+.5f);out[4*i+3]=255;
 }
#include "fur.inc"
}

