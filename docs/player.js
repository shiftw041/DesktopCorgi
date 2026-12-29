'use strict'
;(() => {
const $=id=>document.getElementById(id)
const d=JSON.parse($('motionData').textContent)
const {names,labels,frames,seq,cuts,poster,bounds}=d
const stage=$('view'),movie=$('movie'),bar=$('meter'),cover=$('cover'),sprite=$('sprite'),orbit=$('orbit'),wing=$('wing')
const file=key=>window.nemoFiles?.[key] || 'assets/'+key
const offline=location.protocol==='file:'||!!window.nemoFiles
const clamp=(n,lo,hi)=>Math.min(hi,Math.max(lo,n))
const has=(el,show)=>{if(el.hidden===show)el.hidden=!show}
const setPressed=(b,v)=>{if(b.getAttribute('aria-pressed')!==String(v))b.setAttribute('aria-pressed',String(v))}
const icon=(b,k)=>b.querySelector('use').setAttribute('href','#'+k)
const pick=a=>a[Math.floor(Math.random()*a.length)]
const labelsByName=Object.fromEntries(names.map((k,j)=>[k,labels[j]]))
labelsByName.stand='站姿'
const buttons={}
const mainBox=[289,211,567,599]
const span=[Math.min(...bounds.map(b=>b[0])),Math.min(...bounds.map(b=>b[1])),Math.max(...bounds.map(b=>b[2])),Math.max(...bounds.map(b=>b[3]))]
let mode='pet',key='stand',at=0,playing=false,active=true,auto=!matchMedia('(prefers-reduced-motion: reduce)').matches
let speed=1,timer=0,turnTimer=0,frameRequest=0,pendingFrame=-1,model=null,modelPromise=null,change=0
let state='idle',last='',origin=0,startAt=0,turn=0,zoom=1,turnKey='',turnImage=null,turnVersion=0
let sx=.5,sy=.5,rect={},drag=null,lookX=7,lookY=2,aimX=7,aimY=2,lastEye=37
let noteTimer=0,eyeTimer=0,tapTimer=0,tap=0,tapping=false,queued=false,tapRight=false
let chosenFormat='',pendingSeek=null,started=false,loadStamp=0
let hasFull3D=!offline
const onScreen=()=>active&&!document.hidden
const live=()=>mode==='pet'
const animate=()=>mode==='film'||(live()&&state==='clip')
const idx=()=>names.indexOf(key)
const group=()=>key==='all'||key==='catch'
const first=()=>group()?0:cuts[seq.indexOf(key==='stand'?'lift':key)]
const count=()=>key==='all'?cuts[cuts.length-1]:key==='catch'?cuts[6]:key==='stand'?1:frames[idx()]
const chapter=()=>group()?Math.max(0,cuts.findIndex(c=>c>at)-1):seq.indexOf(key)
const current=()=>group()?seq[chapter()]:key
const localFrame=()=>group()?at-cuts[chapter()]:at
const box=()=>group()?span:key==='stand'?mainBox:bounds[idx()]
const label=k=>labelsByName[k]||''
const display=(el,value)=>{if(el.textContent!==value)el.textContent=value}
const say=(text,ms=0)=>{
 clearTimeout(noteTimer);display($('notice'),text);has($('notice'),!!text)
 if(ms)noteTimer=setTimeout(()=>say(''),ms)
}
const hint=()=>{
 const message=live()?state==='keys'?'在本页敲键盘，尼莫会跟着你打字':state==='drag'?'松开把我放在这里':state==='clip'?'点尼莫停下 · 拖动换位置':'摸摸尼莫，或拖动它换个位置'
 :mode==='model'?'拖动旋转 · 滚轮缩放 · 双击复位':mode==='orbit'?'左右拖动看一圈 · 滚轮缩放':key==='stand'?'选择一个动作开始播放':playing?'':'点击尼莫播放'
 display($('hint'),message)
}
function select(){
 const k=live()&&state==='keys'?'typing':current()
 const title=live()&&state!=='clip'?(state==='keys'?'键盘联动':state==='drag'?'拎起来了':'摸摸我'):label(k)
 display($('title'),title)
 if(last!==k){
    for(const [id,b] of Object.entries(buttons)){b.classList.toggle('active',k===id);setPressed(b,k===id)}
    last=k
 }
}
function sync(){
 $('workspace').dataset.mode=mode
 for(const tab of ['pet','film','orbit','refs'])setPressed($(tab+'Tab'),tab===mode||(mode==='model'&&tab==='orbit'))
 has($('workspace'),mode!=='refs');has($('comparison'),mode==='refs')
 has($('petDeck'),live());has($('deck'),!live())
 has($('resetView'),mode==='model'||mode==='orbit'||(live()&&(sx!==.5||sy!==.5||state!=='idle')))
 has($('all'),mode==='film'||live())
 has($('modelTab'),(mode==='orbit'&&hasFull3D)||mode==='model')
 $('modelTab').innerHTML=mode==='model'?'<svg><use href="#orbitIcon"/></svg>轻量环视':'<svg><use href="#cube"/></svg>实时 3D'
 $('modelTab').title=mode==='model'?'回到预渲染的 360° 环视':'按需加载约 16 MB 的完整三维模型，需要 WebGL 2'
 setPressed($('auto'),auto);setPressed($('keysMode'),state==='keys'&&live());setPressed($('all'),key==='all')
 icon($('toggle'),playing?'pause':'play')
 $('toggle').setAttribute('aria-label',playing?'暂停':'播放');$('toggle').title=(playing?'暂停':'播放')+'（空格）'
 for(const b of [bar,$('toggle'),$('prevFrame'),$('nextFrame')])b.disabled=mode!=='orbit'&&key==='stand'
 for(const b of [$('soundSwitch'),$('petSound')]){
   icon(b,movie.muted?'mute':'sound');b.title=movie.muted?'开启原声':'关闭原声';b.setAttribute('aria-label',b.title)
 }
 hint();select()
}
const position=(o,w,h,x,y)=>{
 o.style.width=w+'px';o.style.height=h+'px';o.style.left=x+'px';o.style.top=y+'px'
}
function fit(){
 const w=stage.clientWidth,h=stage.clientHeight
 if(!w||!h)return
 if(mode==='model'){model?.fit();return}
 if(mode==='orbit'){
    const edge=Math.min(w*.96,h*.83)*zoom
    position(orbit,edge,edge,w*.5,h*.49);return
 }
 if(live()&&state!=='clip'){
    const scale=Math.min(h*.72/317,w*.80/272)
    const a=272*scale,b=336*scale
    const x=clamp(sx*w,a*.48,w-a*.48),y=clamp(sy*h,b*.48+8,h-b*.48-10)
    rect={x,y,a,b}
    position(sprite,a,b,x,y);position(cover,a,b,x,y)
    stage.style.setProperty('--sx',x+'px');stage.style.setProperty('--sy',(y+b*.447)+'px')
    stage.style.setProperty('--sw',(a*.82)+'px')
    return
 }
 const [l,t,r,b]=box()
 const factor=Math.min(w*.90/(r-l),h*.74/(b-t))
 const a=(r-l)*factor,hh=(b-t)*factor
 const x=live()?clamp(sx*w,a*.5+5,w-a*.5-5):w*.5
 const y=live()?clamp(sy*h,hh*.5+9,h-hh*.5-16):h*.5
 rect={x,y,a,b:hh}
 position(movie,856*factor,656*factor,x+(428-(l+r)/2)*factor,y+(328-(t+b)/2)*factor)
 position(cover,w*.82,h*.74,w*.50,h*.50)
}
function surface(which){
 for(const el of [movie,sprite,orbit,cover,$('space')])has(el,el===which)
 stage.classList.toggle('rest',live()&&(which===sprite||which===cover)&&state!=='drag')
}
function status(){
 select()
 if(mode==='refs'||live())return
 const turning=mode==='orbit',max=turning?35:Math.max(1,count()-1),p=turning?turn:at
 bar.max=max;bar.value=p;bar.style.setProperty('--p',100*p/max+'%')
 display($('counter'),turning?String(p*10)+'°':(at+1)+' / '+count()+' 帧')
 if(mode==='model'&&model)model.pose(current(),localFrame(),box())
}
const getImage=src=>new Promise((resolve,reject)=>{
 const img=new Image()
 img.onload=()=>resolve(img);img.onerror=()=>reject(new Error('未能读取图片 '+src))
 img.src=file(src)
})
const bitmaps=new Map()
let spriteVersion=0
function tile(k,i){
 const generation=++spriteVersion,cols=k==='look'?15:k==='tap'?6:1
 const paint=im=>{
   if(!live()||generation!==spriteVersion||state==='clip')return
   const ctx=sprite.getContext('2d')
   ctx.clearRect(0,0,272,336);ctx.drawImage(im,(i%cols)*272,Math.floor(i/cols)*336,272,336,0,0,272,336)
   surface(sprite)
 }
 const ready=bitmaps.get(k)
 if(ready?.naturalWidth){paint(ready);return}
 if(!ready)bitmaps.set(k,getImage('pet-'+k+'.webp').then(img=>{bitmaps.set(k,img);return img}))
 bitmaps.get(k).then(paint,()=>{bitmaps.delete(k);if(generation===spriteVersion)say('动作图片未加载，移动鼠标可重试',1800)})
}
function hideWing(){
 has(wing,false);stage.classList.remove('touched')
}
function eyeStep(){
 clearTimeout(eyeTimer);eyeTimer=0
 if(!live()||state!=='idle'||!onScreen())return
 lookX+=(aimX-lookX)*.48;lookY+=(aimY-lookY)*.48
 const pos=Math.round(lookX)+15*Math.round(lookY)
 if(pos!==lastEye){
   lastEye=pos
   if(pos===37){++spriteVersion;surface(cover)}else tile('look',pos)
 }
 if(Math.abs(aimX-lookX)>.09||Math.abs(aimY-lookY)>.09)eyeTimer=setTimeout(eyeStep,35)
}
function gaze(x,y){
 aimX=x;aimY=y
 if(!eyeTimer)eyeStep()
}
function queueIdle(){
 clearTimeout(timer)
 if(!live()||state!=='idle'||!auto||!onScreen()||drag)return
 timer=setTimeout(()=>{
   if(!onScreen()||state!=='idle'||!live())return
   if(!wing.hidden)hideWing()
   choose(pick(['hello','peek','stretch','water','nap','jump','sleep','typing','catch']),true)
 },14500+Math.round(Math.random()*12500))
}
function clearPet(){
 clearTimeout(timer);clearTimeout(eyeTimer);clearTimeout(tapTimer);eyeTimer=0;queued=tapping=false
 ++spriteVersion;hideWing();drag=null;stage.classList.remove('dragging')
}
function idle(){
 pause(false);clearPet();key='stand';at=0;state='idle';say('')
 lookX=aimX=7;lookY=aimY=2;lastEye=37
 if(cover.getAttribute('src')!==file('idle.webp'))cover.src=file('idle.webp')
 surface(cover);fit();sync();queueIdle()
}
function keys(){
 if(!live())return
 if(state==='keys'){idle();return}
 pause(false);clearPet();say('');state='keys';key='stand';at=0
 fit();sync();surface(cover);tile('tap',0)
}
function strike(){
 if(tapping){queued=true;return}
 tapping=true;tap=0
 const first=tapRight?9:0;tapRight=!tapRight
 function step(){
   if(state!=='keys'||!onScreen()||!live()){queued=tapping=false;return}
   tile('tap',(first+tap)%18)
   if(++tap<=9)tapTimer=setTimeout(step,25)
   else {tapping=false;if(queued){queued=false;strike()}}
 }
 step()
}


function cancelLoop(){
 clearTimeout(turnTimer)
 if(frameRequest)cancelAnimationFrame(frameRequest)
 if(pendingFrame!==-1&&movie.cancelVideoFrameCallback)movie.cancelVideoFrameCallback(pendingFrame)
 frameRequest=0;pendingFrame=-1
}
function pause(refresh=true){
 cancelLoop();playing=false;movie.pause()
 if(refresh)sync()
}
function finish(){
 pause(false)
 if(live())idle()
 else {seek(count()-1);sync()}
}
function queueTick(){
 if(!playing||!onScreen())return
 if(animate()&&movie.requestVideoFrameCallback){
    pendingFrame=movie.requestVideoFrameCallback((ts,meta)=>{
       pendingFrame=-1;tick(ts,meta.mediaTime)
    })
 }else if(mode==='model')turnTimer=setTimeout(()=>tick(performance.now()),50)
 else if(mode==='orbit')turnTimer=setTimeout(()=>tick(performance.now()),1000/(12*speed))
 else frameRequest=requestAnimationFrame(ts=>tick(ts))
}
function tick(ts,media){
 if(!playing||!onScreen())return
 if(mode==='orbit'){rotateTo((turn+1)%36);queueTick();return}
 if(mode==='model'){
    const i=Math.floor(startAt+(ts-origin)*.03*speed)
    if(i>=count()){finish();return}
    if(i!==at){at=i;status()}
 }else if(animate()&&!movie.seeking&&movie.readyState>=2){
    const i=Math.floor((media??movie.currentTime)*30+.05)-first()
    if(i>=count()||movie.ended){finish();return}
    if(i!==at&&i>=0){at=i;status()}
 }
 queueTick()
}
function initMovie(type){
 chosenFormat=type;started=true;movie.preload='auto'
 movie.src=file(type);movie.style.mixBlendMode=type==='Nemo.mp4'?'multiply':'normal'
 movie.playbackRate=speed
}
function seek(i){
 if(mode==='orbit'){rotateTo((Math.round(i)+36)%36);return}
 at=clamp(Math.round(i),0,count()-1)
 if(animate()&&key!=='stand'){
    if(!started)initMovie(movie.canPlayType('video/mp4')||offline?'Nemo.mp4':'Nemo.webm')
    const target=(first()+at+.25)/30
    pendingSeek=target
    if(movie.readyState>=1||movie.duration){movie.currentTime=target;pendingSeek=null}
    else movie.currentTime=target
 }
 status()
}
function start(){
 if(playing||mode==='refs'||!onScreen())return
 if(mode!=='orbit'&&key==='stand')return
 if(at>=count()-1&&mode!=='orbit')seek(0)
 if(animate()){
    if(!started||Math.abs(movie.currentTime*30-first()-at)>1.15)seek(at)
    movie.playbackRate=speed
    const stamp=++loadStamp
    movie.play().catch(e=>{
       if(stamp!==loadStamp||e.name==='AbortError'||!playing||!animate())return
       pause();say('请点击播放按钮继续',2200)
    })
 }else if(mode==='model'){if(!model)return;origin=performance.now();startAt=at}
 playing=true;sync();cancelLoop();queueTick()
}
function movieVisible(){
 if(animate()&&key!=='stand'&&movie.readyState>=2&&!movie.seeking){
   surface(movie);say('')
 }
}
movie.addEventListener('loadedmetadata',()=>{
 if(pendingSeek!==null&&animate()){movie.currentTime=pendingSeek;pendingSeek=null}
})
for(const event of ['seeked','loadeddata','playing','canplay'])movie.addEventListener(event,movieVisible)
movie.addEventListener('waiting',()=>{if(animate()&&playing&&movie.readyState<2)say('正在加载动作…')})
movie.addEventListener('ended',()=>{if(animate()&&playing)finish()})
movie.addEventListener('error',()=>{
 if(!animate())return
 if(chosenFormat==='Nemo.mp4'&&!offline){
    const resume=playing;pause(false);initMovie('Nemo.webm');seek(at);if(resume)start()
 }else{
    pause();if(live())idle()
    say('视频未能播放，请用系统浏览器打开完整页面')
 }
})
function previewMovie(){
 fit()
 if(key==='stand'){
    cover.src=file('idle.webp');surface(cover);status();return
 }
 if(!started||movie.hidden){
    cover.src=file(current()==='prize'?'cover.webp':current()+'.webp')
    surface(cover)
 }
 seek(at);movieVisible()
}
function drawTurn(){
 if(mode!=='orbit'||!turnImage)return
 const s=turnImage.naturalWidth/6
 orbit.getContext('2d',{alpha:false}).drawImage(turnImage,(turn%6)*s,Math.floor(turn/6)*s,s,s,0,0,384,384)
 surface(orbit)
}
function rotateTo(n){turn=n;drawTurn();status()}
async function showTurn(k){
 const id=++turnVersion
 const ready=k===turnKey&&turnImage
 if(!ready){
    turnImage=null;turnKey=k;surface(orbit)
    const ctx=orbit.getContext('2d',{alpha:false})
    ctx.fillStyle='white';ctx.fillRect(0,0,384,384)
    say('正在加载环视图…')
    try{
       const img=await getImage('views/'+k+'.webp')
       if(id!==turnVersion||mode!=='orbit')return false
       turnImage=img
    }catch{
       if(id===turnVersion&&mode==='orbit')say('环视图未加载，点动作重试')
       return false
    }
 }
 if(mode!=='orbit'||id!==turnVersion)return false
 say('');fit();drawTurn();status();return true
}
async function detailed(){
 if(!hasFull3D||mode!=='orbit')return
 pause(false);sync()
 const serial=++change
 let timeout
 try{
    if(!modelPromise){
       const available=document.createElement('canvas').getContext('webgl2')
       if(!available)throw Error('WebGL2')
       available.getExtension('WEBGL_lose_context')?.loseContext()
       modelPromise=(async()=>{
          if(!window.openNemo)await new Promise((resolve,reject)=>{
             const script=document.createElement('script');script.src=file('model.js')
             script.onload=resolve;script.onerror=()=>reject(Error('Script'));document.head.append(script)
          })
          return window.openNemo($('space'),file('Nemo-Plush.glb.gz'))
       })()
    }
    say('正在载入实时模型，仍可拖动环视图…')
    model=await Promise.race([modelPromise,new Promise((_,reject)=>{timeout=setTimeout(()=>reject(Error('Timeout')),42000)})])
    if(change!==serial||mode!=='orbit')return
    mode='model';say('');surface($('space'));sync();fit();status()
    if(!model.canvas.dataset.connected){
       model.canvas.dataset.connected='1'
       model.canvas.addEventListener('webglcontextlost',e=>{
          e.preventDefault();modelPromise=null;model=null
          if(mode==='model')switchMode('orbit').then(()=>say('图形加速已中断，已恢复环视',2900))
       })
    }
 }catch(err){
    if(err.message!=='Timeout')modelPromise=null
    if(change===serial&&mode==='orbit'){
       if(err.message==='WebGL2'){hasFull3D=false;sync()}
       say(err.message==='WebGL2'?'浏览器没有启用 WebGL 2，仍可拖动环视':'实时模型暂未载入，可继续拖动环视',3400)
    }
 }finally{clearTimeout(timeout)}
}
function choose(k,play=true){
 if(mode==='refs')return
 ++change;++loadStamp;clearPet();pause(false);say('')
 key=k;at=0;last=''
 if(innerWidth<=810&&$('player').getBoundingClientRect().top<-16)$('player').scrollIntoView({block:'start'})
 if(live()){
   if(k==='stand'){idle();return}
   state='clip'
 }
 if(mode==='orbit'){
   turn=0;at=k==='stand'?0:poster[idx()];sync();status()
   showTurn(k);return
 }
 sync()
 if(animate())previewMovie()
 else {fit();status()}
 if(play&&k!=='stand')start()
}
async function switchMode(to){
 if(to===mode)return
 const wasPlaying=playing&&!live()&&mode!=='orbit'
 const prev=mode
 ++change;++turnVersion;++loadStamp
 pause(false);clearPet();say('')
 if(group()){const f=localFrame();key=current();at=f}
 mode=to;state='idle';sync()
 if(mode==='refs'){
    document.querySelectorAll('[data-ref]').forEach(img=>{if(!img.src)img.src=file(img.dataset.ref)})
    return
 }
 if(live()){idle();return}
 if(to==='film'&&key==='stand'){key='prize';at=poster[idx()]}
 if(to==='orbit'){
    turn=0;zoom=1
    if(prev!=='model')at=key==='stand'?0:poster[idx()]
    sync();status();await showTurn(key);return
 }
 sync();previewMovie()
 if(wasPlaying)start()
}
function toggle(){
 if(live())return state==='idle'?choose('catch'):idle()
 if(playing)pause();else start()
}
function resetView(){
 if(mode==='model'){model?.reset();return}
 if(mode==='orbit'){pause();zoom=1;fit();rotateTo(0);return}
 sx=.5;sy=.5;idle()
}


const point=e=>{const b=stage.getBoundingClientRect();return {x:e.clientX-b.left,y:e.clientY-b.top}}
function over(p){return Math.abs(p.x-rect.x)<rect.a*.44&&Math.abs(p.y-rect.y)<rect.b*.49}
function follow(e,p){
 if(e.pointerType==='touch'||state!=='idle'||!onScreen()){hideWing();return}
 const x=p.x-rect.x,y=p.y-rect.y+rect.b*.25
 if(Math.hypot(x,y*.8)>rect.b*1.08){hideWing();gaze(7,2);return}
 if(!wing.src)wing.src=file('wings.webp')
 wing.style.left=p.x+'px';wing.style.top=p.y+'px'
 stage.classList.add('touched');has(wing,true)
 gaze(7+clamp(10*x/rect.a,-7,7),2+clamp(4.5*y/rect.b,-2,2))
}
stage.addEventListener('touchstart',e=>{
 if(live()&&e.touches.length===1&&over(point(e.touches[0])))e.preventDefault()
},{passive:false})
stage.addEventListener('pointerdown',e=>{
 if(e.button!==0||!e.isPrimary||(!live()&&mode!=='orbit'))return
 const p=point(e)
 if(live()&&!over(p))return
 drag={...p,id:e.pointerId,x0:rect.x,y0:rect.y,turn,moved:false}
 stage.setPointerCapture(e.pointerId)
 if(mode==='orbit')pause()
 else {hideWing();clearTimeout(timer)}
})
stage.addEventListener('pointermove',e=>{
 if(!live()&&mode!=='orbit')return
 const p=point(e)
 if(!drag){if(live())follow(e,p);return}
 if(drag.id!==e.pointerId)return
 const dx=p.x-drag.x,dy=p.y-drag.y
 if(Math.hypot(dx,dy)<6&&!drag.moved)return
 drag.moved=true
 if(mode==='orbit'){
    const n=(drag.turn+Math.round(dx*36/Math.max(220,stage.clientWidth*.66))%36+36)%36
    if(n!==turn)rotateTo(n)
    return
 }
 if(state!=='drag'){
    pause(false);say('');clearTimeout(tapTimer);clearTimeout(eyeTimer)
    state='drag';stage.classList.add('dragging');tile('hold',0)
    sync()
 }
 sx=clamp((drag.x0+dx)/stage.clientWidth,0,1)
 sy=clamp((drag.y0+dy)/stage.clientHeight,0,1)
 fit()
})
function release(e){
 if(!drag||drag.id!==e.pointerId)return
 const press=drag;drag=null
 if(stage.hasPointerCapture(e.pointerId))stage.releasePointerCapture(e.pointerId)
 if(!live())return
 if(press.moved||e.type!=='pointerup'){idle();return}
 if(state==='clip'||state==='keys'){idle();return}
 const h=(press.y-rect.y)/rect.b
 const reaction=h<-.055?['hello','peek','jump']:h<.245?['stretch','water','nap','hello']:['pawL','pawR','jump']
 choose(pick(reaction))
}
for(const t of ['pointerup','pointercancel','lostpointercapture'])stage.addEventListener(t,release)
stage.addEventListener('pointerleave',()=>{hideWing();if(live()&&!drag){gaze(7,2);queueIdle()}})
stage.addEventListener('click',()=>{if(mode==='film')toggle()})
stage.addEventListener('dblclick',()=>{if(mode==='orbit')resetView()})
stage.addEventListener('wheel',e=>{
 if(mode!=='orbit')return
 e.preventDefault();zoom=clamp(zoom*Math.exp(-e.deltaY*.0015),.68,2.6);fit()
},{passive:false})
for(const k of [...names,'stand']){
 const b=document.createElement('button'),img=document.createElement('img'),caption=document.createElement('span')
 img.src=file(k+'.webp');img.alt='';img.draggable=false
 caption.textContent=label(k);b.append(img,caption);b.onclick=()=>choose(k)
 $('actions').appendChild(b);buttons[k]=b
}
for(const t of ['pet','film','orbit','refs'])$(t+'Tab').onclick=()=>switchMode(t)
$('modelTab').onclick=()=>mode==='model'?switchMode('orbit'):detailed()
document.querySelector('.logo').onclick=e=>{e.preventDefault();if(!live())switchMode('pet');else resetView()}
$('all').onclick=()=>choose('all')
$('catch').onclick=()=>choose('catch')
$('auto').onclick=()=>{auto=!auto;sync();queueIdle()}
$('keysMode').onclick=()=>{keys();$('keysMode').blur()}
$('toggle').onclick=toggle
$('resetView').onclick=resetView
const step=n=>{if(mode!=='orbit'&&key==='stand')return;pause();seek((mode==='orbit'?turn:at)+n)}
$('prevFrame').onclick=()=>step(-1)
$('nextFrame').onclick=()=>step(1)
for(const b of [$('petSound'),$('soundSwitch')])b.onclick=()=>{
 movie.muted=!movie.muted;sync()
 if(!movie.muted&&live())say('已开启原声，点击「钓传奇」试听',2300)
}
$('rate').onclick=()=>{
 const order=[1,1.5,2,.5,.75];speed=order[(order.indexOf(speed)+1)%order.length]
 if(mode==='model'){origin=performance.now();startAt=at}
 movie.playbackRate=speed;$('rate').textContent=speed+'×'
}
bar.oninput=()=>{pause();seek(+bar.value)}
$('expandView').onclick=async()=>{
 if(document.fullscreenElement){await document.exitFullscreen();return}
 const p=$('player')
 if(p.classList.contains('full'))p.classList.remove('full')
 else try{await p.requestFullscreen()}catch{p.classList.add('full')}
 fit()
}
document.addEventListener('keydown',e=>{
 if(e.key==='Escape'){
    $('player').classList.remove('full')
    if(live())idle()
    return
 }
 if(e.ctrlKey||e.metaKey||e.altKey||mode==='refs'||!onScreen())return
 if(live()){
    if(state==='keys'&&!e.repeat&&e.key.length===1)strike()
    return
 }
 if(e.code==='Space'){e.preventDefault();toggle()}
 if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();step(e.key==='ArrowLeft'?-1:1)}
})
function visible(){
 if(!onScreen()){
    hideWing();clearTimeout(timer);clearTimeout(eyeTimer);eyeTimer=0
    clearTimeout(tapTimer);queued=tapping=false
    if(live()&&state!=='keys')idle()
    else pause()
 }else if(live()){
    if(state==='keys')tile('tap',0)
    else queueIdle()
 }
}
document.addEventListener('visibilitychange',visible)
if(typeof IntersectionObserver==='function'){
 new IntersectionObserver(([entry])=>{
   if(entry.isIntersecting!==active){active=entry.isIntersecting;visible()}
 }).observe($('player'))
}
if(typeof ResizeObserver==='function')new ResizeObserver(fit).observe(stage)
else window.addEventListener('resize',fit)
idle()
if(location.hash==='#actions')switchMode('film')
if(location.hash==='#360')switchMode('orbit')
})()


