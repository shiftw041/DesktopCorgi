import * as T from 'three'
import {gunzipSync} from 'three/examples/jsm/libs/fflate.module.js'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js'

window.openNemo = async function(container,src) {
 const rr=new T.WebGLRenderer({alpha:true,antialias:true,powerPreference:'low-power',preserveDrawingBuffer:false})
 rr.setPixelRatio(Math.min(window.devicePixelRatio||1,1.25))
 rr.outputColorSpace=T.SRGBColorSpace
 rr.toneMapping=T.NeutralToneMapping;rr.toneMappingExposure=.86
 const bg=new T.Scene(), view=new T.OrthographicCamera(-1,1,1,-1,.001,2)
 const source=await fetch(src)
 if(!source.ok)throw Error('模型未下载完成')
 let buf=await source.arrayBuffer()
 if(new Uint8Array(buf)[0]===31){
   try{
     buf=await new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
   }catch{buf=gunzipSync(new Uint8Array(buf)).buffer}
 }
 if(new DataView(buf).getUint32(0,true)!==0x46546c67)throw Error('模型文件不完整')
 const gltf=await new GLTFLoader().parseAsync(buf,'')
 container.replaceChildren(rr.domElement)
 const model=gltf.scene
 model.traverse(o=>{if(o.isMesh)o.frustumCulled=false})
 bg.add(model)
 const mix=new T.AnimationMixer(model)
 const acts=new Map(gltf.animations.map(a=>[a.name,mix.clipAction(a)]))
 const light=(col,str,x,y,z)=>{
   const l=new T.DirectionalLight(col,str); l.position.set(x,y,z); bg.add(l)
 }
 bg.add(new T.HemisphereLight(0xfffbf3,0xffe1c5,1.69))
 light(0xfff5e4,1.63,-4,8,5);light(0xe1edff,.92,5,4,6);light(0xfff1d2,1.85,2,6,-4)
 const controls=new OrbitControls(view,rr.domElement)
 controls.enablePan=false; controls.minZoom=.55;controls.maxZoom=3.6
 controls.rotateSpeed=.78;controls.zoomSpeed=.81
 view.position.set(0,.073,.28)
 let active=null,current='stand',limits=null
 let arranging=false
 let requested=0
 const paint=()=>{
   if(arranging||requested||container.hidden||document.hidden)return
   requested=requestAnimationFrame(()=>{
     requested=0
     if(!container.hidden&&!document.hidden&&container.clientWidth)rr.render(bg,view)
   })
 }
 controls.addEventListener('change',paint)
 const fit=()=>{
    let w=container.clientWidth,h=container.clientHeight
    if(!w||!h)return
    const target=rr.getSize(new T.Vector2())
    if(target.x!==w||target.y!==h)rr.setSize(w,h,false)
    const a=w/h, [x0,y0,x1,y1]=limits||[294,210,562,590]
    const span=Math.max(.108,(y1-y0)/4500/.75,(x1-x0)/4500/a/.88)
    view.left=-a*span/2;view.right=a*span/2;view.top=span/2;view.bottom=-span/2
    view.updateProjectionMatrix();paint()
 }
 const center=()=>{
    const [x0,y0,x1,y1]=limits||[294,210,562,590]
    const Y=(586-(y0+y1)*.5)/4500
    const X=((x0+x1)/2-428)/4500
    const delta=new T.Vector3(X,Y,0).sub(controls.target)
    controls.target.add(delta);view.position.add(delta)
    controls.update()
 }
 const reset=()=>{
   view.position.copy(controls.target).add(new T.Vector3(0,.0341,.278))
   view.zoom=1;view.updateProjectionMatrix();controls.update();paint()
 }
 rr.domElement.addEventListener('dblclick',reset)
 const pose=(name,frame,bounds)=>{
    if(current!==name || limits!==bounds){
       if(active)active.stop()
       mix.stopAllAction()
       active=acts.get(name)||null;current=name
       if(active){active.reset().setLoop(T.LoopOnce,1);active.clampWhenFinished=true;active.play();active.paused=true}
       arranging=true;limits=bounds;center();fit();arranging=false
    }
    if(active){active.time=Math.min(frame/30,active.getClip().duration-.00001);mix.update(0)}
    paint()
 }
 center();fit();reset()
 return {pose,reset,fit,canvas:rr.domElement,has:name=>acts.has(name)}
}

