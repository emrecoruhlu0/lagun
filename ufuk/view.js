'use strict'
const $=id=>document.getElementById(id),put=(id,s)=>$(id).textContent=s
const names={V:'Hayvan çeşitliliği',A:'Mevcut dünya',F2:'Bitki evrimi',G:'Sosyal öğrenme'}
const hues={V:'#71edc2',A:'#7ad9ff',F2:'#ceafff',G:'#ffb777'}
const states={single:'Tek küme',diverged:'Ayrışma',candidate:'Aday',testing:'İzleniyor',split:'Türleşme',extinct:'Tükendi'}
const fmt=n=>n==null?'—':n.toLocaleString('tr-TR')
const dec=(n,d=1)=>n==null?'—':(Math.abs(n)<.5*10**(-d)?0:n).toFixed(d).replace('.',',')
const pc=x=>x==null?'—':'%'+dec(x*100)
const dot=(color,s)=>`<span><i class="dot" style="background:${color}"></i>${s}</span>`
const lineItem=(label,value)=>`<div class="row metric"><span>${label}</span><em>${value}</em></div>`
const arms=['A','F2','G','V'],series={},pool={}
let start=54000
let ocean,arm='G',data,i=0,running=false,busy=false,stamp=0,revision=null,noteTimer,floraID=null
const current=()=>data.frames[i],last=()=>data.frames.at(-1)
const isGarden=()=>arm==='F2'
function note(msg){
  clearTimeout(noteTimer)
  put('note',msg);$('note').hidden=false
  noteTimer=setTimeout(()=>$('note').hidden=true,4200)
}
function controls(locked){
  busy=locked
  for(let b of document.querySelectorAll('nav button,.actions>*,#capacityBox button,#capacity,#rounds,#brainMode,#options button,#legend button'))b.disabled=locked
}
function fail(e){
  console.error(e);pause();controls(false);$('wait').hidden=true
  note(token?'İşlem tamamlanamadı. Yerel deney sunucusunu kontrol et.':'Bu kayıt için WebGL 2 ve gzip desteği olan bir tarayıcı gerekiyor.')
}
function nearest(rows,t){
  let j=rows.findIndex(f=>f.m.t>=t)
  if(j<0)return rows.length-1
  if(j===0)return j
  return t-rows[j-1].m.t<rows[j].m.t-t?j-1:j
}
function shortLabel(k){
  return {V:'V · Hayvan çeşitliliği',A:'A · Mevcut dünya',F2:'F2 · Bitki evrimi',G:'G · Sosyal öğrenme'}[k]
}
async function decode(k){
  if(pool[k])return pool[k]
  const str=atob(recordings[k]),arr=new Uint8Array(str.length)
  for(let j=0;j<str.length;j++)arr[j]=str.charCodeAt(j)
  const stream=new Blob([arr]).stream().pipeThrough(new DecompressionStream('gzip'))
  const v=await new Response(stream).json()
  if(v.frames)series[k]=v.frames.map(f=>f.m)
  return pool[k]=v
}
async function request(op,extras={}){
  const reply=await fetch('/lab',{method:'POST',headers:{'X-Reef':token,'Content-Type':'application/json'},body:JSON.stringify({op,rev:revision,arm,...extras})})
  if(!reply.ok)throw Error(op)
  return reply.json()
}
function savedOptions(list){
  let select=$('saved')
  select.replaceChildren(new Option(fmt(start)+' · İlk durum','start'))
  for(let t of data.points)select.add(new Option(fmt(t)+' · Deney kaydı',String(t)))
  for(let s of list)select.add(new Option(s.replace('.ufuk.gz',''),s))
}
async function openWorld(target,source='current',t=null,extra={}){

  if(busy)return
  clearTimeout(noteTimer);$('note').hidden=true
  pause();controls(true);$('wait').hidden=false
  try{
    const at=t??(data&&((arm==='V')===(target==='V'))?current().m.t:Infinity)
    const next=token?await request('open',{arm:target,source,...extra}):await decode(target)
    arm=target;data=next;floraID=null
    start=data.fork.step
    $('seek').min=start
    put('since',fmt(start)+'’den bu yana')
    put('beginning',fmt(start)+' · Başlangıç')
    $('forms').hidden=arm!=='V'
    if(token){
      revision=data.rev
      savedOptions(data.saves)
      if(source!=='current'&&source!=='history')$('saved').value=String(source)
      const cap=$('capacity')
      const sizes=[...new Set([506,768,1024,1536,2025,3072,4096,data.capacity])].sort((a,b)=>a-b)
      cap.replaceChildren(...sizes.map(n=>new Option(fmt(n),n)))
      cap.value=data.capacity
      $('rounds').value=data.rounds
      $('brainMode').value=data.brainMode
    }
    const end=last().m.t
    for(let el of document.querySelectorAll('nav button'))el.classList.toggle('on',el.dataset.arm===arm)
    document.documentElement.style.setProperty('--accent',hues[arm])
    put('title',names[arm])
    put('subtitle',token?(data.cuda?'CUDA görüş · ':'Canlı simülasyon · ')+fmt(start)+' başlangıcı':'300 × 180 × 30 birim · 4 kat alan')
    put('kind',token?'Canlı deney':'3B kayıt')
    put('toggle',arm==='V'?'Gövde':isGarden()?'Savunma':arm==='A'?'Gruplar':'Sinyaller')
    $('toggle').classList.add('on')
    $('food').classList.add('on')
    $('inspect').hidden=true
    document.querySelector('aside').scrollTop=0
    ocean.plants=true;ocean.overlay=true;ocean.groups=arm==='A'
    ocean.meta=data.meta
    if(!ocean.ground){setupPlaces();ocean.build(data)}
    else{
      ocean.select(null,false);ocean.traces.clear();ocean.last=null
      ocean.home()
    }
    $('seek').max=end
    put('finish',fmt(end)+(last().m.state==='extinct'?' · Tükendi':''))
    put('last',last().m.state==='extinct'?'Çöküşü izle':'Son 70 adım')
    const targetTime=at===Infinity?end:at
    show(token?0:nearest(data.frames,targetTime))
    $('wait').hidden=true
  }catch(e){fail(e)}finally{controls(false)}
}
class BranchSea extends Ocean{
  constructor(canvas,pick){
    super(canvas,pick)
    this.network=new T.LineSegments(new T.BufferGeometry(),new T.LineBasicMaterial({transparent:true,opacity:.77,vertexColors:true}))
    this.network.frustumCulled=false
    this.flashes=instance(new T.IcosahedronGeometry(.34,1),new T.MeshBasicMaterial(),slots)
    this.scene.add(this.network,this.flashes)
    this.overlay=true
  }
  hit(e){
    if(isGarden()&&this.plants&&this.overlay){
      const rect=this.canvas.getBoundingClientRect(),x=e.clientX-rect.left,y=e.clientY-rect.top
      let best=10,id=null
      const f=current()
      for(let j=0;j<f.b.length;j++){
        const [u,v,z]=f.b[j]
        const q=new V(u/10-150,-z/10,v/10-90).project(this.camera)
        if(q.z>1||q.z<0)continue
        const d=Math.hypot((1+q.x)*rect.width/2-x,(1-q.y)*rect.height/2-y)
        if(d<best){best=d;id=f.flora[j][0]}
      }
      if(id){
        this.select(null,false);floraID=id;detail();return
      }
    }
    super.hit(e)
  }
  draw(f,next=f,mix=0){
    const prev=this.last
    if(prev!==f){
      this.network.visible=false;this.flashes.count=0
      if(this.overlay&&arm==='G')this.drawSignals(f)
    }
    super.draw(f,next,mix)
    if(prev!==f&&f.flora&&this.overlay){
      const color=new T.Color(),o=this.tmp
      o.rotation.set(0,0,0)
      for(let j=0;j<f.b.length;j++){
        const [x,y,z]=f.b[j],b=f.flora[j]
        o.position.set(x/10-150,-z/10,y/10-90)
        o.scale.setScalar(.36+.22*clamp(b[4]/100,0,1));o.updateMatrix()
        this.food.setMatrixAt(j,o.matrix)
        color.set('#8ffe73').lerp(new T.Color('#fa61ab'),b[6]/100)
        this.food.setColorAt(j,color)
      }
      this.food.instanceMatrix.needsUpdate=true
      if(this.food.instanceColor)this.food.instanceColor.needsUpdate=true
      this.paint()
    }
  }
  drawSignals(f){
    const pos=new Map(f.a.map(a=>[a[0],new V(a[1]/100-150,-a[3]/100,a[2]/100-90)]))
    const colors=['#ffd277','#7bebff','#ff83bb'],xyz=[],rgb=[],c=new T.Color(),o=this.tmp
    for(let [from,to,channel,direction] of f.links){
      let a=pos.get(from),b=pos.get(to)
      if(!a||!b||a.distanceTo(b)>24)continue
      c.set(colors[channel])
      const m=a.clone().lerp(b,.5);m.y+=1.25
      xyz.push(...a.toArray(),...m.toArray(),...m.toArray(),...b.toArray())
      const values=c.toArray()
      for(let j=0;j<4;j++)rgb.push(...values)
    }
    this.network.geometry.dispose()
    const g=this.network.geometry=new T.BufferGeometry()
    g.setAttribute('position',new T.Float32BufferAttribute(xyz,3))
    g.setAttribute('color',new T.Float32BufferAttribute(rgb,3))
    this.network.visible=!!xyz.length
    for(let [id,k] of f.speakers){
      if(!pos.has(id))continue
      o.position.copy(pos.get(id));o.position.y+=1.18;o.scale.setScalar(1.4);o.updateMatrix()
      this.flashes.setMatrixAt(this.flashes.count,o.matrix)
      this.flashes.setColorAt(this.flashes.count++,c.set(colors[k]))
    }
    this.flashes.instanceMatrix.needsUpdate=true
    if(this.flashes.instanceColor)this.flashes.instanceColor.needsUpdate=true
  }
}
function describe(m){
  const rows=[]
  $('key').innerHTML=!ocean.overlay?dot('#ffb465','Sığ')+dot('#79f3da','Orta')+dot('#a39bff','Derin'):
    isGarden()?dot('#8ffe73','Düşük savunma')+dot('#fa61ab','Yüksek savunma'):
    arm==='A'?dot('#ffb066','Uyum < 0,5')+dot('#62e5ff','Uyum ≥ 0,5'):
    dot('#ffd277','Sinyal 1')+dot('#7bebff','Sinyal 2')+dot('#ff83bb','Yavru bakımı')
  if(arm==='V'){
    $('key').innerHTML=ocean.overlay?'':$('key').innerHTML
    put('studyTitle','Gövde biçimleri')
    put('mark',fmt(m.mutations)+' mutasyon')
    cards(m)
    kinds.forEach((k,j)=>rows.push([k,fmt(m.forms[j])+' · '+dec(m.formDepth[j])+' derinlik']))
    put('explain','66.000. adımda A koluna dört kalıtsal gövde biçimi eklendi. Farklı biçimler birbiriyle çiftleşebilir.')
  }else if(isGarden()){
    put('studyTitle','Bitki evrimi')
    put('mark',fmt(m.plants)+' bitki')
    rows.push(['Canlı tohum',fmt(m.seedbank)],['Bitki nesli · en ileri',fmt(m.plantGen)],['Yaşayan bitki soyları',fmt(m.roots)],
      ['Büyüme / savunma',dec(m.growth,2)+' / '+dec(m.guard,2)],['Gölge uyumu / yayılma',dec(m.shade,2)+' / '+dec(m.reach,2)],
      ['Engellenen ısırık',fmt(m.guarded)])
    put('explain',m.plants===0&&m.seedbank===0?'Bitkiler ve canlı tohumlar tükendi. Dışarıdan yeni tohum eklenmiyor.':'Bir bitkiye dokunarak soyunu ve özelliklerini gör. Tohumlar en fazla 1.200 adım bekleyebilir.')
  }else if(arm==='G'){
    put('studyTitle','Sosyal etkileşim')
    put('mark',fmt(current().links.length)+' bağ')
    rows.push(['Yayılan sinyal',fmt(m.signals)],['Yaklaşma / uzaklaşma',fmt(m.approach)+' / '+fmt(m.avoid)],
              ['Tanıdık gönderici',fmt(m.recognized)],['Öğrenme güncellemesi',fmt(m.lessons)],
              ['Yavruya enerji aktarımı',fmt(m.care)],['Ebeveyn etkisi taşıyan yumurta',fmt(m.transmissions)])
    put('explain','Çizgiler son altı adımlık döngüdeki etkileşimleri gösterir. Sinyallere önceden anlam atanmadı.')
  }else{
    put('studyTitle','Başlangıç kuralları')
    put('mark',fmt(m.plants)+' bitki')
    rows.push(['Uyum < 0,5 · ort. derinlik',dec(m.depth0)],['Uyum ≥ 0,5 · ort. derinlik',dec(m.depth1)],
      ['Plankton / yosun öğünü',fmt(m.plankton)+' / '+fmt(m.film)],['Çapraz kabul / deneme',fmt(m.accepted)+' / '+fmt(m.cross)],
      ['Gözlenen yalıtım',pc(m.observed)])
    put('explain','Aynı 3B kurallarıyla geniş alanı keşfeden referans kolu.')
  }
  $('details').innerHTML=rows.map(pair=>lineItem(...pair)).join('')
}
function pick(id,follow){
  if(ocean.follow&&!follow)ocean.home()
  floraID=null;ocean.select(id,follow);ocean.paths();ocean.paint()
  detail()
}
function detail(){
  const f=current(),panel=$('inspect')
  let idx=f.a.findIndex(a=>a[0]===ocean.id)
  const b=f.flora?.find(x=>x[0]===floraID)
  if(!b)floraID=null
  panel.hidden=idx<0&&!b
  if(panel.hidden)return
  let info=[]
  if(b){
    info=[['Ana bitki / ilk soy',`${b[1]||'—'} / ${b[2]}`],['Nesil / depo',b[3]+' / '+dec(b[4]/100,2)],
      ['Büyüme / savunma',pc(b[5]/100)+' / '+pc(b[6]/100)],['Yayılma / gölge uyumu',pc(b[7]/100)+' / '+pc(b[8]/100)]]
  }else{
    const a=f.a[idx],meta=data.meta[a[0]]
    info=[['Nesil / yaş',meta[0]+' / '+fmt(a[8])],['Ebeveynler',meta[1]?`#${meta[1]} × #${meta[2]}`:'Kurucu'],
      ['Derinlik / enerji',dec(a[3]/100)+' / '+fmt(a[7])],['Yüzdürme / dalış',pc(meta[6])+' / '+pc(meta[7])]]
    if(arm==='V')info.unshift(['Gövde',kinds[meta[12]]])
    if(f.social){
      let [x,y,n,k]=f.social[idx]
      info.push(['Sinyal puanları',dec(x/100,2)+' / '+dec(y/100,2)],['Kayıtlı birey / güncelleme',n+' / '+fmt(k)],['Öğrenme / bakım eğilimi',pc(meta[14])+' / '+pc(meta[17])])
    }
  }
  const title=b?'Bitki #'+b[0]:'Canlı #'+ocean.id
  panel.innerHTML=`<div class="row"><h2>${title}</h2>${b?'':'<button id="seeBrain">Nöronlar</button><button id="follow">'+(ocean.follow?'Bırak':'İzle')+'</button>'}<button id="clear" aria-label="Kapat">×</button></div>`+info.map(row=>lineItem(...row)).join('')
  $('clear').onclick=()=>pick(null,false)
  if(!b)$('seeBrain').onclick=openMind
  if(!b)$('follow').onclick=()=>pick(ocean.id,!ocean.follow)
}

