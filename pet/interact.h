// Methods of Pet. Only use the keyboard device header during an explicitly
// requested session. No text, make/break data, scan codes or key identities.
 bool canSense() const{
    return !blocked()&&!pause&&!pressed&&!menuOpen&&!clickDue&&cur<0&&alarm<0;
 }
 int resting() const {
    return partner&&alarm<0?scene[TAP].index:scene[LOOK].index+CENTER_VIEW;
 }
 bool keyboard(bool enable){
    if(rawActive==enable)return true;
    if(!test){
       RAWINPUTDEVICE dev{1,6,enable?DWORD(RIDEV_INPUTSINK):DWORD(RIDEV_REMOVE),enable?hwnd:nullptr};
       if(!RegisterRawInputDevices(&dev,1,sizeof(dev)))return false;
    }
    rawActive=enable;return true;
 }
 void stopTap(){
    KillTimer(hwnd,tapTick);tapping=pendingTap=false;
    keyboard(false);
 }
 void clearGaze(){
    KillTimer(hwnd,hover);captureHover=false;gaze={};wings.hide();
 }
 void syncSensors(){
    bool active=canSense();
    if(!active||!partner)stopTap();
    else if(!keyboard(true)){
       partner=false;finish();
       MessageBoxW(hwnd,L"系统未能启用键盘联动，已恢复普通模式。",L"尼莫",MB_OK|MB_ICONINFORMATION);
       return;
    }
    if(!active||!playMouse||partner)clearGaze();
    else if(!captureHover)SetTimer(hwnd,hover,economy()?200:108,nullptr);
 }
 void beginTap(Time now){
    tapping=true;pendingTap=false;tapStart=now;rightPaw=!rightPaw;
    show(scene[TAP].index+(rightPaw?9:0)+1);
    SetTimer(hwnd,tapTick,economy()?44:22,nullptr);
 }
 void pulse(Time now){
    if(!partner||!rawActive||!canSense())return;
    if(!tapping)beginTap(now);
    else if(now-tapStart>=100)pendingTap=true;   // one follow-up at most
 }
 void animateTap(Time now){
    if(!tapping||!canSense()||!partner){stopTap();return;}
    int i=1+int((now-tapStart)/25);
    if(i>=9){
       if(pendingTap)beginTap(now);
       else{KillTimer(hwnd,tapTick);tapping=false;show(resting());}
    }else show(scene[TAP].index+(rightPaw?9:0)+i);
 }
 // Measure distance from the middle of the dog. Head direction still uses eye level.
 bool inRange(POINT pt,int h,bool alreadyInside)const{
    double x=(pt.x-feet.x)/double(h),y=(pt.y-feet.y)/double(h)+.48;
    double radius=alreadyInside?1.60:1.42;
    return x*x+y*y<=radius*radius;
 }
 // A click must start and end over the displayed dog, not its transparent bounds.
 Spot part(POINT pt){
    if(shown<scene[LOOK].index||shown>=scene[LOOK].index+scene[LOOK].n)return None;
    int h=unit(),x=pt.x-origin.x,y=pt.y-origin.y;
    const auto &s=frame[shown];
    if(x<0||y<0||x>=px(s.w,h)||y>=px(s.h,h)||!output.p)return None;
    if((output.p[y*output.stride+x]>>24)<48)return None;
    double up=(feet.y-pt.y)/double(h),across=(pt.x-feet.x)/double(h);
    if(up>=.53)return Head;
    if(up>=.07&&up<.46&&abs(across)>=.21)return across>0?PawLeft:PawRight;
    return Belly;
 }
 void cancelClick(){
    KillTimer(hwnd,click);clickDue=0;spot=None;
 }
 void resolveClick(Time now){
    if(!clickDue)return;
    if(now<clickDue){SetTimer(hwnd,click,UINT(clickDue-now),nullptr);return;}
    Spot hit=spot;
    cancelClick();
    if(hit==None||partner||!canSense())return;
    // Choose a reaction only on a completed single click.
    bool first=(rnd()&1)!=0;
    switch(hit){
       case Head:queue({{first?PEEK:HELLO}});break;
       case Belly:queue({{first?STRETCH:JUMP}});break;
       case PawLeft:case PawRight:queue({{first?(hit==PawLeft?PAWL:PAWR):HELLO}});break;
       default:break;
    }
 }
 void mouseTease(POINT pt,Time now,bool timer){
    if(!playMouse||!canSense()||partner){clearGaze();return;}
    if(!timer&&captureHover)return;
    if(timer)events++;
    int h=unit();
    double dx=(pt.x-feet.x)/double(h),dy=(pt.y-feet.y)/double(h)+.65;
    bool nearPet=inRange(pt,h,captureHover);
    if(nearPet){
       if(!captureHover){
          captureHover=true;gaze.moved=gaze.flap=now;
          next=forever;wake(now); // Only scheduled reminders run while following.
       }
       if(pt.x!=gaze.point.x||pt.y!=gaze.point.y){
          if(now-gaze.moved>950)gaze.flap=now;
          gaze.moved=now;gaze.point=pt;
       }
       if(butterflies&&wings.prepare(hwnd,art,clamp(40*h/sizes[size],32,90))){
          int ix=(now-gaze.moved<880)?int((now-gaze.flap)/38%BUTTERFLY_COUNT):1;
          wings.follow(pt,ix,test);
       }
    }else{
       if(captureHover){
          captureHover=false;
          standby(now);wake(now); // Start a fresh idle interval on exit.
       }
       wings.hide();
       if(!gaze.last){SetTimer(hwnd,hover,economy()?200:108,nullptr);return;}
    }
    gaze.tick(nearPet?15*tanh(dx*2.17):0,nearPet?6*tanh(dy*2.12):0,now);
    int col=clamp(int(lround(gaze.x))+COLS/2,0,COLS-1);
    int row=clamp(int(lround(gaze.y))+ROWS/2,0,ROWS-1);
    show(scene[LOOK].index+row*COLS+col);
    if(!nearPet&&col==COLS/2&&row==ROWS/2)gaze={};
    bool active=gaze.last&&(!nearPet||now-gaze.moved<900);
    SetTimer(hwnd,hover,active?(economy()?31:15):nearPet?(economy()?100:54):(economy()?200:108),nullptr);
 }
