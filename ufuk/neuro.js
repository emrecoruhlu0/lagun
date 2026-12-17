'use strict'
const kinds=['Ok yüzgeçli','Vatoz','Şerit','Balon'],shades=['#4ce7ef','#c3a6ff','#ffc574','#f98cae']
const paths=[
 'M3 4L13 10L24 7L22 2L33 7L46 12L33 17L13 14L3 20L6 12Z',
 'M1 12L15 10L25 2Q34 -1 45 12Q34 25 25 22L15 14Z',
 'M1 18Q10 5 20 11T36 9Q40 2 46 8Q43 16 35 17T17 14Q11 11 1 18Z',
 'M4 5L16 10Q21 -2 35 3Q50 12 35 21Q21 26 16 14L4 19Z']
const strategy=['Yüksek hız ve plankton verimi · yüksek enerji gideri','Taban yosununda verimli · düşük hız','Tabana yakın yüzerken daha az enerji tüketir','Düşük hız ve düşük enerji gideri']
function cards(m){
  const el=$('forms')
  if(!el.children.length)kinds.forEach((kind,j)=>{
    const btn=document.createElement('button')
    btn.style.setProperty('--shape',shades[j])
    btn.title=strategy[j]
    btn.innerHTML=`<svg viewBox="0 0 48 24" fill="${shades[j]}"><path d="${paths[j]}"/></svg><span>${kind}</span><b></b>`
    btn.onclick=()=>{
      pause()
      const animals=current().a.filter(a=>data.meta[a[0]][12]===j)
      if(!animals.length)return
      function score(a){
        const depth=a[3]/100
        const room=data.bed[Math.floor(a[2]/100)%180][Math.floor(a[1]/100)%300]/100-depth
        const input=current().inputs?.[a[0]],g=data.networks[a[0]]
        const v=input?readDecision(g,input,a[0],current().individual?.[a[0]]||data.rounds||3).at(-1):null
        const activity=v?Math.abs(v[g[0]])+Math.abs(v[g[0]+1]):0
        let clear=8
        for(const b of current().a)if(b!==a){
          clear=Math.min(clear,Math.hypot(a[1]-b[1],a[2]-b[2],a[3]-b[3])/100)
        }
        return Math.min(6,room)*12+a[6]-Math.abs(a[5])*.75+Math.min(50,a[8])+8*clear+activity*65
      }
      const at=animals.findIndex(a=>a[0]===ocean.id)
      const a=at===-1?animals.map(a=>[a,score(a)]).sort((a,b)=>b[1]-a[1])[0][0]:animals[(at+1)%animals.length]
      pick(a[0],true)
      ocean.radius=10.8;ocean.el=j===1?.82:.32;ocean.az=-a[4]/100+.5
      ocean.draw(current())
      document.querySelector('aside').scrollTop=0
      note(kind+' · '+strategy[j])
    }
    el.append(btn)
  })
  Array.from(el.children).forEach((btn,j)=>{
    btn.lastElementChild.textContent=m.forms[j]
    btn.disabled=!m.forms[j]
  })
}
const acts=['Dönüş','İtki','Atılım','Feromon','Ses']
let motion=null,netId,netSource,netList,cycle=3,unit=null,points=[],activeNet
const posColor='#56e9c6',negColor='#ff977e'
function readDecision(g,x,id,rounds){
  const pulse=current().pulse?.[id]
  if(!pulse)return propagate(g,x,rounds,current().traces?.[id],data.traceGain)
  const size=Math.max(...g[2])+1
  return pulse.ticks.map(([ids,out])=>{
    const v=new Float64Array(size)
    v.set(x)
    v.set(out,g[0])
    for(const k of ids)v[k]=1
    return v
  })
}
function spikeReadout(model){
  const panel=$('spikePanel'),pulse=model.pulse
  panel.hidden=!pulse
  for(const b of document.querySelectorAll('[data-pass]'))b.hidden=!!pulse
  if(!pulse)return
  const ticks=pulse.ticks.slice(1),counts=ticks.map(t=>t[0].length)
  const high=Math.max(1,...counts)
  panel.innerHTML='<div class="micro">TUR BAŞINA ATEŞLEME</div><div class="spikeBars"></div>'
  counts.forEach((v,j)=>{
    const b=document.createElement('button')
    b.title=(j+1)+'. tur · '+v+' ateşleme'
    b.setAttribute('aria-label',b.title)
    b.innerHTML='<i style="height:'+Math.max(2,32*v/high)+'px"></i>'+(j+1)
    b.onclick=()=>{cycle=j+1;renderBrain()}
    panel.querySelector('.spikeBars').append(b)
  })
  panel.insertAdjacentHTML('beforeend','<p>'+counts.reduce((a,b)=>a+b,0)+' ateşleme · '+dec(pulse.cost,5)+' enerji<br>'+
    pulse.delta.length+' öğrenilmiş ağırlık'+(data.brainMode==='reward'||pulse.stage>=6?'<br>Karar sonrası ödül '+dec(pulse.reward,3):'')+'</p>')
}
function circuitDetails(pulse,original,idx){
  const info=original[5],j=idx
  if(!info)return
  const area=['','Duyu','İlişkilendirme','Motor'][info.area[j]]
  const type=info.stage<2?'':info.sign[j]>0?'Uyarıcı':'Baskılayıcı'
  const lag=info.stage>=4?info.delay[j]+' tur gecikme':''
  const label=[area,type,lag].filter(Boolean).join(' · ')
  if(label)$('unit').insertAdjacentHTML('afterbegin','<p class="spikeTrain">'+label+'</p>')
}
function spikeUnit(pulse,original,unit){
  const [ni,no,nodes,edges,traits]=original
  const cells=nodes.filter(k=>k>=ni+no)
  const idx=cells.indexOf(unit)
  const count=pulse.ticks[cycle][0].length
  put('routeCount',cycle+'. tur · '+count+' ateşleme')
  for(const [i,b] of [...$('spikePanel').querySelectorAll('button')].entries())
    b.setAttribute('aria-pressed',String(cycle===i+1))
  const box=$('unit')
  if(pulse.stage){
    const read=$('spikePanel')
    let tag=read.querySelector('.circuitNote')
    if(!tag){tag=document.createElement('p');tag.className='circuitNote';read.append(tag)}
    const raw=pulse.raw[cycle-1],value=pulse.ticks[cycle][1]
    const fields=['Dönüş · ham '+dec(raw[0],3)+' → birikimli '+dec(value[0],3)]
    if(pulse.stage>=5)fields.push('Budanmış bağ '+pulse.cut.length)
    if(pulse.stage>=6)fields.push('Ödül izi '+dec(pulse.tone[0],3)+' · Sıkıntı '+dec(pulse.tone[1],3))
    if(pulse.stage>=7)fields.push('Kalıcı iz taşıyan bağ '+pulse.slow)
    tag.innerHTML=fields.join('<br>')
  }
  if(unit===null){
    box.innerHTML='<h3>Ara nöron seç</h3><p>Sarı halkalar bu turda ateşleyen hücreleri gösterir. Sütunlara basarak gerçek sinyalleri tur tur izle.</p>'
    return
  }
  if(idx!==-1){
    const [leak,threshold,gain,decay,eta,price]=traits[idx]
    const pattern=pulse.ticks.slice(1).map(([ids])=>ids.includes(unit)?'●':'·').join(' ')
    box.innerHTML='<h3>Ara #'+unit+' · '+(pulse.ticks[cycle][0].includes(unit)?'Ateşledi':'Sessiz')+'</h3>'+
      '<p class="spikeTrain">'+pattern+'</p><p>Karar sonu zar değeri '+dec(pulse.voltage[idx],3)+
      '<br>Sonraki eşik '+dec(threshold+.2*pulse.adapt[idx],3)+' · Taban '+dec(threshold,3)+
      '<br>Zar tutma '+dec(leak,3)+' · Duyarlılık '+dec(gain,3)+
      '<br>Uyum izi '+dec(decay,3)+' · Öğrenme '+dec(eta,4)+
      '<br>Atım başına enerji '+dec(price,6)+'</p>'
  }
  if(idx!==-1)circuitDetails(pulse,original,idx)
  const changed=pulse.delta.filter(([j])=>edges[j][0]===unit||edges[j][1]===unit)
  if(changed.length){
    const [j,d]=changed.sort((a,b)=>Math.abs(b[1])-Math.abs(a[1]))[0]
    const [a,b,w]=edges[j]
    box.insertAdjacentHTML('beforeend','<p>#'+a+' → #'+b+' · Başlangıç '+dec(w,5)+'<br>Öğrenilen '+dec(d,6)+' · Toplam '+dec(w+d,5)+'</p>')
  }
}
function propagate([ni,no,nodes,edges],input,rounds=3,trace=null,gain=0){
  const n=Math.max(...nodes)+1,series=[new Float64Array(n)]
  if(input)series[0].set(input)
  for(let r=0;r<rounds;r++){
    const cur=series.at(-1),next=new Float64Array(n)
    for(const [a,b,w] of edges)next[b]+=cur[a]*w
    if(trace)for(let j=0;j<trace.length;j++)next[ni+no+j]+=gain*trace[j]
    for(const k of nodes)next[k]=k<ni?cur[k]:Math.tanh(next[k])
    series.push(next)
  }
  return series
}
// A nonzero path is necessary for influence, but its signals can still cancel.
function decisionRoutes([ni,no,nodes,edges],rounds=3,trace=null){
  const valid=edges.filter(([a,b,w])=>b>=ni&&w!==0)
  const first=new Map(nodes.filter(i=>i<ni).map(i=>[i,0]))
  if(trace)trace.forEach((v,j)=>{if(v!==0)first.set(ni+no+j,1)})
  const last=new Map(nodes.filter(i=>i>=ni&&i<ni+no).map(i=>[i,0]))
  for(let d=1;d<rounds;d++)for(const [a,b] of valid){
    if(first.get(a)===d-1&&!first.has(b))first.set(b,d)
    if(last.get(b)===d-1&&!last.has(a))last.set(a,d)
  }
  return new Set(nodes.filter(i=>i>=ni+no&&first.get(i)+last.get(i)<=rounds))
}
async function openMind(){
  if(busy||!data)return
  pause()
  if(!token&&arm!=='V'&&current()!==last()){
    if(ocean.id&&!last().a.some(a=>a[0]===ocean.id)){
      note('Bu bireyin ağı arşivlenmedi. Bu kolda 66.000. adımdaki canlıların ağları var.')
      return
    }
    show(data.frames.length-1)
  }
  if(!current().a.length)return note('Bu karede canlı yok.')
  const key=arm
  if(token||arm==='V')netSource={networks:data.networks,inputs:current().inputs||{}}
  else{
    controls(true)
    try{netSource=await decode(arm+'-brain')}finally{controls(false)}
  }
  if(arm!==key)return
  netList=current().a.map(a=>a[0]).filter(id=>netSource.networks[id])
  if(!netList.length)return note('Bu karede sinir ağı kaydı yok.')
  const nearby=ocean.visible.filter(a=>netSource.inputs[a.id]).sort((a,b)=>a.pos.distanceToSquared(ocean.focus)-b.pos.distanceToSquared(ocean.focus))
  const near=nearby.slice(0,24).find(a=>{
    const g=netSource.networks[a.id],v=readDecision(g,netSource.inputs[a.id],a.id,current().individual?.[a.id]||data.rounds||3).at(-1)
    return Math.abs(v[g[0]])+Math.abs(v[g[0]+1])>.45
  })||nearby[0]
  netId=netList.includes(ocean.id)?ocean.id:(near?.id||netList[0])
  $('record').hidden=token||arm!=='V'
  $('mind').showModal()
  setBrain(netId)
}
function setBrain(id,keep=false){
  netId=id
  if(!keep){stopDecisions();unit=null;cycle=current().individual?.[id]||data.rounds||3}
  const g=netSource.networks[id],input=netSource.inputs[id]
  const [ni,no,nodes,edges]=g,meta=data.meta[id]
  const trace=input?current().traces?.[id]:null
  const pulse=current().pulse?.[id],series=readDecision(g,input,id,12)
  const effective=g.slice()
  if(pulse){
    effective[3]=edges.map(e=>e.slice())
    for(const [j,d] of pulse.delta)effective[3][j][2]+=d
    if(pulse.cut?.length){
      const cut=new Set(pulse.cut)
      effective[3]=effective[3].filter((_,j)=>!cut.has(j))
    }
    cycle=Math.min(cycle,series.length-1)
  }
  activeNet={g:effective,original:g,pulse,series,hasInput:!!input,trace,actual:series,empty:trace?propagate(g,input,12):null}
  spikeReadout(activeNet)
  put('who',(arm==='V'?kinds[meta[12]]:'Canlı')+' #'+id+' · Sinir ağı')
  $('neuralStats').innerHTML=`<span><b>${nodes.length}</b> nöron</span><span><b>${edges.length}</b> bağlantı</span><span>${ni} giriş</span><span>${nodes.length-ni-no} ara nöron</span><span>${no} çıkış</span>`
  const mark=document.createElement('span')
  mark.id='routeCount'
  mark.style.color='#ffda88'
  mark.title='Sarı halka, duyu veya hafıza izinden çıkışa seçilen tur sayısı içinde ulaşan yolları gösterir. Gerçek etki girdilere ve ağırlıklara bağlıdır.'
  if(pulse)mark.title='Ateşlemeler ağın gerçek iletim turlarından kaydedildi.'
  $('neuralStats').append(mark)
  if(trace){
    const btn=document.createElement('button')
    btn.id='muteTrace';btn.onclick=()=>{
      activeNet.series=activeNet.series===activeNet.actual?activeNet.empty:activeNet.actual
      renderBrain()
    }
    $('neuralStats').append(btn)
  }
  $('edgeKey').innerHTML=dot(posColor,'Pozitif ağırlık')+dot(negColor,'Negatif ağırlık')
  renderBrain()
}
function renderBrain(){
  if(!$('mind').open||!activeNet)return
  const {g,series,hasInput}=activeNet
  const [ni,no,nodes,edges]=g,v=series[cycle],before=series[cycle-1]
  const muted=series!==activeNet.actual
  const pulse=activeNet.pulse
  activeNet.routes=pulse?new Set(pulse.ticks[cycle][0]):decisionRoutes(g,cycle,muted?null:activeNet.trace)
  const actual=current().individual?.[netId]||data.rounds||3
  if(activeNet.trace){
    const delta=Math.max(...acts.map((_,j)=>Math.abs(activeNet.actual[cycle][ni+j]-activeNet.empty[cycle][ni+j])))
    put('muteTrace',(muted?'İzi geri getir':'İzi yok say')+' · En büyük fark '+dec(delta,4))
    $('muteTrace').setAttribute('aria-pressed',String(muted))
  }
  put('routeCount',cycle+' tur · '+activeNet.routes.size+' ara nöron çıkışa ulaşabilir')
  document.querySelector('.cycles span').textContent=pulse?'İletim kaydı':cycle===actual&&!muted?'Karar':'Önizleme'
  put('stamp',arm+' KOLU   /   '+fmt(data.meta[netId][0])+'. NESİL   /   '+(hasInput?fmt(current().m.t+(!token&&arm!=='V'?1:0))+'. ADIM':'YALNIZCA YAPI')+'   /   '+(muted?'İZSİZ ÖNİZLEME · '+cycle+' TUR':actual===cycle?'DENEY · '+actual+' TUR':'ÖNİZLEME · DENEY '+actual+' TUR'))
  const names=[...Array.from({length:ni-4},(_,j)=>'Görüş '+(j+1)),'Hız','Enerji','Koku','Ses',...acts]
  const title=k=>names[k]||'Ara #'+k
  const canvas=$('wiring'),width=canvas.clientWidth,height=canvas.clientHeight
  const factor=Math.min(2,devicePixelRatio||1)
  canvas.width=width*factor;canvas.height=height*factor
  const ctx=canvas.getContext('2d')
  ctx.scale(factor,factor)
  const H=height-85,L=width<520?64:94,R=width-L
  points=[]
  const label=(s,x,y,align='left',col='#92adbd',size=11)=>{
    ctx.font='500 '+size+'px Segoe UI, sans-serif';ctx.fillStyle=col
    ctx.textAlign=align;ctx.textBaseline='middle';ctx.fillText(s,x,y)
  }
  label('GİRİŞ',L,22,'center')
  label('ARA NÖRONLAR',width/2,22,'center')
  label('ÇIKIŞ',R,22,'center')
  function place(k,x,y,r){points[k]={k,x,y,r}}
  const spread=(i,n)=>50+H*(i+.5)/n
  for(let j=0;j<ni;j++)place(j,L,spread(j,ni),6.7)
  for(let j=0;j<no;j++)place(ni+j,R,spread(j,no),8)
  const hidden=nodes.filter(k=>k>=ni+no)
  // Arrange by distance from sensory inputs. Include all recurrent and isolated nodes.
  const depth=Object.fromEntries(nodes.map(k=>[k,k<ni?0:100]))
  for(let r=0;r<6;r++)for(const [a,b] of edges)depth[b]=Math.min(depth[b],1+depth[a])
  hidden.sort((a,b)=>depth[a]-depth[b]||a-b)
  const cols=Math.min(13,Math.max(6,Math.round(Math.sqrt(hidden.length*(R-L)/H))))
  let p=0
  for(let col=0;col<cols;col++){
    const n=Math.ceil((hidden.length-p)/(cols-col))
    for(let j=0;j<n;j++)place(hidden[p++],L+(col+1)*(R-L)/(cols+1),spread(j,n)+(col%2?4:-4),Math.min(5.6,(R-L)/(cols+1)*.31))
  }
  const selected=unit===null?null:new Set([unit])
  for(const [a,b] of edges)if(unit!==null&&(a===unit||b===unit)){selected.add(a);selected.add(b)}
  const bright=(a,b)=>unit===null||a===unit||b===unit
  const arriving=pulse?.arrivals?.length?new Set(pulse.arrivals[cycle-1]):null
  for(const [a,b,w] of edges){
    const from=points[a],to=points[b]
    if(!from||!to)continue
    const source=arriving&&a>=ni+no?Number(arriving.has(a)):before[a]
    const strength=Math.min(1,Math.abs(w*(hasInput?source:.4)))
    const hot=bright(a,b)
    ctx.globalAlpha=hot?(unit===null?.108+.58*strength:.78):.025
    ctx.strokeStyle=w>=0?posColor:negColor
    ctx.lineWidth=hot?.65+1.55*strength:.55
    const {x,y}=from,dx=to.x-x,dy=to.y-y
    ctx.beginPath();ctx.moveTo(x,y)
    if(a===b)ctx.arc(x,y-7,8,0,full)
    else ctx.bezierCurveTo(x+.5*dx+(dx?0:18),y,x+.48*dx+(dx?0:18),to.y,to.x,to.y)
    ctx.stroke()
    if(hot&&unit!==null&&a!==b){
      const dir=Math.atan2(dy,dx||.0001)
      const u=x+.48*dx+(dx?0:13),o=y+.5*dy
      ctx.beginPath();ctx.moveTo(u+3*Math.cos(dir),o+3*Math.sin(dir))
      for(let z of [2.55,-2.55])ctx.lineTo(u+5*Math.cos(dir+z),o+5*Math.sin(dir+z))
      ctx.fillStyle=ctx.strokeStyle;ctx.fill()
    }
  }
  ctx.globalAlpha=1
  for(const node of points){
    if(!node)continue
    let {k,x,y,r}=node
    const mag=Math.min(1,Math.abs(v[k])),color=v[k]<0?negColor:posColor
    ctx.globalAlpha=!selected||selected.has(k)?1:.32
    if(mag>.58){
      ctx.beginPath();ctx.arc(x,y,r+3,0,full);ctx.fillStyle=color+'25';ctx.fill()
    }
    ctx.beginPath();ctx.arc(x,y,r,0,full)
    ctx.fillStyle='#103143';ctx.fill()
    ctx.strokeStyle=k===unit?'#ffffff':mag>.06?color:'#547383'
    ctx.lineWidth=k===unit?2.6:1;ctx.stroke()
    if(mag>.02){
      ctx.beginPath();ctx.arc(x,y,(r-1)*Math.sqrt(mag),0,full)
      ctx.fillStyle=color;ctx.fill()
    }
    if(activeNet.routes.has(k)){
      ctx.beginPath();ctx.arc(x,y,r+2.4,0,full);ctx.strokeStyle='#ffda88';ctx.lineWidth=1.3;ctx.stroke()
    }
    if(k<ni)label(title(k),x-13,y,'right','#c6dde8',width<520?10:12)
    else if(k<ni+no)label(title(k),x+14,y,'left','#e7f0f4',width<520?10:12)
  }
  ctx.globalAlpha=1
  $('outputs').innerHTML=acts.map((a,j)=>{
    const value=v[ni+j]
    return `<button data-sel="${ni+j}"><span>${a}</span><b>${hasInput?dec(value,3):'—'}</b>
      <i><em style="background:${value>=0?posColor:negColor};left:${50+50*Math.min(0,value)}%;width:${50*Math.abs(value)}%"></em></i></button>`
  }).join('')
  for(let b of $('outputs').children)b.onclick=()=>{unit=Number(b.dataset.sel);renderBrain()}
  $('unit').innerHTML='<h3>Bir nöron seç</h3><p>Sarı halkalar, seçilen tur sayısında duyudan veya hafıza izinden çıkışa ulaşabilecek ara nöronları gösterir. Ağırlıkları görmek için bir düğüme dokun.</p><p>'+(hasInput?'Dolu alan etkinliğin büyüklüğünü gösterir. Yeşil pozitif, turuncu negatif değerleri belirtir.':'Bu canlı için henüz bir karar kaydı yok. Bir sonraki adımda tekrar bak.')+'</p>'
  if(unit!==null){
    const incoming=edges.filter(e=>e[1]===unit),outgoing=edges.filter(e=>e[0]===unit)
    const list=(incoming.length?incoming:outgoing).slice().sort((a,b)=>Math.abs(b[2])-Math.abs(a[2]))
    $('unit').innerHTML=`<h3>${title(unit)} · ${hasInput?dec(v[unit],4):'—'}</h3><p>${incoming.length} gelen · ${outgoing.length} giden</p>`+
      list.slice(0,4).map(([a,b,w])=>lineItem((a===unit?'→ '+title(b):title(a)+' →'),dec(w,3))).join('')
  }
  if(pulse)spikeUnit(pulse,activeNet.original,unit)
  if(!pulse&&unit!==null&&unit>=ni+no){
    const detail=document.createElement('p')
    detail.textContent=activeNet.routes.has(unit)?'Bu ara nöron seçilen tur sayısında kararı etkileyebilir.':'Bu ara nöron seçilen tur sayısında çıkışa sinyal iletemiyor.'
    $('unit').append(detail)
  }
  if(pulse){
    put('stamp',arm+' KOLU · '+fmt(current().m.t)+'. ADIM · '+cycle+' / '+actual+' TUR · KAYIT')
  }
  for(let b of document.querySelectorAll('[data-pass]'))b.classList.toggle('chosen',Number(b.dataset.pass)===cycle)
}
function stopDecisions(){
  clearInterval(motion);motion=null;put('record','Kararları oynat')
}
function playDecisions(){
  if(motion)return stopDecisions()
  const indices=data.frames.map((f,k)=>f.inputs?.[netId]?k:-1).filter(k=>k>=0)
  if(indices.length<2){put('record','Tek karar var');return}
  let n=indices.indexOf(i)
  if(n===indices.length-1)n=-1
  put('record','Durdur')
  motion=setInterval(()=>{
    if(!$('mind').open||++n>=indices.length)return stopDecisions()
    show(indices[n])
    netSource.inputs=current().inputs
    netList=current().a.map(a=>a[0]).filter(id=>netSource.networks[id])
    setBrain(netId,true)
  },175)
}
function mindControls(){
  $('record').onclick=playDecisions
  $('mind').onclose=stopDecisions
  $('brain').onclick=openMind
  $('closeMind').onclick=()=>$('mind').close()
  $('previous').onclick=()=>setBrain(netList[(netList.indexOf(netId)+netList.length-1)%netList.length])
  $('another').onclick=()=>setBrain(netList[(netList.indexOf(netId)+1)%netList.length])
  $('returnTo').onclick=()=>{stopDecisions();$('mind').close();pick(netId,true);ocean.radius=11;ocean.el=.54;ocean.draw(current())}
  $('probeAll').onclick=()=>{unit=null;renderBrain()}
  for(let b of document.querySelectorAll('[data-pass]'))b.onclick=()=>{cycle=Number(b.dataset.pass);renderBrain()}
  $('wiring').onclick=e=>{
    let min=16
    unit=null
    for(const o of points)if(o){
      const d=Math.hypot(o.x-e.offsetX,o.y-e.offsetY)
      if(d<min){min=d;unit=o.k}
    }
    renderBrain()
  }
  window.addEventListener('resize',renderBrain)
}
