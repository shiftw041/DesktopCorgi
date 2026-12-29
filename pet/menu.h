#pragma once
#include <objidl.h>
namespace Gdiplus {using std::min;using std::max;}
#include <gdiplus.h>

// GDI+ is loaded only while the popup is open. A single layered surface carries
// the border, shadow and text, including on Windows 10.
struct Ink {
 ULONG_PTR token=0;
 Ink(){Gdiplus::GdiplusStartupInput init;Gdiplus::GdiplusStartup(&token,&init,nullptr);}
 ~Ink(){if(token)Gdiplus::GdiplusShutdown(token);}
};
enum Symbol {Plain,Fishy,Luna,Board,Games,Alarm,Bars,PauseIcon,PlayIcon,HideIcon,SeeIcon,PowerIcon,Back};
struct Row {
 wstring title;int id=0;Symbol symbol=Plain;int toggle=-1;wstring hint=L"";bool chosen=false;
 bool live()const{return id!=0;}
 float dy()const{return title.empty()?11.f:symbol==Back?38.f:live()?35.f:27.f;}
};
using Page=vector<Row>;
struct Popup {
 static constexpr int back=-100;
 static constexpr float width=240,pad=17;
 vector<Page> pages=vector<Page>(7);
 int pg=0,hovered=-1,down=-1,selection=0;
 bool done=false;HWND win=nullptr;
 float scale=1;int w=0,h=0;Surface canvas;
 RECT bounds{};POINT anchor{},pos{};
 static constexpr DWORD blue=0xff176ceb,ink=0xff1e2d45,muted=0xff64778f;
 static void round(Gdiplus::GraphicsPath& p,float x,float y,float w,float h,float r){
    float d=2*r;
    p.AddArc(x,y,d,d,180.f,90.f);p.AddArc(x+w-d,y,d,d,270.f,90.f);
    p.AddArc(x+w-d,y+h-d,d,d,0.f,90.f);p.AddArc(x,y+h-d,d,d,90.f,90.f);p.CloseFigure();
 }
 void icon(Gdiplus::Graphics& g,Symbol s,float center,float mid,DWORD col){
    if(s==Plain)return;
    using namespace Gdiplus;
    Pen pen(Color(col),1.63f);
    pen.SetLineCap(LineCapRound,LineCapRound,DashCapRound);pen.SetLineJoin(LineJoinRound);
    auto state=g.Save();g.TranslateTransform(center,mid);
    auto path=[&](initializer_list<PointF> v){g.DrawLines(&pen,v.begin(),INT(v.size()));};
    switch(s){
      case Fishy:
        g.DrawBezier(&pen,-4,0,0,-7,6,-5,9,0);
        g.DrawBezier(&pen,9,0,6,5,0,7,-4,0);
        path({{-4,0},{-8,4},{-8,-4},{-4,0}});g.DrawLine(&pen,4,-1,4,0);break;
      case Luna:
        g.DrawArc(&pen,-7,-7,14,14,18,241);
        g.DrawBezier(&pen,-1,-7,-4,-2,1,4,7,2);
        path({{3,-5},{7,-5},{3,-1},{7,-1}});break;
      case Board:{
        GraphicsPath box;round(box,-8,-6,16,12,2);g.DrawPath(&pen,&box);
        for(int y=-3;y<=0;y+=3)for(int x=-5;x<=5;x+=3)g.DrawLine(&pen,float(x),float(y),x+.3f,float(y));
        g.DrawLine(&pen,-3,3,3,3);break;}
      case Games:
        g.DrawEllipse(&pen,-7,-6,5,5);g.DrawEllipse(&pen,1,-8,4,4);g.DrawEllipse(&pen,5,-3,3,4);
        g.DrawBezier(&pen,-6,4,-5,-2,3,-3,5,5);g.DrawBezier(&pen,5,5,5,9,-7,7,-6,4);break;
      case Alarm:
        g.DrawEllipse(&pen,-6,-5,12,12);path({{0,-2},{0,1},{3,2}});
        g.DrawLine(&pen,-7,-5,-4,-8);g.DrawLine(&pen,4,-8,7,-5);break;
      case Bars:
        for(int y=-5;y<6;y+=5){int x=y?-3:3;g.DrawLine(&pen,-7,y,x-2,y);g.DrawLine(&pen,x+2,y,7,y);g.DrawEllipse(&pen,x-2,y-2,4,4);}break;
      case PauseIcon:g.DrawLine(&pen,-3,-6,-3,6);g.DrawLine(&pen,3,-6,3,6);break;
      case PlayIcon:path({{-4,-6},{6,0},{-4,6},{-4,-6}});break;
      case SeeIcon:case HideIcon:
        g.DrawBezier(&pen,-8,0,-3,-7,4,-7,8,0);g.DrawBezier(&pen,-8,0,-3,7,4,7,8,0);
        if(s==HideIcon)g.DrawLine(&pen,-6,-7,6,7);else g.DrawEllipse(&pen,-2,-2,4,4);break;
      case PowerIcon:g.DrawArc(&pen,-6,-5,12,12,-51,282);g.DrawLine(&pen,0,-8,0,-1);break;
      case Back:path({{2,-5},{-3,0},{2,5}});break;
      default:break;
    }
    g.Restore(state);
 }
 float height(int n)const{
    float y=pad*2+3;for(auto &row:pages[n])y+=row.dy();return y;
 }
 int pick(int x,int y)const{
    float k=pad;
    if(x/scale<pad||x/scale>=width-pad)return -1;
    for(int i=0;i<int(pages[pg].size());++i){
       auto &r=pages[pg][i];
       if(y/scale>=k&&y/scale<k+r.dy())return r.live()?i:-1;
       k+=r.dy();
    }
    return -1;
 }
 bool draw(){
    using namespace Gdiplus;
    float hh=height(pg);w=int(ceil(width*scale));h=int(ceil(hh*scale));
    if(!canvas.reserve(w,h))return false;
    Bitmap bm(w,h,4*canvas.stride,PixelFormat32bppPARGB,(BYTE*)canvas.p);
    Graphics g(&bm);g.Clear(Color(0u));g.SetSmoothingMode(SmoothingModeAntiAlias);
    g.ScaleTransform(scale,scale);g.SetTextRenderingHint(TextRenderingHintAntiAliasGridFit);
    auto fill=[&](float x,float y,float a,float b,float r,DWORD argb){
       GraphicsPath shape;round(shape,x,y,a,b,r);SolidBrush brush{Color(argb)};g.FillPath(&brush,&shape);
    };
    for(int i=9;i>=0;--i)fill(10-i,13-i,width-20+2*i,hh-23+2*i,15+i,((10-i)<<24)|0x00102c56);
    fill(10,10,width-20,hh-23,15,0xffdbe3ef);fill(10.8f,10.8f,width-21.6f,hh-24.6f,14.3f,0xfffdfefe);
    FontFamily yahei(L"Microsoft YaHei UI");
    Gdiplus::Font main(&yahei,14,FontStyleRegular,UnitPixel),small(&yahei,12,FontStyleRegular,UnitPixel),bold(&yahei,14,FontStyleBold,UnitPixel);
    auto text=[&](const wstring &value,float x,float y,float right,DWORD col,Gdiplus::Font& font,bool end=false){
       StringFormat fmt;fmt.SetAlignment(end?StringAlignmentFar:StringAlignmentNear);
       fmt.SetLineAlignment(StringAlignmentCenter);fmt.SetFormatFlags(StringFormatFlagsNoWrap);
       SolidBrush brush{Color(col)};
       g.DrawString(value.c_str(),-1,&font,RectF(x,y-14,right-x,28),&fmt,&brush);
    };
    float top=pad;
    int i=0;
    for(auto &r:pages[pg]){
       float mid=top+r.dy()*.5f;bool hot=i==hovered&&r.live();
       if(r.title.empty()){
          Pen rule(Color(0xffe6ecf4),1.f);g.DrawLine(&rule,29.f,mid,width-29,mid);
       }else{
          if(hot)fill(pad,top+1,width-2*pad,r.dy()-2,8,0xffeaf3ff);
          bool head=r.symbol==Back, link=r.id<0&&!head;
          DWORD col=hot||r.chosen?blue:r.live()?ink:muted;
          icon(g,r.symbol,35,mid,hot||head?blue:muted);
          text(r.title,r.symbol==Plain?29:53,mid,width-27,col,head?bold:r.live()?main:small);
          if(!r.hint.empty())text(r.hint,90,mid,link?188:209,hot?blue:muted,small,true);
          if(r.toggle>=0){
             fill(179,mid-8.5f,32,17,8.5f,r.toggle?blue:0xffcbd6e3);
             SolidBrush knob{Color(0xffffffff)};g.FillEllipse(&knob,r.toggle?196.f:181.f,mid-6.5f,13.f,13.f);
          }else if(link||r.chosen){
             Pen pen(Color(r.chosen||hot?blue:muted),1.65f);pen.SetLineCap(LineCapRound,LineCapRound,DashCapRound);pen.SetLineJoin(LineJoinRound);
             PointF arrow[]={{203,mid-4},{207,mid},{203,mid+4}},tick[]={{198,mid},{202,mid+4},{210,mid-4}};
             g.DrawLines(&pen,link?arrow:tick,3);
          }
       }
       top+=r.dy();++i;
    }
    g.Flush(FlushIntentionSync);return g.GetLastStatus()==Ok;
 }

