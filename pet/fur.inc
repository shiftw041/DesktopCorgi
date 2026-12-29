 // Fibres are seeded in triangle space. The skinning pass transports their comb
 // direction and the two coats independently inherit a guide from each vertex.
 vector<float> front=depth;
 vector<unsigned char> base(out,out+W*H*4);
 const float density=min(23.f,5.f+scale*1.13f);
 for(int i=0;i<nf;i++){
   auto &a=v[faces[i*3]],&b=v[faces[i*3+1]],&c=v[faces[i*3+2]];
   if(a.gl!=0||b.gl!=0||c.gl!=0||a.n.z+b.n.z+c.n.z<-.86f)continue;
   V d=b.p-a.p,e=c.p-a.p;
   V cross={d.y*e.z-d.z*e.y,d.z*e.x-d.x*e.z,d.x*e.y-d.y*e.x};
   int count=int(density*sqrtf(cross.dot(cross))/(scale*scale)+noiseAt(i,425));
   for(int j=0;j<count;j++){
     float u=noiseAt(i+110,j*7+2),w=noiseAt(i+189,j*7+3);
     if(u+w>1){u=1-u;w=1-w;}
     float r=1-u-w;
     V n=(a.n*r+b.n*u+c.n*w).unit();
     V root=a.p+d*u+e*w;
     int x=int(root.x+.5f),y=int(root.y+.5f);
     if(x<0||y<0||x>=W||y>=H)continue;
     int ix=x+y*W;
     if(depth[ix]<-1.e3f||depth[ix]>root.z+max(1.4f,scale*.42f)||buf[ix].gl!=0)continue;
     V comb=a.comb*r+b.comb*u+c.comb*w;
     float len=sqrtf(comb.dot(comb));
     if(len<.025f)continue;
     float ra=noiseAt(i+1,j*7+4),rb=noiseAt(i+5,j*7+5),rc=noiseAt(i+9,j*7+6);
     float guard=ra>.84f?1.f:0.f;
     float span=scale*len*(.52f+.53f*ra+.41f*guard);
     V fall=comb*(1/len)+V{(rb-.5f)*.49f, .22f*(ra-.5f),(rc-.5f)*.37f};
     V T=fall-n*fall.dot(n);
     V dir=(n*(.48f-.08f*guard+.21f*rb)+T*.98f).unit();
     dir.y=-dir.y;
     float tone=(rc-.5f)*.174f+.019f*guard+.036f*(noiseAt(i,15)-.5f);
     int steps=max(1,int(ceilf(span)));
     float cr=base[ix*4],cg=base[ix*4+1],cb=base[ix*4+2];
     for(int s=1;s<=steps;s++){
       float t=float(s)/steps;
       V p=root+dir*(span*t);p.y+=span*t*t*.066f;
       int x1=int(p.x+.5f),y1=int(p.y+.5f);
       if(x1<0||y1<0||x1>=W||y1>=H)continue;
       int k=x1+y1*W;
       if(front[k]>p.z+.18f)continue;
       float alpha=.82f-.44f*t;
       float k1=out[4*k+3]?alpha:1.f;
       float f=1.f+tone+.069f*t-.028f;
       float opacity=base[k*4+3]?255.f:234.f-153.f*t*t;
       out[4*k]=min(255.f,cr*f*k1+out[4*k]*(1-k1));
       out[4*k+1]=min(255.f,cg*f*k1+out[4*k+1]*(1-k1));
       out[4*k+2]=min(255.f,cb*f*k1+out[4*k+2]*(1-k1));
       out[4*k+3]=max(int(out[4*k+3]),int(opacity));
       front[k]=p.z;
     }
   }
 }
