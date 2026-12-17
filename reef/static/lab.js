'use strict'
const $=id=>document.getElementById(id)
const live=KEY!==null, reduced=matchMedia('(prefers-reduced-motion:reduce)').matches
const n=x=>Number(x).toLocaleString('tr-TR'), dec=(x,d=2)=>x==null?'—':x.toFixed(d).replace('.',',')
const pct=x=>x==null?'—':'%'+dec(100*x,1)
const channelReplay=!!DATA?.channel
const names=channelReplay?{channel:'Dar geçit · uyum',channel_any:'Dar geçit · rastgele',gradient:'Tam karışma · uyum',full_any:'Tam karışma · rastgele'}:{linked:'Uyuma göre seçim',random:'Rastgele eşleşme',independent:'Bağımsız sinyal',gradient:'Farklı çevreler'}
names.nursery='Gelişim ortamına göre'
const verdicts={single:'Ayrışma doğrulanmadı',diverged:'Ayrışma başladı',candidate:'İki aday grup',testing:'Yalıtım izleniyor',split:'Modelde türleşme',extinct:'Yaşam sona erdi'}
const palette=['#62e3ce','#ffbc79'], full=Math.PI*2
let sim,head,tail,current=0,arm='linked',chosen=null,tab='stats',mode=0,speed=1,playing=false,working=false,lastFrame=0
let states={},idIndex={},roots={},lastNotice,tween=null,goal=null
const layers=[['Uyum özelliği','Düşük değer','Yüksek değer'],['Kurucu soyu','Batı kökeni','Doğu kökeni'],['Eş sinyali','Düşük sinyal','Yüksek sinyal']]
const iconPlay='<svg viewBox="0 0 24 24"><path d="M6 4 20 12 6 20Z"/></svg>'
const iconPause='<svg viewBox="0 0 24 24"><path d="M6 4h4v16H6zM14 4h4v16h-4z"/></svg>'
const show=(key,x)=>$(key).textContent=x
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x))
function notify(x){clearTimeout(lastNotice);$('notice').hidden=false;show('notice',x);lastNotice=setTimeout(()=>$('notice').hidden=true,3500)}
function stop(){
  playing=false;goal=null
  $('play').innerHTML=iconPlay
  $('play').setAttribute('aria-label','Oynat')
}
function start(){
  if(working&&!goal)return
  if(!live&&current===sim.frames.length-1)seekIndex(0)
  playing=true;lastFrame=performance.now()
  $('play').innerHTML=iconPause
  $('play').setAttribute('aria-label','Duraklat')
}
function dialog(title,html){
  stop()
  show('modalTitle',title)
  $('content').innerHTML=html
  if(!$('modal').open)$('modal').showModal()
}
async function inflate(encoded){
  let b=atob(encoded)
  const bytes=new Uint8Array(b.length)
  for(let i=0;i<b.length;i++)bytes[i]=b.charCodeAt(i)
  const stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))
  return new Response(stream).json()
}
function at(){return sim.frames[current]}
function previousOrEqual(rows,t,field){
  let lo=0,hi=rows.length
  while(lo<hi){let m=(lo+hi)>>1;if(rows[m][field]<=t)lo=m+1;else hi=m}
  return Math.max(0,lo-1)
}
function latest(t=at().t){return sim.history[previousOrEqual(sim.history,t,'step')]}
function collectChildren(meta){
  idIndex={};roots={}
  for(const [id,c] of Object.entries(meta)){
    // Integer IDs are enumerated in birth order. Bit masks keep both founders
    // visible for arbitrarily dilute pedigrees even if display values round off.
    roots[id]=c.parents.length?(roots[c.parents[0]]|roots[c.parents[1]]):(1<<c.side)
    for(const p of c.parents)(idIndex[p]??=[]).push(Number(id))
  }
}
async function armAt(name,t){
  if(working)return
  stop();working=true
  $('arm').disabled=true
  try{
    tail=await inflate(DATA[name])
    arm=name
    sim={...tail,meta:{...head.meta,...tail.meta},frames:head.frames.concat(tail.frames),history:head.history.concat(tail.history)}
    collectChildren(sim.meta)
    chosen=null;tab='stats'
    $('arm').value=name
    seekIndex(previousOrEqual(sim.frames,t,'t'))
  }finally{working=false;$('arm').disabled=false}
}
let queued=null
async function command(op,params={}){
  if(working){
    if(op!=='advance')queued=[op,params]
    return
  }
  working=true
  try{
    const res=await fetch('/lab',{method:'POST',headers:{'Content-Type':'application/json','X-Reef':KEY},
      body:JSON.stringify({op,version:sim?.version,serial:sim?.serial,samples:sim?.history.length,...params})})
    if(!res.ok)throw Error('İşlem uygulanamadı. Ayarları kontrol et.')
    let x=await res.json()
    if(x.delta){
      x.profile=sim.profile;x.atlas=sim.atlas;x.snapshots=sim.snapshots
      if(x.atlas)x.track=sim.track.concat(x.track).slice(-20)
      Object.assign(sim.meta,x.meta);x.meta=sim.meta
      sim.history.push(...x.history);x.history=sim.history
    }
    if(['load','new','fork','mature','state','ocean_checkpoint'].includes(op)){
      chosen=null;tab=x.config.niches?'niche':x.atlas?'bio':'stats'
      if(x.atlas)resetAtlas(x)
    }
    if(!x.delta||x.serial!==sim.serial)collectChildren(x.meta)
    const old=sim&&at()
    sim=x;current=0;arm=x.arm
    $('arm').value=arm||''
    $('arms').hidden=!!x.atlas||!x.ready
    if(sim.atlas&&sim.track)chart.track=sim.track
    if(op==='advance'&&old)interpolate(old,at(),90)
    else tween=null
    refresh()
    if(op==='advance'&&x.stopped){
      const reason=x.stopped
      stop()
      if(reason==='egg'&&at().events.length)selectAnimal(at().events.at(-1)[4])
      notify(({egg:'Yeni yumurta oluştu',generation:'Yeni nesil çıktı',contact:'Temas başladı',
        split:'Türleşme ölçütleri sağlandı',extinct:'Canlı ve yumurta kalmadı'})[reason]+' · '+n(at().t)+'. adım')
    }else if(goal&&at().t>=goal.end){
      stop();notify('Seçilen adım sınırına ulaşıldı.');refresh()
    }
    if(op==='save')notify('Deney bu bilgisayara kaydedildi.')
    if(op==='load')notify('Kayıt açıldı.')
    if(op==='mature')notify('Tohum 120 · 100.000. adım açıldı.')
  }catch(err){stop();notify(err.message);if(!sim)throw err}
  finally{working=false;if(queued){let args=queued;queued=null;command(...args)}}
}
function seekIndex(i,animate=false){
  const old=sim.frames[current]
  current=clamp(Math.round(i),0,sim.frames.length-1)
  if(animate&&old)interpolate(old,at(),95/speed)
  else tween=null
  refresh()
}
function go(t){stop();seekIndex(previousOrEqual(sim.frames,t,'t'))}
function interpolate(old,now,duration){
  if(reduced||now.t-old.t>6||now.t<=old.t){tween=null;return}
  tween={start:performance.now(),duration,from:old.pools.map(p=>new Map(p.a.map(a=>[a[0],a])))}
}
function speedButtons(){
  $('speeds').innerHTML=''
  for(let s of (live?[1,5,20,80]:[.5,1,2,5])){
    let el=document.createElement('button')
    el.textContent=dec(s,s<1?1:0)+(live?'':'×')
    el.title=live?s+' adım / güncelleme':s+' kat'
    if(s===speed)el.className='active'
    el.onclick=()=>{speed=s;speedButtons();refresh()}
    $('speeds').append(el)
  }
}
function updateTime(now){
  if(playing&&!working){
    if(live&&now-lastFrame>32){
      lastFrame=now
      if(goal)command('advance',{n:Math.min(80,goal.end-at().t),goal:goal.code})
      else command('advance',{n:speed})
    }
    else if(!live&&now-lastFrame>=95/speed){
      lastFrame=now
      if(current+1>=sim.frames.length)stop()
      else seekIndex(current+1,true)
    }
  }
  if(sim&&tween){
    drawWaters()
    if(now-tween.start>=tween.duration)tween=null
  }
  requestAnimationFrame(updateTime)
}
function surface(el){
  const w=el.clientWidth,h=el.clientHeight,r=Math.min(2,window.devicePixelRatio||1)
  if(!w||!h)return null
  const W=Math.round(w*r),H=Math.round(h*r)
  if(el.width!==W||el.height!==H){el.width=W;el.height=H}
  const ctx=el.getContext('2d')
  ctx.setTransform(r,0,0,r,0,0)
  ctx.clearRect(0,0,w,h)
  return [ctx,w,h]
}
const colorTable=Array.from({length:101},(_,i)=>{
  const a=[72,226,203],b=[250,233,176],c=[255,166,96]
  const u=i<50?a:b,v=i<50?b:c,z=(i<50?i:i-50)/50
  return 'rgb('+u.map((x,k)=>Math.round(x*(1-z)+v[k]*z)).join(',')+')'
})
function tint(x){return colorTable[clamp(Math.round(x*100),0,100)]}
function tone(m){
  const v=[m.eco,m.origin,m.signal,m.niche?.jaw,m.niche?.fidelity,m.niche?.plasticity,m.niche?.selectivity][mode]
  return v==null?'#98a9b3':tint(v)
}
const grounds=[]
function waterTexture(c,w,h,side){
  if(grounds[side]?.w===w)return c.drawImage(grounds[side].el,0,0,w,h)
  const el=document.createElement('canvas');el.width=w*2;el.height=h*2
  let g=el.getContext('2d');g.scale(2,2)
  let grad=g.createRadialGradient(w*.35,h*.37,0,w*.44,h*.46,w*.81)
  grad.addColorStop(0,side?'#223837':'#104349')
  grad.addColorStop(.65,side?'#14282c':'#0b2931')
  grad.addColorStop(1,'#071b24')
  g.fillStyle=grad;g.fillRect(0,0,w,h)
  g.strokeStyle='#b5e9d41a';g.lineWidth=.6
  for(let k=0;k<27;k++){
    g.beginPath()
    for(let j=0;j<=70;j++){
      const phi=j/70*full,rad=(k+1)*w*.037
      const r=rad*(1+.06*Math.sin(phi*3+k*.2)+.08*Math.cos(phi*4+.8))
      g.lineTo(w*(side?.85:.13)+r*Math.cos(phi),h*(side?.16:.84)+r*Math.sin(phi))
    }
    g.stroke()
  }
  for(let x=1;x<12;x++)for(let y=1;y<12;y++){
    g.fillStyle='#caf8e639';g.fillRect(x*w/12,y*h/12,1.2,1.2)
  }
  grounds[side]={el,w}
  c.drawImage(el,0,0,w,h)
}
function drawWaters(canvases=['west','east']){
  if(!sim)return
  if(sim.atlas)return drawOcean()
  const f=at(), relatives=sim.meta[chosen]?.parents||[]
  for(let side=0;side<2;side++){
    const dim=surface($(canvases[side]))
    if(!dim)continue
    const [c,w,h]=dim,p=f.pools[side],k=w/60
    waterTexture(c,w,h,side)
    for(const [px,py] of p.p){
      let x=k*px/10,y=k*py/10
      c.fillStyle='#8ac66cab';c.beginPath()
      c.ellipse(x,y,k*.44,k*.22,(px+py)*.2,0,full);c.fill()
      disk(c,x+.17*k,y-.21*k,.14*k,'#bef682aa')
    }
    for(const [x,y] of p.s)disk(c,x*k/10,y*k/10,.31*k,'#d37f7e')
    if(chosen&&relatives.length){
      const here=p.a.concat(p.e).find(a=>a[0]===chosen)
      if(here){
        c.save();c.lineWidth=1.2;c.strokeStyle='#f8dd9eaf';c.setLineDash([4,4])
        for(const a of p.a.filter(row=>relatives.includes(row[0]))){
          let dx=(a[1]-here[1]+9000)%6000-3000,dy=(a[2]-here[2]+9000)%6000-3000
          for(let tx of [-6000,0,6000])for(let ty of [-6000,0,6000]){
            let x=(here[1]+tx)*k/100,y=(here[2]+ty)*k/100
            c.beginPath();c.moveTo(x,y);c.lineTo(x+dx*k/100,y+dy*k/100);c.stroke()
          }
        }
        c.restore()
      }
    }
    for(const [id,x,y] of p.e){
      const X=x*k/100,Y=y*k/100
      if(id===chosen){
        c.strokeStyle='#fff';c.lineWidth=2;c.beginPath();c.arc(X,Y,k*1.5,0,full);c.stroke()
      }
      disk(c,X,Y,k*.51,'#071b20')
      c.strokeStyle='#ffe3b6';c.lineWidth=1.2;c.stroke()
      disk(c,X,Y,k*.25,tone(sim.meta[id]))
    }
    const ratio=tween?clamp((performance.now()-tween.start)/tween.duration,0,1):1
    for(const a of p.a){
      let [id,x,y,ang,sz]=a
      const old=tween?.from[side].get(id)
      if(old&&Math.abs(old[1]-x)<1100&&Math.abs(old[2]-y)<1100){
        x=old[1]+(x-old[1])*ratio;y=old[2]+(y-old[2])*ratio
        ang=old[3]+((ang-old[3]+300*Math.PI)%(200*Math.PI)-100*Math.PI)*ratio
      }
      const m=sim.meta[id]
      const r=Math.max(2.7,k*sz*.0108)
      animal(c,x*k/100,y*k/100,ang/100,r,tone(m),.18*Math.sin(f.t*.5+id),id===chosen,relatives.includes(id))
    }
  }
}

