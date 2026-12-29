 void choices(Popup &box,Time before){
    auto &p=box.pages;
    p[0]={
      {L"钓到传奇",BigFish,Fishy,-1,L"连播"},
      {L"倒头就睡",ShowSleep,Luna},
      {L"键盘搭档",TogglePartner,Board,int(partner)},
      {L"更多动作",-1,Games},{L""},
      {L"休息与喝水",-3,Alarm},{L"偏好设置",-2,Bars},{L""},
      {pause?L"恢复活动":L"暂停活动",TogglePause,pause?PlayIcon:PauseIcon}
    };
    if(trayOK)p[0].push_back({hide?L"显示尼莫":L"隐藏到托盘",ToggleHide,hide?SeeIcon:HideIcon});
    p[0].push_back({L"退出尼莫",Exit,PowerIcon});
    auto title=[](const wchar_t* s){return Row{s,Popup::back,Back};};
    auto pick=[](wstring name,int id,bool tick){return Row{name,id,Plain,-1,L"",tick};};
    p[1]={title(L"更多动作"),{L""},
      pick(L"正面钓鱼",ChooseFront,!view),pick(L"背面钓鱼",ChooseRear,view),
      {L"举鱼转圈",RoundTrip},{L"提鱼跑",GoRun},{L""},
      {L"戴眼镜敲键盘",TypeOnce,Plain,-1,L"演示"},
      {L"站着打盹",Nod},{L"挥爪打招呼",Greet},{L"歪头听",Inspect},{L"开心蹦一下",Cheer},
      {L"伸懒腰",ShowStretch},{L"捧杯喝水",ShowDrink}
    };
    const wchar_t* sizesText[]={L"小",L"适中",L"大",L"特大"};
    p[2]={title(L"偏好设置"),{L""},{L"鼠标逗尼莫",ToggleMouse,Plain,int(playMouse)},
      {L"蓝蝴蝶",ToggleWings,Plain,int(playMouse&&butterflies)},
      {L"离开后自动轮播",ToggleAuto,Plain,int(automatic)},
      {L"手动钓鱼原声",ToggleVoice,Plain,int(voice)},
      {L"试听「呜～传奇！」",Sample},{L""},
      {L"桌宠大小",-6,Plain,-1,sizesText[size]},
      {L"移到屏幕中央",Center},
      battery?Row{L"省电模式",0,Plain,-1,L"电池供电中"}:Row{L"省电模式",ToggleEco,Plain,int(eco)}
    };
    p[6]={title(L"桌宠大小"),{L""}};
    for(int i=0;i<4;++i)p[6].push_back(pick(sizesText[i],Size1+i,i==size));
    p[3]={title(L"休息与喝水"),{L""}};
    for(int k=0;k<2;k++){
       auto &timer=alarms[k];const wchar_t* name=k?L"喝水提醒":L"休息提醒";
       p[3].push_back({name,-4-k,Plain,-1,timer.mins?to_wstring(timer.mins)+L" 分钟":L"关闭"});
       auto &q=p[4+k];q={title(name),{L""}};
       for(int i=0;i<7;i++)q.push_back(pick(i?to_wstring(periods[i])+L" 分钟":L"关闭",(k?Water1:Rest1)+i,timer.mins==periods[i]));
       if(timer.mins){
          wstring hint;
          if(alarm==k)hint=L"正在提醒";
          else if(pause||blocked())hint=L"已暂停";
          else hint=L"下次约 "+to_wstring(timer.due<=before?0:(timer.due-before+59999)/60000)+L" 分钟后";
          q.push_back({L""});q.push_back({hint});q.push_back({L"改为 5 分钟后提醒",k?WaterDelay:RestDelay});
       }
    }
 }
 void popup(POINT at){
    if(menuOpen||pressed)return;
    menuOpen=true;KillTimer(hwnd,react);cancelClick();
    if(tapping)show(resting());
    syncSensors();
    Time before=GetTickCount64();
    Popup box;choices(box,before);
    int cmd=box.track(hwnd,at);
    menuOpen=false;
    if(!IsWindow(hwnd))return;
    Time elapsed=GetTickCount64()-before;
    if(cur>=0)began+=elapsed;
    if(alarm>=0)bubbleEnd+=elapsed;
    if(canSense()&&!partner)show(resting());
    command(cmd);
 }
