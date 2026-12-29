#define NOMINMAX
#define WIN32_LEAN_AND_MEAN
#define _WIN32_WINNT 0x0602
#ifndef UNICODE
#define UNICODE
#endif
#define _UNICODE
#include <windows.h>
#include <windowsx.h>
#include <shellapi.h>
#include <shlobj.h>
#include <wtsapi32.h>
#include <cmath>
#include <cstdio>
#include <deque>
#include <array>
#include <limits>
#include "assets.h"
using Time=ULONGLONG;
#include "nearby.h"
#include "menu.h"
constexpr Time forever=~Time(0);
constexpr int trayMsg=WM_APP+101;
constexpr int react=1,click=2,hover=3,bark=4,tapTick=5;
constexpr wchar_t cls[]=L"NemoMotion.Desktop.2";
enum Command{ChooseFront=101,ChooseRear,BigFish,RoundTrip,GoRun,Cheer,Inspect,Nod,Greet,
 ShowStretch,ShowDrink,ShowSleep,TypeOnce,TogglePartner,ToggleWings,ToggleMouse,ToggleAuto,ToggleVoice,ToggleEco,TogglePause,ToggleHide,
 Center,Exit,Sample,RestDelay,WaterDelay,Size1=160,Rest1=170,Water1=180};
constexpr int sizes[]={116,156,198,250};
constexpr int periods[]={0,20,30,45,60,90,120};
enum Spot{None,Head,Belly,PawLeft,PawRight};
struct Step{Clip clip;int speech=-1;bool reverse=false;};
struct Clock {
 int mins;Time due=forever;
 void restart(Time now){due=mins?now+mins*60000ULL:forever;}
 void delay(Time now){due=mins?now+300000ULL:forever;}
};
struct Pet {
 HWND hwnd=nullptr;HINSTANCE instance=nullptr;UINT taskbar=0;HPOWERNOTIFY watch=nullptr;
 Assets art;Surface output;Wings wings;Gaze gaze;
 bool reverse=false,butterflies=true,partner=false,rawActive=false,tapping=false,pendingTap=false,rightPaw=true;
 Time tapStart=0;
 bool test=false,hide=false,pause=false,screenOff=false,locked=false,suspend=false;
 bool playMouse=true,automatic=true,voice=true,eco=false,battery=false,trayOK=false,menuOpen=false;
 bool pressed=false,dragging=false,captureHover=false;
 int size=1,view=0,shown=-1,say=-1,cur=-1,alarm=-1;
 int events=0,paints=0,passes=0,renderFailures=0;
 int dialogHeight=0;
 Clock alarms[2]={{45},{60}};
 POINT feet={0,0},origin={},down={},downFeet={};
 Spot spot=None;int idleIndex=0;
 RECT work={0,0,1920,1080};
 wstring ini;
 Time began=0,next=forever,bubbleEnd=0,clickDue=0,voiceEnd=0;
 deque<Step> sequence;
 unsigned seed=uint32_t(GetTickCount64());
 bool blocked()const{return hide||locked||screenOff||suspend;}
 int rnd(){seed=1664525u*seed+1013904223u;return (seed>>12)&0x7ffff;}
 bool economy()const{return eco||battery;}
 void power(){SYSTEM_POWER_STATUS stat{};battery=GetSystemPowerStatus(&stat)&&stat.ACLineStatus==0;}
 int read(const wchar_t* key,int def){return GetPrivateProfileIntW(L"Nemo",key,def,ini.c_str());}
 void write(const wchar_t* key,int val){WritePrivateProfileStringW(L"Nemo",key,to_wstring(val).c_str(),ini.c_str());}
 void save(){
    if(test||ini.empty())return;
    write(L"size",size);write(L"x",feet.x);write(L"y",feet.y);write(L"view",view);
    write(L"voice",voice);write(L"auto",automatic);write(L"eco",eco);write(L"mouse",playMouse);
    write(L"butterflies",butterflies);write(L"rest",alarms[0].mins);write(L"water",alarms[1].mins);
 }
 void restore(){
    POINT p{0,0};area(p);
    feet={work.right-295,work.bottom-80};
    if(!test){
       wchar_t path[MAX_PATH]={};
       if(SUCCEEDED(SHGetFolderPathW(nullptr,CSIDL_LOCAL_APPDATA,nullptr,SHGFP_TYPE_CURRENT,path))){
          ini=wstring(path)+L"\\NemoMotion";
          if(CreateDirectoryW(ini.c_str(),nullptr)||GetLastError()==ERROR_ALREADY_EXISTS)ini+=L"\\pet.ini";else ini.clear();
       }
       if(!ini.empty()){
          size=clamp(read(L"size",size),0,3);
          feet={read(L"x",feet.x),read(L"y",feet.y)};view=read(L"view",0)!=0;
          voice=read(L"voice",1);automatic=read(L"auto",1);eco=read(L"eco",0);playMouse=read(L"mouse",1);
          butterflies=read(L"butterflies",1);alarms[0].mins=clamp(read(L"rest",45),0,120);alarms[1].mins=clamp(read(L"water",60),0,120);
       }
    }
    area(feet);confine();
    for(auto &a:alarms)a.restart(GetTickCount64());
 }
 void area(POINT point){
    MONITORINFO mi{};mi.cbSize=sizeof(mi);
    if(GetMonitorInfoW(MonitorFromPoint(point,MONITOR_DEFAULTTONEAREST),&mi))work=mi.rcWork;
 }
 int unit(){
    using Fn=UINT(WINAPI*)(HWND);
    static auto dpi=(Fn)GetProcAddress(GetModuleHandleW(L"user32"),"GetDpiForWindow");
    UINT d=dpi?dpi(hwnd):96;
    int limit=min(int(work.right-work.left)*10/24,int(work.bottom-work.top)*10/18);
    return min(max(88,limit),sizes[size]*int(d?d:96)/96);
 }
 int px(int n,int h){return int(lround(n*double(h)/240));}
 POINT fit(POINT p,int l,int y,int r,int b,int h){
    int x1=work.left+px(l,h),x2=work.right-px(r,h),y1=work.top+px(y,h),y2=work.bottom-px(b,h);
    p.x=clamp(int(p.x),x1,max(x1,x2));p.y=clamp(int(p.y),y1,max(y1,y2));return p;
 }
 void confine(){feet=fit(feet,105,255,105,17,unit());}
 void standby(Time now){
    next=automatic&&!partner&&!captureHover?now+(economy()?49000:19000)+rnd()%(economy()?40000:18000):forever;
 }
 void plan(Clip clip){
    int h=unit();auto &g=scene[clip];int l=g.left,y=g.top,r=g.right,b=g.bottom;
    for(auto step:sequence){auto &q=scene[step.clip];l=max(l,q.left);r=max(r,q.right);y=max(y,q.top);b=max(b,q.bottom);}
    if(alarm>=0){l=max(l,160);r=max(r,160);y=max(y,365);}
    feet=fit(feet,l+2,y+2,r+2,b+2,h);
 }
 bool paint(int id){
    if(id<0||!art.load(id))return false;
    int height=unit();
    auto &s=frame[id];
    int sx=px(s.x,height),sy=px(s.y,height),sw=px(s.w,height),sh=px(s.h,height);
    int bx=0,by=0,bw=0,bh=0;
    if(alarm>=0){
       bx=px(156,height);by=px(356,height);bw=px(312,height);bh=px(94,height);
    }
    int l=max(sx,bx),u=max(sy,by),w=l+max(sw-sx,bw-bx),h=u+max(sh-sy,bh-by);
    if(!output.reserve(w,h))return false;
    if(alarm>=0||w>sw||h>sh)for(int i=0;i<h;i++)memset(output.p+i*output.stride,0,w*4);
    output.blit(art.pixels,s,l-sx,u-sy,sw,sh);
    if(alarm>=0){
       if(!art.load(BUBBLE+alarm))return false;
       output.blit(art.pixels,frame[BUBBLE+alarm],l-bx,u-by,bw,bh);
    }
    dialogHeight=alarm>=0?u-by+bh:0;
    origin={feet.x-l,feet.y-u};
    POINT at=test?POINT{-30000,-30000}:origin,zero{};
    SIZE sz{w,h};BLENDFUNCTION bf{AC_SRC_OVER,0,255,AC_SRC_ALPHA};
    if(!UpdateLayeredWindow(hwnd,nullptr,&at,&sz,output.dc,&zero,0,&bf,ULW_ALPHA))return false;
    shown=id;paints++;return true;
 }
 void show(int id){
    if(id!=shown&&!paint(id)){renderFailures++;PostMessageW(hwnd,WM_CLOSE,0,0);}
 }
 void sayLine(int i){
    if(!test&&voice&&i>=0){
        art.play(i);voiceEnd=GetTickCount64()+sound[i].bytes/88+120;
        SetTimer(hwnd,bark,DWORD(sound[i].bytes/88+130),nullptr);
    }
 }
 void silence(){KillTimer(hwnd,bark);voiceEnd=0;art.quiet();}
 void stopMotion(){
    cur=-1;sequence.clear();alarm=-1;bubbleEnd=0;KillTimer(hwnd,react);cancelClick();
    clearGaze();stopTap();
 }
 void redraw(){int id=shown<0?resting():shown;shown=-1;show(id);}
 void startNext(Time now){
    if(sequence.empty()){
       cur=-1;
       if(alarm<0){show(resting());standby(now);}
       else show(resting());
       return;
    }
    Step s=sequence.front();sequence.pop_front();
    cur=s.clip;reverse=s.reverse;began=now;next=forever;passes++;sayLine(s.speech);
    show(scene[cur].index+(reverse?scene[cur].n-1:0));
 }
 void wake(Time now){
    syncSensors();
    KillTimer(hwnd,react);
    if(blocked()||pause||menuOpen||pressed)return;
    if(cur<0&&alarm<0&&automatic&&!partner&&!captureHover&&next==forever)standby(now);
    Time at=forever;
    if(cur>=0){
       int step=economy()?2:1;
       Time frameNo=(now-began)*30/1000;
       Time target=min<Time>(scene[cur].n,(frameNo/step+1)*step);
       at=began+(target*1000+29)/30;
    }else if(alarm>=0)at=bubbleEnd;
    else at=min({next,alarms[0].due,alarms[1].due});
    if(at!=forever)SetTimer(hwnd,react,UINT(at<=now?10:min<Time>(at-now,3600000)),nullptr);
 }
 void queue(initializer_list<Step> list,int alert=-1){
    if(blocked())return;
    stopMotion();silence();pause=false;alarm=alert;
    Time now=GetTickCount64();
    if(alert>=0)bubbleEnd=now+9800;
    sequence=list;
    if(partner&&alert<0&&sequence.front().clip!=SIT){
        sequence.push_front({SIT,-1,true});sequence.push_back({SIT});
    }
    plan(sequence.front().clip);startNext(now);wake(now);
 }
 void fish(bool rear,bool full=false,bool audible=false){
    int v=audible?1:-1;
    if(full)queue({{rear?REAR:FRONT},{PRIZE,audible?0:-1},{SPIN,v},{SPIN},{RUN,audible?2:-1},{OFFER,audible?3:-1}});
    else queue({{rear?REAR:FRONT},{PRIZE,v},{OFFER}});
 }
 void demo(int id){
    if(id==ChooseFront||id==ChooseRear){view=(id==ChooseRear);fish(view,false,true);}
    if(id==BigFish)fish(view,true,true);
    if(id==RoundTrip)queue({{LIFT},{SPIN,1},{SPIN},{OFFER}});
    if(id==GoRun)queue({{LIFT},{RUN,2},{OFFER,3}});
    if(id==Greet)queue({{HELLO}});
    if(id==Cheer)queue({{JUMP}});
    if(id==Inspect)queue({{PEEK}});
    if(id==Nod)queue({{NAP}});
    if(id==ShowSleep)queue({{SLEEP}});
    if(id==TypeOnce)queue({{TYPING}});
    if(id==ShowStretch)queue({{STRETCH}});
    if(id==ShowDrink)queue({{WATER}});
 }