function plot(m,all){
  const dims=surface($('histogram'))
  if(!dims)return
  const [c,w,h]=dims,bins=Array(24).fill(0)
  const adults=all.filter(a=>a[6]>=45)
  for(const a of adults)bins[Math.min(23,Math.floor(sim.meta[a[0]].eco*24))]++
  show('adultCount',adults.length+' yetişkin')
  const max=Math.max(1,...bins)
  for(let i=0;i<24;i++){
    const value=bins[i]*(h-10)/max,x=i*w/24
    c.fillStyle=tint((i+.5)/24)
    c.beginPath();c.roundRect(x+1,h-value,Math.max(1,w/24-3),value,2);c.fill()
  }
  c.strokeStyle='#c3d9d677';c.setLineDash([3,4])
  c.beginPath();c.moveTo(w/2,4);c.lineTo(w/2,h);c.stroke();c.setLineDash([])
  const [g,W,H]=surface($('trend'))
  const maxStep=Math.max(100,m.step),points=sim.history.filter(r=>r.step<=m.step&&r.gap!=null)
  const y=v=>H-2-Math.max(0,v)*(H-7)
  g.lineWidth=1;g.strokeStyle='#537373';g.setLineDash([3,3])
  for(const v of [.35,.7]){g.beginPath();g.moveTo(0,y(v));g.lineTo(W,y(v));g.stroke()}
  g.setLineDash([])
  if(sim.contact<=maxStep){
    const x=W*sim.contact/maxStep;g.fillStyle='#f7bc7f12';g.fillRect(x,0,W-x,H)
    g.strokeStyle='#ffbd7ba3';g.beginPath();g.moveTo(x,1);g.lineTo(x,H);g.stroke()
  }
  if(points.length){
    g.beginPath();g.lineWidth=2;g.strokeStyle='#64e0cf'
    let prior=-1000
    for(const p of points){
      const x=W*p.step/maxStep
      if(p.step-prior>100)g.moveTo(x,y(p.gap))
      else g.lineTo(x,y(p.gap))
      prior=p.step
    }
    g.stroke()
  }
  show('trendEnd',n(m.step)+'. adım')
}
function stats(m,all){
  const counts=m.tries,hits=m.yes
  const rate=(a,b)=>b?n(a)+' / '+n(b)+'  ·  '+pct(a/b):'—'
  let why={
    extinct:'Canlı ya da yumurta kalmadı.',
    single:'İki kalıcı grup için yeterli kanıt yok. Ortalama fark ve eşleşmeler izleniyor.',
    diverged:'Özellikler ayrışıyor. Kalıcı üreme yalıtımı henüz doğrulanmadı.',
    candidate:m.contact?'İki grup var. Gerçek eşleşmeler ve sonraki nesiller izleniyor.':'İki grup belirginleşti. Eşleşmeyi sınamak için koyların karışması gerekiyor.',
    testing:'Beş koşul birlikte sağlanıyor. Süreklilik ölçümü devam ediyor.',
    split:'İki grup temas altında da kendi içinde ürüyor. Beş ölçüt en az 1.200 adım korundu.'
  }
  show('verdict',verdicts[m.state])
  $('verdict').style.color=m.state==='split'?'#69e1c9':''
  show('detail',why[m.state])
  show('within',rate(hits[0]+hits[2],counts[0]+counts[2]))
  show('between',rate(hits[1],counts[1]))
  show('observed',pct(m.observed))
  show('gapValue',dec(m.gap))
  show('milestone',m.first!=null?'İlk doğrulama · '+n(m.first)+'. adım':m.duration?
     'Kesintisiz süre · '+n(m.duration)+' / 1.200':m.contact?'Farklı gruplardan '+n(m.unique)+' ayrı çift':'Temas için '+n(Math.max(0,sim.contact-at().t))+' adım kaldı')
  const totals=originCounts(all)
  const total=all.length||1
  show('rootCounts',totals.join('  ·  ')+'  ↗')
  document.querySelectorAll('.rootbar i').forEach((bar,i)=>bar.style.width=(100*totals[i]/total)+'%')
  plot(m,all)
}
function row(k,v){return `<div class="row"><span>${k}</span><b>${v}</b></div>`}
function selectAnimal(id){
  chosen=Number(id);tab='family'
  refresh()
}
function family(f,all){
  let now=f.t,el=$('family')
  if(!chosen||!sim.meta[chosen]||sim.meta[chosen].hatch>now+16){
    chosen=f.events.at(-1)?.[4]||all.at(-1)?.[0]
  }
  if(!chosen){el.innerHTML='<p>Henüz görüntülenecek bir soy yok.</p>';return}
  const a=sim.meta[chosen],p=all.find(x=>x[0]===chosen)
  let kids=(idIndex[chosen]||[]).filter(id=>sim.meta[id].hatch<=now+16)
  const where=p?(sim.atlas?habitatAt(p[1]/100,p[2]/100):(f.pools[0].a.includes(p)?'Batı koyu':'Doğu koyu')):a.hatch>now?'Kuluçkada':'Soy kaydı'
  const born=a.parents.length
  const link=id=>`<button data-animal="${id}" class="relative" style="color:${tone(sim.meta[id])}">#${id}<small>${sim.meta[id].gen}. nesil · ${dec(sim.meta[id].eco)}</small></button>`
  const b=a.mask.toString(2).split('').filter(c=>c==='1').length
  el.innerHTML=`<div class="panelTitle"><span class="eyebrow">${where.toLocaleUpperCase('tr')}</span><button id="recent" class="bare" ${f.events.length?'':'disabled'}>Son yumurta ↗</button></div>
    <h2 style="color:${tone(a)}">#${chosen} <small>· ${a.gen}. nesil</small></h2>
    <div class="relations">${a.parents.map(link).join('')}</div>
    <p class="support">${born?'13 özellikten '+(13-b)+' tanesi ilk, '+b+' tanesi ikinci ebeveynden geldi. İkinci ebeveyn '+n(a.donor)+' bağlantıya ağırlık verdi.':'İlk kuşaktan bir kurucu. Tüm kurucular aynı özelliklerle başladı.'}</p>
    <div>${row('Çıkış adımı',a.hatch?n(a.hatch):'Kurucu')+row('Doğu soyunun payı',pct(a.origin))+row('Uyum değeri',dec(a.eco,3))+row('Eş toleransı',dec(a.width,3))+row('Bağımsız sinyal',dec(a.signal,3))}</div>
    <small>Soy · ${['','Yalnız batı','Yalnız doğu','İki köken de var'][roots[chosen]]}</small>
    <div class="loci">${a.loci.map((v,i)=>`<i style="background:${tint(v)}" title="${i+1}. bileşen · ${dec(v,3)}"></i>`).join('')}</div>
    <small>Uyumu belirleyen altı kalıtsal değer</small>
    <div>${row('Beden / hız',dec(a.size)+' / '+dec(a.speed))+row('Görüş / ışın',dec(a.sight)+' / '+a.rays)+row('Ağ bağlantısı',n(a.wires))+
      (p?row('Yaş / enerji',n(p[6])+' / '+n(p[5])):'')}</div>
    <b class="rule">Yavrular ve yumurtalar · ${kids.length}</b>
    <div class="relatives">${kids.map(id=>`<button data-animal="${id}">#${id}</button>`).join('')||'<small>Bu adımda kayıtlı yavrusu yok.</small>'}</div>`
  if(sim.atlas)tracePanel(el)
  if(a.niche)familyStrategy(el,a,p)
  if(live&&(p||a.hatch>now)){
    const id=chosen
    el.insertAdjacentHTML('beforeend','<div class="flex geneActions"><button id="breedFrom">Bu genomla başlat</button><button id="downloadGene">Genomu indir</button></div>')
    $('breedFrom').onclick=async()=>{stop();try{await settings(await genomeRequest({id}))}catch{notify('Bu canlı artık kayıtlı değil.')}}
    $('downloadGene').onclick=()=>saveGenome(id)
  }
  el.querySelectorAll('[data-animal]').forEach(b=>b.onclick=()=>selectAnimal(b.dataset.animal))
  $('recent').onclick=()=>selectAnimal(f.events.at(-1)[4])
}
function refresh(){
  if(!sim)return
  const f=at(),m=latest(),ct=f.t>=sim.contact
  const all=f.pools.flatMap(p=>p.a)
  show('tick',n(f.t));show('total',n(all.length));show('births',n(f.born));show('gen',n(f.gen))
  show('status',live?'CANLI':'KAYIT')
  const mixing=sim.config.mixing??1
  show('phase',ct?(mixing===1?'Koylar karışıyor':mixing===0?'Geçiş yok':'Kısmi geçiş'):'Ayrı koylar')
  show('seed','Tohum '+sim.config.seed+'  ·  '+(sim.config.hunts?'Av açık':'Av kapalı'))
  show('gate',ct&&mixing>0?'⇄':'∥');$('gate').classList.toggle('open',ct&&mixing>0)
  for(const [i,p] of f.pools.entries()){
    const k=i?'E':'W'
    show(k,p.a.length+' canlı')
    show('goal'+k,'Hedef '+dec(p.optimum)+'  ·  '+p.e.length+' yumurta')
  }
  $('transport').hidden=live
  show('chapters',live?'Hedefe ilerle':'Olaylar')
  $('compare').hidden=live
  $('jump').disabled=live&&ct
  show('jump',live?(ct?'Temas başladı':'Koyları karıştır'):'Temasa git ↗')
  if(!live){
    const last=sim.frames.at(-1).t
    $('seek').max=last;$('seek').value=f.t
    $('seek').style.setProperty('--p',100*f.t/last+'%')
    $('contactMark').style.left=100*sim.contact/last+'%'
    show('endLabel',n(last))
    const delta=sim.frames[current+1]?.t-f.t
    show('rate',isFinite(delta)?delta+' adım/kare':'Kayıt sonu')
  }else show('rate',goal?('En çok '+n(goal.end-f.t)+' adım'):'adım / güncelleme')
  $('statsTab').classList.toggle('active',tab==='stats')
  $('familyTab').classList.toggle('active',tab==='family')
  $('stats').hidden=tab!=='stats';$('family').hidden=tab!=='family'
  if(sim.atlas)refreshAtlas(f)
  if(tab==='niche')strategyPanel(f,all)
  else if(tab==='bio')bioPanel(f)
  else if(tab==='family')family(f,all)
  else stats(m,all)
  drawWaters()
}
function criteria(){
  const m=latest(),f=m.flags
  const conditions=[
    ['clusters',`En az 6 yetişkinli iki grup. Ortalama farkı ≥ 0,35 ve merkezler arası boşluk ≥ 0,08. Şu anda ${m.sizes.join(' ve ')} yetişkin, fark ${dec(m.gap)}, boşluk ${dec(m.core)}.`],
    ['assay',`Uygun tüm yetişkin çiftleri için beklenen yalıtım ≥ %85. Ölçülen değer ${pct(m.expected)}.`],
    ['contact',`En az 20 karşı grup buluşması, en az 12 ayrı çift ve her grupta 8 başarılı iç eşleşme. Sayılar ${m.tries[1]}, ${m.unique}, ${m.yes[0]} ve ${m.yes[2]}.`],
    ['isolation',`Gerçek kabul oranlarından hesaplanan yalıtım ≥ %85. Ölçülen değer ${pct(m.observed)}.`],
    ['offspring',`Her grupta en az iki tam temas sonrası nesle ulaşmış bir yetişkin. Gözlenen derinlikler ${m.depths.join(' ve ')}.`]]
  dialog('Türleşme ölçütleri',`<p>Son ölçüm <b>${n(m.step)}. adımda</b> yapıldı. Beş koşulun kesintisiz 1.200 adım sürmesi gerekiyor. Şu anki süre <b>${n(m.duration)} adım</b>.</p>
    ${conditions.map(([k,v])=>`<p><b style="color:${f[k]?'#65e7ce':'#ffbd79'}">${f[k]?'✓':'○'}</b> &nbsp;${v}</p>`).join('')}
    <p>Yalıtım, birden gruplar arası kabul oranının grup içi kabul oranına bölümünün çıkarılmasıyla hesaplanır. Negatif değer, gruplar arası kabulün daha yüksek olduğu anlamına gelir. Ölçüm için uygun karşılaşma yoksa çizgi gösterilir.</p>
    <p>Bu eşikler yalnızca bu simülasyonda kullanılır. Ölçüm her 100 adımda yenilenir.</p>`)
}

