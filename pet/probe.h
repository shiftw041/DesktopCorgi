#include <psapi.h>
#include <fstream>
#include <iomanip>
static void snapshot(Pet& p,const char* filename){
 RECT r{};GetWindowRect(p.hwnd,&r);
 int W=r.right-r.left,H=r.bottom-r.top;
 ofstream f(filename,ios::binary);f.write((const char*)&W,4);f.write((const char*)&H,4);
 for(int y=0;y<H;y++)f.write((const char*)(p.output.p+y*p.output.stride),4*W);
}
static int verifyPet(Pet& p){
 ofstream log("check/pet/tests.txt");
 #define CHECK(x) do {if(!(x)){log<<"FAIL "<<__LINE__<<" "<<#x<<" error "<<GetLastError()<<endl;return __LINE__;}}while(0)
 const int count=sizeof(frame)/sizeof(Sprite);
 for(int i=0;i<count;i++){
    CHECK(p.art.load(i,true));
    for(auto c:p.art.pixels)CHECK((c&255)<=(c>>24)&&((c>>8)&255)<=(c>>24)&&((c>>16)&255)<=(c>>24));
    if(i<int(BUBBLE))CHECK(p.paint(i));
 }
 log<<count<<" sprites decoded and matched CRC and premultiplied alpha, "<<p.paints<<" paints"<<endl;
 for(int i=0;i<4;i++){CHECK(p.art.play(i,true));p.art.voice.clear();}
 log<<"4 voice entries matched CRC, audio silenced"<<endl;
 p.automatic=true;p.finish();p.area(p.feet);
 for(int sc=0;sc<4;sc++)for(int corner=0;corner<4;corner++)for(int clip=0;clip<NCLIP;clip++){
    p.size=sc;p.feet={corner&1?p.work.right-1:p.work.left,corner&2?p.work.top:p.work.bottom-1};
    p.queue({{Clip(clip)}});auto s=scene[clip];
    for(int i=0;i<s.n;i++){
       auto &a=frame[s.index+i];int h=p.unit();
       CHECK(p.feet.x-p.px(a.x,h)>=p.work.left);
       CHECK(p.feet.x-p.px(a.x,h)+p.px(a.w,h)<=p.work.right);
       CHECK(p.feet.y-p.px(a.y,h)>=p.work.top);
       CHECK(p.feet.y-p.px(a.y,h)+p.px(a.h,h)<=p.work.bottom);
    }
 }
 log<<"4 sizes x 4 corners x all sprite bounds passed"<<endl;
 p.size=1;p.feet={(p.work.left+p.work.right)/2,p.work.bottom-40};p.finish();
 auto now=GetTickCount64();
 p.alarms[0].due=now;p.alarms[1].due=now+62000;p.advance(now);
 CHECK(p.alarm==0&&p.cur==STRETCH);
 p.advance(p.began+1410);snapshot(p,"check/pet/stretch.raw");
 p.downMouse(p.feet,30);CHECK(p.alarm==-1&&p.cur==-1&&p.alarms[0].due>=now+300000);
 now=GetTickCount64();p.alarms[1].due=now;p.advance(now);
 CHECK(p.alarm==1&&p.cur==WATER);p.advance(p.began+1750);
 snapshot(p,"check/pet/water.raw");
 p.advance(p.began+4000);CHECK(p.alarm==1&&p.cur==-1);
 p.advance(p.bubbleEnd);CHECK(p.alarm<0&&p.cur==-1);
 p.command(Rest1);p.command(Water1);
 CHECK(p.alarms[0].due==forever&&p.alarms[1].due==forever);
 log<<"Reminders, snooze, expiry, individual off passed"<<endl;
 now=GetTickCount64();int h=p.unit();
 p.feet={(p.work.left+p.work.right)/2,(p.work.top+p.work.bottom)/2};p.finish();
 POINT pt=p.feet;pt.x-=h/5;pt.y-=h*2/3;
 p.mouseTease(pt,now,false);CHECK(p.captureHover);CHECK(p.gaze.x<0);
 pt.x+=h/2;p.mouseTease(pt,now+155,true);
 CHECK(p.cur<0&&p.captureHover);
 p.finish();p.mouseTease(pt,now,false);pt.x-=h/2;
 p.mouseTease(pt,now+133,true);CHECK(p.cur<0&&p.captureHover);
 p.finish();p.downMouse(pt,132);pt.x+=30;p.move(pt);CHECK(p.dragging);
 p.upMouse(pt);CHECK(!p.pressed&&!p.dragging&&p.cur==-1&&!p.clickDue);
 p.resolveClick(now+10000);CHECK(p.cur<0);
 p.command(ToggleMouse);p.mouseTease(pt,now+2000,false);CHECK(!p.captureHover);p.command(ToggleMouse);
 log<<"Both formerly triggering fast swipes, drag-release, and opt-out passed"<<endl;
 int samples=0,clicks=0;p.seed=77302;
 for(int sc=0;sc<4;sc++){
    p.size=sc;p.feet={(p.work.left+p.work.right)/2,(p.work.top+p.work.bottom)/2};p.finish();
    int u=p.unit();
    auto pos=[&](double x,double y){return POINT{p.feet.x+LONG(lround(x*u)),p.feet.y+LONG(lround(y*u))};};
    now=GetTickCount64();
    for(int j=0;j<2;j++){
       p.eco=j;p.finish();int count0=p.passes;
       for(POINT outside:{pos(1.46,-.48),pos(0,.99),pos(-1.46,-.48),pos(0,-1.95)}){
          p.mouseTease(outside,now+=22,true);CHECK(!p.captureHover);
       }
       for(POINT lower:{pos(0,.88),pos(.55,.76),pos(-.55,.76),pos(1.39,-.48),pos(-1.39,-.48),pos(0,-1.86)}){
          p.mouseTease(lower,now+=25,true);CHECK(p.captureHover&&p.wings.visible&&p.cur<0);
          p.mouseTease(pos(0,1.16),now+=25,true);CHECK(!p.captureHover);
       }
       for(int y=-13;y<=8;y++){
          for(double x:{-.32,.32,-.32,.32}){
             p.mouseTease(pos(x,y*.1),now+=58,true);samples++;
             CHECK(p.cur<0&&!p.clickDue&&p.captureHover&&p.wings.visible);
          }
       }
       p.next=now;p.advance(now);CHECK(p.cur<0&&p.next==forever);
       for(int k=0;k<6;k++){
          p.mouseTease(pos(0,.74),now+=55000,true);
          p.advance(now);CHECK(p.next==forever&&p.cur<0&&p.captureHover);
       }
       p.mouseTease(pos(0,1.04),now+=100,true);CHECK(p.captureHover);
       p.mouseTease(pos(0,1.18),now+=100,true);CHECK(!p.captureHover&&p.next!=forever&&p.next>=now+19000);
       CHECK(p.passes==count0);
       p.advance(p.next-1);CHECK(p.cur<0);
       p.advance(p.next);CHECK(p.cur>=0);p.finish();
    }
    p.eco=false;
    for(int part=1;part<=4;part++){
       POINT a=part==Head?pos(0,-.73):part==Belly?pos(0,-.29):pos(part==PawLeft?.282:-.282,-.198);
       bool opt1=false,opt2=false;
       for(int rep=0;rep<12;rep++){
          p.finish();CHECK(int(p.part(a))==part);
          p.downMouse(a,0);CHECK(p.pressed&&int(p.spot)==part);p.upMouse(a);
          CHECK(!p.pressed&&p.clickDue&&p.cur<0);
          Time due=p.clickDue;
          p.resolveClick(due-5);CHECK(p.cur<0);
          p.resolveClick(due);CHECK(p.cur>=0&&!p.clickDue);
          auto clip1=part==Head?PEEK:part==Belly?STRETCH:part==PawLeft?PAWL:PAWR;
          auto clip2=part==Belly?JUMP:HELLO;
          CHECK(p.cur==clip1||p.cur==clip2);
          opt1|=p.cur==clip1;opt2|=p.cur==clip2;
          int passes=p.passes;p.resolveClick(due+800);CHECK(p.passes==passes);clicks++;
       }
       CHECK(opt1&&opt2);
    }
    p.finish();
    pt=pos(.31,-.95);CHECK(p.part(pt)==None);
    p.downMouse(pt,0);p.upMouse(pt);CHECK(!p.clickDue);
    pt=pos(0,-.32);p.downMouse(pt,0);p.upMouse(pos(0,.2));CHECK(!p.clickDue);
    p.downMouse(pt,0);p.upMouse(pt);CHECK(p.clickDue);
    p.handle(WM_LBUTTONDBLCLK,0,0);CHECK(!p.clickDue&&p.cur==FRONT);
    p.handle(WM_TIMER,click,0);CHECK(p.cur==FRONT);p.finish();
    p.downMouse(pt,0);p.upMouse(pt);CHECK(p.clickDue);p.command(TogglePause);
    p.resolveClick(GetTickCount64()+2000);CHECK(p.pause&&p.cur<0&&!p.clickDue);p.command(TogglePause);
 }
 log<<samples<<" hover samples, 4 sizes x 2 power modes, 330s simulated holds, edge hysteresis and away-only playlist passed"<<endl;
 log<<clicks<<" part-based clicks, transparent pixels, canceled releases, double clicks and paused state passed"<<endl;
 p.size=1;p.eco=false;p.battery=false;p.finish();now=GetTickCount64();

 int idle=p.paints;
 pt={p.feet.x-2*h,p.feet.y-h*65/100};
 for(int i=0;i<110;i++)p.mouseTease(pt,now+110*i,true);
 CHECK(p.paints==idle&&!p.captureHover&&!p.wings.visible);
 now+=12400;
 int last=0,largest=0,changes=0;
 for(int i=0;i<=120;i++){
    pt.x=p.feet.x+int(lround(h*(-1.02+2.04*i/120)));
    p.mouseTease(pt,now+16*i,true);CHECK(p.cur<0&&p.captureHover&&p.wings.visible);
    int bucket=p.shown-scene[LOOK].index;CHECK(bucket>=0&&bucket<scene[LOOK].n);
    int col=bucket%COLS;if(i>0){largest=max(largest,abs(col-last));changes+=col!=last;}
    last=col;
    if(i==10)CHECK(col<=5);
    if(i==60)snapshot(p,"check/pet/gaze.raw");
 }
 CHECK(last>=28&&largest<=3&&changes>=26);
 for(auto handle:p.wings.local)CHECK(handle!=nullptr);
 CHECK(SendMessageW(p.wings.overlay,WM_NCHITTEST,0,0)==HTTRANSPARENT);
 idle=p.paints;
 for(int i=0;i<32;i++)p.mouseTease(pt,now+2600+110*i,true);
 CHECK(p.paints-idle<=1);
 pt.x=p.feet.x+int(h*1.51);p.mouseTease(pt,now+6600,true);CHECK(p.captureHover);
 pt.x=p.feet.x+int(h*1.72);p.mouseTease(pt,now+6700,true);
 CHECK(!p.captureHover&&!p.wings.visible&&p.shown!=p.resting());
 for(int i=1;i<32;i++)p.mouseTease(pt,now+6700+16*i,true);
 CHECK(p.shown==p.resting());
 p.command(ToggleWings);pt.x=p.feet.x-h/2;
 p.mouseTease(pt,now+8000,false);CHECK(p.captureHover&&!p.wings.visible);
 p.command(ToggleWings);p.finish();
 log<<"Gaze sweep: "<<changes<<" angle changes, max adjacent horizontal step "<<largest<<"; range hysteresis, smooth return, all cursor frames, pass-through and opt-out passed"<<endl;
 CHECK(!p.partner&&!p.rawActive);
 p.command(TogglePartner);CHECK(p.cur==SIT&&!p.rawActive);
 p.advance(p.began+700);CHECK(p.cur<0&&p.rawActive&&p.shown==scene[TAP].index&&p.next==forever);
 p.advance(GetTickCount64()+200000);CHECK(p.cur<0&&p.rawActive);
 now=GetTickCount64();
 p.pulse(now);CHECK(p.tapping&&!p.rightPaw);
 p.pulse(now+30);CHECK(!p.pendingTap);
 p.animateTap(now+78);CHECK(p.shown==scene[TAP].index+4);
 snapshot(p,"check/pet/tap-left.raw");
 for(int k=110;k<200;k++)p.pulse(now+k);
 p.animateTap(now+201);CHECK(p.tapping&&p.rightPaw&&!p.pendingTap);
 p.animateTap(now+280);CHECK(p.shown==scene[TAP].index+13);
 snapshot(p,"check/pet/tap-right.raw");
 p.animateTap(now+415);CHECK(p.shown==scene[TAP].index&&!p.tapping&&!p.pendingTap);
 p.pulse(now+540);p.command(TogglePause);
 CHECK(!p.tapping&&!p.rawActive);p.pulse(now+640);CHECK(!p.tapping);
 p.command(TogglePause);CHECK(p.rawActive);
 p.menuOpen=true;p.syncSensors();CHECK(!p.rawActive);p.menuOpen=false;p.syncSensors();
 p.command(ToggleHide);CHECK(!p.rawActive);p.command(ToggleHide);CHECK(p.rawActive);
 p.handle(WM_WTSSESSION_CHANGE,WTS_SESSION_LOCK,0);CHECK(!p.rawActive);
 p.handle(WM_WTSSESSION_CHANGE,WTS_SESSION_UNLOCK,0);CHECK(p.rawActive);
 p.handle(WM_POWERBROADCAST,PBT_APMSUSPEND,0);CHECK(!p.rawActive);
 p.handle(WM_POWERBROADCAST,PBT_APMRESUMEAUTOMATIC,0);CHECK(p.rawActive);
 p.screenOff=true;p.setState();CHECK(!p.rawActive);p.screenOff=false;p.setState();CHECK(p.rawActive);
 p.queue({{STRETCH}},0);CHECK(!p.rawActive);p.advance(p.began+4000);CHECK(!p.rawActive&&p.alarm==0);
 p.advance(p.bubbleEnd);CHECK(p.rawActive&&p.partner);p.command(TogglePartner);
 CHECK(!p.rawActive&&!p.partner&&p.cur==SIT&&p.reverse);
 p.advance(p.began+350);CHECK(p.shown==scene[SIT].index+9);
 p.advance(p.began+700);CHECK(p.cur<0&&p.shown==p.resting());p.finish();
 log<<"Opt-in keyboard mode: synthetic bursts, both paws, idle and cancellation across all interrupt states passed"<<endl;

 {
    Ink graphics;CHECK(graphics.token);
    p.alarms[0].mins=45;p.alarms[1].mins=60;for(auto &a:p.alarms)a.restart(GetTickCount64());
    p.trayOK=true;p.partner=true;Popup box;p.choices(box,GetTickCount64());p.partner=false;p.trayOK=false;
    int tries=0;
    for(UINT dpi:{96,120,144,192,288}){
       for(int corner=0;corner<4;corner++){
          RECT bounds{-1920,0,0,1040};POINT spot{corner&1?-1:-1920,corner&2?1039:0};
          box.layout(spot,bounds,dpi);
          for(int j=0;j<int(box.pages.size());j++){
             box.pg=j;box.hovered=2;
             CHECK(box.redraw());
             CHECK(box.pos.x>=bounds.left&&box.pos.x+box.w<=bounds.right);
             CHECK(box.pos.y>=bounds.top&&box.pos.y+box.h<=bounds.bottom);
             float y=Popup::pad;int i=0;
             for(auto &r:box.pages[j]){
                CHECK(box.pick(box.w/2,int((y+r.dy()*.5f)*box.scale))==(r.live()?i:-1));
                y+=r.dy();i++;
             }
             if(corner==0&&(dpi==96||dpi==144)){
                ofstream f("check/pet/menu"+to_string(dpi)+"-"+to_string(j)+".raw",ios::binary);
                f.write((const char*)&box.w,4);f.write((const char*)&box.h,4);
                for(int k=0;k<box.h;k++)f.write((const char*)(box.canvas.p+k*box.canvas.stride),4*box.w);
             }
             tries++;
          }
       }
    }
    box.pg=0;box.hovered=-1;box.key(VK_UP);CHECK(box.pages[0][box.hovered].id==Exit);
    box.key(VK_DOWN);CHECK(box.hovered==0);
    box.select(-3);box.select(-4);box.key(VK_LEFT);CHECK(box.pg==3);box.key(VK_ESCAPE);CHECK(box.pg==0);
    box.select(-2);box.select(-6);box.key(VK_LEFT);CHECK(box.pg==2);box.key(VK_ESCAPE);
    box.key(VK_DOWN);box.key(VK_DOWN);box.key(VK_DOWN);box.key(VK_RETURN);CHECK(box.done&&box.selection==TogglePartner);
    log<<tries<<" native menu layouts, hit targets, Escape, arrow and enter navigation passed"<<endl;
 }

 for(int id=ChooseFront;id<=TypeOnce;id++){
   p.command(id);CHECK(p.cur>=0);
   int budget=20;
   while(p.cur>=0&&--budget)p.advance(p.began+(scene[p.cur].n*1000+29)/30);
   CHECK(budget>0&&p.sequence.empty()&&!p.renderFailures);
 }
 log<<"All direct action sequences completed"<<endl;
 p.command(ChooseFront);p.advance(p.began+2510);snapshot(p,"check/pet/reel.raw");
 p.command(TogglePause);int n=p.paints;p.advance(GetTickCount64()+40000);CHECK(p.paints==n&&p.cur==-1);
 p.command(TogglePause);p.command(ToggleHide);CHECK(p.blocked());p.command(ToggleHide);
 p.handle(WM_WTSSESSION_CHANGE,WTS_SESSION_LOCK,0);CHECK(p.blocked());
 p.handle(WM_WTSSESSION_CHANGE,WTS_SESSION_UNLOCK,0);CHECK(!p.blocked());
 p.handle(WM_POWERBROADCAST,PBT_APMSUSPEND,0);CHECK(p.blocked());
 p.handle(WM_POWERBROADCAST,PBT_APMRESUMEAUTOMATIC,0);CHECK(!p.blocked());
 CHECK(!p.renderFailures);
 log<<"Pause, tray state, lock and power state passed. No failed paints."<<endl;
 #undef CHECK
 return 0;
}
static uint64_t cpuTicks(){
 FILETIME a,b,c,d;GetProcessTimes(GetCurrentProcess(),&a,&b,&c,&d);
 return (uint64_t(c.dwHighDateTime+d.dwHighDateTime)<<32)+uint64_t(c.dwLowDateTime)+d.dwLowDateTime;
}
static int profilePet(Pet& p){
 ofstream os("check/pet/profile.csv");
 os<<"test,milliseconds,ms_cpu,one_core_percent,cpu_percent,working_set_MiB,private_MiB,paints,timer_events,handles,gdi"<<endl;
 p.power();p.battery=false;p.eco=false;
 auto run=[&](const char* label,DWORD span,int simulate=0){
    Time start=GetTickCount64(),end=start+span;int old=p.paints,e=p.events;
    Time due=start;uint64_t base=cpuTicks();
    while(GetTickCount64()<end){
       Time current=GetTickCount64();
       if(simulate&&current>=due){
          if(simulate==1)p.pulse(current);
          if(simulate==2){
             POINT target{p.feet.x+int(.94*p.unit()*sin((current-start)*.00126)),p.feet.y-int(p.unit()*(.64+.44*cos((current-start)*.00126)))};
             p.mouseTease(target,current,true);KillTimer(p.hwnd,hover);
          }
          due=current+(simulate==1?72:16);
       }
       Time stop=simulate?min(due,end):end;
       if(current<stop)MsgWaitForMultipleObjectsEx(0,nullptr,DWORD(stop-current),QS_ALLINPUT,MWMO_INPUTAVAILABLE);
       MSG msg{};while(PeekMessageW(&msg,nullptr,0,0,PM_REMOVE)){TranslateMessage(&msg);DispatchMessageW(&msg);}
    }
    double d=GetTickCount64()-start,used=(cpuTicks()-base)/10000.0;
    auto h=GetCurrentProcess();PROCESS_MEMORY_COUNTERS_EX mem{};mem.cb=sizeof(mem);
    GetProcessMemoryInfo(h,(PROCESS_MEMORY_COUNTERS*)&mem,sizeof(mem));DWORD handles=0;GetProcessHandleCount(h,&handles);
    os<<label<<","<<d<<","<<used<<","<<100*used/d<<","<<100*used/d/GetActiveProcessorCount(ALL_PROCESSOR_GROUPS)<<","<<mem.WorkingSetSize/1048576.<<","<<mem.PrivateUsage/1048576.<<","<<p.paints-old<<","<<p.events-e<<","<<handles<<","<<GetGuiResources(h,GR_GDIOBJECTS)<<endl;
 };
 p.finish();run("idle",8000);
 p.command(ToggleMouse);run("idle_mouse_off",5100);p.command(ToggleMouse);
 p.automatic=false;p.finish();KillTimer(p.hwnd,hover);run("gaze_simulated",5300,2);p.finish();
 p.command(TogglePartner);p.advance(p.began+700);
 run("keyboard_wait",5200);run("keyboard_simulated",5500,1);
 p.command(TogglePartner);p.finish();p.automatic=true;
 p.fish(false,true,false);run("fishing",10500);
 p.eco=true;p.fish(false,true,false);run("fishing_eco",10500);
 p.eco=true;p.fish(false,true,false);run("fishing_eco_return",10500);
 p.eco=false;p.fish(false,true,false);run("fishing_return",10500);
 p.queue({{SLEEP}});run("sleep",6700);
 p.queue({{TYPING}});run("typing",5020);
 p.queue({{WATER}},1);run("water",5300);
 p.command(TogglePause);run("paused",6000);
 p.command(TogglePause);p.handle(WM_WTSSESSION_CHANGE,WTS_SESSION_LOCK,0);run("locked",5000);
 return p.renderFailures?5:0;
}

