'use strict'
const $=s=>document.getElementById(s), text=(id,v)=>$(id).textContent=v
const fmt=n=>n==null?'—':n.toLocaleString('tr-TR'),dec=(n,d=2)=>n==null?'—':n.toFixed(d).replace('.',',')
const geneKeys=['buoyancy','dive','twilight','thermal','migration','baric']
const geneNames=['Yüzdürme','Dalış gücü','Loş ışıkta görüş','Isı tercihi','Dikey göç','Basınç tercihi']
const states={single:'Tek küme',diverged:'Ayrışma',candidate:'Aday',testing:'İzleniyor',split:'Türleşme',extinct:'Tükendi'}
let sea,data,index=0,key='ridge',arm='niche',running=false,busy=false,then=0,toast
const now=()=>data.frames[index],last=()=>data.frames.at(-1)
function note(s){
  clearTimeout(toast);text('message',s);$('message').hidden=false
  toast=setTimeout(()=>$('message').hidden=true,4100)
}
function guard(active){
  busy=active
  for(let b of document.querySelectorAll('nav button,#arm,#next,#save,#load,#point'))b.disabled=active
}
function fail(e){
  console.error(e);pause();guard(false);$('waiting').hidden=true
  note('Deney açılamadı. Canlı sürümde bağlantıyı, kayıtta WebGL desteğini kontrol et.')
}
async function api(action,fields){
  const reply=await fetch('/lab',{method:'POST',headers:{'Content-Type':'application/json','X-Reef':token},
    body:JSON.stringify({action,key,arm,revision:data?.revision,...fields})})
  if(!reply.ok)throw Error(action)
  return await reply.json()
}
async function unpack(name){
  const chars=atob(recordings[name]),bytes=new Uint8Array(chars.length)
  for(let i=0;i<chars.length;i++)bytes[i]=chars.charCodeAt(i)
  let stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))
  return await new Response(stream).json()
}
function options(list){
  const el=$('point')
  el.replaceChildren(new Option('18.000 · Aktarım','start'),new Option('Son kayıt · Deney sonu','end'))
  for(let t of data.points.slice(1,-1))el.add(new Option(fmt(t)+' · Ara kayıt',String(t)))
  if(data.origin.key==='delta'&&data.origin.arm==='niche'){
    for(let n of [1,2])el.add(new Option('30.000 · Ek yerleşim '+n,'repeat'+n))
  }
  for(let file of list)el.add(new Option(file.replace('.ocean.gz',''),file))
}
async function load(point='start',t=18000){
  if(busy)return
  pause();guard(true);$('waiting').hidden=false
  try{
    data=token?await api('load',{point}):await unpack(key+'-'+arm)
    key=data.origin.key;arm=data.origin.arm
    $('arm').value=arm
    document.querySelectorAll('nav button').forEach(b=>b.classList.toggle('on',b.dataset.map===key))
    if(token){options(data.saves);$('point').value=point}
    text('name',data.atlas.name)
    text('finish',fmt(last().m.t)+(last().m.state==='extinct'?' · Tükendi':''))
    $('seek').max=last().m.t
    $('endclip').textContent=last().m.state==='extinct'?'İlk 80 adım':'Son 100 adım'
    $('endclip').title=last().m.state==='extinct'?'Aktarım anını oynat':'Son 100 adımı tek tek oynat'
    $('fork').hidden=!!token||last().m.t<=30000
    $('jump').hidden=!!token||!last().m.first
    $('chartKind').value=last().m.first?'observed':'pop'
    if(last().m.first)text('jump','Türleşme · '+fmt(last().m.first))
    if(!token){
      let since=null
      for(let frame of data.frames){
        const m=frame.m
        if(!['testing','split'].includes(m.state))since=null
        else if(since===null)since=m.sample
        m.duration=since===null?0:m.sample-since
      }
    }
    sea.meta=data.meta;sea.build(data)
    show(closest(t))

    $('waiting').hidden=true
  }catch(e){fail(e)}finally{guard(false)}
}
function closest(t){
  let i=data.frames.findIndex(f=>f.m.t>=t)
  if(i<0)return data.frames.length-1
  if(i>0&&t-data.frames[i-1].m.t<data.frames[i].m.t-t)i--
  return i
}
function plot(){
  const c=$('plot'),w=c.width=c.clientWidth*2,h=c.height=c.clientHeight*2,ctx=c.getContext('2d')
  const first=data.frames[0].m.t,end=last().m.t,f=now().m
  text('begin',fmt(first));text('end',fmt(end))
  const kind=$('chartKind').value
  let change=f.pop-data.origin.pop
  text('change',(change>0?'+':'')+fmt(change)+' canlı')
  $('change').style.color=change<0?'#ffaf87':''
  const x=t=>3+(w-6)*(t-first)/Math.max(1,end-first)
  const max=kind==='pop'?510:kind==='z'?30:kind==='gen'?last().m.gen+1:1
  const min=kind==='observed'?Math.min(0,...data.frames.map(f=>f.m.observed??0)):0
  const y=n=>h-8-(h-18)*(n-min)/(max-min)
  $('plotKey').hidden=kind!=='observed'
  if(kind!=='pop'){
    $('change').style.color=''
    text('change',kind==='observed'?(f.observed==null?'—':'%'+dec(100*f.observed,1)):kind==='gen'?fmt(f.gen):dec(f.z,1))
  }
  c.setAttribute('aria-label',$('chartKind').selectedOptions[0].textContent)
  if(kind==='observed'){
    ctx.fillStyle='#ff9a423d'
    for(let i=1;i<data.frames.length;i++){
      const prev=data.frames[i-1].m,m=data.frames[i].m
      if(prev.state==='split')ctx.fillRect(x(prev.t),0,x(m.t)-x(prev.t),h)
    }
    ctx.strokeStyle='#ffbd80';ctx.lineWidth=2;ctx.setLineDash([6,4])
    ctx.beginPath();ctx.moveTo(0,y(.85));ctx.lineTo(w,y(.85));ctx.stroke();ctx.setLineDash([])
  }
  ctx.beginPath()
  for(let y0 of [.2,.5,.8]){ctx.moveTo(0,h*y0);ctx.lineTo(w,h*y0)}
  ctx.strokeStyle='#28414e';ctx.lineWidth=1;ctx.stroke()
  ctx.beginPath()
  let gap=true
  for(let {m} of data.frames){
    if(m[kind]==null){gap=true;continue}
    if(gap)ctx.moveTo(x(m.t),y(m[kind]))
    else ctx.lineTo(x(m.t),y(m[kind]))
    gap=false
  }
  ctx.lineWidth=3;ctx.strokeStyle='#5ce2c9';ctx.stroke()
  ctx.lineTo(w,h);ctx.lineTo(0,h);ctx.closePath()
  let g=ctx.createLinearGradient(0,0,0,h)
  g.addColorStop(0,'#48c9ac54');g.addColorStop(1,'#48c9ac03');ctx.fillStyle=g;if(kind==='pop')ctx.fill()
  ctx.beginPath();ctx.moveTo(x(f.t),0);ctx.lineTo(x(f.t),h)
  ctx.strokeStyle='#e4fffc88';ctx.lineWidth=2;ctx.stroke();if(f[kind]!=null)disk(ctx,x(f.t),y(f[kind]),5,'#e5fffb')
}
function detail(){
  const el=$('detail'),a=now().a.find(a=>a[0]===sea.id)
  el.hidden=!a
  if(!a)return
  const [gen,p,q,eco,signal,jaw,...traits]=data.meta[a[0]]
  const labels=['Nesil · Yaş','Ebeveynler','Derinlik · Enerji','Ekolojik uyum',...geneNames]
  const values=[`${gen} · ${fmt(a[8])} adım`,p?`#${p} × #${q}`:'Kurucu',`${dec(a[3]/100,1)} · ${a[7]}`,dec(eco),...traits.map(v=>dec(v))]
  el.innerHTML=`<div class="row"><h2>Birey #${a[0]}</h2><button id="follow">${sea.follow?'Bırak':'Takip et'}</button><button id="close" aria-label="Seçimi kaldır">×</button></div>`+
    labels.map((s,i)=>`<div class="row small"><span>${s}</span><em>${values[i]}</em></div>`).join('')
  $('follow').onclick=()=>sea.follow?reset():pick(a[0],true)
  $('close').onclick=()=>pick(null,false)
}
function pick(id,focus){
  if(sea.follow&&!focus)sea.home()
  sea.select(id,focus);sea.paths();sea.paint()
  detail()
  if(id)document.querySelector('aside').scrollTop=0
}
function reset(pose){
  sea.home(pose);detail()
}
function show(i){
  index=clamp(i,0,data.frames.length-1)
  const f=now(),m=f.m
  if(sea.id&&!f.a.some(a=>a[0]===sea.id)){
    if(sea.follow)sea.home()
    sea.id=null
    note('Seçilen birey bu karede bulunmuyor.')
  }
  sea.draw(f)
  text('time',fmt(m.t));text('state',states[m.state])
  text('cycle',Math.cos(full*m.t/600)>.3?'Gündüz':Math.cos(full*m.t/600)<-.3?'Gece':'Alacakaranlık')
  text('mode',token?(data.origin.placement?'EK YERLEŞİM '+data.origin.placement:'CANLI DENEY'):(index&&m.t-data.frames[index-1].m.t>1?'100 ADIMLIK ÖRNEK':'DENEY KAYDI'))
  $('state').title='Üreme yalıtımı değerlendirmesi · '+fmt(m.sample)+'. adım'
  for(let k of ['pop','eggs','gen','born','lost','bottom'])text(k,fmt(m[k]))
  text('mean','Ort. '+dec(m.z,1))
  const max=Math.max(...m.bins,1)
  $('bands').innerHTML=m.bins.map((n,k)=>`<div class="bar"><span>${k*5}–${k*5+5}</span><div><b style="width:${100*n/max}%;background:${bands[k]}"></b></div><span>${n}</span></div>`).join('')
  $('genes').innerHTML=geneKeys.map((k,i)=>`<div class="bar"><span>${geneNames[i]}</span><div><b style="width:${100*(m[k]||0)}%"></b></div><span>${dec(m[k])}</span></div>`).join('')
  $('seek').value=m.t
  let pc=100*(m.t-18000)/Math.max(1,last().m.t-18000)
  $('seek').style.background=`linear-gradient(to right,#5ae4c9 ${pc}%,#264253 ${pc}%)`
  text('sample',fmt(m.sample)+'. adım')
  text('duration',fmt(m.duration)+' / 1.200 adım')
  $('state').style.color=m.state==='split'?'#ffca83':''
  $('statusLine').title='Tüm ölçütlerin aralıksız sağlandığı süre'
  const percent=n=>n==null?'—':'%'+dec(n*100,1)
  text('isolation',percent(m.observed)+' / '+percent(m.expected))
  $('cohorts').hidden=!sea.groups
  if(sea.groups){
    const groups=[[],[]]
    for(const a of f.a)groups[+(data.meta[a[0]][3]>=.5)].push(a[3]/100)
    $('cohorts').innerHTML=groups.map((zs,k)=>`<div class="row small">
      <span style="color:${k?'#62e5ff':'#ffb066'}">Uyum ${k?'≥':'&lt;'} 0,5 · ${zs.length} canlı</span>
      <em>Ort. ${zs.length?dec(zs.reduce((s,v)=>s+v,0)/zs.length,1):'—'} derinlik</em></div>`).join('')
  }
  detail();plot()
}
function pause(){
  running=false
  $('play').innerHTML='<svg viewBox="0 0 20 20"><path d="M5 3L17 10L5 17Z"/></svg>'
}
function play(){
  if(!data)return
  if(index===data.frames.length-1&&!token)show(0)
  if(token&&now().m.state==='extinct'){note('Bu deneyde canlı ve yumurta kalmadı.');return}
  running=true;then=performance.now()
  $('play').innerHTML='<svg viewBox="0 0 20 20"><path d="M4 3H8V17H4ZM12 3H16V17H12Z"/></svg>'
}
async function advance(count){
  if(busy)return
  guard(true)
  try{
    const reply=await api('advance',{count})
    Object.assign(data.meta,reply.meta)
    for(let f of reply.frames){
      if(last().m.t<f.m.t)data.frames.push(f)
    }
    if(data.frames.length>650)data.frames.splice(0,data.frames.length-650)
    show(data.frames.length-1)
    if(last().m.state==='extinct')pause()
  }catch(e){fail(e)}finally{guard(false)}
}
function tick(t){
  requestAnimationFrame(tick)
  if(!running||busy)return
  let rate=Number($('speed').value)
  if(token){
    if(t-then>=88){then=t;advance(rate)}
    return
  }
  let n=data.frames[index+1]
  if(!n)return pause()
  let dt=n.m.t-now().m.t
  let period=(dt===1?95:255)/rate
  let portion=(t-then)/period
  if(portion>=1){
    show(index+1)
    then=t
  }else if(dt===1)sea.draw(now(),n,portion)
}
function init(){
  try{
    sea=new Ocean($('ocean'),pick)
    for(let el of document.querySelectorAll('.recorded'))el.hidden=!!token
    for(let el of document.querySelectorAll('.live'))el.hidden=!token
    for(let b of document.querySelectorAll('nav button'))b.onclick=()=>{
      key=b.dataset.map
      load('start',token?18000:now().m.t)
    }
    $('arm').onchange=()=>{arm=$('arm').value;load('start',token?18000:now().m.t)}
    $('play').onclick=()=>running?pause():play()
    $('seek').oninput=e=>{if(data){pause();show(closest(+e.target.value))}}
    $('chartKind').onchange=plot
    $('plot').onclick=e=>{
      if(token)return
      pause();show(closest(18000+(last().m.t-18000)*e.offsetX/e.target.clientWidth))
    }
    $('endclip').onclick=()=>{if(data){show(last().m.state==='extinct'?0:closest(last().m.t-100));play()}}
    $('home').onclick=()=>reset()
    $('topview').onclick=()=>reset('top')
    $('side').onclick=()=>reset('side')
    $('in').onclick=()=>sea.zoom(.78)
    $('out').onclick=()=>sea.zoom(1.28)
    for(let k of ['plants','trails'])$(k).onclick=()=>{
      sea[k]=!sea[k];$(k).classList.toggle('on',sea[k]);sea.paths();sea.paint()
      if(k==='trails'&&sea[k]&&!token&&data.frames[index+1]?.m.t-now().m.t>1)note('İzler tek adımlık kayıtlarda görünür.')
    }
    $('fork').onclick=()=>{pause();show(closest(30000))}
    $('jump').onclick=()=>{
      pause()
      if(!sea.groups)$('groups').click()
      sea.home()
      $('chartKind').value='observed'
      show(closest(last().m.first))
    }
    $('groups').onclick=()=>{
      sea.groups=!sea.groups;$('groups').classList.toggle('on',sea.groups)
      show(index);sea.paths();sea.paint()
    }
    $('dive').onclick=()=>{
      if(!data||!sea.visible.length){note('Bu karede izlenecek canlı yok.');return}
      let closest=sea.visible.reduce((a,b)=>a.pos.distanceToSquared(sea.focus)<b.pos.distanceToSquared(sea.focus)?a:b)
      pick(sea.id||closest.id,true)
    }
    $('expand').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()
    $('load').onclick=()=>load($('point').value)
    $('save').onclick=async()=>{
      if(busy)return
      pause();guard(true)
      try{
        const r=await api('save');options(r.saves);$('point').value=r.saved;note('3B deney kaydedildi.')
      }catch(e){fail(e)}finally{guard(false)}
    }
    $('next').onclick=()=>{pause();advance(100)}
    window.addEventListener('resize',()=>{if(data)plot()})
    window.addEventListener('keydown',e=>{
      if(['BUTTON','INPUT','SELECT'].includes(e.target.tagName)||!data)return
      if(e.code==='Space'){e.preventDefault();running?pause():play()}
      if(e.key==='Escape')pick(null,false)
      if(!token&&['ArrowLeft','ArrowRight'].includes(e.key)){pause();show(index+(e.key==='ArrowLeft'?-1:1))}
    })
    load();requestAnimationFrame(tick)
  }catch(e){fail(e)}
}
init()
