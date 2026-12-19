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
const depthColors=['#ffe393','#84f3c8','#6bceff','#c8acff']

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
    b.textContent=(r.title||r.id+' · 2B / 3B')+' · '+fmt(r.step)+'. adım'
    b.onclick=()=>{el('choices').close();join(r)}
    return b
  }))
  el('choices').showModal()
}

function openView(run,owner,external=false,replay=null){
  clearTimeout(homeTimer)
  const v=view={id:run.id,owner,external,flat:external||failed3D,plants:true,replay}
  el('playback').hidden=!replay
  el('huntStrip').hidden=true
  el('markers').replaceChildren()
  el('webPanel').hidden=el('webToggle').hidden=true
  el('home').hidden=true
  el('watch').hidden=false
  for(const id of ['waiting','bar','stats'])el(id).hidden=false
  for(const id of ['pin','selected','camera','operate','controls','water','flat'])el(id).hidden=true
  for(const id of ['step','pop','plants','eggs','gen'])set(id,'—')
  set('waiting','Dünya yükleniyor…')
  set('watchTitle',run.title||run.id)
  set('watchStatus',labels[run.state]||'İzleyici')
  if(replay){
    for(const id of ['playAt','playSeek']){
      el(id).min=replay.parts[0].start
      el(id).max=replay.parts.at(-1).end
    }
    set('playToggle','Oynat')
    seekReplay(run.step)
  }else poll(v)
}
el('homeLink').onclick=()=>{
  if(document.fullscreenElement)document.exitFullscreen()
  closeScope()
  clearTimeout(view.timer)
  releaseView(view)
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
  set('watchStatus',ext?(r.state==='open'?'İzleyici · '+(v.flat?'2B':'3B'):labels[r.state]||'Kayıt'):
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
    set('count',v.flat?'Konum haritası · Renk derinliği gösterir':'3B konumlar · Renk derinliği gösterir')
    if(v.opening)set('watchStatus','3B açılıyor…')
    set('speedInfo','')
  }
  const msg={loading:'Başlangıç kaydı açılıyor…',saving:'Son adım yazılıyor…',done:'Kaydedildi. Girişten bu kaydı sürdürebilirsin.',
             extinct:'Hayatta kalan canlı veya yumurta yok.',error:'Deney kesildi. Girişten son kaydı kontrol et.'}
  set('readOnly',ext?'Dış oturum · '+(r.state!=='open'?'Kayıt sona erdi.':v.flat?'Yeni kayıtlar otomatik gösterilir.':'Gövde temsili, yön hareketten tahmin edilir.'):
      msg[r.state]||'İzleyici modundasın. Pencereyi kapatmak deneyi durdurmaz.')
  if(v.replay){
    set('watchStatus',v.opening?'3B açılıyor…':v.flat?'Arşiv · 2B':'Arşiv · 3B')
    set('count',fmt(v.replay.parts[0].start)+' – '+fmt(v.replay.parts.at(-1).end))
    set('speedInfo','Kayıt · '+fmt(r.step))
    set('readOnly',v.flat?'Ana canlıların konumları · Renk derinliği gösterir.':'Kayıtlı konumlar · Gövde temsili, yön hareketten tahmin edilir.')
  }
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
  if(view!==v||v.reading)return
  if(v.external&&document.hidden)return
  v.reading=true
  let delay=v.external?700:190
  try{
    const q=v.replay,requested=q?.at
    const part=q?.parts.find(p=>p.start<=requested&&requested<=p.end)
    const d=q?await api('archive_frame',{id:part.id,first:!v.frame,at:requested}):
      await api(v.external?'other':'watch',{id:v.id,first:!v.frame,since:v.external?v.frame?.step:v.frame?.m?.t})
    if(q&&q.at!==requested){
      if(view===v)v.timer=setTimeout(()=>poll(v),0)
      return
    }
    if(q)v.id=d.id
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
      if(r.positions){
        if(r.chart)v.relief=atob(r.chart)
        v.prior=v.frame
        v.frame=r
        if(r.web)paintWeb(v,r.web,!!v.prior?.web)
        stats(r)
        v.dirty=true
      }
      if(q)huntBar(v)
      if(!document.hidden&&v.dirty){
        if(v.flat)renderMap(v)
        else presentExternal(v)
        v.dirty=false
      }
      if(q){
        set('watchTitle',r.title||r.id)
        if(document.activeElement!==el('playAt'))el('playAt').value=r.step
        el('playSeek').value=r.step
        el('playPrev').disabled=r.step<=q.parts[0].start
        el('playNext').disabled=r.step>=q.parts.at(-1).end
        if(el('playNext').disabled)q.playing=false
        set('playToggle',q.playing?'Duraklat':'Oynat')
        el('waiting').hidden=true
        if(!q.playing&&logSession&&!logSession.archive&&logSession.at==null)readScope()
        scheduleReplay(v)
        return
      }
      if(r.next){
        v.id=r.next
        delete v.ended
        set('watchTitle',r.title||r.next)
        delay=150
      }else if(r.state==='complete'){
        v.ended??=Date.now()
        delay=2500
      }
    }else if(d.picture){
      if(d.terrain)v.terrain=d.terrain
      await snapshot(v,d.picture)
      if(view!==v)return
      stats(d.picture.m)
    }
    if(v.frame)el('waiting').hidden=true
    if(v.external?(r.state!=='open'&&!r.next&&(!v.ended||Date.now()-v.ended>60000)):!active(r)){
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
    if(v.replay){
      console.warn(e)
      v.replay.playing=false
      set('playToggle','Oynat')
      set('watchStatus','Kayıt okunamadı')
      if(!v.frame)set('waiting','Arşiv adımı okunamadı.')
      return
    }
    set('watchStatus','Bağlantı bekleniyor')
    set('waiting','Bağlantı kurulamadı. Lagün’ü tekrar aç.')
    delay=1500
    if(!(e instanceof TypeError&&e.message.includes('fetch')))console.warn(e)
  }finally{v.reading=false}
  if(view===v)v.timer=setTimeout(()=>poll(v),delay)
}

