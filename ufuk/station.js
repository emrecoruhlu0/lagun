const shades=['#4ce7ef','#c3a6ff','#ffc574','#f98cae']
;(()=>{
'use strict'
const el=id=>document.getElementById(id)
const fmt=n=>n==null?'—':n.toLocaleString('tr-TR')
const set=(id,text)=>{if(el(id).textContent!==text)el(id).textContent=text}
const labels={loading:'Hazırlanıyor',running:'Canlı',paused:'Duraklatıldı',saving:'Kaydediliyor',
              done:'Kaydedildi',extinct:'Soy tükendi',error:'Deney kesildi',complete:'Tamamlandı'}
const active=r=>['loading','running','paused','saving'].includes(r.state)
let cfg={preset:'regions',speed:4,steps:500}, listing, view, homeTimer, alertTimer, starting=false
let ocean, library, failed3D=false

// Seeded decoration belongs only to the welcome illustration.
let seed=843
const rand=n=>((seed=seed*16807%2147483647)/2147483647*n).toFixed(1)*1
function scatter(id,n,draw){
  el(id).innerHTML=Array.from({length:n},(_,i)=>draw(i)).join('')
}
scatter('dust',210,()=>`<circle cx="${rand(1440)}" cy="${rand(800)}" r="${.55+rand(1.9)}" opacity="${.1+rand(.5)}"/>`)
scatter('caustics',90,()=>`<path d="M${500+rand(940)} ${rand(85)}q40 -8 ${22+rand(125)} 0" stroke-width="${1+rand(4)}" opacity="${rand(.25)}"/>`)
scatter('weed',42,()=>`<use href="#algae" transform="translate(${650+rand(835)} ${690+rand(105)}) rotate(${rand(50)-25}) scale(${.4+rand(1.15)})"/>`)
scatter('shoal',23,i=>`<use href="#small" opacity="${.35+rand(.4)}" transform="translate(${i<12?620+rand(224):1195+rand(255)} ${i<12?191+rand(124):144+rand(107)}) rotate(${rand(30)-15}) scale(${.25+rand(.52)})"/>`)

function notice(msg){
  clearTimeout(alertTimer)
  el('notice').hidden=false
  set('notice',msg)
  alertTimer=setTimeout(()=>el('notice').hidden=true,5500)
}
async function api(op,params={}){
  const response=await fetch('/lab',{method:'POST',headers:{'Content-Type':'application/json','X-Reef':key},
                                    body:JSON.stringify({op,...params})})
  if(!response.ok)throw Error('İşlem yapılamadı. Girişe dönüp kaydı kontrol et.')
  return response.json()
}
function options(presets){
  if(el('preset').length)return
  if(presets.some(p=>p[0]==='web-late'))cfg.preset='web-late'
  for(const [id,name,t] of presets)el('preset').add(new Option(name+' · '+fmt(t)+'. adım',id))
  try{
    const saved=JSON.parse(localStorage.getItem('lagun-1'))
    if(saved&&presets.some(p=>p[0]===saved.preset)&&[100,500,1000,5000].includes(saved.steps)
       &&[1,4,0].includes(saved.speed))cfg=saved
  }catch{}
}
function paintHome(){
  const {run,presets,recent,other}=listing
  options(presets)
  const live=active(run),any=live||other.length>0
  const [,name,t]=presets.find(p=>p[0]===cfg.preset)
  set('summary',`${name} · ${fmt(t)} + ${fmt(cfg.steps)} adım · ${({0:'Tam hız',1:'Sakin',4:'Normal'})[cfg.speed]}`)
  el('start').disabled=starting||live
  el('join').disabled=starting||!any
  el('lamp').classList.toggle('on',any)
  set('homeStatus',live?labels[run.state]+' · '+fmt(run.step)+'. adım':
      any?other.length+' etkin deney':'Çalışan deney yok')
  const last=recent[0]
  set('recordText',last?presets.find(p=>p[0]===last.preset)[1]+' · '+fmt(last.step)+'. adım':'Henüz masaüstü kaydı yok')
  if(last)el('recordText').href='/history#run='+encodeURIComponent(last.id)
  else el('recordText').removeAttribute('href')
  el('resume').hidden=live||!last||!(last.pop||last.eggs)
  el('resume').disabled=starting
  el('manage').hidden=!live
  el('manage').disabled=starting
}
async function home(){
  clearTimeout(homeTimer)
  if(view)return
  try{
    const response=await api('home')
    if(view)return
    listing=response
    paintHome()
  }catch{
    set('homeStatus','Bağlantı yok. Lagün’ü tekrar aç.')
    for(const id of ['start','join','manage','resume'])el(id).disabled=true
  }
  if(!view)homeTimer=setTimeout(home,1500)
}
el('settings').onclick=()=>{
  if(!listing)return
  el('preset').value=cfg.preset
  el('length').value=cfg.steps
  el('rate').value=cfg.speed
  el('options').returnValue=''
  el('options').showModal()
}
el('options').onclose=()=>{
  if(el('options').returnValue!=='ok')return
  cfg={preset:el('preset').value,speed:+el('rate').value,steps:+el('length').value}
  try{localStorage.setItem('lagun-1',JSON.stringify(cfg))}catch{}
  paintHome()
}
async function start(resume){
  if(starting)return
  starting=true
  paintHome()
  try{
    const result=await api('start',{...cfg,resume})
    openView(result.run,!result.conflict)
    if(result.conflict)notice('Zaten çalışan deneye katıldın.')
  }catch(e){notice(e.message);home()}
  finally{starting=false}
}
el('start').onclick=()=>start()
el('resume').onclick=()=>start(listing.recent[0].id)
el('manage').onclick=()=>openView(listing.run,true)
el('closeChoices').onclick=()=>el('choices').close()
el('join').onclick=()=>{
  const {run,other}=listing
  const choices=[...(active(run)?[run]:[]),...other]
  const join=r=>openView(r,false,r!==run)
  if(choices.length===1)return join(choices[0])
  el('sessions').replaceChildren(...choices.map(r=>{
    const b=document.createElement('button')
    b.textContent=(r.title||r.id+' · 2B')+' · '+fmt(r.step)+'. adım'
    b.onclick=()=>{el('choices').close();join(r)}
    return b
  }))
  el('choices').showModal()
}

function openView(run,owner,external=false){
  clearTimeout(homeTimer)
  const v=view={id:run.id,owner,external,flat:external||failed3D,plants:true}
  el('webPanel').hidden=el('webToggle').hidden=true
  el('home').hidden=true
  el('watch').hidden=false
  for(const id of ['waiting','bar','stats'])el(id).hidden=false
  for(const id of ['pin','selected','camera','operate','controls','water','flat'])el(id).hidden=true
  for(const id of ['step','pop','plants','eggs','gen'])set(id,'—')
  set('waiting','Dünya yükleniyor…')
  set('watchTitle',run.title||run.id)
  set('watchStatus',labels[run.state]||'İzleyici')
  poll(v)
}
el('homeLink').onclick=()=>{
  if(document.fullscreenElement)document.exitFullscreen()
  clearTimeout(view.timer)
  cancelAnimationFrame(view.anim)
  view=null
  el('watch').hidden=true
  el('home').hidden=false
  el('start').disabled=el('join').disabled=el('manage').disabled=el('resume').disabled=true
  home()
}
el('full').hidden=!document.fullscreenEnabled
el('full').onclick=()=>document.fullscreenElement?document.exitFullscreen():el('watch').requestFullscreen()
document.onfullscreenchange=()=>set('full',document.fullscreenElement?'Çık':'Tam ekran')

function status(v,r){
  v.run=r
  const ext=v.external,operable=v.owner&&['running','paused'].includes(r.state)
  set('watchStatus',ext?(r.state==='open'?'İzleyici · 2B':labels[r.state]||'Kayıt'):
      (v.owner?'':'İzleyici · ')+labels[r.state])
  el('operate').hidden=!operable
  el('readOnly').hidden=operable
  el('controls').hidden=false
  el('progress').hidden=ext
  if(!ext){
    el('progress').max=r.target-r.start
    el('progress').value=r.step-r.start
    set('count',fmt(r.step-r.start)+' / '+fmt(r.target-r.start)+' adım')
    set('speedInfo',r.state==='running'?fmt(r.rate)+' adım/sn':'')
    set('pause',r.state==='paused'?'Devam et':'Duraklat')
    if(!v.busy)el('speed').value=r.speed
  }else{
    set('count','Konum haritası · Renk derinliği gösterir')
    set('speedInfo','')
  }
  const msg={loading:'Başlangıç kaydı açılıyor…',saving:'Son adım yazılıyor…',done:'Kaydedildi. Girişten bu kaydı sürdürebilirsin.',
             extinct:'Hayatta kalan canlı veya yumurta yok.',error:'Deney kesildi. Girişten son kaydı kontrol et.'}
  set('readOnly',ext?'Dış oturum · '+(r.state==='open'?'Yeni kayıtlar otomatik gösterilir.':'Kayıt sona erdi.'):
      msg[r.state]||'İzleyici modundasın. Pencereyi kapatmak deneyi durdurmaz.')
  if(!v.frame&&!ext)set('waiting',msg[r.state]||'Dünya yükleniyor…')
}
async function action(op,params){
  const v=view
  if(!v?.owner||v.busy)return
  v.busy=true
  try{
    const data=await api(op,{id:v.id,...params})
    if(v===view&&data.run)status(v,data.run)
  }catch(e){notice(e.message)}
  finally{v.busy=false}
}
el('pause').onclick=()=>action(view.run.state==='paused'?'play':'pause')
el('speed').onchange=e=>action('speed',{speed:+e.target.value})
el('stop').onclick=()=>action('stop')

function stats(m){
  for(const k of ['pop','eggs','plants'])set(k,fmt(m[k]))
  set('step',fmt(m.t??m.step))
  set('gen',fmt(m.generation))
}
async function poll(v){
  if(view!==v)return
  let delay=v.external?850:190
  try{
    const d=await api(v.external?'other':'watch',{id:v.id,first:!v.frame,since:v.frame?.m?.t})
    if(view!==v)return
    if(d.stale){
      el('operate').hidden=true
      el('readOnly').hidden=false
      set('watchStatus','Oturum kapandı')
      set('readOnly','Başka bir dünya açıldı. Girişten katılabilirsin.')
      if(!v.frame)set('waiting','Oturum kapandı.')
      return
    }
    const r=v.external?d:d.run
    status(v,r)
    if(v.external){
      v.frame=r
      stats(r)
      renderMap(v)
    }else if(d.picture){
      if(d.terrain)v.terrain=d.terrain
      await snapshot(v,d.picture)
      if(view!==v)return
      stats(d.picture.m)
    }
    if(v.frame)el('waiting').hidden=true
    if(v.external?r.state!=='open':!active(r)){
      // Keep a completed experiment navigable until its viewer closes.
      const ping=()=>{
        if(view!==v)return
        fetch('/identity').catch(()=>{})
        v.timer=setTimeout(ping,60000)
      }
      v.timer=setTimeout(ping,60000)
      return
    }
    if(r.state==='paused'||document.hidden)delay=850
  }catch(e){
    if(view!==v)return
    set('watchStatus','Bağlantı bekleniyor')
    set('waiting','Bağlantı kurulamadı. Lagün’ü tekrar aç.')
    delay=1500
    if(!(e instanceof TypeError&&e.message.includes('fetch')))console.warn(e)
  }
  if(view===v)v.timer=setTimeout(()=>poll(v),delay)
}

function loadOcean(){
  return library??=new Promise((resolve,reject)=>{
    const tag=document.createElement('script')
    tag.src='/ocean.js'
    tag.onload=resolve
    tag.onerror=reject
    document.head.append(tag)
  })
}
const foodNames=['Fitoplankton','Yosun','Dip bitkisi','Leş','Yumurta','Canlı av']
const plantColors=['#9af2dc','#82df56','#ecc55a']
const dietNames=['Henüz belirsiz','Filtreleyici','Plankton yiyen','Otlayıcı','Karma diyet','Leşçil','Yumurta yiyen','Avcı']
const palette=['#a2b5c7','#63eadd','#70b4ff','#a4e866','#ffa967','#c8a2ff','#ffe075','#ff6682']
const verbs={filter:'süzme',pluck:'toplama',graze:'otlama',scavenge:'leş',raid:'baskın',pack:'ortak av',ambush:'pusu',pursuit:'takip'}
function showPanel(on){
  el('webPanel').hidden=!on
  el('webToggle').setAttribute('aria-expanded',String(on))
}
el('webToggle').onclick=()=>showPanel(el('webPanel').hidden)
el('hideWeb').onclick=()=>showPanel(false)
function panelTab(flow){
  el('dietList').hidden=flow
  el('webResources').hidden=!flow
  el('webDiet').setAttribute('aria-pressed',String(!flow))
  el('webFlow').setAttribute('aria-pressed',String(flow))
}
el('webDiet').onclick=()=>panelTab(false)
el('webFlow').onclick=()=>panelTab(true)
function groupRows(names,colors,id,interactive){
  names.forEach((name,i)=>{
    const row=document.createElement(interactive?'button':'div')
    row.className='webRow'
    const swatch=document.createElement('span')
    swatch.className='webDot'
    swatch.style.background=colors[i]
    const number=document.createElement('b')
    number.id=id+i
    row.append(swatch,name,number)
    if(interactive){
      row.title='Bu gruptan bir canlıyı takip et'
      row.onclick=()=>{
        const target=view.frame.a.find(([key])=>view.frame.meta[key][2]===i)
        if(target&&!view.flat)select(target[0],true)
      }
    }
    el(id).append(row)
  })
}
groupRows(dietNames,palette,'dietList',true)
groupRows(foodNames.slice(0,3),plantColors,'producerList',false)
function paintWeb(v,w,seen){
  el('webToggle').hidden=false
  if(!seen){
    showPanel(innerWidth>900)
    panelTab(false)
  }
  w.diets.forEach((n,i)=>{
    set('dietList'+i,fmt(n))
    el('dietList'+i).parentNode.disabled=!n||v.flat
  })
  w.producers.forEach((n,i)=>set('producerList'+i,fmt(n)))
  ;['pursued','ambushed','shared'].forEach((key,i)=>set(key,fmt(w.tactics[i])))
  set('remainsCount',fmt(w.meals[3]))
  set('eggCount',fmt(w.meals[4]))
  set('huntCount',fmt(w.tactics.reduce((a,b)=>a+b,0)))
  set('topCount',fmt(w.predator_eaten))
  set('wasteCount',fmt(Math.round(w.waste)))
  set('bioCount',fmt(Math.round(w.microbes)))
  set('minCount',fmt(Math.round(w.minerals)))
  set('webHint','Av sayıları '+fmt(w.start)+'. adımdan beri. '+(v.flat?
    'Yeşil zemin mineral stokunu gösterir.':'Renkler son beslenmeye göre değişir. Takip için bir diyete tıkla.'))
}
function cameraUI(v){
  el('water').hidden=v.flat
  el('flat').hidden=!v.flat
  el('camera').hidden=v.external
  for(const name of ['zoomIn','zoomOut','all','track'])el(name).hidden=v.flat
  el('mode').hidden=failed3D
  set('mode',v.flat?'3B':'2B')
  el('food').setAttribute('aria-pressed',v.plants)
  if(v.flat)el('pin').hidden=el('selected').hidden=true
}
function inspect(v){
  const id=ocean.id,row=v.frame.a.find(a=>a[0]===id)
  el('selected').hidden=!row
  if(!row&&id!=null){
    const wasFollowing=ocean.follow
    ocean.select(null,false)
    if(wasFollowing)ocean.home()
    notice('Seçtiğin canlı artık dünyada yok.')
  }
  set('track',ocean.follow?'Bırak':'Takip et')
  if(!row)return
  const [g,form,role,last,level,traits,action]=v.frame.meta[id]
  const name=['Ok yüzgeçli','Vatoz','Şerit','Balon'][form]||'Canlı'
  let info=`${name} #${id} · Nesil ${fmt(g)}\nEnerji ${fmt(row[7])} · Yaş ${fmt(row[8])}`
  el('selected').classList.toggle('trophic',!!traits)
  if(traits){
    const [filter,fang,gut,raid,nose,chase,patience,team,alert]=traits
    info+=`\n${dietNames[role]} · Besin düzeyi ${last<0?'—':fmt(level)}`
    if(last>=0)info+=`\nSon öğün · ${foodNames[last]} (${verbs[action]})`
    info+=`\n\nKalıtsal özellikler · 0–100\nFiltre ${filter} · Diş ${fang} · Sindirim ${gut}\nYumurta arama ${raid} · Koku ${nose}\nTakip ${chase} · Sabır ${patience} · İş birliği ${team}\nTehlike algısı ${alert}`
  }
  set('selected',info)
}
function select(id,follow){
  if(id!=null)showPanel(false)
  ocean.select(id,follow)
  inspect(view)
}
async function snapshot(v,picture){
  const previous=v.frame
  v.frame=picture
  if(picture.m.web)paintWeb(v,picture.m.web,!!previous)
  if(v.flat)return renderMap(v)
  try{
    if(!v.built){
      // The instanced fish shader requires WebGL2 (gl_InstanceID).
      if(!ocean&&!el('water').getContext('webgl2',{alpha:true,antialias:true,powerPreference:'high-performance'})){
        return fallback(v)
      }
      await loadOcean()
      if(view!==v)return
      cameraUI(v)
      ocean??=new Ocean(el('water'),select)
      ocean.resize()
      ocean.overlay=true
      ocean.plants=v.plants
      ocean.build(v.terrain)
      ocean.zoom(.65)
      v.built=true
    }
    cancelAnimationFrame(v.anim)
    const smooth=previous&&picture.m.t===previous.m.t+1&&v.run.state==='running'
                &&!matchMedia('(prefers-reduced-motion: reduce)').matches
    const meta=smooth?{...previous.meta,...picture.meta}:picture.meta
    ocean.dietColors=picture.m.web?Object.fromEntries(Object.entries(meta).map(([id,m])=>[id,palette[m[2]]])):null
    ocean.meta=Object.fromEntries(Object.entries(meta).map(([id,[g,form]])=>[id,{0:g,12:form}]))
    if(smooth){
      const start=performance.now(),span=Math.min(650,920/Math.max(1,v.run.rate))
      function blend(now){
        if(view!==v||v.flat)return
        const fraction=(now-start)/span
        if(fraction>=1){ocean.draw(picture);return}
        ocean.draw(previous,picture,Math.max(0,fraction))
        v.anim=requestAnimationFrame(blend)
      }
      v.anim=requestAnimationFrame(blend)
    }else ocean.draw(picture)
    inspect(v)
  }catch(e){
    console.warn('3B',e)
    fallback(v)
  }
}
function fallback(v){
  failed3D=v.flat=true
  renderMap(v)
  notice('3B görüntü açılamadı. Canlı konumlar 2B haritada gösteriliyor.')
}
el('water').addEventListener('webglcontextlost',()=>{if(view?.frame&&!view.flat)fallback(view)})
el('zoomIn').onclick=()=>ocean.zoom(.76)
el('zoomOut').onclick=()=>ocean.zoom(1.32)
el('all').onclick=()=>{select(null,false);ocean.home()}
el('track').onclick=()=>{
  if(ocean.follow)return select(ocean.id,false)
  let nearest,dist=Infinity
  for(const a of ocean.visible){
    const d=a.pos.distanceToSquared(ocean.focus)
    if(d<dist){nearest=a.id;dist=d}
  }
  if(nearest!=null)select(ocean.id??nearest,true)
}
el('food').onclick=()=>{
  view.plants=!view.plants
  cameraUI(view)
  if(view.flat)renderMap(view)
  else{ocean.plants=view.plants;ocean.paint()}
}
el('mode').onclick=()=>{
  const v=view
  v.flat=!v.flat
  cameraUI(v)
  if(v.flat){
    if(v.frame.m.web)paintWeb(v,v.frame.m.web,true)
    renderMap(v)
  }else{
    ocean.plants=v.plants
    ocean.resize()
    snapshot(v,v.frame)
  }
}

function renderMap(v){
  cameraUI(v)
  const canvas=el('flat'),ctx=canvas.getContext('2d'),f=v.frame
  const [width,height]=v.external?f.shape:[300,180]
  const ratio=Math.min(devicePixelRatio,2),w=canvas.clientWidth,h=canvas.clientHeight
  canvas.width=w*ratio
  canvas.height=h*ratio
  const scale=Math.min((w-36)/width,(h-274)/height)
  if(scale<=0)return
  ctx.scale(ratio,ratio)
  ctx.translate((w-width*scale)/2,(h-height*scale)/2)
  ctx.fillStyle='#062033'
  ctx.fillRect(0,0,width*scale,height*scale)
  ctx.strokeStyle='#b7f5ff16'
  const size=scale*height/6
  if(f.m?.web){
    f.minerals.forEach((n,i)=>{
      ctx.fillStyle='rgba(60,199,164,'+Math.min(.65,n/24)+')'
      ctx.fillRect(i%20*size/2,Math.floor(i/20)*size/2,size/2,size/2)
    })
  }
  for(let y=0;y<6;y++)for(let x=0;x<10;x++)ctx.strokeRect(x*size,y*size,size,size)
  if(!v.external&&v.plants){
    ctx.fillStyle='#89e78088'
    for(const [x,y,,k] of f.b){
      if(f.m.web)ctx.fillStyle=plantColors[k]+'99'
      ctx.fillRect(x*scale/10,y*scale/10,1.6,1.6)
    }
  }
  function dot(x,y,z,form){
    ctx.fillStyle=(f.m?.web?palette[form]:shades[form])||['#ffe393','#84f3c8','#6bceff','#c8acff'][Math.min(3,Math.floor(z/7.5))]
    ctx.beginPath()
    ctx.arc(x*scale,y*scale,Math.max(1.4,.85*scale),0,Math.PI*2)
    ctx.fill()
  }
  if(v.external)for(const [,x,y,z] of f.positions)dot(x,y,z)
  else for(const [id,x,y,z] of f.a)dot(x/100,y/100,z/100,f.meta[id][f.m.web?2:1])
}
window.addEventListener('resize',()=>{if(view?.flat&&view.frame)renderMap(view)})
home()
})()