 void layout(POINT at,RECT area,UINT dpi){
    bounds=area;float maxH=0;
    for(int i=0;i<(int)pages.size();i++)maxH=max(maxH,height(i));
    scale=min({dpi/96.f,(area.bottom-area.top)/maxH,(area.right-area.left)/width});
    int sizeX=int(ceil(width*scale)),sizeY=int(ceil(height(0)*scale));
    anchor.x=at.x+sizeX<=area.right?at.x-int(12*scale):at.x-sizeX+int(12*scale);
    anchor.y=clamp(at.y-int(14*scale),area.top,max(area.top,area.bottom-sizeY));
 }
 bool redraw(){
    if(!draw())return false;
    pos.x=clamp(anchor.x,bounds.left,max(bounds.left,bounds.right-w));
    pos.y=clamp(anchor.y,bounds.top,max(bounds.top,bounds.bottom-h));
    if(!win)return true;
    POINT o{};SIZE size{w,h};BLENDFUNCTION blend{AC_SRC_OVER,0,255,AC_SRC_ALPHA};
    return UpdateLayeredWindow(win,nullptr,&pos,&size,canvas.dc,&o,0,&blend,ULW_ALPHA);
 }
 int previous()const{return pg==4||pg==5?3:pg==6?2:0;}
 void select(int i){
    if(i==back){if(!pg){done=true;return;}pg=previous();}
    else if(i<0)pg=-i;
    else {selection=i;done=true;return;}
    hovered=down=-1;redraw();
 }
 void key(int k){
    if(k==VK_ESCAPE||k==VK_LEFT){select(back);return;}
    auto &page=pages[pg];int n=int(page.size());
    if(k==VK_UP||k==VK_DOWN){
       int s=k==VK_UP?-1:1;
       if(hovered<0)hovered=s<0?0:-1;
       do{hovered=(hovered+s+n)%n;}while(!page[hovered].live());
       redraw();
    }
    if(hovered>=0&&(k==VK_RETURN||k==VK_SPACE||(k==VK_RIGHT&&page[hovered].id<0)))select(page[hovered].id);
 }
 static LRESULT CALLBACK entry(HWND h,UINT m,WPARAM a,LPARAM b){
    auto self=(Popup*)GetWindowLongPtrW(h,GWLP_USERDATA);
    if(m==WM_NCCREATE){
       self=(Popup*)((CREATESTRUCTW*)b)->lpCreateParams;
       SetWindowLongPtrW(h,GWLP_USERDATA,(LONG_PTR)self);self->win=h;
    }
    if(self){
       int which=self->pick(GET_X_LPARAM(b),GET_Y_LPARAM(b));
       switch(m){
         case WM_LBUTTONDOWN:case WM_RBUTTONDOWN:
            self->down=which;
            if(which<0&&(GET_X_LPARAM(b)<0||GET_Y_LPARAM(b)<0||GET_X_LPARAM(b)>=self->w||GET_Y_LPARAM(b)>=self->h))self->done=true;
            return 0;
         case WM_LBUTTONUP:case WM_RBUTTONUP:
            if(which>=0&&which==self->down)self->select(self->pages[self->pg][which].id);
            self->down=-1;return 0;
         case WM_MOUSEMOVE:
            if(which!=self->hovered){self->hovered=which;self->redraw();}
            return 0;
         case WM_KEYDOWN:self->key(int(a));return 0;
         case WM_ACTIVATE:if(LOWORD(a)==WA_INACTIVE)self->done=true;return 0;
         case WM_CLOSE:case WM_CANCELMODE:case WM_CAPTURECHANGED:case WM_KILLFOCUS:self->done=true;return 0;
         case WM_ERASEBKGND:return 1;
         case WM_DESTROY:self->done=true;self->win=nullptr;return 0;
       }
    }
    return DefWindowProcW(h,m,a,b);
 }
 int track(HWND owner,POINT p){
    Ink graphics;if(!graphics.token)return 0;
    WNDCLASSW wc{};wc.lpszClassName=L"NemoMotion.ActionMenu";wc.hCursor=LoadCursorW(nullptr,IDC_ARROW);
    wc.lpfnWndProc=entry;wc.hInstance=GetModuleHandleW(nullptr);RegisterClassW(&wc);
    if(!CreateWindowExW(WS_EX_LAYERED|WS_EX_TOOLWINDOW|WS_EX_TOPMOST,wc.lpszClassName,L"尼莫菜单",WS_POPUP,
        p.x,p.y,1,1,owner,nullptr,wc.hInstance,this))return 0;
    MONITORINFO mi{};mi.cbSize=sizeof(mi);
    GetMonitorInfoW(MonitorFromPoint(p,MONITOR_DEFAULTTONEAREST),&mi);
    using Dpi=UINT(WINAPI*)(HWND);
    auto getDpi=(Dpi)GetProcAddress(GetModuleHandleW(L"user32"),"GetDpiForWindow");
    layout(p,mi.rcWork,getDpi?getDpi(win):96);
    if(!redraw()){DestroyWindow(win);return 0;}
    ShowWindow(win,SW_SHOWNORMAL);SetForegroundWindow(win);SetFocus(win);SetCapture(win);
    MSG msg{};
    while(!done){
       int rc=GetMessageW(&msg,nullptr,0,0);
       if(rc<=0){if(!rc)PostQuitMessage(int(msg.wParam));break;}
       TranslateMessage(&msg);DispatchMessageW(&msg);
    }
    if(win&&GetCapture()==win)ReleaseCapture();
    if(win)DestroyWindow(win);
    return selection;
 }
};


