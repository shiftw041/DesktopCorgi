// Signed rays along Z from the user's source in millimetres. Trilinear smooth boundary using fractional cells.
#include <algorithm>
#include <vector>
#include <cmath>
using namespace std;
struct Vec {float x,y,z;};
extern "C" __declspec(dllexport) void scan(int nx,int ny,int nz,float s,float ox,float oy,float oz,Vec* vv,int nv,int* ff,int nf,float* out) {
 vector<Vec> q(nv);
 for(int i=0;i<nv;++i)q[i]={(vv[i].x-ox)*s,(vv[i].y-oy)*s,(vv[i].z-oz)*s};
 for(int i=0;i<nf;i++){
  auto a=q[ff[3*i]],b=q[ff[3*i+1]],c=q[ff[3*i+2]];
  int x0=max(0,int(ceil(min({a.x,b.x,c.x})))),x1=min(nx-1,int(floor(max({a.x,b.x,c.x}))));
  int y0=max(0,int(ceil(min({a.y,b.y,c.y})))),y1=min(ny-1,int(floor(max({a.y,b.y,c.y}))));
  float ux=b.x-a.x,uy=b.y-a.y,vx=c.x-a.x,vy=c.y-a.y;
  float r=ux*vy-uy*vx;
  if(fabsf(r)<1.e-9)continue;
  for(int x=x0;x<=x1;x++) for(int y=y0;y<=y1;y++){
    float dx=x-a.x,dy=y-a.y;
    float u=(dx*vy-dy*vx)/r, v=(dy*ux-dx*uy)/r;
    if(u<0||v<0||u+v>1)continue;
    float z=a.z+u*(b.z-a.z)+v*(c.z-a.z);
    int k=int(floor(z));
    float val=r>0?1.f:-1.f;
    float* d=out+(y*nx+x)*nz;
    if(k<0)continue;
    if(k<nz)d[k]+=val*(z-k);
    if(k>0)d[min(k,nz)-1]+=val*(1.f-(k>=nz?0:z-k));
  }
 }
 for(int j=0;j<nx*ny;j++){
    float w=0;for(int k=nz-1;k>=0;k--){int i=j*nz+k;w+=out[i];out[i]=min(1.f,max(0.f,w));}
 }
}
