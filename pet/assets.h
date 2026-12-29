#pragma once
#include <windows.h>
#include <mmsystem.h>
#include <zlib.h>
#include <cstdint>
#include <emmintrin.h>
#include <algorithm>
#include <string>
#include <vector>
#include "../work/pet/index.h"
using namespace std;
using ByteBuf=vector<unsigned char>;
using Pixels=vector<uint32_t>;
struct Assets {
 HANDLE f=INVALID_HANDLE_VALUE;
 ByteBuf pack,voice;
 Pixels pixels;
 bool open(){
    wchar_t exe[32768]={}; GetModuleFileNameW(nullptr,exe,32767);
    wstring dir(exe);dir=dir.substr(0,dir.find_last_of(L"\\/")+1);
    f=CreateFileW((dir+L"Nemo.art").c_str(),GENERIC_READ,FILE_SHARE_READ,nullptr,OPEN_EXISTING,FILE_ATTRIBUTE_NORMAL,nullptr);
    if(f==INVALID_HANDLE_VALUE)return false;
    LARGE_INTEGER s{};if(!GetFileSizeEx(f,&s)||s.QuadPart!=FILESIZE)return false;
    return read(0,8,pack)&&memcmp(pack.data(),"NEMOPET3",8)==0;
 }
 ~Assets(){if(f!=INVALID_HANDLE_VALUE)CloseHandle(f);}
 bool read(unsigned off,unsigned n,ByteBuf& b){
    b.resize(n);DWORD actual=0;
    if(SetFilePointer(f,off,nullptr,FILE_BEGIN)==INVALID_SET_FILE_POINTER)return false;
    return ReadFile(f,b.data(),n,&actual,nullptr)&&actual==n;
 }
 bool load(int id,bool crc=false){
    if(id<0||id>=int(sizeof(frame)/sizeof(Sprite)))return false;
    auto &p=frame[id];
    if(!read(p.pos,p.bytes,pack))return false;
    if(crc&&crc32(0,pack.data(),pack.size())!=p.crc)return false;
    pixels.resize(p.w*p.h);uLongf cap=pixels.size()*4;
    if(uncompress((Bytef*)pixels.data(),&cap,pack.data(),pack.size())!=Z_OK||cap!=pixels.size()*4)return false;
    // SSE2 four-channel prefix sums for PNG-style horizontal differences.
    for(int i=0;i<p.h;i++){
       auto row=pixels.data()+i*p.w;
       __m128i carry=_mm_setzero_si128();int j=0;
       for(;j+3<p.w;j+=4){
          __m128i d=_mm_loadu_si128((__m128i*)(row+j));
          d=_mm_add_epi8(d,_mm_slli_si128(d,4));d=_mm_add_epi8(d,_mm_slli_si128(d,8));
          d=_mm_add_epi8(d,carry);carry=_mm_shuffle_epi32(d,255);
          _mm_storeu_si128((__m128i*)(row+j),d);
       }
       for(;j<p.w;++j){
          auto b=(unsigned char*)(row+j);
          for(int c=0;c<4;c++)b[c]+=b[c-4];
       }
    }
    return true;
 }
 void quiet(){if(!voice.empty()){PlaySoundW(nullptr,nullptr,0);ByteBuf().swap(voice);}}
 bool play(int i,bool test=false){
    quiet();if(i<0||i>=4)return false;
    auto a=sound[i];
    if(!read(a.pos,a.bytes,voice)||crc32(0,voice.data(),a.bytes)!=a.crc)return false;
    return test||PlaySoundW((LPCWSTR)voice.data(),nullptr,SND_MEMORY|SND_ASYNC|SND_NODEFAULT);
 }
};
static uint32_t lerp4(uint32_t a,uint32_t b,unsigned v){
 const unsigned mask=0x00ff00ffu,u=256-v;
 return (((a&mask)*u+(b&mask)*v)>>8&mask)|((((a>>8)&mask)*u+((b>>8)&mask)*v)&~mask);
}
struct Surface {
 HDC dc=nullptr;HBITMAP buf=nullptr;HGDIOBJ old=nullptr;
 uint32_t *p=nullptr;int stride=0,rows=0;
 void reset(){if(dc){SelectObject(dc,old);DeleteObject(buf);DeleteDC(dc);dc=nullptr;}p=nullptr;}
 ~Surface(){reset();}
 bool reserve(int w,int h){
    if(p&&w<=stride&&h<=rows)return true;
    reset();stride=(w+127)&~127;rows=(h+127)&~127;
    BITMAPINFO bi={};auto &b=bi.bmiHeader;b.biSize=sizeof(b);b.biWidth=stride;b.biHeight=-rows;b.biPlanes=1;b.biBitCount=32;b.biCompression=BI_RGB;
    dc=CreateCompatibleDC(nullptr);buf=CreateDIBSection(dc,&bi,DIB_RGB_COLORS,(void**)&p,nullptr,0);
    if(!dc||!buf||!p)return false;
    old=SelectObject(dc,buf);return !!old;
 }
 void blit(const Pixels& src,const Sprite &m,int x,int y,int w,int h){
    int stepX=m.w*65536/w,stepY=m.h*65536/h;
    vector<unsigned> xs(w);
    for(int i=0;i<w;i++)xs[i]=clamp(i*stepX+(stepX-65536)/2,0,(m.w-1)*65536-1);
    for(int r=0;r<h;r++){
       int q=clamp(r*stepY+(stepY-65536)/2,0,(m.h-1)*65536-1);
       auto a=src.data()+(q>>16)*m.w,b=a+m.w;
       auto dst=p+(r+y)*stride+x;
       for(int j=0;j<w;j++){
          unsigned t=xs[j],u=t>>16,v=t>>8&255;
          dst[j]=lerp4(lerp4(a[u],a[u+1],v),lerp4(b[u],b[u+1],v),q>>8&255);
       }
    }
 }
};