 void finish(bool redrawPet=true){
    stopMotion();silence();Time now=GetTickCount64();standby(now);
    if(redrawPet){shown=-1;show(resting());}
    wake(now);
 }
 void snooze(int id){alarms[id].delay(GetTickCount64());finish();}
 void advance(Time now){
    KillTimer(hwnd,react);
    if(blocked()||pause||menuOpen||pressed)return;
    events++;
    if(cur>=0){
       int i=int((now-began)*30/1000);
       if(i>=scene[cur].n)startNext(now);
       else{
          int j=economy()?i/2*2:i;
          show(scene[cur].index+(reverse?scene[cur].n-1-j:j));
       }
    }else if(alarm>=0){
       if(now>=bubbleEnd){finish();return;}
    }else{
       int a=alarms[0].due<=alarms[1].due?0:1;
       if(now>=alarms[a].due){
          alarms[a].restart(now);
          queue({{a==0?STRETCH:WATER}},a);return;
       }
       if(automatic&&!partner&&now>=next){
          // The pointer may have just entered between two low-frequency samples.
          if(playMouse){
             POINT pt{};
             if(!captureHover&&!test&&GetCursorPos(&pt)&&inRange(pt,unit(),false))mouseTease(pt,now,true);
             if(captureHover||clickDue){next=forever;wake(now);return;}
          }
          // The away-only playlist is independent of click reactions.
          static constexpr Clip playlist[]={HELLO,FRONT,PEEK,TYPING,JUMP,SPIN,NAP,RUN,STRETCH,SLEEP};
          Clip action=playlist[idleIndex];
          idleIndex=(idleIndex+1)%int(std::size(playlist));
          if(action==FRONT)fish(view);
          else if(action==SPIN||action==RUN)queue({{LIFT},{action},{OFFER}});
          else queue({{action}});
          return;
       }
    }
    wake(now);
 }
#include "interact.h"
 void move(POINT pt){
    Time now=GetTickCount64();
    if(!pressed){if(!captureHover&&canSense()&&!partner&&playMouse)mouseTease(pt,now,false);return;}
    int dx=pt.x-down.x,dy=pt.y-down.y;
    if(!dragging&&abs(dx)+abs(dy)<6)return;
    if(!dragging){dragging=true;stopMotion();silence();began=now;}
    feet={downFeet.x+dx,downFeet.y+dy};area(pt);confine();
    int id=scene[HOLD].index+int(((now-began)/70)%scene[HOLD].n);
    if(!pause&&id!=shown)show(id);
    else if(!test){
       RECT r;GetWindowRect(hwnd,&r);
       auto s=frame[shown];int u=unit();
       SetWindowPos(hwnd,nullptr,feet.x-px(s.x,u),feet.y-px(s.y,u),0,0,SWP_NOSIZE|SWP_NOACTIVATE|SWP_NOZORDER);
    }
 }
 void downMouse(POINT p,int y){
    if(blocked()||menuOpen)return;
    if(alarm>=0&&y<dialogHeight){snooze(alarm);return;}
    cancelClick();
    if(!partner&&canSense())spot=part(p);
    pressed=true;down=p;downFeet=feet;
    KillTimer(hwnd,react);syncSensors();
    if(!test)SetCapture(hwnd);
 }
 void upMouse(POINT p){
    if(!pressed)return;
    pressed=false;
    if(!test)ReleaseCapture();
    if(dragging){dragging=false;finish();save();return;}
    auto now=GetTickCount64();
    if(partner&&cur<0&&alarm<0)show(resting());
    if(spot!=None&&canSense()&&!partner&&abs(p.x-down.x)+abs(p.y-down.y)<6&&part(p)!=None){
       UINT delay=GetDoubleClickTime()+12;
       clickDue=now+delay;
       if(!SetTimer(hwnd,click,delay,nullptr))cancelClick();
    }else spot=None;
    wake(now);
 }
 POINT clickPoint(LPARAM param){
    POINT pt{GET_X_LPARAM(param),GET_Y_LPARAM(param)};
    ClientToScreen(hwnd,&pt);return pt;
 }
 void setState(){
    if(blocked()){
       if(pressed){pressed=dragging=false;if(!test)ReleaseCapture();}
       finish(false);if(!test)ShowWindow(hwnd,SW_HIDE);
    }else{
       area(feet);confine();finish();if(!test)ShowWindow(hwnd,SW_SHOWNOACTIVATE);
    }
 }
 void tray(DWORD which){
    if(test)return;
    NOTIFYICONDATAW n{};n.cbSize=sizeof(n);n.hWnd=hwnd;n.uID=1;
    n.uFlags=NIF_ICON|NIF_TIP|NIF_MESSAGE;n.uCallbackMessage=trayMsg;
    n.hIcon=(HICON)LoadImageW(instance,MAKEINTRESOURCEW(101),IMAGE_ICON,16,16,LR_SHARED);
    lstrcpynW(n.szTip,hide?L"尼莫 · 双击恢复":pause?L"尼莫 · 已暂停":L"尼莫 · 双击钓鱼，右键菜单",128);
    trayOK=Shell_NotifyIconW(which,&n)!=FALSE;
 }
 void command(int id){
    auto now=GetTickCount64();
    if(!id){wake(now);return;}
    if(id==Exit){DestroyWindow(hwnd);return;}
    if(id==ToggleHide){
       hide=!hide;setState();tray(NIM_MODIFY);return;
    }
    if(id==Center||id==TogglePause||(id>=ChooseFront&&id<=TogglePartner)){
       if(hide){hide=false;setState();}
    }
    if(id==Center){
       POINT c{};GetCursorPos(&c);area(c);
       feet={(work.left+work.right)/2,(work.top+work.bottom+unit())/2};confine();finish();
    }else if(id==TogglePause){pause=!pause;finish();}
    else if(id==ToggleVoice){voice=!voice;if(!voice)silence();}
    else if(id==Sample){voice=true;sayLine(1);}
    else if(id==ToggleAuto){automatic=!automatic;standby(now);}
    else if(id==TogglePartner){
       bool stand=partner&&canSense();
       partner=!partner;rightPaw=true;
       if(partner)queue({{SIT}});
       else if(stand)queue({{SIT,-1,true}});
       else finish();
    }
    else if(id==ToggleWings){butterflies=!(butterflies&&playMouse);if(butterflies)playMouse=true;clearGaze();}
    else if(id==ToggleMouse){playMouse=!playMouse;finish();}
    else if(id==ToggleEco){eco=!eco;standby(now);}
    else if(id==RestDelay||id==WaterDelay)snooze(id==WaterDelay);
    else if(id>=Size1&&id<Size1+4){size=id-Size1;confine();finish();}
    else if((id>=Rest1&&id<Rest1+7)||(id>=Water1&&id<Water1+7)){
        int which=id>=Water1;
        alarms[which].mins=periods[id-(which?Water1:Rest1)];alarms[which].restart(now);
        if(alarm==which)finish();
    }
    else demo(id);
    save();tray(NIM_MODIFY);wake(GetTickCount64());
 }
#include "choices.h"
 LRESULT handle(UINT msg,WPARAM wp,LPARAM lp){
    if(msg==taskbar&&taskbar){tray(NIM_ADD);return 0;}
    switch(msg){
      case WM_APP+75:if(hide)command(ToggleHide);else command(Center);return 0;
      case WM_MOUSEACTIVATE:return MA_NOACTIVATE;
      case WM_SETCURSOR:
        if(wings.onPet&&wings.at>=0&&wings.local[wings.at]){SetCursor(wings.local[wings.at]);return TRUE;}
        break;
      case WM_INPUT:{
        if(partner&&rawActive&&canSense()&&!test){
           RAWINPUTHEADER hdr{};UINT n=sizeof(hdr);
           if(GetRawInputData((HRAWINPUT)lp,RID_HEADER,&hdr,&n,sizeof(hdr))==sizeof(hdr)&&hdr.dwType==RIM_TYPEKEYBOARD)
              pulse(GetTickCount64());
        }
        break;
      }
      case WM_ERASEBKGND:return 1;
      case WM_PAINT:{PAINTSTRUCT ps;BeginPaint(hwnd,&ps);EndPaint(hwnd,&ps);return 0;}
      case WM_TIMER:{
        Time now=GetTickCount64();
        if(wp==react)advance(now);
        if(wp==hover){
           POINT p{-29000,-29000};
           if(test||!GetCursorPos(&p))p={-29000,-29000};
           mouseTease(p,now,true);
        }
        if(wp==tapTick){events++;animateTap(now);}
        if(wp==click)resolveClick(now);
        if(wp==bark&&now>=voiceEnd)silence();
        return 0;
      }
      case WM_LBUTTONDOWN:downMouse(clickPoint(lp),GET_Y_LPARAM(lp));return 0;
      case WM_LBUTTONDBLCLK:
        if(alarm<0&&!pause&&!blocked()&&!menuOpen){cancelClick();fish(view,false,true);}return 0;
      case WM_MOUSEMOVE:{POINT p;if(GetCursorPos(&p))move(p);return 0;}
      case WM_LBUTTONUP:upMouse(clickPoint(lp));return 0;
      case WM_CAPTURECHANGED:if(pressed){pressed=dragging=false;finish();}return 0;
      case WM_RBUTTONUP:{POINT p;GetCursorPos(&p);popup(p);return 0;}
      case trayMsg:
        if(lp==WM_RBUTTONUP){POINT p;GetCursorPos(&p);popup(p);}
        else if(lp==WM_LBUTTONDBLCLK){if(hide)command(ToggleHide);else if(pause)command(TogglePause);else fish(view,false,true);}
        return 0;
      case WM_DPICHANGED:case WM_DISPLAYCHANGE:case WM_SETTINGCHANGE:
        if(shown>=0&&!blocked()){area(feet);confine();if(cur>=0)plan(Clip(cur));redraw();}return 0;
      case WM_WTSSESSION_CHANGE:
        if(wp==WTS_SESSION_LOCK||wp==WTS_SESSION_UNLOCK){locked=wp==WTS_SESSION_LOCK;setState();}return 0;
      case WM_POWERBROADCAST:
        if(wp==PBT_APMPOWERSTATUSCHANGE){power();wake(GetTickCount64());}
        if(wp==PBT_APMSUSPEND||wp==PBT_APMRESUMEAUTOMATIC){suspend=wp==PBT_APMSUSPEND;setState();}
        if(wp==PBT_POWERSETTINGCHANGE&&lp){
            auto s=(POWERBROADCAST_SETTING*)lp;
            if(IsEqualGUID(s->PowerSetting,GUID_CONSOLE_DISPLAY_STATE)&&s->DataLength>=sizeof(DWORD)){
               bool off=*(DWORD*)s->Data==0;
               if(off!=screenOff){screenOff=off;setState();}
            }
        }
        return TRUE;
      case WM_QUERYENDSESSION:save();return TRUE;
      case WM_CLOSE:DestroyWindow(hwnd);return 0;
      case WM_DESTROY:
        clearGaze();stopTap();wings.freeAll();
        if(!test){tray(NIM_DELETE);WTSUnRegisterSessionNotification(hwnd);if(watch)UnregisterPowerSettingNotification(watch);}
        save();silence();PostQuitMessage(0);return 0;
    }
    return DefWindowProcW(hwnd,msg,wp,lp);
 }
 static LRESULT CALLBACK entry(HWND h,UINT m,WPARAM w,LPARAM l){
    Pet* p=(Pet*)GetWindowLongPtrW(h,GWLP_USERDATA);
    if(m==WM_NCCREATE){p=(Pet*)((CREATESTRUCT*)l)->lpCreateParams;p->hwnd=h;SetWindowLongPtrW(h,GWLP_USERDATA,(LONG_PTR)p);}
    return p?p->handle(m,w,l):DefWindowProcW(h,m,w,l);
 }
 bool setup(HINSTANCE hi){
    instance=hi;
    if(!art.open())return false;
    WNDCLASSW wc{};wc.style=CS_DBLCLKS;wc.lpfnWndProc=entry;wc.hInstance=hi;wc.hCursor=LoadCursor(nullptr,IDC_HAND);
    wc.lpszClassName=cls;wc.hIcon=LoadIconW(hi,MAKEINTRESOURCEW(101));
    if(!RegisterClassW(&wc))return false;
    HWND win=CreateWindowExW(WS_EX_TOOLWINDOW|WS_EX_NOACTIVATE|WS_EX_LAYERED|WS_EX_TOPMOST,cls,L"尼莫",WS_POPUP,0,0,8,8,nullptr,nullptr,hi,this);
    if(!win)return false;
    restore();power();
    if(!paint(resting()))return false;
    if(!test){
       taskbar=RegisterWindowMessageW(L"TaskbarCreated");
       WTSRegisterSessionNotification(hwnd,NOTIFY_FOR_THIS_SESSION);
       watch=RegisterPowerSettingNotification(hwnd,&GUID_CONSOLE_DISPLAY_STATE,DEVICE_NOTIFY_WINDOW_HANDLE);
       tray(NIM_ADD);ShowWindow(hwnd,SW_SHOWNOACTIVATE);queue({{HELLO}});
    }
    return true;
 }
};
#include "probe.h"
int WINAPI wWinMain(HINSTANCE hi,HINSTANCE,PWSTR args,int){
 bool verify=!wcscmp(args,L"--check"),bench=!wcscmp(args,L"--bench");
 Pet p;p.test=verify||bench;
 HANDLE single=nullptr;
 if(!p.test){
    single=CreateMutexW(nullptr,FALSE,L"Local\\NemoMotion_Desktop_2_638A");
    if(GetLastError()==ERROR_ALREADY_EXISTS){
       auto hwnd=FindWindowW(cls,L"尼莫");
       if(hwnd)PostMessageW(hwnd,WM_APP+75,0,0);
       return 0;
    }
 }
 if(!p.setup(hi)){
    if(!p.test)MessageBoxW(nullptr,L"请把压缩包完整解压，确认 Nemo.exe 和对应的 Nemo.art 在同一目录。",L"尼莫暂时无法打开",MB_ICONWARNING);
    return 2;
 }
 if(verify||bench){int result=verify?verifyPet(p):profilePet(p);DestroyWindow(p.hwnd);return result;}
 MSG m;while(GetMessageW(&m,nullptr,0,0)>0){TranslateMessage(&m);DispatchMessageW(&m);}
 if(single)CloseHandle(single);
 return p.renderFailures?3:0;
}
