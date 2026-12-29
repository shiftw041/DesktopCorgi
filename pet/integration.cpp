// Native off-screen integration check. Run separately from the desktop release.
// No SendInput, foreground activation, global cursor changes or reading user input.
#include "main.cpp"
int main(){
    HINSTANCE hi=GetModuleHandleW(nullptr);Pet pet;pet.test=true;
    ofstream report("check/pet/integration.txt");
    #define REQUIRE(x) do{if(!(x)){report<<"FAIL "<<__LINE__<<" "<<#x<<" error "<<GetLastError()<<endl;return __LINE__;}}while(0)
    REQUIRE(pet.setup(hi));
    // Verify the OS registration and removal synchronously without dispatching input.
    UINT n=0;REQUIRE(!GetRegisteredRawInputDevices(nullptr,&n,sizeof(RAWINPUTDEVICE))&&!n);
    pet.test=false;
    bool registered=pet.keyboard(true);
    RAWINPUTDEVICE devices[2]{};n=2;UINT count=GetRegisteredRawInputDevices(devices,&n,sizeof(RAWINPUTDEVICE));
    bool removed=pet.keyboard(false);pet.test=true;
    REQUIRE(registered&&count==1&&devices[0].usUsagePage==1&&devices[0].usUsage==6);
    REQUIRE(devices[0].hwndTarget==pet.hwnd&&devices[0].dwFlags==RIDEV_INPUTSINK);
    REQUIRE(removed&&!GetRegisteredRawInputDevices(nullptr,&n,sizeof(RAWINPUTDEVICE))&&!n);
    report<<"Windows keyboard notification registration and removal verified. No input read."<<endl;
    {
       Ink ink;Popup menu;pet.trayOK=true;pet.choices(menu,GetTickCount64());pet.trayOK=false;
       WNDCLASSW wc{};wc.lpszClassName=L"Nemo.OffscreenMenuTest";wc.lpfnWndProc=Popup::entry;
       wc.hInstance=hi;REQUIRE(RegisterClassW(&wc));
       auto w=CreateWindowExW(WS_EX_LAYERED|WS_EX_NOACTIVATE|WS_EX_TOOLWINDOW,wc.lpszClassName,L"",WS_POPUP,-28000,-28000,1,1,pet.hwnd,nullptr,hi,&menu);
       REQUIRE(w);menu.layout({-28200,-28500},{-30000,-30000,-26000,-26000},144);
       REQUIRE(menu.redraw());
       auto push=[&](int item){
          float y=Popup::pad;for(int i=0;i<item;i++)y+=menu.pages[menu.pg][i].dy();
          y+=menu.pages[menu.pg][item].dy()*.5f;
          auto at=MAKELPARAM(menu.w/2,int(y*menu.scale));
          SendMessageW(w,WM_MOUSEMOVE,0,at);
          SendMessageW(w,WM_LBUTTONDOWN,MK_LBUTTON,at);
          SendMessageW(w,WM_LBUTTONUP,0,at);
       };
       push(5);REQUIRE(menu.pg==3);push(3);REQUIRE(menu.pg==5);push(0);push(0);
       REQUIRE(menu.pg==0);push(6);REQUIRE(menu.pg==2);push(8);REQUIRE(menu.pg==6);
       push(0);push(0);push(2);REQUIRE(menu.done&&menu.selection==TogglePartner);
       DestroyWindow(w);report<<"Native layered window received off-screen mouse messages for submenu, return and toggle."<<endl;
    }
    pet.finish();pet.battery=false;
    int h=pet.unit();Time start=GetTickCount64();
    ofstream trace("check/pet/follow.csv");
    trace<<"frame,look,x,y,wing"<<endl;
    for(int i=0;i<336;i++){
       double a=i*6.2831853/284.;
       double x=-.83*cos(a),y=-.18-.48*sin(2*a);
       if(i>=284)x-=.03*(i-284);
       POINT target{pet.feet.x+LONG(lround(h*x)),pet.feet.y+LONG(lround(h*(y-.65)))};
       pet.mouseTease(target,start+int(i*1000./60),true);
       REQUIRE(pet.cur<0);
       if(i%2==0)trace<<i/2<<","<<pet.shown-scene[LOOK].index<<","<<double(target.x-pet.feet.x)/h<<","<<double(target.y-pet.feet.y)/h<<","<<pet.wings.at<<endl;
    }
    REQUIRE(pet.shown==pet.resting()&&!pet.captureHover);
    report<<"336 simulated pointer positions, smooth return and butterfly departure verified."<<endl;
    // Align the simulated origin to the hidden test window before routing native clicks.
    POINT originalFeet=pet.feet;
    for(int part=1;part<=4;part++){
       pet.feet=originalFeet;pet.finish();
       POINT zero{};ClientToScreen(pet.hwnd,&zero);
       pet.feet.x+=zero.x-pet.origin.x;pet.feet.y+=zero.y-pet.origin.y;pet.origin=zero;
       auto y=part==Head?.72:part==Belly?.33:.2,x=part==PawLeft?.28:part==PawRight?-.28:0.;
       auto point=MAKELPARAM(pet.feet.x-zero.x+int(h*x),pet.feet.y-zero.y-int(h*y));
       SendMessageW(pet.hwnd,WM_LBUTTONDOWN,MK_LBUTTON,point);
       REQUIRE(pet.pressed&&int(pet.spot)==part);
       SendMessageW(pet.hwnd,WM_LBUTTONUP,0,point);
       REQUIRE(!pet.pressed&&pet.cur<0&&pet.clickDue!=0);
       pet.clickDue=GetTickCount64();SendMessageW(pet.hwnd,WM_TIMER,click,0);
       REQUIRE(!pet.clickDue&&pet.cur>=0);
    }
    pet.feet=originalFeet;pet.finish();
    report<<"All 4 hit zones passed through native left-button down/up and timer messages."<<endl;

    pet.command(TogglePartner);pet.advance(pet.began+710);REQUIRE(pet.rawActive);
    pet.command(ChooseRear);REQUIRE(!pet.rawActive);
    for(Clip k:{SIT,REAR,PRIZE,OFFER,SIT}){
       REQUIRE(pet.cur==k);pet.advance(pet.began+(scene[k].n*1000+29)/30+1);
    }
    REQUIRE(pet.rawActive&&pet.shown==scene[TAP].index);
    report<<"Typing mode leaves the desk for fishing and returns to the desk."<<endl;
    DestroyWindow(pet.hwnd);return 0;
}