async function compare(){
  if(sim.atlas)return compareMaps()
  stop()
  dialog('Dört kolun son durumu','<p>Kayıtlar okunuyor…</p>')
  let rows=''
  for(const [k,label] of Object.entries(names)){
    if(!states[k]){
      const r=await inflate(DATA[k])
      states[k]=r.history.at(-1)
    }
    const m=states[k]
    rows+=`<tr><td><button data-arm="${k}" class="bare">${label}</button></td><td>${dec(m.gap)}</td><td>${pct(m.observed)}</td><td>${m.yes[1]}/${m.tries[1]}</td></tr>`
  }
  $('content').innerHTML=`<p>Aynı kurucular, aynı geçmiş. Dört koşul da <b>${n(sim.contact-1)}. adımın</b> sonundaki canlı ve yumurtalarla başlıyor. Bir satıra tıklayıp son kareye git.</p>
    <table><thead><tr><th>Koşul</th><th>Fark</th><th>Yalıtım</th><th>Çapraz</th></tr></thead><tbody>${rows}</tbody></table>
    <p>Fark, yetişkin grupların ortalamaları arasındadır. Çapraz sütunu son 2.000 adımda kabul edilen grup dışı eşleşmeleri ve karşılaşma sayısını gösterir.</p>
    ${Object.entries(names).map(([k,label])=>`<p><b>${label}</b> · ${verdicts[states[k].state]}${states[k].first!=null?' · İlk doğrulama '+n(states[k].first):''}</p>`).join('')}
    <p>Bu ekran yalnızca ${sim.config.seed} numaralı başlangıcın sonuçlarını gösterir. Çizgi, hesap için yeterli veri olmadığını belirtir.</p>`
  $('content').querySelectorAll('[data-arm]').forEach(b=>b.onclick=()=>{$('modal').close();armAt(b.dataset.arm,head.end)})
}
function help(){
  if(sim.atlas)return mapGuide()
  dialog('İki koy, ortak bir başlangıç',`<p>İki koyda aynı özelliklere sahip 29’ar kurucu var. Batıdaki çevre daha düşük, doğudaki daha yüksek uyum değerini destekleyebilir. Hedeften uzaklaştıkça hareketten bağımsız bir enerji gideri oluşur.</p>
    <h3>İki ebeveyn, tek yumurta</h3><p>Yakındaki iki uygun yetişkin 40’ar enerji verir. 16 adım sonra yumurtadan 80 enerjili bir yavru çıkar. Ebeveynlerin özellikleri ve eşleşen sinir ağı bağlantıları kalıtılır. Mutasyonlar yeni farklar yaratabilir.</p>
    <h3>Renkler neyi gösteriyor?</h3><p>Üstteki renk düğmesi uyum değerini, doğu koyundan gelen soy payını ve bağımsız eş sinyalini sırayla gösterir. Açık sarı ara değerleri temsil eder. Bir canlıya tıklayarak ebeveynlerini görebilirsin.</p>
    <h3>Karışma ve türleşme</h3><p>Temas başladığında her 180 adımda seçilen canlılar iki koya tekrar dağıtılır. Dar geçitte her canlının seçilme şansı %10 olur. Seçilenlerin yaklaşık yarısı koy değiştirir. Uyum değeri 0,5 sınırında iki gözlem grubuna ayrılır. Bu etiket eş seçimini etkilemez. Eş tercihi modelde baştan vardır. Tolerans ve uyum değerleri değişebilir.</p>
    <p>${live?'Hız düğmeleri her görüntüde hesaplanan adım sayısını seçer.':'Yakın çekimlerde genellikle iki adım, uzun dönemlerde 80 adım bir kareye karşılık gelir. Karşılaştırma menüsünden farklı koşullara geçebilirsin.'} Boşluk tuşu oynatır veya duraklatır.</p>
    <button id="toCriteria">Beş ölçütü incele</button>`)
  $('toCriteria').onclick=criteria
}
async function settings(chosenProfile=null){
  const c={mixing:1,hunt_interval:32,...sim.config}
  if(sim.atlas&&!live)return mapGuide()
  if(!live){
    dialog('Kayıt bilgileri',`<p>Çevrimdışı oynatılan gerçek simülasyon kaydı. Alt menüden aynı geçmişe sahip dört koşula geçebilirsin.</p>
      ${row('Başlangıç tohumu',c.seed)+row('Temas adımı',n(sim.contact))+row('Koşul',names[arm])+row('Karışmaya katılım',pct(c.mixing))+row('Kurucu enerjisi',n(c.founder_energy))+row('Eş bulma yarıçapı',dec(c.radius))+row('Tolerans',dec(c.width,3))+row('Çevre etkisi',dec(c.selection))+row('Avcılık',c.hunts?'Açık':'Kapalı')}
      <p>Kendi ayarlarınla başlamak veya kaydetmek için proje klasöründeki <b>${channelReplay?'Lagun-Gecit.cmd':'Lagun-Bogaz.cmd'}</b> dosyasını aç.</p>`)
    return
  }
  stop()
  let profile=chosenProfile??sim.profile??null
  if(chosenProfile)c.width=chosenProfile.reef.width
  let fields=[
    ['hunt_interval','Av sonrası bekleme (adım)',1,600,1],['mixing','Karışmaya katılım (0–1)',0,1,'any'],['seed','Başlangıç tohumu',0,2147483647,1],['contact','Temas adımı',1,1000000,1],
    ['width','Başlangıç toleransı',.045,.5,'any'],['radius','Eş bulma yarıçapı',1,15,'any'],
    ['contrast','Koyların hedef farkı',0,1,'any'],['selection','Çevre etkisi',0,3,'any'],
    ['richness','Bitki bolluğu',.25,2,'any'],['founder_energy','Kurucu enerjisi',80,240,'any']]
  if(sim.atlas){
    fields=fields.filter(([k])=>!['contact','mixing'].includes(k))
    fields.find(([k])=>k==='contrast')[1]='Habitatlar arası fark'
    fields.unshift(['map_seed','Harita tohumu',0,2147483647,1],['currents','Akıntı gücü (0–2)',0,2,'any'])
  }
  dialog('Deney ayarları',`<div class="flex">
    <button id="save">Bu anı kaydet</button><button id="load" ${sim.saved?'':'disabled'}>Kaydı aç</button>
    ${!sim.atlas&&sim.ready?'<button id="ref">Temas öncesini aç</button>':''}
      ${!sim.atlas&&sim.mature?'<button id="mature">100.000. adımı aç</button>':''}</div>
    <p>Tek kayıt alanı kullanılır. Kaydetmek önceki kaydın yerini alır. Yeni deney aynı özelliklerle ${sim.atlas?116:58} canlıdan başlar.</p>
    ${sim.snapshots?.length?savedSeas():''}
    <form id="builder"><div class="form">
      ${sim.atlas?`<label>Coğrafya<select id="f-terrain">${mapOptions(c.terrain)}</select></label>`:''}
      ${fields.map(([k,label,min,max,step])=>`<label>${label}<input type="number" required id="f-${k}" min="${min}" max="${max}" step="${step}" value="${c[k]}"></label>`).join('')}
      ${sim.atlas?`<label class="check"><input type="checkbox" id="f-niches" ${c.niches?'checked':''}>Besin ve yaşam alanı tercihleri</label>`:''}
      <label>Eş seçimi<select id="f-mode">${(sim.atlas?['linked','random','independent','nursery']:['linked','random','independent']).map(k=>`<option value="${k}" ${c.mode===k?'selected':''}>${names[k]}</option>`).join('')}</select></label>
      <label class="check"><input type="checkbox" id="f-hunts" ${c.hunts?'checked':''}>Aktif avcılık</label>
      <label class="check" ${sim.atlas?'hidden':''}><input type="checkbox" id="f-common" ${c.common?'checked':''}>Temasta hedefleri eşitle</label>
    </div><details class="custom" id="geneDetails">
      <summary>Kurucu özellikleri ve sinir ağı</summary>
      <p>Kurucularda aynı genom kullanılır. Yaş ve soy bilgisi sıfırlanır. İstersen Lagün, Serbest veya Boğaz genomu seç.</p>
      <div class="flex"><button type="button" id="uploadGene">Genom aç</button>
        <input type="file" id="geneFile" accept="application/json,.json" hidden>
        <button type="button" id="baseGene">İlk genoma dön</button></div>
      <div id="geneFields"></div>
      <p id="geneAlert" role="alert"></p>
    </details><button class="primary" id="new">Yeni deney başlat</button></form>`)
  if(sim.atlas){
    if($('continueSea'))$('continueSea').onclick=()=>{
      const [terrain,arm,step]=sim.snapshots[Number($('savedSeas').value)]
      $('modal').close();command('ocean_checkpoint',{terrain,arm,step})
    }
    $('f-niches').onchange=()=>{
      if(!$('f-niches').checked&&$('f-mode').value==='nursery')$('f-mode').value='linked'
    }
    $('f-mode').onchange=()=>{if($('f-mode').value==='nursery')$('f-niches').checked=true}
  }
  for(const op of ['save','load'])$(op).onclick=()=>{$('modal').close();command(op)}
  if($('mature'))$('mature').onclick=()=>{$('modal').close();command('mature')}
  if($('ref'))$('ref').onclick=()=>{$('modal').close();command('fork',{arm:sim.default_arm})}
  function setProfile(data,keepWidth=false){
    profile=structuredClone(data)
    if(!keepWidth)$('f-width').value=profile.reef.width
    buildGenomeFields(profile)
    show('geneAlert','')
  }
  function profileError(){show('geneAlert','Genom açılamadı. Geçerli bir Lagün veya Boğaz JSON dosyası seç.')}
  $('geneDetails').ontoggle=async()=>{
    if($('geneDetails')?.open&&!profile){
      try{setProfile(await genomeRequest(),true)}catch{profileError()}
    }
  }
  if(profile){setProfile(profile,true);$('geneDetails').open=!!chosenProfile}
  $('baseGene').onclick=async()=>{try{setProfile(await genomeRequest())}catch{profileError()}}
  $('uploadGene').onclick=()=>$('geneFile').click()
  $('geneFile').onchange=async e=>{
    const file=e.target.files[0]
    if(!file)return
    try{
      if(file.size>262144)throw Error()
      const raw=JSON.parse(await file.text())
      setProfile(await genomeRequest({op:'validate',profile:raw}))
    }catch{profileError()}
  }
  $('builder').onsubmit=e=>{
    e.preventDefault()
    let config={mode:$('f-mode').value,hunts:$('f-hunts').checked,common:$('f-common').checked}
    if(sim.atlas){
      config.terrain=$('f-terrain').value
      config.niches=$('f-niches').checked
    }
    for(const [k] of fields)config[k]=Number($('f-'+k).value)
    if(profile){
      updateGenome(profile)
      profile.reef.width=config.width
    }
    $('modal').close();command('new',{config,profile})
  }
}
function controls(){
  $('play').onclick=()=>{if(playing){stop();refresh()}else start()}
  $('reset').onclick=()=>{stop();if(live){if(arm)command('fork',{arm});else command('new',{config:sim.config,profile:sim.profile})}else go(0)}
  $('next').onclick=()=>{stop();if(live)command('advance',{n:1});else seekIndex(current+1)}
  $('jump').onclick=()=>{stop();if(live)command('open');else go(sim.contact)}
  $('seek').oninput=e=>go(+e.target.value)
  $('arm').onchange=async e=>{
    stop()
    if(live)await command('fork',{arm:e.target.value})
    else await armAt(e.target.value,Math.max(at().t,sim.contact))
  }
  $('statsTab').onclick=()=>{chosen=null;tab='stats';refresh()}
  $('familyTab').onclick=()=>{tab='family';refresh()}
  $('layers').onclick=()=>{
    mode=(mode+1)%(sim.config.niches?layers.length:3)
    for(const [i,key] of ['layerName','cold','hot'].entries())show(key,layers[mode][i])
    refresh()
  }
  $('ancestry').onclick=ancestry;
  $('settings').onclick=()=>settings();$('criteria').onclick=criteria
  $('chapters').onclick=live?setGoal:chapters
  $('compare').onclick=compare;$('explain').onclick=help;$('close').onclick=()=>$('modal').close()
  for(const [i,id] of ['west','east'].entries()){
    $(id).onclick=e=>{
      const rect=$(id).getBoundingClientRect(),x=(e.clientX-rect.left)*6000/rect.width,y=(e.clientY-rect.top)*6000/rect.height
      const p=at().pools[i]
      let d=170,selected
      for(const row of p.a.concat(p.e)){
        const radius=Math.hypot(row[1]-x,row[2]-y)
        if(radius<d){d=radius;selected=row[0]}
      }
      if(selected){stop();selectAnimal(selected)}
      else notify('Bir canlıya veya yumurtaya tıkla.')
    }
  }
  document.addEventListener('keydown',e=>{
    if(!sim||$('modal').open||['INPUT','SELECT','BUTTON'].includes(e.target.tagName))return
    if(e.code==='Space'){e.preventDefault();$('play').click()}
    if(!live&&e.key==='ArrowLeft'){stop();seekIndex(current-1)}
    if(e.key==='ArrowRight')$('next').click()
  })
  window.addEventListener('resize',()=>refresh())
}
async function init(){
  stop();speedButtons();controls()
  if(live){
    for(const [key,label] of Object.entries({channel:'Dar geçit · uyuma göre',channel_any:'Dar geçit · rastgele',full_any:'Farklı çevreler · rastgele'})){
      $('arm').add(new Option(label,key))
    }
    await command('state')
    $('arms').querySelector('span').textContent='Temas öncesinden başlat'
    $('reset').title='Deneyi yeniden başlat'
  }else if(DATA.maps){
    await loadMap('atoll',0)
  }else{
    head=await inflate(DATA.before)
    if(channelReplay){
      $('arm').replaceChildren(...Object.entries(names).map(([k,label])=>new Option(label,k)))
      document.title='Dar geçit · Boğaz'
    }
    await armAt(channelReplay?'channel':'linked',Math.max(0,head.contact-1))
  }
  $('loading').hidden=true
  requestAnimationFrame(updateTime)
}
queueMicrotask(initApp)
function initApp(){init().catch(err=>{show('loading','Kayıt açılamadı. Güncel bir tarayıcıyla yeniden dene.');console.error(err)})}

