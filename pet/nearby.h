#pragma once
// There are two distinct surfaces. Only the pet owns a cursor. The other
// window is a passive visual next to the pointer, never a mouse target.
struct Wings {
 HWND overlay=nullptr; HWND owner=nullptr;
 Pixels atlas[BUTTERFLY_COUNT];
 HCURSOR local[BUTTERFLY_COUNT]={};
 int span=0,at=-1;POINT where{0,0};bool onPet=false,visible=false;
 Surface wing;
 ~Wings(){freeAll();}
 void freeAll(){
   hide();
   if(overlay)DestroyWindow(overlay);
   overlay=nullptr;
   for(auto &c:local){if(c)DestroyCursor(c);c=nullptr;}
   span=0;
 }
 void hide(){
    if(onPet){
       HCURSOR c=GetCursor();
       if(c)for(auto h:local)if(c==h){SetCursor(LoadCursor(nullptr,IDC_HAND));break;}
    }
    if(visible&&overlay)ShowWindow(overlay,SW_HIDE);
    visible=onPet=false;at=-1;
 }
 static LRESULT CALLBACK procedure(HWND w,UINT m,WPARAM a,LPARAM b){
    if(m==WM_NCHITTEST)return HTTRANSPARENT;
    if(m==WM_MOUSEACTIVATE)return MA_NOACTIVATE;
    return DefWindowProcW(w,m,a,b);
 }
 bool prepare(HWND host,Assets &art,int pixels){
    if(span==pixels&&overlay)return true;
    freeAll();owner=host;
    WNDCLASSW wc{};wc.hInstance=GetModuleHandleW(nullptr);wc.lpszClassName=L"Nemo.Motion.Wings";
    wc.lpfnWndProc=procedure;RegisterClassW(&wc);
    overlay=CreateWindowExW(WS_EX_TOOLWINDOW|WS_EX_NOACTIVATE|WS_EX_LAYERED|WS_EX_TRANSPARENT|WS_EX_TOPMOST,wc.lpszClassName,L"",WS_POPUP,0,0,1,1,nullptr,nullptr,wc.hInstance,nullptr);
    if(!overlay||!wing.reserve(pixels,pixels)){freeAll();return false;}
    span=pixels;
    HBITMAP mask=CreateBitmap(span,span,1,1,nullptr);BITMAPINFO b{};
    b.bmiHeader.biSize=sizeof(BITMAPINFOHEADER);b.bmiHeader.biWidth=span;b.bmiHeader.biHeight=-span;
    b.bmiHeader.biPlanes=1;b.bmiHeader.biBitCount=32;
    uint32_t* p=nullptr;HBITMAP dib=CreateDIBSection(wing.dc,&b,DIB_RGB_COLORS,(void**)&p,nullptr,0);
    if(!mask||!dib){if(mask)DeleteObject(mask);if(dib)DeleteObject(dib);freeAll();return false;}
    vector<BYTE> transparent(((span+15)/16)*2*span,0);
    SetBitmapBits(mask,DWORD(transparent.size()),transparent.data());
    for(int i=0;i<BUTTERFLY_COUNT;i++){
       if(!art.load(BUBBLE+2+i)){DeleteObject(dib);DeleteObject(mask);freeAll();return false;}
       wing.blit(art.pixels,frame[BUBBLE+2+i],0,0,span,span);
       for(int r=0;r<span;r++)memcpy(p+span*r,wing.p+wing.stride*r,span*4);
       atlas[i].assign(p,p+span*span);
       ICONINFO ii{};ii.hbmMask=mask;ii.hbmColor=dib;ii.xHotspot=span/2;ii.yHotspot=span*46/112;
       local[i]=(HCURSOR)CreateIconIndirect(&ii);
    }
    DeleteObject(dib);DeleteObject(mask);
    return true;
 }
 void follow(POINT cursor,int index,bool simulate){
    bool inside=!simulate&&WindowFromPoint(cursor)==owner;
    if(inside&&local[index]){
       if(visible){ShowWindow(overlay,SW_HIDE);visible=false;}
       at=index;onPet=true;SetCursor(local[index]);return;
    }
    if(onPet){onPet=false;at=-1;}
    POINT spot{cursor.x+span/9,cursor.y-span*5/6};
    MONITORINFO mi{};mi.cbSize=sizeof(mi);GetMonitorInfoW(MonitorFromPoint(cursor,MONITOR_DEFAULTTONEAREST),&mi);
    if(spot.x+span>mi.rcMonitor.right)spot.x=cursor.x-span-span/9;
    if(spot.y<mi.rcMonitor.top)spot.y=cursor.y+span/5;
    if(simulate)spot={-29000,-29000};
    if(at!=index||!visible){
       auto src=atlas[index].data();
       for(int r=0;r<span;r++)memcpy(wing.p+wing.stride*r,src+r*span,span*4);
       POINT origin{};SIZE sz{span,span};BLENDFUNCTION mode{AC_SRC_OVER,0,255,AC_SRC_ALPHA};
       UpdateLayeredWindow(overlay,nullptr,&spot,&sz,wing.dc,&origin,0,&mode,ULW_ALPHA);
       if(!visible&&!simulate)ShowWindow(overlay,SW_SHOWNOACTIVATE);
       visible=true;at=index;
    }else if(spot.x!=where.x||spot.y!=where.y){
       SetWindowPos(overlay,nullptr,spot.x,spot.y,0,0,SWP_NOACTIVATE|SWP_NOSIZE|SWP_NOZORDER);
    }
    where=spot;
 }
};
struct Gaze {
 double x=0,y=0,vx=0,vy=0;
 Time last=0,moved=0,flap=0;POINT point{-30001,-30001};
 void tick(double tx,double ty,Time now){
   // Exact step of a critically damped spring. Control remains stable after missed frames.
   double t=last?min(0.033,(now-last)*.001):.026;
   last=now;double k=28.,decay=exp(-k*t);
   auto step=[=](double goal,double& val,double& speed){
       double e=val-goal,w=speed+k*e;
       val=goal+(e+w*t)*decay;speed=(speed-w*k*t)*decay;
       if(abs(val-goal)<.004&&abs(speed)<.07){val=goal;speed=0;}
   };
   step(tx,x,vx);step(ty,y,vy);
 }
};