function plot(){
  const c=$('plot'),w=c.width=c.clientWidth*2,h=c.height=c.clientHeight*2
  const ctx=c.getContext('2d'),kind=$('metric').value
  const entries=token||arm==="V"?[[arm,data.frames.map(f=>f.m)]]:arms.filter(k=>series[k]&&k!=="V").map(k=>[k,series[k]])
  const low=token?entries[0][1][0].t:start,high=Math.max(...entries.map(row=>row[1].at(-1).t))
  const all=entries.flatMap(e=>e[1].map(d=>d[kind]).filter(v=>v!=null))
  const min=Math.min(0,...all),max=Math.max(1,...all)
  const x=t=>7+(w-14)*(t-low)/Math.max(1,high-low),y=v=>h-9-(h-19)*(v-min)/(max-min)
  put('comparison',token?'Oturum':arm==='V'?'V kolu':'Karşılaştırma')
  put('first',fmt(low));put('end',fmt(high))
  let scale=high-low
  for(let r of [.25,.5,.75]){
    ctx.beginPath();ctx.moveTo(0,h*r);ctx.lineTo(w,h*r)
    ctx.strokeStyle='#274454';ctx.lineWidth=1;ctx.stroke()
  }
  if(kind==='observed'){
    ctx.setLineDash([6,5]);ctx.beginPath();ctx.moveTo(0,y(.85));ctx.lineTo(w,y(.85));ctx.strokeStyle='#f0bf87';ctx.stroke();ctx.setLineDash([])
  }
  const t=current().m.t
  let html=''
  for(let [k,rows] of entries){
    const color=hues[k],hi=k===arm
    ctx.lineWidth=hi?4:2.6;ctx.strokeStyle=color;ctx.globalAlpha=hi?1:.75
    ctx.beginPath()
    let up=true,prev=null
    for(let m of rows){
      if(m.t<=t)prev=m
      if(m[kind]==null){up=true;continue}
      if(up)ctx.moveTo(x(m.t),y(m[kind]))
      else ctx.lineTo(x(m.t),y(m[kind]))
      up=false
    }
    ctx.stroke();ctx.globalAlpha=1
    const done=prev&&t>prev.t&&prev.state==='extinct'&&kind in prev
    const val=prev?.[kind]
    if(val!=null&&!done)disk(ctx,x(prev.t),y(val),hi?7:5,color)
    const label=done?'Tükendi · '+fmt(prev.t):['observed','guard','growth'].includes(kind)?pc(val):kind==='association'?dec(val,3):['energy','z'].includes(kind)?dec(val):fmt(val)
    html+=`<button class="row ${hi?'on':''}" data-go="${k}">${dot(color,shortLabel(k))}<b>${label}</b></button>`
  }
  ctx.beginPath();ctx.moveTo(x(t),0);ctx.lineTo(x(t),h)
  ctx.lineWidth=1.5;ctx.strokeStyle='#e9f7ffc9';ctx.stroke()
  $('legend').innerHTML=html
  for(let b of $('legend').querySelectorAll('button'))b.onclick=()=>{if(!token&&arm!==b.dataset.go)openWorld(b.dataset.go)}
  if(!token)c.onclick=e=>{pause();show(nearest(data.frames,low+scale*e.offsetX/c.clientWidth))}
}
function show(j){
  i=clamp(j,0,data.frames.length-1)
  const f=current(),m=f.m
  if(m.state!=='extinct'&&$('note').textContent.startsWith('Bu koşu '))$('note').hidden=true
  if(ocean.id&&!f.a.some(a=>a[0]===ocean.id)){
    if(ocean.follow)ocean.home()
    ocean.id=null
  }
  ocean.draw(f)
  for(const k of ['pop','born','gen'])put(k,fmt(m[k]))
  put('egg',fmt(m.eggs));put('dead',fmt(m.lost))
  put('step',fmt(m.t));put('state',states[m.state])
  $('state').title='Son yalıtım ölçümü · '+fmt(m.sample)
  put('mean','Ort. '+dec(m.z))
  const daylight=Math.cos(full*m.t/600)
  put('sun',daylight>.3?'Gündüz':daylight<-.3?'Gece':'Alacakaranlık')
  const mx=Math.max(1,...m.bins)
  $('bars').innerHTML=m.bins.map((n,k)=>`<div class="bar"><span>${k*5}–${k*5+5}</span><div><b style="width:${n*100/mx}%;background:${bands[k]}"></b></div><span>${n}</span></div>`).join('')
  $('seek').value=m.t
  const percent=(m.t-start)*100/Math.max(1,last().m.t-start)
  $('seek').style.background=`linear-gradient(to right,var(--accent) ${percent}%,#234153 ${percent}%)`
  if(token){
    put('occupancy',fmt(m.pop+m.eggs)+' / '+fmt(data.capacity))
    const mixed=current().individual
    const counts=mixed?Object.values(mixed):[]
    const mode=$('brainMode').querySelector('option[value="'+data.brainMode+'"]').textContent
    put('modeNote',mode+(mixed?' · '+[3,6,12].map(n=>n+' tur '+counts.filter(v=>v===n).length).join(' / '):''))
    put('recording',(mixed?'Kalıtsal':data.rounds+' tur')+' · '+(data.journal?'Kaydediliyor':'İlk adımda kayıt'))
    for(let option of $('capacity').options)option.disabled=Number(option.value)<m.pop+m.eggs
  }
  describe(m);detail();plot();indicators(m)
}
function pause(){
  running=false
  $('play').innerHTML='<svg viewBox="0 0 20 20"><path d="M5 3L17 10L5 17Z"/></svg>'
}
function play(){
  if(!data)return
  if(!token&&current()===last())show(0)
  if(token&&current().m.state==='extinct')return note('Koşu tükendi. Yeni bir başlangıç kaydı seçebilirsin.')
  running=true;stamp=performance.now()
  $('play').innerHTML='<svg viewBox="0 0 20 20"><path d="M4 3H8V17H4ZM12 3H16V17H12Z"/></svg>'
}
async function advance(n){
  if(busy)return
  controls(true)
  try{
    const more=await request('step',{n})
    Object.assign(data.meta,more.meta)
    Object.assign(data.networks,more.networks)
    if(more.frames[0].m.t>last().m.t)data.frames.push(...more.frames)
    data.journal=more.journal
    const keep=more.frames[0].pulse?Math.max(3,Math.floor(12000/data.capacity)):data.traceGain?Math.min(60,Math.max(8,Math.floor(30000/data.capacity))):Math.min(480,Math.max(48,Math.floor(175000/data.capacity)))
    if(data.frames.length>keep){
      data.frames.shift()
      if(data.frames.length===keep && more.frames[0].m.t%20===0){
        const seen=new Set(data.frames.flatMap(f=>f.a.map(a=>String(a[0]))))
        for(const id of Object.keys(data.networks))if(!seen.has(id))delete data.networks[id]
      }
    }
    show(data.frames.length-1)
    if(last().m.state==='extinct')pause()
  }catch(e){fail(e)}finally{controls(false)}
}
function tick(t){
  requestAnimationFrame(tick)
  if(busy||!running)return
  const speed=Number($('speed').value)
  if(token){
    if(t-stamp>90){stamp=t;advance(speed)}
    return
  }
  const next=data.frames[i+1]
  if(!next)return pause()
  const gap=next.m.t-current().m.t
  const alpha=(t-stamp)*speed/(gap===1?96:245)
  if(alpha>=1){show(i+1);stamp=t}
  else if(gap===1)ocean.draw(current(),next,alpha)
}
async function setup(){
  ocean=new BranchSea($('water'),pick)
  document.querySelector('aside').prepend($('inspect'))
  document.querySelectorAll('.recorded').forEach(el=>el.hidden=!!token)
  document.querySelectorAll('.live').forEach(el=>el.hidden=!token)
  if(!token){
    await Promise.all(arms.map(decode))
    $('metric').value='observed'
  }
  const q=new URLSearchParams(location.hash.slice(1))
  if(token&&q.has('run')&&arms.includes(q.get('arm'))){
    await openWorld(q.get('arm'),'history',null,{run:q.get('run'),at:Number(q.get('at'))})
  }else await openWorld('V')
  mindControls()
  tools()
  for(let b of document.querySelectorAll('nav button'))b.onclick=()=>{
    const k=b.dataset.arm
    if(k!==arm)openWorld(k)
  }
  $('play').onclick=()=>running?pause():play()
  $('last').onclick=()=>{pause();show(nearest(data.frames,last().m.state==='extinct'?last().m.t-1600:last().m.t-70));play()}
  $('seek').oninput=e=>{pause();show(nearest(data.frames,Number(e.target.value)))}
  $('metric').onchange=plot
  $('toggle').onclick=()=>{
    ocean.overlay=!ocean.overlay;ocean.groups=arm==='A'&&ocean.overlay
    $('toggle').classList.toggle('on',ocean.overlay);ocean.last=null;show(i)
  }
  $('food').onclick=()=>{
    ocean.plants=!ocean.plants;$('food').classList.toggle('on',ocean.plants);ocean.paint()
  }
  $('traces').onclick=()=>{
    ocean.trails=!ocean.trails;$('traces').classList.toggle('on',ocean.trails);ocean.paths();ocean.paint()
    if(ocean.trails&&!token)note('İzler art arda gelen tek adımlık karelerde görünür.')
  }
  $('focus').onclick=()=>{
    if(!ocean.visible.length)return note('Bu karede canlı yok.')
    if(ocean.follow)return pick(null,false)
    const best=ocean.visible.reduce((a,b)=>a.pos.distanceToSquared(ocean.focus)<b.pos.distanceToSquared(ocean.focus)?a:b)
    pick(ocean.id||best.id,true);document.querySelector('aside').scrollTop=0
  }
  for(let [id,pose] of [['reset','orbit'],['topview','top'],['side','side']])$(id).onclick=()=>{ocean.home(pose);detail()}
  $('plus').onclick=()=>ocean.zoom(.76)
  $('minus').onclick=()=>ocean.zoom(1.3)
  $('expand').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()
  $('save').onclick=async()=>{
    if(busy)return
    pause();controls(true)
    try{
      const result=await request('save')
      savedOptions(result.saves);$('saved').value=result.saved;note('Bu kol için ayrı bir kayıt oluşturuldu.')
    }catch(e){fail(e)}finally{controls(false)}
  }
  $('load').onclick=()=>{
    const source=$('saved').value
    openWorld(arm,/^\d+$/.test(source)?Number(source):source)
  }
  $('branch').onclick=async()=>{
    if(busy||!data)return
    pause()
    const capacity=Number($('capacity').value)
    const rounds=Number($('rounds').value)
    const brainMode=$('brainMode').value
    if(capacity===data.capacity&&rounds===data.rounds&&brainMode===data.brainMode)return note('Yeni kol için bir ayarı değiştir.')
    if(capacity<current().m.pop+current().m.eggs)return note('Sınır canlı ve yumurta toplamından küçük olamaz.')
    if(brainMode==='inherit'&&data.brainMode==='inherit'&&rounds!==data.rounds){
      return note('Kalıtsal kolda tur sayıları bireyseldir. Önce sabit turlu bir kol aç.')
    }
    await openWorld(arm,'current',null,{capacity,rounds,brainMode})
    if(data.capacity===capacity&&data.rounds===rounds&&data.brainMode===brainMode)note(rounds+' tur · '+fmt(capacity)+' sınır · '+$('brainMode').selectedOptions[0].text)
  }
  $('step100').onclick=()=>{pause();advance(100)}
  window.addEventListener('resize',()=>{if(data)plot()})
  window.addEventListener('keydown',e=>{
    if(!data||busy||$('mind').open||['BUTTON','INPUT','SELECT'].includes(e.target.tagName))return
    if(e.code==='Space'){e.preventDefault();running?pause():play()}
    if(e.key==='Escape')pick(null,false)
    if(!token&&['ArrowLeft','ArrowRight'].includes(e.key)){pause();show(i+(e.key==='ArrowLeft'?-1:1))}
  })
  requestAnimationFrame(tick)
}
let labels=true
function visit(j){
  const [name,x,y]=data.atlas.landmarks[j]
  pick(null,false)
  ocean.fit=false
  ocean.az=.14
  ocean.el=.81
  ocean.radius=99
  ocean.focus.set(x-150,-data.bed[y][x]/100,y-90)
  ocean.paint()
  if(matchMedia('(max-width:875px)').matches)$('stage').scrollIntoView()
  note(name+' · 22 birim içinde '+fmt(current().m.sites[j])+' canlı')
}
function setupPlaces(){
  const places=data.atlas.landmarks
  $('places').replaceChildren()
  $('atlaslist').replaceChildren()
  const nodes=places.map(([name,x,y],j)=>{
    const btn=document.createElement('button')
    btn.className='place'
    btn.textContent=name
    btn.onclick=()=>visit(j)
    btn.title='Bölgeye yaklaş'
    $('places').append(btn)
    const link=document.createElement('button')
    link.className='row'
    link.innerHTML=`<span>${name}</span><em id="zone${j}"></em>`
    link.onclick=btn.onclick
    $('atlaslist').append(link)
    return [btn,new V(x-150,-data.bed[y][x]/100+3,y-90)]
  })
  ocean.placeLabels=()=>{
    const width=ocean.canvas.clientWidth,height=ocean.canvas.clientHeight
    const boxes=[]
    for(let [el,pt] of nodes){
      el.hidden=true
      if(!labels||ocean.follow||ocean.radius<35)continue
      let p=pt.clone().project(ocean.camera)
      let x=(p.x+1)*width/2,y=(1-p.y)*height/2-22
      if(p.z<0||p.z>1||x<61||x>width-64||y<43||y>height-88)continue
      if(x<265&&y<134||x>width-120&&y<255)continue
      if(arm==='V'&&(innerWidth<=1120?x<405&&y<209:x>width-482&&y<160))continue
      if(boxes.some(([bx,by])=>Math.abs(bx-x)<123&&Math.abs(by-y)<54))continue
      boxes.push([x,y]);el.hidden=false
      el.style.transform=`translate(${x}px,${y}px) translate(-50%,-100%)`
    }
  }
}
function indicators(m){
  const obs=m.observed
  put('isoval',pc(obs)+' / %85')
  $('ruler').firstElementChild.style.width=(100*clamp(obs??0,0,1))+'%'
  $('isodetail').innerHTML=[
    ['Beklenen yalıtım',pc(m.expected)],['Kabul / çapraz deneme',fmt(m.accepted)+' / '+fmt(m.cross)],
    ['Kesintisiz süre',fmt(m.duration)+' / 1.200 adım'],
    ['Başlangıç alanı dışında',fmt(m.outside)+' canlı']
  ].map(pair=>lineItem(...pair)).join('')
  const reason={clusters:'grup farkı',assay:'beklenen yalıtım',isolation:'gözlenen yalıtım',offspring:'nesil',contact:'temas'}
  const remaining=Object.entries(m.flags).filter(([k,v])=>!v).map(([k])=>reason[k])
  put('timing',m.episodes?fmt(m.episodes)+' yeni türleşme dönemi':remaining.length?'Eksik ölçütler · '+remaining.join(', '):'Ölçütler sağlandı · süre izleniyor')
  m.sites.forEach((n,k)=>put('zone'+k,n+' canlı'))
}
function tools(){
  $('labels').onclick=()=>{
    labels=!labels
    $('labels').classList.toggle('on',labels)
    ocean.paint()
  }
  $('event').onclick=()=>{
    pause()
    const frames=data.frames
    const episode=frames.findIndex(f=>f.m.state==='split')
    let target=episode
    if(target<0){
      const score=f=>f.m.flags.contact?(f.m.observed??-Infinity):-Infinity
      target=frames.reduce((k,f,j)=>score(f)>score(frames[k])?j:k,0)
      if(!Number.isFinite(score(frames[target])))return note('Yeterli temas içeren ölçüm yok.')
    }
    $('metric').value='observed';show(target)
    note(episode>=0?'İlk yeni türleşme kaydı':'Yeterli temasla en yüksek yalıtım · '+pc(current().m.observed))
  }
  $('quality').onchange=()=>{
    if(!data||busy)return
    pause()
    const {radius,az,el}=ocean,center=ocean.focus.clone()
    quality=$('quality').value
    ocean.renderer.setPixelRatio(quality==='lite'?.78:Math.min(devicePixelRatio,quality==='high'?1.7:1.3))
    ocean.build(data)
    ocean.fit=false;ocean.radius=radius;ocean.az=az;ocean.el=el;ocean.focus.copy(center)
    show(i)
  }
}
setup().catch(fail)
