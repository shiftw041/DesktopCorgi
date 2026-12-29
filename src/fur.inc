 // Sub-millimetre coat: roots are fixed to barycentric coordinates in source triangles.
 // Position, tangent and visibility use the posed 3D vertices. Never sampled from a sprite.
 vector<float> depth2=depth;
 vector<unsigned char> base(out,out+W*H*4);
 for(int i=0;i<nf;i++){
  auto &a=v[faces[i*3]], &b=v[faces[i*3+1]], &c=v[faces[i*3+2]];
  if(a.gl!=0||b.gl!=0||c.gl!=0||a.n.z+b.n.z+c.n.z<-.6f)continue;
  V d=b.p-a.p,e=c.p-a.p;
  V cross={d.y*e.z-d.z*e.y,d.z*e.x-d.x*e.z,d.x*e.y-d.y*e.x};
  int count=int(14.0f*sqrtf(cross.dot(cross))/(scale*scale)+noiseAt(i,425));
  for(int j=0;j<count;j++){
    float u=noiseAt(i+110,j*7+2),w=noiseAt(i+189,j*7+3);
    if(u+w>1){u=1-u;w=1-w;}
    float r=1-u-w;
    V n=(a.n*r+b.n*u+c.n*w).unit();
    V root=a.p+d*u+e*w;
    int x=int(root.x+.5f),y=int(root.y+.5f);
    if(x<0||y<0||x>=W||y>=H)continue;
    int ix=x+y*W;
    if(depth[ix]<-1.e3f||depth[ix]>root.z+max(1.6f,scale*.45f)||buf[ix].gl!=0)continue;
    float ra=noiseAt(i+1,j*7+4),rb=noiseAt(i+5,j*7+5),rc=noiseAt(i+9,j*7+6);
    float len=scale*(.27f+.58f*ra*ra)*(.66f+.34f*sat(1-n.z+.21f));
    V fall=V{(rb-.5f)*.86f,-.94f,(rc-.5f)*.67f};
    V T=(fall-n*fall.dot(n));
    V dir=(n*(.58f+.25f*ra)+T*.87f).unit();
    dir.y=-dir.y;
    float tone=1.f+(rc-.45f)*.186f;
    int steps=max(1,int(ceilf(len)));
    float cr=base[ix*4],cg=base[ix*4+1],cb=base[ix*4+2];
    for(int s=1;s<=steps;s++){
      float t=float(s)/steps;
      V p=root+dir*(len*t);p.y+=t*t*len*.075f;
      int x1=int(p.x+.5f),y1=int(p.y+.5f);
      if(x1<0||y1<0||x1>=W||y1>=H)continue;
      int k=x1+y1*W;
      if(depth2[k]>p.z+.19f)continue;
      float k1=(out[4*k+3]==0?1.f:.88f-.35f*t);
      float f=tone*(.99f+t*.025f);
      float ao=base[k*4+3]?255.f:245.f-92.f*t*t;
      out[4*k]=min(255.f,cr*f*k1+out[4*k]*(1-k1));
      out[4*k+1]=min(255.f,cg*f*k1+out[4*k+1]*(1-k1));
      out[4*k+2]=min(255.f,cb*f*k1+out[4*k+2]*(1-k1));
      out[4*k+3]=max(int(out[4*k+3]),int(ao));
      depth2[k]=p.z;
    }
  }
 }