document.addEventListener('visibilitychange',()=>{
  const v=view
  if(!v?.external)return
  clearTimeout(v.timer)
  if(document.hidden){
    cancelAnimationFrame(ocean?.anim)
    return
  }
  if(!v.flat&&ocean?.current)ocean.draw(ocean.current)
  poll(v)
})

function loadOcean(){
  return library??=new Promise((resolve,reject)=>{
    const tag=document.createElement('script')
    tag.src='/ocean.js'
    tag.onload=resolve
    tag.onerror=reject
    document.head.append(tag)
  })
}
const foodNames=['Fitoplankton','Yosun','Dip bitkisi','Leş','Yumurta','Canlı av','Zooplankton','Küçük yüzücü','Küçük leşçil','Ayrıştırıcı']
const smallColors=['#a1d9ff','#ffaa53','#cf9dff','#e99b8c']
const plantColors=['#9af2dc','#82df56','#ecc55a']
const dietNames=['Henüz belirsiz','Filtreleyici','Plankton yiyen','Otlayıcı','Karma diyet','Leşçil','Yumurta yiyen','Avcı','Küçük av yiyen']
const palette=['#a2b5c7','#63eadd','#70b4ff','#a4e866','#ffa967','#c8a2ff','#ffe075','#ff6682','#85d9fb']
const verbs={snap:'yakalama',filter:'süzme',pluck:'toplama',graze:'otlama',scavenge:'leş',raid:'baskın',pack:'ortak av',ambush:'pusu',pursuit:'takip'}
function showPanel(on){
  if(on)closeScope()
  el('webPanel').hidden=!on
  el('webToggle').setAttribute('aria-expanded',String(on))
}
el('webToggle').onclick=()=>showPanel(el('webPanel').hidden)
el('hideWeb').onclick=()=>showPanel(false)
function panelTab(flow){
  const groups=flow==='groups'
  el('dietList').hidden=!!flow
  el('webResources').hidden=flow!==true
  el('webCensus').hidden=!groups
  el('webGroups').setAttribute('aria-pressed',String(groups))
  el('webDiet').setAttribute('aria-pressed',String(!flow))
  el('webFlow').setAttribute('aria-pressed',String(flow===true))
}
el('webGroups').onclick=()=>panelTab('groups')
el('webDiet').onclick=()=>panelTab(false)
el('webFlow').onclick=()=>panelTab(true)
function groupRows(names,colors,id,interactive,field=2){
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
        const target=view.frame.a.find(([key])=>view.frame.meta[key][field]===i)
        if(target&&!view.flat)select(target[0],true)
      }
    }
    el(id).append(row)
  })
}
groupRows(['Ekotip A','Ekotip B'],['#74e3ee','#ffb374'],'ecoList',true,8)
groupRows(['Ok yüzgeçli','Vatoz','Şerit','Balon'],shades,'formList',true,1)
groupRows(dietNames,palette,'dietList',true)
groupRows(foodNames.slice(0,3),plantColors,'producerList',false)
groupRows(foodNames.slice(6),smallColors,'smallList',false)
function paintWeb(v,w,seen){
  el('webToggle').hidden=false
  set('food',w.small?'Besinler':'Bitkiler')
  if(!seen){
    showPanel(!v.external&&innerWidth>900)
    panelTab(v.external)
  }
  const c=w.census
  el('webGroups').hidden=!c
  if(c){
    set('splitNote',c.split?'İki tür · Üreme yalıtımı doğrulandı':'Tek popülasyon · İki ekolojik grup')
    set('isolationNote',fmt(c.at)+'. adımda yalıtım '+(c.isolation==null?'ölçülemedi':'%'+fmt(Math.round(c.isolation*1000)/10))+' · Eşik %85')
    for(const [id,counts] of [['ecoList',c.eco],['formList',c.forms]]){
      counts.forEach((n,i)=>{
        const row=el(id+i).parentNode
        row.disabled=!n||v.flat||v.external
        if(id==='ecoList')row.childNodes[1].textContent=(c.split?'Tür ':'Ekotip ')+(i?'B':'A')
        set(id+i,fmt(n))
      })
    }
  }
  el('dietList8').parentNode.hidden=el('smallWeb').hidden=!w.small
  if(!w.small)el('dietList8').parentNode.disabled=true
  if(w.small){
    w.small.pop.forEach((n,i)=>set('smallList'+i,fmt(n)))
    set('smallEaten',fmt(w.meals.slice(6).reduce((x,y)=>x+y,0)))
    const s=w.small
    el('capacityStats').hidden=!w.room
    el('guardStats').hidden=!w.guard
    if(w.room)set('capacityStats','Ana canlı ve yumurta sınırı '+fmt(w.room[0])+' · Küçük canlılar '+fmt(s.pop.reduce((a,b)=>a+b,0))+' / '+fmt(w.room[1]))
    if(w.guard)set('guardStats','Ani kaçış '+fmt(s.counts.bursts||0)+' · Sürüyle engellenen yakalama '+fmt(s.counts.confused||0))
    el('shelterStats').hidden=!s.sheltered
    if(s.sheltered){
      const total=key=>fmt(Object.entries(s.counts).reduce((n,[k,v])=>n+(k.startsWith(key+'_')?v:0),0))
      set('sheltered',fmt(s.sheltered.reduce((a,b)=>a+b,0))+' / '+fmt(s.pop.reduce((a,b)=>a+b,0)))
      set('escape',fmt(s.counts.shelter_escape||0))
      set('buds',total('born'))
      set('losses',total('starved')+' / '+total('age'))
      set('smallGeneration','En ileri kuşak · '+s.generation.map(n=>n==null?'—':fmt(n)).join(' / '))
    }
    set('nutrients','Ortalama depolar · Protein, yağ, mineral '+w.nutrition.map(v=>'%'+fmt(Math.round(100*v))).join(' / '))
  }
  w.diets.forEach((n,i)=>{
    set('dietList'+i,fmt(n))
    el('dietList'+i).parentNode.disabled=!n||v.flat||v.external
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
  set('webHint','Av sayıları '+fmt(w.start)+'. adımdan beri. '+(v.external?'Küçük canlıların sayıları kayıttan gelir. Haritada ana canlılar gösterilir.':v.flat?
    'Yeşil zemin mineral stokunu gösterir.':'Renkler son beslenmeye göre değişir. Takip için bir diyete tıkla.'))
}
function cameraUI(v){
  el('water').hidden=v.flat
  el('flat').hidden=!v.flat
  el('camera').hidden=v.external&&failed3D
  el('food').hidden=v.external
  set('food',v.frame?.micro?'Besinler':'Bitkiler')
  const places=el('landmarks'),atlas=v.terrain?.atlas
  places.hidden=v.flat||!atlas?.geography
  if(!places.hidden&&places.source!==atlas){
    places.source=atlas
    places.replaceChildren(new Option('Bölgeler',''))
    atlas.landmarks.forEach(([name],i)=>places.add(new Option(name,i)))
  }
  for(const name of ['zoomIn','zoomOut','all','track'])el(name).hidden=v.flat
  el('mode').hidden=failed3D
  set('mode',v.opening?'İptal':v.flat?'3B':'2B')
  el('mode').title=v.opening?'3B yüklemeyi iptal et':v.flat?'3B görünümü aç':'2B haritaya dön'
  el('food').setAttribute('aria-pressed',v.plants)
  if(v.flat)el('pin').hidden=el('selected').hidden=true
}
function inspect(v){
  const id=ocean.id,row=(v.external?v.frame.positions:v.frame.a).find(a=>a[0]===id)
  el('selected').hidden=!row
  if(!row&&id!=null){
    const wasFollowing=ocean.follow
    ocean.select(null,false)
    if(wasFollowing)ocean.home()
    notice('Seçtiğin canlı artık dünyada yok.')
  }
  set('track',ocean.follow?'Bırak':'Takip et')
  if(!row)return
  if(v.external){
    el('selected').classList.remove('trophic')
    set('selected',`Canlı #${id} · Derinlik ${fmt(row[3])}\nX ${fmt(row[1])} · Y ${fmt(row[2])}`)
    return
  }
  const [g,form,role,last,level,traits,action]=v.frame.meta[id]
  const name=['Ok yüzgeçli','Vatoz','Şerit','Balon'][form]||'Canlı'
  let info=`${name} #${id} · Nesil ${fmt(g)}\nEnerji ${fmt(row[7])} · Yaş ${fmt(row[8])}`
  el('selected').classList.toggle('trophic',!!traits)
  if(traits){
    const [filter,fang,gut,raid,nose,chase,patience,team,alert]=traits
    if(v.frame.meta[id].length>8)info+='\n'+(v.frame.m.web.census.split?'Tür ':'Ekotip ')+(v.frame.meta[id][8]?'B':'A')
    info+=`\n${dietNames[role]} · Besin düzeyi ${last<0?'—':fmt(level)}`
    if(last>=0)info+=`\nSon öğün · ${foodNames[last]} (${verbs[action]})`
    info+=`\n\nKalıtsal özellikler · 0–100\nFiltre ${filter} · Diş ${fang} · Sindirim ${gut}\nYumurta arama ${raid} · Koku ${nose}\nTakip ${chase} · Sabır ${patience} · İş birliği ${team}\nTehlike algısı ${alert}`
  }
  if(v.frame.meta[id][10]){
    const [protein,lipid,mineral]=v.frame.meta[id][10]
    info+='\nHayvansal sindirim dokusu %'+v.frame.meta[id][9]+'\nProtein %'+protein+' · Yağ %'+lipid+' · Mineral %'+mineral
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
      if(view!==v||v.flat)return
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
  releaseView(v)
  renderMap(v)
  notice('3B görüntü açılamadı. Canlı konumlar 2B haritada gösteriliyor.')
}
function onContextLoss(event){
  if(event.target===el('water')&&view?.frame&&!view.flat)fallback(view)
}
el('water').addEventListener('webglcontextlost',onContextLoss)
function releaseView(v){
  v.opening=null
  cancelAnimationFrame(v.anim)
  const canvas=el('water'),next=canvas.cloneNode(false)
  next.hidden=true
  canvas.replaceWith(next)
  next.addEventListener('webglcontextlost',onContextLoss)
  const old=ocean
  ocean=null
  if(old&&typeof releaseOcean==='function')releaseOcean(old)
  v.built=false
}
function presentExternal(v){
  try{
    ocean.present(v.frame,v.prior)
    inspect(v)
  }catch(e){
    console.warn(e)
    fallback(v)
  }
}
async function toggleExternal(v){
  if(!v.flat||v.opening){
    v.flat=true
    releaseView(v)
    renderMap(v)
    status(v,v.run)
    return
  }
  const token=v.opening={}
  cameraUI(v)
  set('watchStatus','3B açılıyor…')
  try{
    const [,terrain]=await Promise.all([loadOcean(),api(v.replay?'archive_terrain':'terrain',{id:v.id})])
    if(view!==v||v.opening!==token)return
    if(document.hidden){v.opening=null;cameraUI(v);return}
    v.opening=null
    const canvas=el('water')
    if(!canvas.getContext('webgl2',{alpha:true,antialias:true,powerPreference:'high-performance'})){
      fallback(v);return
    }
    v.flat=false
    v.terrain=terrain
    cameraUI(v)
    ocean=new JournalOcean(canvas,select,terrain,depthColors)
    if(v.replay){
      ocean.markHunt=()=>mark3D(v)
      ocean.halo.material.opacity=v.replay.highlight?0:.85
      if(v.replay.clip)v.replay.clip.focused=false
    }
    presentExternal(v)
    status(v,v.run)
  }catch(e){
    if(view!==v||(v.opening!==token&&v.flat))return
    console.warn(e)
    fallback(v)
  }
}
el('landmarks').onchange=e=>{
  if(!ocean||e.target.value==='')return
  const [,x,y]=view.terrain.atlas.landmarks[+e.target.value]
  select(null,false)
  ocean.fit=false
  ocean.focus.set(x-150,-view.terrain.bed[y][x]/100,y-90)
  ocean.radius=102
  ocean.az=.16
  ocean.el=.91
  ocean.paint()
  e.target.value=''
}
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
  if(v.external)return toggleExternal(v)
  v.flat=!v.flat
  cameraUI(v)
  if(v.flat){
    if(v.frame.m.web)paintWeb(v,v.frame.m.web,true)
    releaseView(v)
    renderMap(v)
  }else{
    snapshot(v,v.frame)
  }
}

function surveyBackground(v){
  if(v.chart)return v.chart
  const atlas=v.terrain?.atlas
  if(!v.relief&&!atlas?.geography)return null
  const layer=document.createElement('canvas'),g=layer.getContext('2d')
  layer.width=300
  layer.height=180
  const img=g.createImageData(300,180),src=v.relief||atob(atlas.relief)
  const scale=v.relief?1:atlas.detail
  for(let y=0;y<180;y++)for(let x=0;x<300;x++){
    const j=(x*scale+(scale>>1))+(y*scale+(scale>>1))*300*scale
    const a=src.charCodeAt(j)/255,b=a*a*a
    img.data.set([7+108*b,29+91*a,59+61*a-36*b,255],4*(y*300+x))
  }
  g.putImageData(img,0,0)
  return v.chart=layer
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
  const chart=surveyBackground(v)
  if(chart)ctx.drawImage(chart,0,0,width*scale,height*scale)
  ctx.strokeStyle='#b7f5ff16'
  const size=scale*height/6
  if(f.m?.web){
    f.minerals.forEach((n,i)=>{
      ctx.fillStyle='rgba(60,199,164,'+Math.min(chart ? .24 : .65,n/24)+')'
      ctx.fillRect(i%20*size/2,Math.floor(i/20)*size/2,size/2,size/2)
    })
  }
  for(let y=0;y<6;y++)for(let x=0;x<10;x++)ctx.strokeRect(x*size,y*size,size,size)
  if(!v.external&&v.plants){
    for(const [x,y,,k,angle] of f.micro||[]){
      ctx.fillStyle=smallColors[k]
      ctx.beginPath()
      ctx.ellipse(x*scale/100,y*scale/100,k===1?2.3:1.5,1.1,angle/100,0,2*Math.PI)
      ctx.fill()
    }
    ctx.fillStyle='#89e78088'
    for(const [x,y,,k] of f.b){
      if(f.m.web)ctx.fillStyle=plantColors[k]+'99'
      ctx.fillRect(x*scale/10,y*scale/10,1.6,1.6)
    }
  }
  function dot(x,y,z,form){
    ctx.fillStyle=(f.m?.web?palette[form]:shades[form])||depthColors[Math.min(3,Math.floor(z/7.5))]
    ctx.beginPath()
    ctx.arc(x*scale,y*scale,Math.max(1.4,.85*scale),0,Math.PI*2)
    ctx.fill()
  }
  if(v.external)for(const [,x,y,z] of f.positions)dot(x,y,z)
  else for(const [id,x,y,z] of f.a)dot(x/100,y/100,z/100,f.meta[id][f.m.web?2:1])
  if(v.replay)markHunt(v,id=>{
    const pt=f.positions.find(a=>a[0]===id)
    if(pt)return [(w-width*scale)/2+pt[1]*scale,(h-height*scale)/2+pt[2]*scale]
  })
}
function huntSummary(hit){
  return verbs[hit.method]+' · #'+hit.hunters.join(' + #')+' → #'+hit.target
}
function huntBar(v){
  const q=v.replay,f=v.frame,list=f.hunts||[],clip=q.clip
  if(clip&&f.step===clip.end)q.playing=false
  const options=el('huntTarget')
  const highlight=clip||(!q.playing&&list[0])
  el('huntStrip').hidden=!highlight
  q.highlight=highlight
  if(ocean&&!v.flat)ocean.halo.material.opacity=highlight?0:.85
  if(!highlight){el('markers').replaceChildren();return}
  options.hidden=!!clip||list.length<2
  if(!options.hidden)options.replaceChildren(...list.map((h,j)=>new Option('#'+h.target,j)))
  el('huntClip').hidden=!!clip&&f.step<clip.end
  set('huntSummary',huntSummary(highlight)+(f.step<clip?.end?' · '+(clip.end-f.step)+' adım kaldı':''))
  if(clip&&ocean&&!v.flat&&!clip.focused){
    const id=clip.hunters.find(id=>f.positions.some(a=>a[0]===id))
    if(id){ocean.select(id,true);clip.focused=true}
  }
}
function markHunt(v,locate){
  if(view!==v)return
  const box=el('markers'),hit=v.replay.highlight
  if(!hit){if(box.childElementCount)box.replaceChildren();return}
  const ids=[...hit.hunters,hit.target]
  if(box.childElementCount!==ids.length||box.dataset.ids!==ids.join()){
    box.dataset.ids=ids.join()
    box.replaceChildren(...ids.map(id=>{
      const target=id===hit.target,node=document.createElement('i')
      node.className=target?'target':'hunter'
      node.dataset.name=(target?'Av #':'Avcı #')+id
      node.style.setProperty('--mark',target?'#ff997c':'#fff399')
      return node
    }))
  }
  ids.forEach((id,j)=>{
    const p=locate(id),node=box.children[j]
    node.hidden=!p
    if(p){node.style.left=p[0]+'px';node.style.top=p[1]+'px'}
  })
}
function mark3D(v){
  if(v.flat||!ocean||view!==v)return
  markHunt(v,id=>{
    const a=ocean.visible.find(a=>a.id===id)
    if(!a)return
    const p=a.pos.clone().project(ocean.camera)
    if(p.z>=0&&p.z<=1)return [(1+p.x)*ocean.canvas.clientWidth/2,(1-p.y)*ocean.canvas.clientHeight/2]
  })
}
el('huntTarget').onchange=e=>{
  const v=view,hit=v.frame.hunts[+e.target.value]
  v.replay.highlight=hit
  set('huntSummary',huntSummary(hit))
  if(v.flat)renderMap(v);else mark3D(v)
}
el('huntClip').onclick=()=>{
  const v=view,q=v.replay
  closeScope()
  showPanel(false)
  clearTimeout(v.timer)
  q.clip={...q.highlight,end:v.frame.step,focused:false}
  q.at=Math.max(q.parts[0].start,q.clip.end-24)
  q.playing=true
  poll(v)
}
function scheduleReplay(v){
  clearTimeout(v.timer)
  const q=v.replay
  if(q.playing){
    v.timer=setTimeout(()=>{
      if(view!==v||!q.playing)return
      q.at++
      poll(v)
    },1000/+el('playRate').value)
  }else{
    const idle=()=>{
      if(view!==v)return
      fetch('/identity').catch(()=>{})
      v.timer=setTimeout(idle,60000)
    }
    v.timer=setTimeout(idle,60000)
  }
}
function seekReplay(t){
  const v=view,q=v?.replay
  if(!q||!Number.isFinite(t))return
  clearTimeout(v.timer)
  q.playing=false
  if(q.clip&&(t>q.clip.end||t<q.clip.end-24))q.clip=null
  q.at=Math.min(q.parts.at(-1).end,Math.max(q.parts[0].start,Math.round(t)))
  set('playToggle','Oynat')
  poll(v)
}
el('playSeek').oninput=e=>seekReplay(+e.target.value)
el('playAt').onchange=e=>{if(e.target.value)seekReplay(+e.target.value);e.target.blur()}
el('playAt').onkeydown=e=>{if(e.key==='Enter')e.target.blur()}
el('playPrev').onclick=()=>seekReplay(view.replay.at-1)
el('playNext').onclick=()=>seekReplay(view.replay.at+1)
el('playToggle').onclick=()=>{
  const v=view,q=v.replay
  if(q.playing)return seekReplay(v.frame.step)
  if(q.clip&&q.at>=q.clip.end)q.clip=null
  q.playing=true
  set('playToggle','Duraklat')
  if(q.at>=q.parts.at(-1).end){
    q.at=q.parts[0].start
    poll(v)
  }else if(!v.reading)scheduleReplay(v)
}
async function archiveMap(id,step){
  const parts=await api('archive_chain',{id})
  if(view||!parts.some(p=>p.id===id&&p.start<=step&&step<=p.end))return
  closeScope()
  openView({id,step},false,true,{parts,at:step,playing:false})
}
/*SCOPE*/
window.addEventListener('resize',()=>{if(view?.flat&&view.frame)renderMap(view)})
const opening=new URLSearchParams(location.hash.slice(1))
if(opening.has('izle')&&opening.has('adim')){
  archiveMap(opening.get('izle'),+opening.get('adim')).catch(()=>notice('Arşiv görünümü açılamadı.')).finally(()=>{if(!view)home()})
}else home()
})()
