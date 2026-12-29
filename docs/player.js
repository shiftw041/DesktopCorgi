'use strict'
const $=id=>document.getElementById(id), V=$('movie'), frameBar=$('meter'), stage=$('view'), note=$('notice')
const asset=n=>window.nemoFiles?.[n] || 'assets/'+n
const data=window.nemoMotions || null
async function launch(d){
 const {names,labels,frames,seq,cuts,poster,bounds}=d
 const modelSrc=()=>asset('Nemo-Plush.glb.gz')
 let mode='film',key='prize',at=poster[names.indexOf(key)],playing=false,speed=1,ready3d=null,rig=null
 let started=false,elapsed=0,origin=0,raf=0
 const m=(id)=>names.indexOf(id), N=()=>key==='all'?cuts[cuts.length-1]:key==='stand'?1:frames[m(key)]
 const windowStart=()=>key==='all'?0:cuts[seq.indexOf(key==='stand'?'lift':key)]
 const clip=()=>key==='all'?Math.max(0,cuts.findIndex(c=>c>at)-1):seq.indexOf(key)
 const name=()=>key==='all'?seq[clip()]:key
 const local=()=>key==='all'?at-cuts[clip()]:at
 const title=k=>k==='stand'?'站姿':labels[m(k)]
 const is3=()=>mode==='model'
 const use=(btn,id)=>btn.querySelector('use').setAttribute('href','#'+id)
 const notice=t=>{note.hidden=!t;note.textContent=t||''}
 const blurb=()=>{ $('hint').textContent=is3()?'拖动旋转 · 滚轮缩放 · 双击复位':key==='stand'?'选择一个动作开始播放':playing?'':key==='all'?'点击尼莫继续播放':'点击尼莫播放' }
 const useMp4=()=>!V.canPlayType('video/webm; codecs="vp9,opus"') || (/AppleWebKit/.test(navigator.userAgent)&&!/(Chrome|Chromium|Edg)\//.test(navigator.userAgent))
 let fallback=useMp4()
 const setSrc=()=>{
    started=true;V.src=asset(fallback?'Nemo.mp4':'Nemo.webm')
    document.querySelector('.stage').classList.toggle('fallback',fallback)
    V.playbackRate=speed
 }
 const gate=()=>{
    const visible=mode==='film' && started && V.readyState>=2 && !V.seeking
    if(visible){$('cover').hidden=true;V.hidden=false;stage.classList.add('moving')}
    if(!visible && !started){$('cover').hidden=false;V.hidden=true}
 }
 const buttons={}
 for(const k of [...names,'stand']){
    const b=document.createElement('button')
    const img=document.createElement('img')
    img.alt='';img.src=asset((k==='stand'?'stand':k)+'.webp');img.draggable=false
    const label=document.createElement('span');label.textContent=title(k)
    b.append(img,label)
    b.addEventListener('click',()=>choose(k,true))
    $('actions').appendChild(b);buttons[k]=b
 }
 const totalBox=[Math.min(...bounds.map(b=>b[0])),Math.min(...bounds.map(b=>b[1])),Math.max(...bounds.map(b=>b[2])),Math.max(...bounds.map(b=>b[3]))]
 const neutral=[289,211,567,599]
 const box=()=>key==='all'?totalBox:key==='stand'?neutral:bounds[m(key)]
 const size=()=>{
    if(mode==='refs')return
    if(is3()){rig?.fit();return}
    const [l,t,r,b]=box()
    const w=stage.clientWidth,h=stage.clientHeight
    const scale=Math.min(w*.90/(r-l),h*.74/(b-t))
    V.style.width=856*scale+'px';V.style.height=656*scale+'px'
    V.style.left=(w*.50+(428-(l+r)/2)*scale)+'px'
    V.style.top=(h*.50+(328-(t+b)/2)*scale)+'px'
 }
 let visibleKey=''
 const paint=()=>{
    frameBar.max=Math.max(1,N()-1);frameBar.value=at
    frameBar.style.setProperty('--p',100*at/Math.max(1,N()-1)+'%')
    $('counter').textContent=(at+1)+' / '+N()+' 帧'
    const current=name()
    if(current!==visibleKey){
       $('title').textContent=title(current)
       for(const [k,b] of Object.entries(buttons)){
          b.classList.toggle('active',k===current);b.setAttribute('aria-pressed',String(k===current))
       }
       visibleKey=current
    }
    if(is3()&&rig)rig.pose(current,local(),box())
 }
 const sync=()=>{
    use($('toggle'),playing?'pause':'play')
    $('toggle').title=(playing?'暂停':'播放')+'（空格）'
    $('toggle').setAttribute('aria-label',playing?'暂停':'播放')
    $('all').setAttribute('aria-pressed',String(key==='all'))
    $('soundSwitch').hidden=is3()
    $('resetView').hidden=!is3()
    for(const b of [frameBar,$('prevFrame'),$('nextFrame'),$('toggle')])b.disabled=key==='stand'
    blurb()
 }
 function pause(){
    cancelAnimationFrame(raf);playing=false;V.pause();sync()
 }
 function seek(i){
    at=Math.max(0,Math.min(N()-1,Math.round(i)))
    if(mode==='film'){
       if(!started)setSrc()
       V.currentTime=(windowStart()+at+.25)/30
    }
    paint()
 }
 function stopAtEnd(){
    pause();seek(N()-1)
 }
 function tick(ts){
    if(!playing)return
    if(!is3() && (V.seeking||V.readyState<2)){raf=requestAnimationFrame(tick);return}
    const i=is3()?Math.floor(elapsed+(ts-origin)*.03*speed):Math.floor(30*V.currentTime+.03)-windowStart()
    if(i>=N()||(!is3()&&V.ended)){stopAtEnd();return}
    if(i!==at&&i>=0){at=i;paint()}
    raf=requestAnimationFrame(tick)
 }
 function start(){
    if(playing||key==='stand'||mode==='refs'||(is3()&&!rig))return
    if(at>=N()-1)seek(0)
    if(mode==='film'){
       if(!started || Math.abs(V.currentTime*30-windowStart()-at)>1.15)seek(at)
       V.playbackRate=speed
       V.play().catch(e=>{if(e.name!=='AbortError'&&playing&&!is3()){pause();notice('播放未开始，点击尼莫重试')}})
    }else{origin=performance.now();elapsed=at}
    playing=true;sync();cancelAnimationFrame(raf);raf=requestAnimationFrame(tick)
 }
 function choose(k,play){
    pause();key=k;visibleKey='';size();sync()
    if(innerWidth<=810 && $('player').getBoundingClientRect().top < -16)$('player').scrollIntoView({block:'start'})
    if(mode==='film'&&k!=='all'&&!started){
       $('cover').src=asset((k==='stand'?'stand':k)+'.webp')
    }
    seek(0)
    if(play&&k!=='stand')start()
 }
 function toggle(){if(playing)pause();else start()}
 async function switchMode(to){
    if(mode===to)return
    const resume=playing
    pause()
    mode=to;notice('')
    for(const tab of ['model','film','refs'])$(tab+'Tab').setAttribute('aria-pressed',String(mode===tab))
    $('workspace').hidden=mode==='refs';$('comparison').hidden=mode!=='refs'
    if(mode==='refs'){
       document.querySelectorAll('[data-ref]').forEach(img=>{if(!img.src)img.src=asset(img.dataset.ref)})
       return
    }
    $('space').hidden=!is3();V.hidden=is3()||!started
    $('cover').hidden=is3()||started
    stage.classList.toggle('moving',is3()||started)
    sync();size()
    if(is3()&&!rig){
       notice('正在加载三维模型…')
       try{
          if(!ready3d)ready3d=(async()=>{
             if(!window.openNemo)await new Promise((resolve,reject)=>{
               const js=document.createElement('script');js.src=asset('model.js')
               js.onload=resolve;js.onerror=reject;document.head.append(js)
             })
             return window.openNemo($('space'),modelSrc())
          })()
          rig=await ready3d
          if(!is3())return
          notice('');size()
       }catch(e){
          console.error(e);ready3d=null
          if(is3()){await switchMode('film');notice('无法载入三维模型，请检查网络或 WebGL 支持')}
          return
       }
    }
    if(is3())paint()
    else if(started||at!==30||key!=='prize'){seek(at);gate()}
    if(resume)start()
 }
 $('filmTab').onclick=()=>switchMode('film')
 $('refsTab').onclick=()=>switchMode('refs')
 $('modelTab').onclick=()=>switchMode('model')
 $('all').onclick=()=>choose('all',true)
 $('toggle').onclick=toggle
 stage.onclick=()=>{if(!is3())toggle()}
 $('prevFrame').onclick=()=>{pause();seek(at-1)}
 $('nextFrame').onclick=()=>{pause();seek(at+1)}
 $('resetView').onclick=()=>rig?.reset()
 $('soundSwitch').onclick=()=>{
    V.muted=!V.muted;use($('soundSwitch'),V.muted?'mute':'sound')
    $('soundSwitch').setAttribute('aria-label',V.muted?'开启原声':'关闭原声')
    $('soundSwitch').title=V.muted?'开启原声':'关闭原声'
 }
 $('rate').onclick=()=>{
    const order=[1,1.5,2,.5,.75];speed=order[(order.indexOf(speed)+1)%order.length]
    if(is3()){origin=performance.now();elapsed=at}else V.playbackRate=speed
    $('rate').textContent=speed+'×'
 }
 frameBar.oninput=()=>{pause();seek(+frameBar.value)}
 $('expandView').onclick=async()=>{
    if(document.fullscreenElement){await document.exitFullscreen();return}
    const p=$('player')
    if(p.classList.contains('full'))p.classList.remove('full')
    else try{await p.requestFullscreen()}catch{p.classList.add('full')}
    size()
 }
 document.addEventListener('keydown',e=>{
    if(e.key==='Escape')$('player').classList.remove('full')
    if(e.ctrlKey||e.metaKey||e.altKey||mode==='refs'||key==='stand')return
    if(e.code==='Space'){e.preventDefault();toggle()}
    if(e.key==='ArrowLeft'||e.key==='ArrowRight'){
       e.preventDefault();pause();seek(at+(e.key==='ArrowLeft'?-1:1))
    }
 })
 document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()})
 V.addEventListener('loadedmetadata',()=>{if(mode==='film')V.currentTime=(windowStart()+at+.25)/30})
 for(const e of ['canplay','seeked','playing','loadeddata'])V.addEventListener(e,()=>{if(mode==='film'){notice('');gate()}})
 V.addEventListener('waiting',()=>{if(mode==='film'&&V.readyState<2)notice('正在加载动作…')})
 V.addEventListener('error',()=>{
   if(!fallback){fallback=true;const again=playing;pause();setSrc();seek(at);if(again)start()}
   else{pause();notice('视频加载失败，请重新打开页面')}
 })
 new ResizeObserver(size).observe(stage)
 size();sync();paint()
}
;(data?Promise.resolve(data):fetch(asset('motions.json')).then(r=>r.json())).then(launch).catch(e=>{
  console.error(e);note.textContent='动作资源加载失败，请刷新或打开离线版';note.hidden=false
})