function originCounts(all){
  const counts=[0,0,0]
  for(const a of all){
    let k=roots[a[0]]
    counts[k===1?0:k===3?1:2]++
  }
  return counts
}
function ancestry(){
  const f=at(),animals=f.pools.flatMap(p=>p.a),eggs=f.pools.flatMap(p=>p.e)
  const g=originCounts(animals),e=originCounts(eggs)
  const mixed=Object.keys(roots).filter(k=>roots[k]===3&&sim.meta[k].hatch<=f.t+16)
  const crossed=mixed.filter(k=>{
    const [p,q]=sim.meta[k].parents
    return roots[p]!==3&&roots[q]!==3
  })
  const lostWest=!g[0]&&!g[1]&&!e[0]&&!e[1],lostEast=!g[1]&&!g[2]&&!e[1]&&!e[2]
  const msg=lostWest&&lostEast?'Hiçbir soy kalmadı.':lostWest?'Batı kurucularının soyu kalmadı.':lostEast?'Doğu kurucularının soyu kalmadı.':'İki kurucu grubunun da soyundan gelen canlı veya yumurta var.'
  dialog('Kurucu soyları',`<p><b>${msg}</b></p>
    <table><thead><tr><th>Soy ağacı</th><th>Canlı</th><th>Yumurta</th></tr></thead>
    ${['Yalnız batı','İki köken de var','Yalnız doğu'].map((name,i)=>`<tr><td style="color:${['#62e3ce','#fae9b0','#ffc07c'][i]}">${name}</td><td>${g[i]}</td><td>${e[i]}</td></tr>`).join('')}</table>
    <p>Yalnızca batı ve yalnızca doğu kökenli ebeveynlerin birlikte oluşturduğu yumurta sayısı <b>${n(crossed.length)}</b>. İki soyu da taşıyan toplam yumurta sayısı, yavruların sonraki nesilleriyle birlikte <b>${n(mixed.length)}</b>.</p>
    <p>Bu sayım iki ebeveynin bütün atalarını izler. Bir canlının soyunda iki kurucu grubun da görülmesi, ikisinden de aynı miktarda özellik aldığı anlamına gelmez. Uyum değerinin 0,5 sınırını aşması soy bilgisini değiştirmez.</p>
    <div class="flex"><button id="toLayer">Soy rengini göster</button>
    ${crossed.length?'<button id="toCross">İlk ortak yumurtayı incele</button>':''}</div>`)
  $('toLayer').onclick=()=>{$('modal').close();mode=0;$('layers').click()}
  if($('toCross'))$('toCross').onclick=()=>{$('modal').close();selectAnimal(crossed[0])}
}
function chapters(){
  const events=[]
  const firstEgg=Object.values(sim.meta).find(a=>a.parents.length)
  const first=sim.history.find(m=>m.state==='split')
  const drop=first&&sim.history.find(m=>m.step>first.step&&m.state!=='split')
  const firstPair=Object.keys(roots).find(k=>roots[k]===3)
  function add(t,label,id=null){if(t!=null)events.push({t,label,id})}
  add(0,sim.atlas?'116 kurucu':'İki koyda aynı başlangıç')
  if(firstEgg){
    const eggID=Object.keys(sim.meta).find(id=>sim.meta[id]===firstEgg)
    add(firstEgg.hatch-16,'İlk yumurta · ebeveynler',eggID)
    add(firstEgg.hatch,'İlk yavru',eggID)
  }
  add(sim.history.find(m=>m.state==='candidate')?.step,'İlk iki aday grup')
  if(!sim.atlas){
    add(sim.contact-1,'Son ayrı an')
    add(sim.contact,'İlk karışma')
  }else{
    if(sim.record==='recovery'){
      add(1900,'Toparlanma öncesi · 20 canlı')
      add(4000,'Nüfus 304 canlıya ulaştı')
    }
    for(const t of [2980,5880])if(t<sim.frames.at(-1).t)add(t,'Yakın izleme · '+n(t)+'. adım')
  }
  if(firstPair)add(sim.meta[firstPair].hatch-16,'İlk ortak soy',firstPair)
  add(first?.step,'İlk türleşme doğrulaması')
  add(drop?.step,'Ölçütlerin ilk kaybı')
  add(sim.frames.at(-1).t,'Son durum')
  events.sort((a,b)=>a.t-b.t)
  dialog('Deneydeki olaylar',`<p>Seçili koşul · <b>${sim.atlas?sim.atlas.name+' · Tohum '+sim.config.seed:names[arm]}</b>. Kayıt, olay anını veya hemen sonraki ilk kareyi açar.</p>
    <div class="chapterList">${events.map((e,i)=>`<button data-idx="${i}"><span>${e.label}</span><b>${n(e.t)} ↗</b></button>`).join('')}</div>`)
  $('content').querySelectorAll('[data-idx]').forEach(el=>el.onclick=()=>{
    const e=events[Number(el.dataset.idx)]
    $('modal').close()
    tab=e.id?'family':sim.atlas?'bio':'stats'
    chosen=e.id?Number(e.id):null
    seekIndex(sim.frames.findIndex(f=>f.t>=e.t))
  })
}
const genomeFields=[
 ['speed','Yetişkin hızı',.049,3.001],['genes.size','Beden ölçüsü',.65,1.55],
 ['genes.meat','Et eğilimi',0,1],['genes.storage','Depo kapasitesi',8,110],
 ['genes.social','Sürü eğilimi',0,1],['traits.mutation_rate','Mutasyon olasılığı',.01,.5],
 ['traits.max_age','Ömür sınırı',1,1000000],['traits.sight','Görüş mesafesi',.5,25],
 ['traits.fov','Görüş açısı',5,360],['traits.memory','Hafıza',0,.95],
 ['traits.cruise','Seyir',0,.9],['traits.steering','Dönüş',0,3]]
async function genomeRequest(params={}){
  const res=await fetch('/lab',{method:'POST',headers:{'Content-Type':'application/json','X-Reef':KEY},
     body:JSON.stringify({op:'genome',...params})})
  if(!res.ok)throw Error('Genom okunamadı.')
  return res.json()
}
function buildGenomeFields(profile){
  const el=$('geneFields')
  el.innerHTML=`<p>Kaynak #${profile.source_id} · ${profile.traits.rays} ışın · ${profile.brain.edges.length} bağlantı</p><div class="form"></div>`
  const form=el.querySelector('.form')
  for(const [i,[key,title,min,max]] of genomeFields.entries()){
    const val=key.split('.').reduce((x,k)=>x[k],profile)
    form.insertAdjacentHTML('beforeend',`<label>${title}<input type="number" required id="g-${i}" min="${min}" max="${max}" step="any" value="${val}"></label>`)
  }
  if(sim.atlas)strategyFields(form,profile)
  for(const [k,title] of [['eco','Uyum'],['signal','Bağımsız sinyal']]){
    const line=document.createElement('div')
    line.className='locusRow'
    for(const [i,v] of profile.reef[k].entries()){
      line.insertAdjacentHTML('beforeend',`<input type="number" required aria-label="${title} ${i+1}" id="g-${k}-${i}" min="0" max="1" step="any" value="${v}">`)
    }
    const label=document.createElement('p')
    label.textContent=title+' · Altı kalıtsal bileşen'
    el.append(label,line)
  }
}
function updateGenome(profile){
  for(const [i,[path]] of genomeFields.entries()){
    const keys=path.split('.'),k=keys.pop()
    const owner=keys.reduce((x,key)=>x[key],profile)
    owner[k]=Number($('g-'+i).value)
  }
  if(sim.atlas&&$('g-jaw')){
    profile.reef.strategy=Object.fromEntries(Object.keys(strategyNames).map(k=>[k,Number($('g-'+k).value)]))
  }
  for(const k of ['eco','signal'])profile.reef[k]=profile.reef[k].map((_,i)=>Number($('g-'+k+'-'+i).value))
}
async function saveGenome(id){
  stop()
  try{
    const data=await genomeRequest({id})
    const a=document.createElement('a')
    a.href=URL.createObjectURL(new Blob([JSON.stringify(data)],{type:'application/json'}))
    a.download=`Bogaz-${sim.config.seed}-${id}.json`
    a.click()
    setTimeout(()=>URL.revokeObjectURL(a.href),2000)
  }catch{notify('Yalnızca yaşayan canlıların ve yumurtaların genomu indirilebilir.')}
}
function setGoal(){
  dialog('Hedefe kadar ilerle',`<p>Deney, seçtiğin olayda veya belirlediğin adım sınırında durur. İstediğin zaman duraklatabilirsin.</p>
    <label>En fazla <input type="number" value="10000" min="1" max="100000" step="1" id="budget" required> adım</label>
    <div class="chapterList">
    <button data-go="egg">Bir sonraki yumurta <b>↗</b></button>
    <button data-go="generation">Nesil rekoru yükselince <b>↗</b></button>
    <button data-go="contact" ${sim.atlas?"hidden":""} ${at().t>=sim.contact?'disabled':''}>Planlanan ilk temas <b>↗</b></button>
    <button data-go="split" ${latest().state==='split'?'disabled':''}>Türleşme doğrulanınca <b>↗</b></button>
    <button data-go="">Tüm adımları hesapla <b>↗</b></button>
    </div>`)
  document.querySelectorAll('[data-go]').forEach(b=>b.onclick=()=>{
    if(!$('budget').reportValidity())return
    goal={code:b.dataset.go||null,end:at().t+Number($('budget').value)}
    $('modal').close();start()
  })
}
