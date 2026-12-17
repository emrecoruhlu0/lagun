// One bathymetric field drives both the organisms and the painted seafloor.
const zoneColors=['#768dde','#56b8d7','#57ce99','#ff9881','#e2cb86','#ff9d4f']
const zoneInfo=[
  'Tabanın en derin kıvrımları. Burada yeni bitkiler seyrek filizlenir.',
  'Açık sudaki akıntılar canlıları derin çukurlarla kıyı kuşağı arasında taşır.',
  'Bitki tohumları en sık burada tutunur. Yosunlar akıntının etkisini azaltır.',
  'Mercan dalları arasında su daha yavaş akar. Canlılar resiflerin üzerinden yüzebilir.',
  'Deniz tabanının en yüksek bölümleri. Kumun üstünde bitki örtüsü seyrektir.',
  'Beş volkanik bacanın çevresindeki sıcak cepler en yüksek uyum değerini destekler.'
]
const mapInfo={
  atoll:'Ortadaki lagünü çevreleyen parçalı resif halkası.',
  delta:'Birbirinden ayrılan kanallar ve geniş kum sığlıkları.',
  ridge:'Çapraz uzanan denizaltı sırtları ve aralarındaki çukurlar.'
}
let chart, camera, focusZone=-1, dragStart, atlasBound=false
function mapOptions(key){
  const list={...sim.atlas.maps}
  if(!live&&DATA.maps.recovery)list.recovery='İnci Atolü · Toparlanma'
  return Object.entries(list).map(([k,v])=>`<option value="${k}" ${key===k?'selected':''}>${v}</option>`).join('')
}
function mapCell(x,y){
  const {w,h}=chart
  return Math.floor(((y%h)+h)%h)*w+Math.floor(((x%w)+w)%w)
}
function habitatAt(x,y){return chart.labels[chart.zone[mapCell(x,y)]]}
async function loadMap(key,t){
  if(working)return
  stop();working=true
  $('mapChoice').disabled=true
  try{
    sim=await inflate(DATA.maps[key])
    sim.record=key
    collectChildren(sim.meta)
    chosen=null;tab='bio'
    resetAtlas(sim)
    seekIndex(previousOrEqual(sim.frames,t,'t'))
  }finally{working=false;$('mapChoice').disabled=false}
}
function readChart(a){
  const unpack=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0))
  return {...a,zone:unpack(a.zone),relief:unpack(a.relief),flow:new Int8Array(unpack(a.flow).buffer)}
}
function resetAtlas(x){
  const a=x.atlas
  chart=readChart(a)
  chart.track=x.track||x.frames.filter(f=>f.t%20===0).map(f=>[f.t,f.pools[0].a])
  camera={x:a.w/2,y:a.h/2,z:1}
  focusZone=-1
  chart.base=paintShelf(x.config.map_seed)
  chart.points=landmarks()
  document.body.classList.add('ocean')
  document.title='Takımada · '+a.name
  document.querySelector('h1').textContent='Takımada'
  $('location').hidden=true
  $('bioTab').hidden=$('seascape').hidden=false
  $('mapChoice').hidden=live
  $('phase').hidden=!live
  $('settings').lastChild.textContent=live?'Deney':'Rehber'
  show('mapSize',a.w+' × '+a.h+' birim')
  show('compare','Üç haritayı karşılaştır ↗')
  show('hint','Soyu görmek için bir canlı seç')
  show('fit','1×')
  if(!atlasBound){
    if(window.innerWidth<720)$('namesOn').setAttribute('aria-pressed','false')
    bindOcean()
  }
}
function refreshAtlas(f){
  if(!live&&$('mapChoice').value!==sim.record)$('mapChoice').innerHTML=mapOptions(sim.record)
  show('phase',chart.name)
  show('seed','Harita tohumu '+n(sim.config.map_seed)+'  ·  Kurucu tohumu '+n(sim.config.seed)+'  ·  '+(sim.config.hunts?'Av açık':'Av kapalı'))
  $('cohort').hidden=sim.record!=='recovery'
  $('bioTab').classList.toggle('active',tab==='bio')
  $('bio').hidden=tab!=='bio'
}
function canvasOf(w,h){
  const el=document.createElement('canvas')
  el.width=w;el.height=h
  return el
}
function paintShelf(seed,source=chart){
  const {w,h,detail,relief,levels,zone}=source, W=w*detail,H=h*detail
  const src=canvasOf(W,H),ctx=src.getContext('2d'),pixels=ctx.createImageData(W,H)
  let state=(seed+31415)>>>0
  const rand=()=>((state=(Math.imul(state,1664525)+1013904223)>>>0)/4294967296)
  const stops=[0,...levels,255],tints=[[6,14,42],[13,42,76],[9,76,100],[15,119,111],[69,145,127],[201,179,114]]
  const table=Array.from({length:256},(_,z)=>{
    let j=0
    while(j<4&&z>stops[j+1])j++
    let f=(z-stops[j])/(stops[j+1]-stops[j])
    return tints[j].map((v,i)=>v+(tints[j+1][i]-v)*f)
  })
  for(let y=0;y<H;y++)for(let x=0;x<W;x++){
    const i=y*W+x,z=relief[i],a=relief[y*W+(x+W-1)%W],b=relief[((y+H-1)%H)*W+x]
    const light=clamp((z*2-a-b)*1.38,-30,34)+(rand()-.5)*6
    const edge=Math.floor(z/18)!==Math.floor(a/18)||Math.floor(z/18)!==Math.floor(b/18)
    const v=table[z]
    for(let j=0;j<3;j++)pixels.data[4*i+j]=v[j]+light+(edge?(j?10:6):0)
    pixels.data[4*i+3]=255
  }
  ctx.putImageData(pixels,0,0)
  const scale=16,el=canvasOf(w*scale,h*scale),g=el.getContext('2d')
  g.scale(scale,scale);g.imageSmoothingQuality='high';g.drawImage(src,0,0,w,h)
  g.lineCap='round'
  function wash(x,y,r,color){
    const grad=g.createRadialGradient(x,y,0,x,y,r)
    grad.addColorStop(0,color);grad.addColorStop(1,color.slice(0,7)+'00')
    disk(g,x,y,r,grad)
  }
  // Branching sea fans. Their tips grow in pairs with a shared orientation.
  function fan(x,y,angle,len,depth){
    let a=x+len*Math.sin(angle),b=y-len*Math.cos(angle)
    g.strokeStyle=['#ffd2a3cf','#f69a76d8','#cd5f58dc','#9e514bd9'][depth]
    g.lineWidth=.06+.049*depth;g.beginPath();g.moveTo(x,y)
    g.quadraticCurveTo((x+a)/2+.11,(b+y)/2,a,b);g.stroke()
    if(depth)for(let d of [-1,1])fan(a,b,angle+d*(.21+rand()*.64),len*(.57+rand()*.27),depth-1)
    else disk(g,a,b,.084,'#ffd3b2c5')
  }
  function stone(x,y,r){
    disk(g,x+.14,y+.16,r,'#05243288')
    disk(g,x,y,r,'#2d5054')
    disk(g,x-r*.18,y-r*.18,r*.81,'#558680')
    disk(g,x-r*.35,y-r*.42,r*.42,'#80ada095')
  }
  function leaf(x,y,a,l){
    g.save();g.translate(x,y);g.rotate(a)
    g.fillStyle=rand()>.45?'#5ccb83ae':'#168966ce'
    g.beginPath();g.moveTo(0,0);g.bezierCurveTo(-.6,-.5,.51,-l*.8,0,-l)
    g.bezierCurveTo(.98,-l*.68,-.12,-.32,0,0);g.fill();g.restore()
  }
  for(let i=0;i<27000;i++){
    let x=rand()*w,y=rand()*h,k=zone[Math.floor(y)*w+Math.floor(x)]
    disk(g,x,y,.025+rand()*.076,rand()<.4?'#defced41':'#03192346')
    if(k===4&&rand()<.11){
      g.lineWidth=.077;g.strokeStyle='#ffe4a759';g.beginPath();g.moveTo(x-.6,y)
      g.quadraticCurveTo(x,y-.25,x+.7,y-.15);g.stroke()
    }
  }
  for(let i=0;i<660;i++){
    const x=rand()*w,y=rand()*h,k=zone[Math.floor(y)*w+Math.floor(x)]
    if(k===2){
      wash(x,y,3,'#073e36a3')
      for(let j=0;j<4;j++){
        let a=x+rand()*2-1,b=y+rand()*1.7-.8
        for(let d=-2;d<3;d++)leaf(a,b,.39*d-.35+rand()*.34,.58+rand()*1.58)
      }
    }else if(k===3){
      wash(x,y,2.5,'#56223366')
      for(let f=0;f<6;f++)stone(x+rand()*2-1,y+rand()-.4,.2+rand()*.38)
      for(let j=-1;j<=1;j++)fan(x+.45*j,y,.82*j-.3+rand()*.6,.35+rand()*.6,3)
    }else if(k===1&&rand()<.21){
      for(let j=0;j<6;j++)stone(x+rand()*2-1,y+rand()-.35,.13+rand()*.38)
    }
  }
  for(const [x,y,r] of source.vents){
    wash(x,y,r*1.1,'#551d34f8')
    for(let i=0;i<48;i++){
      let t=rand()*full,d=rand()*r*.86
      stone(x+d*Math.cos(t),y+d*Math.sin(t),.2+rand()*.55)
    }
    wash(x,y,r,'#e5612599')
    for(let dx of [-1.2,1.1,0]){
      const a=x+dx,b=y+(dx?rand()*1.3-.2:-1.1),s=dx?.68:1
      g.fillStyle='#402432';g.beginPath();g.moveTo(a-s*1.2,b+1.8*s);g.lineTo(a-s*.77,b)
      g.lineTo(a+s*.77,b);g.lineTo(a+s*1.2,b+1.8*s);g.fill()
      wash(a,b,2.75*s,'#ff823ed4')
      for(let [d,col] of [[1,'#6a3533'],[.83,'#ffad4d'],[.55,'#ffdb8d'],[.34,'#742928']]){
        g.beginPath();g.ellipse(a,b,d*s,d*s*.62,0,0,full);g.fillStyle=col;g.fill()
      }
    }
  }
  return el
}
function landmarks(){
  const {w,h,zone}=chart, points=[]
  for(const k of [5,4,0,3,2,1]){
    let best=-1,point
    for(let y=7;y<h-7;y++)for(let x=12;x<w-12;x++){
      if(zone[y*w+x]!==k)continue
      let score=0
      for(let i=-4;i<=4;i++)for(let j=-4;j<=4;j++){
        if(zone[(y+j)*w+x+i]===k)score+=1
      }
      const dist=Math.min(...points.map(([a,b])=>Math.hypot((x-a)*.64,y-b)),32)
      score+=dist*1.5-(dist<14?200:0)
      if(score>best){best=score;point=[x+.5,y+.5,k]}
    }
    if(point)points.push(point)
  }
  return points
}
function enabled(id){return $(id).getAttribute('aria-pressed')==='true'}
function wrapDiff(x,w){return x-Math.round(x/w)*w}
function drawOcean(){
  const base=surface($('sea'))
  if(!base||!chart)return
  const [c,w,h]=base,{w:W,h:H,flow}=chart,f=at(),p=f.pools[0],z=camera.z,k=w*z/W
  const X=x=>w/2+(x-camera.x)*k,Y=y=>h/2+(y-camera.y)*k
  c.drawImage(chart.base,X(0),Y(0),w*z,h*z)
  const heat=enabled('heatOn')
  $('heatScale').hidden=!heat
  if(heat){
    const map=density(f.t)
    c.drawImage(map.buffer,X(0),Y(0),w*z,h*z)
  }
  if(focusZone>=0&&tab==='bio'){
    if(chart.maskZone!==focusZone){
      chart.maskZone=focusZone
      chart.mask=canvasOf(W,H)
      const g=chart.mask.getContext('2d')
      g.fillStyle='#030d1cc4'
      for(let i=0;i<W*H;i++)if(chart.zone[i]!==focusZone)g.fillRect(i%W,Math.floor(i/W),1,1)
    }
    c.drawImage(chart.mask,X(0),Y(0),w*z,h*z)
  }
  for(let [a,b] of chart.vents)for(let i=0;i<10;i++){
    const t=((f.t+i*7)%70)/70,dx=Math.sin(t*5+i*24)*(.54+t*.75)
    disk(c,X(a+dx),Y(b-1.27-t*4.8),(.09+.14*t)*k,'rgba(255,224,165,'+(.83-.69*t)+')')
  }
  if(enabled('driftOn')&&f.census.tide){
    const gap=z>2?4:7
    c.strokeStyle='#ceffffcf';c.lineWidth=1.22;c.lineCap='round'
    c.beginPath()
    for(let a=3;a<W;a+=gap)for(let b=3;b<H;b+=gap){
      let i=2*mapCell(a,b),dx=flow[i],dy=flow[i+1],l=Math.hypot(dx,dy)
      if(l<8)continue
      dx/=l;dy/=l
      const m=k*gap*.0039*l*f.census.tide,phase=((f.t+a+b)%40)/40
      const x=X(a)+dx*m*phase,y=Y(b)+dy*m*phase,r=Math.min(5,1+m*.26)
      c.moveTo(x-dx*m,y-dy*m);c.lineTo(x,y)
      c.lineTo(x-dx*r+dy*r*.65,y-dy*r-dx*r*.65)
      c.moveTo(x,y);c.lineTo(x-dx*r-dy*r*.65,y-dy*r+dx*r*.65)
    }
    c.stroke()
  }
  if(enabled('plantsOn')){
    for(const [a,b] of p.p){
      let x=X(a/10),y=Y(b/10)
      if(x<-k||y<-k||x>w+k||y>h+k)continue
      c.fillStyle='#92d75a';c.strokeStyle='#1a5125bc';c.lineWidth=.8
      c.beginPath();c.ellipse(x,y,k*.45,k*.23,(a+b)*.2,0,full);c.fill();c.stroke()
      disk(c,x+.16*k,y-.15*k,.14*k,'#e0ffa6')
    }
    for(const [a,b] of p.s)disk(c,X(a/10),Y(b/10),k*.34,'#f38782')
  }
  if(chosen&&tab==='family'&&followTrail)drawTrail(c,X,Y)
  if(enabled('lifeOn')){
    const relatives=sim.meta[chosen]?.parents||[], here=chosen?p.a.concat(p.e).find(a=>a[0]===chosen):null
    if(here&&relatives.length){
      c.save();c.setLineDash([5,4]);c.lineWidth=1.5;c.strokeStyle='#fff0bc'
      for(const a of p.a.filter(row=>relatives.includes(row[0]))){
        const dx=wrapDiff((a[1]-here[1])/100,W),dy=wrapDiff((a[2]-here[2])/100,H)
        for(const [x,y] of [[here[1]/100,here[2]/100],[a[1]/100-dx,a[2]/100-dy]]){
          c.beginPath();c.moveTo(X(x),Y(y));c.lineTo(X(x+dx),Y(y+dy));c.stroke()
        }
      }
      c.restore()
    }
    const ratio=tween?clamp((performance.now()-tween.start)/tween.duration,0,1):1
    for(const [id,a,b,ang,s] of p.a){
      const old=tween?.from[0].get(id)
      let x=a/100,y=b/100,angle=ang/100
      if(old){
        x=(x+wrapDiff(old[1]/100-x,W)*(1-ratio)+W)%W
        y=(y+wrapDiff(old[2]/100-y,H)*(1-ratio)+H)%H
        angle+=wrapDiff(old[3]/100-angle,full)*(1-ratio)
      }
      x=X(x);y=Y(y)
      if(x<-3*k||y<-3*k||x>w+3*k||y>h+3*k)continue
      animal(c,x,y,angle,Math.max(2.9,k*s*.0106),tone(sim.meta[id]),.18*Math.sin(f.t*.5+id),id===chosen,relatives.includes(id))
    }
    for(const [id,a,b] of p.e){
      const x=X(a/100),y=Y(b/100)
      disk(c,x,y,.66*k,'#09212a')
      c.strokeStyle='#fff3d1';c.lineWidth=id===chosen?3:1.5;c.stroke()
      disk(c,x,y,.32*k,tone(sim.meta[id]))
    }
  }
  if(enabled('namesOn')){
    const font=w<600?10:12,used=[]
    c.font='600 '+font+'px Segoe UI, sans-serif';c.textAlign='center';c.textBaseline='middle'
    for(const [a,b,id] of chart.points){
      const x=X(a),y=Y(b)-k*2.2,label=chart.labels[id],box=c.measureText(label).width+20
      if(enabled("heatOn")&&y<56&&x<340)continue
      if((tab==='bio'&&focusZone>=0&&id!==focusZone)||x<box/2||y<15||x>w-box/2||y>h-15)continue
      if(used.some(([u,v,d])=>Math.abs(u-x)<(d+box)*.5+6&&Math.abs(v-y)<31))continue
      used.push([x,y,box])
      c.beginPath();c.roundRect(x-box/2,y-11,box,22,6);c.fillStyle='#031b28ca';c.fill()
      c.fillStyle='#e3f4f1';c.fillText(label,x,y-.5)
      disk(c,x,y+11,2.4,zoneColors[id])
    }
  }
}
function selectZone(id){
  tab='bio';chosen=null;focusZone=id
  refresh()
}
function zoomAt(z,x=.5,y=.5){
  const old=camera.z,{w,h}=chart
  z=clamp(z,1,6)
  camera.z=z
  camera.x+=w*(x-.5)*(1/old-1/z)
  camera.y+=h*(y-.5)*(1/old-1/z)
  constrain()
  show('fit',dec(z,z%1?1:0)+'×')
  drawOcean()
}
function constrain(){
  let {w,h}=chart,z=camera.z
  camera.x=clamp(camera.x,w/(2*z),w-w/(2*z))
  camera.y=clamp(camera.y,h/(2*z),h-h/(2*z))
}
function bindOcean(){
  atlasBound=true
  const el=$('sea')
  $('near').onclick=()=>zoomAt(camera.z*1.5)
  $('far').onclick=()=>zoomAt(camera.z/1.5)
  $('fit').onclick=()=>zoomAt(1)
  $('mapHelp').onclick=mapGuide
  $('cohort').onclick=cohortReport
  $('mapChoice').onchange=e=>loadMap(e.target.value,e.target.value==='recovery'?1900:at().t)
  $('bioTab').onclick=()=>selectZone(focusZone)
  $('clearZone').onclick=()=>selectZone(-1)
  for(const id of ['driftOn','namesOn','plantsOn','lifeOn','heatOn'])$(id).onclick=()=>{
    $(id).setAttribute('aria-pressed',String(!enabled(id)))
    drawOcean()
  }
  const point=e=>{
    const r=el.getBoundingClientRect()
    return [(e.clientX-r.left)/r.width,(e.clientY-r.top)/r.height]
  }
  el.onwheel=e=>{e.preventDefault();zoomAt(camera.z*(e.deltaY>0?.8:1.25),...point(e))}
  el.onpointerdown=e=>{
    el.setPointerCapture(e.pointerId)
    dragStart={point:point(e),x:camera.x,y:camera.y,moved:false}
  }
  el.onpointermove=e=>{
    const [u,v]=point(e),{w,h}=chart,z=camera.z
    if(dragStart){
      const du=u-dragStart.point[0],dv=v-dragStart.point[1]
      if(Math.hypot(du,dv)>.008)dragStart.moved=true
      if(dragStart.moved){
        el.classList.add('drag')
        camera.x=dragStart.x-du*w/z;camera.y=dragStart.y-dv*h/z
        constrain();drawOcean()
      }
    }
    if(e.pointerType==='touch')return
    const x=camera.x+(u-.5)*w/z,y=camera.y+(v-.5)*h/z
    $('location').hidden=false
    const count=enabled('heatOn')?density(at().t).counts[densityIndex(x,y)]:null
    show('location',habitatAt(x,y)+'  ·  '+Math.floor(x)+' / '+Math.floor(y)+(count==null?'':'  ·  '+n(count)+' gözlem'))
  }
  el.onpointerleave=()=>$('location').hidden=true
  el.onpointercancel=()=>{dragStart=null;el.classList.remove('drag')}
  el.onpointerup=e=>{
    const click=dragStart&&!dragStart.moved
    el.onpointercancel()
    if(!click)return
    const [u,v]=point(e),{w,h}=chart,z=camera.z,p=at().pools[0]
    const x=camera.x+(u-.5)*w/z,y=camera.y+(v-.5)*h/z
    let d=Math.max(1.5,9*w/(z*el.clientWidth)),id
    if(enabled('lifeOn'))for(const a of p.a.concat(p.e)){
      const r=Math.hypot(a[1]/100-x,a[2]/100-y)
      if(r<d){d=r;id=a[0]}
    }
    if(id){stop();selectAnimal(id)}
    else{
      const k=chart.zone[mapCell(x,y)]
      selectZone(k===focusZone?-1:k)
    }
  }
}
function bioPanel(f){
  const {zones,tide}=f.census, {labels,area,w,h}=chart, pop=f.pools[0].a.length
  if(!$('zones').children.length){
    $('zones').innerHTML=labels.map((name,i)=>`<button class="zoneGrid" style="--z:${zoneColors[i]}"><strong>${name}</strong><span></span><span></span><span></span></button>`).join('')
    Array.from($('zones').children).forEach((btn,i)=>btn.onclick=()=>selectZone(focusZone===i?-1:i))
  }
  for(const [i,r] of zones.entries()){
    const btn=$('zones').children[i]
    btn.setAttribute('aria-pressed',String(i===focusZone))
    btn.style.setProperty('--share',100*r.pop/(pop||1)+'%')
    btn.title='Nüfus payı '+pct(r.pop/(pop||1))+' · Alan payı '+pct(area[i]/(w*h))
    for(const [j,k] of ['pop','plants','births'].entries())btn.children[j+1].textContent=n(r[k])
  }
  const top=zones.reduce((best,r,i)=>r.pop/area[i]>zones[best].pop/area[best]?i:best,0)
  const sum=k=>zones.reduce((a,v)=>a+v[k],0),i=focusZone<0?top:focusZone,r=zones[i]
  $('report').innerHTML=focusZone<0?`
    <span class="eyebrow">BİRİM ALANDA EN ÇOK CANLI</span>
    <h2 style="color:${pop?zoneColors[i]:'#ccc'}">${pop?labels[i]:'Canlı kalmadı'}</h2>
    <p>${pop?`Denizdeki payı <b>${pct(area[i]/(w*h))}</b>. Nüfustaki payı <b>${pct(r.pop/pop)}</b>.`:'Bekleyen yumurtaların sayısını aşağıda görebilirsin.'}</p>
    ${row('Bekleyen yumurta',n(sum('eggs')))+row('Habitat geçişi',n(sum('arrivals')))+row('Akıntı çarpanı',dec(tide)+'×')}
    <p>Haritada bir alanı vurgulamak için yukarıdaki satırlardan birini seç.</p>`:`
    <span class="eyebrow">SEÇİLİ YAŞAM ALANI</span><h2 style="color:${zoneColors[i]}">${labels[i]}</h2>
    <p>${zoneInfo[i]}</p>
    ${row('Alan / nüfus payı',pct(area[i]/(w*h))+' / '+pct(pop?r.pop/pop:null))+row('Uyum ortalaması / hedef',dec(r.eco)+' / '+dec(chart.targets[i]))+row('Tohum ağırlığı',dec(chart.fertility[i]))+row('Bekleyen yumurta',n(r.eggs))+row('Bölgeye giriş',n(r.arrivals))}`
}
function mapGuide(){
  const a=chart,c=sim.config
  dialog(a.name,`<p>${mapInfo[c.terrain]} Denizdeki tüm yapıların üstünden geçilebilir. Kenarı aşan canlı karşıdan devam eder. Bir canlının kökeni, kurucu atalarının haritanın batı veya doğu yarısında başlamasına bağlıdır.</p>
    <h3>Haritayı keşfet</h3>
    <p>Tekerlekle veya + ve − ile yakınlaştır. Sürükleyerek gezin. Ortadaki büyütme oranı tüm haritayı açar. Bir canlıyı seçerek soyuna, boş bir noktayı seçerek habitatına bak. Boşluk tuşu oynatır veya duraklatır.</p>
    <h3>Yoğunluk ve bireysel izler</h3>
    <p>Yoğunluk katmanı her 20 adımda kaydedilen son 20 sayımı kullanır. Her 3 × 3 birimlik karede görülen canlıların sayısı toplanır. Aynı canlı farklı zamanlarda yeniden sayılır. Parlak renkler yüksek sayıları, sol üstteki ölçek o andaki aralığı gösterir. Bir canlı seçtiğinde sarı noktalar örneklenen konumları işaretler. Büyük noktalar daha yenidir.</p>
    <h3>Coğrafya neyi değiştiriyor?</h3>
    <p>Bitkiler yerel olarak yayılır. Yeni tohumların düşme şansı habitatın ağırlığıyla orantılıdır. Kalıtsal uyum değeri yerel hedeften uzaklaştıkça canlı daha çok enerji harcar. Akıntı okları tabanın eğimine bağlı yönü ve görece gücü gösterir. Yumurtalar sabit kalır.</p>
    <p>Satır altındaki çubuklar toplam nüfustaki payı gösterir. Doğumlar yumurtanın açıldığı yerde sayılır. Her habitat değişimi bir geçiştir. Aynı canlı birden fazla geçiş yapabilir.</p>
    ${row('Boyut',a.w+' × '+a.h)+row('Harita tohumu',n(c.map_seed))+row('Kurucu tohumu',n(c.seed))+row('Akıntı gücü',dec(c.currents))+row('Eş seçimi',names[c.mode])+row('Kurucu enerjisi',n(c.founder_energy))+row('Çevre etkisi',dec(c.selection))}
    <p>${live?'Deney menüsünden coğrafyayı ve kurucuları değiştirebilirsin.':'Her harita aynı 116 kurucuyla başlar. İlk üç kayıt arasında geçişte adım korunur. Toparlanma kaydı 1.900. adımda başlar. Kendi deneyin için Lagun-Takimada.cmd dosyasını aç.'}</p>`)
}
async function compareMaps(){
  const cards=Object.entries(chart.maps).map(([k,label])=>{
    const a=DATA.summary[k]
    return `<button data-route="${k}" class="route">
      <canvas width="900" height="540" aria-label="${label} deniz tabanı"></canvas>
      <strong>${label} <small>↗</small></strong>
      <div class="routeData">${['Canlı','Doğum','En ileri nesil'].map((name,i)=>`<div>${name}<b>${n([a.pop[0],a.births,a.gen][i])}</b></div>`).join('')}</div>
      <canvas class="popLine" width="900" height="160" aria-label="Nüfusun zaman içindeki değişimi"></canvas>
    </button>`
  })
  dialog('Üç haritada 6.000 adım',`<p>Aynı 116 kurucu aynı konumlardan yola çıktı. Bu üç kayıt 73 numaralı başlangıca ait. Son kareyi açmak için bir harita seç.</p>
    ${DATA.trials?'<button id="trialsBtn">9 koşunun sonuçları ↗</button>':''}
    <div id="mapGrid">${cards.join('')}</div>
    <p>Çizgiler 100 adımda bir ölçülen nüfusu aynı ölçekte gösteriyor. Kesikli çizgi başlangıç nüfusunu işaretliyor. Üç koşuda da türleşme doğrulanmadı.</p>`)
  if($('trialsBtn'))$('trialsBtn').onclick=showTrials
  const buttons=Array.from(document.querySelectorAll('[data-route]'))
  const series=[]
  for(const el of buttons){
    const key=el.dataset.route
    el.onclick=()=>{$('modal').close();loadMap(key,Infinity)}
    const data=key===sim.record?sim:await inflate(DATA.maps[key])
    if(!el.isConnected||!$('modal').open)return
    const shelf=key===sim.config.terrain?chart.base:paintShelf(data.config.map_seed,readChart(data.atlas))
    const ctx=el.querySelector('canvas').getContext('2d')
    ctx.imageSmoothingQuality='high'
    ctx.drawImage(shelf,0,0,900,540)
    series.push(data.history.map(r=>r.pop[0]))
  }
  const highest=Math.max(...series.flat())
  for(const [i,pop] of series.entries()){
    const ctx=buttons[i].querySelector('.popLine').getContext('2d')
    const y=v=>152-v*144/highest
    ctx.lineWidth=3;ctx.strokeStyle='#90b1c2';ctx.setLineDash([10,8])
    ctx.beginPath();ctx.moveTo(0,y(pop[0]));ctx.lineTo(900,y(pop[0]));ctx.stroke()
    ctx.setLineDash([]);ctx.lineWidth=5;ctx.strokeStyle='#64e3c5'
    ctx.beginPath()
    pop.forEach((v,t)=>ctx.lineTo(t*900/(pop.length-1),y(v)))
    ctx.stroke();ctx.lineTo(900,160);ctx.lineTo(0,160);ctx.fillStyle='#63dfcb20';ctx.fill()
  }
  $('mapGrid').dataset.ready='yes'
}

// The live server and the portable player use the same 20-step cadence, even in slow motion.
let followTrail=true
function samplesThrough(t){
  const rows=chart.track
  if(!rows.length)return []
  const end=previousOrEqual(rows,t,0)+1
  return rows.slice(Math.max(0,end-20),end).filter(([step])=>step<=t)
}
function densityIndex(x,y){
  const {w,h}=chart
  return Math.floor((y%h)/3)*(w/3)+Math.floor((x%w)/3)
}
function density(t){
  const rows=samplesThrough(t),end=rows.at(-1)?.[0]
  if(chart.heat&&chart.heat.end===end)return chart.heat
  const w=chart.w/3,h=chart.h/3,counts=new Uint16Array(w*h)
  let total=0
  for(const [,points] of rows)for(const [,x,y] of points){
    counts[densityIndex(x/100,y/100)]++
    total++
  }
  const peak=Math.max(...counts)
  const buffer=canvasOf(w,h),ctx=buffer.getContext('2d')
  const colors=[[5,12,36,175],[15,62,120,181],[12,175,189,207],[248,139,92,230],[255,243,135,246]]
  const img=ctx.createImageData(w,h)
  for(let i=0;i<counts.length;i++){
    const value=4*Math.sqrt(counts[i]/(peak||1)),index=Math.min(3,Math.floor(value))
    for(let j=0;j<4;j++)img.data[4*i+j]=colors[index][j]+(value-index)*(colors[index+1][j]-colors[index][j])
  }
  ctx.putImageData(img,0,0)
  show('periodLabel',rows.length?n(rows[0][0])+' – '+n(end)+'. adım':'Örnek bekleniyor')
  show('heatTop','0 – '+peak+' gözlem')
  return chart.heat={buffer,counts,peak,total,end}
}
function trailOf(id){
  const dots=[]
  for(const [t,points] of samplesThrough(at().t)){
    const r=points.find(p=>p[0]===id)
    if(r)dots.push([r[1]/100,r[2]/100,t])
  }
  return dots
}
function drawTrail(c,X,Y){
  const dots=trailOf(chosen)
  c.save()
  for(const [i,[x,y]] of dots.entries()){
    const weight=(i+1)/dots.length
    c.globalAlpha=.48+weight*.52
    const r=2.4+2.3*weight
    disk(c,X(x),Y(y),r+1.2,'#051f32')
    disk(c,X(x),Y(y),r,'#ffea97')
    if(i===dots.length-1)disk(c,X(x),Y(y),r*.5,'#3d2530')
  }
  c.restore()
}
function tracePanel(el){
  const dots=trailOf(chosen),last=dots.at(-1)
  const info=last?n(dots[0][2])+' – '+n(last[2])+' · '+dots.length+' konum':'Henüz örnek yok'
  el.insertAdjacentHTML('beforeend',`<button id="trail" aria-pressed="${followTrail}">${followTrail?'İzi gizle':'İzi göster'}<small>${info}</small></button>`)
  $('trail').onclick=()=>{followTrail=!followTrail;refresh()}
}
function showTrials(){
  const rows=DATA.trials, seeds=[...new Set(rows.map(r=>r.seed))], ink=['#64e3c5','#ffc58a','#b0abff']
  const high=Math.ceil(Math.max(...rows.flatMap(r=>r.curve),116)/100)*100
  function graph(key){
    const series=rows.filter(r=>r.map===key)
    const values=series.map(r=>r.pop).sort((a,b)=>a-b)
    const curve=(r,i)=>{
      const x=t=>t/6000*299+33,y=v=>158-146*v/high
      const points=[[33,y(r.start)],...r.steps.map((t,j)=>[x(t),y(r.curve[j])])]
      const [endx,endy]=points.at(-1)
      return `<polyline points="${points.join(' ')}" stroke="${ink[i]}" stroke-width="2.2" stroke-linejoin="round" fill="none"/><circle cx="${endx}" cy="${endy}" r="3.1" fill="${ink[i]}"/>`
    }
    return `<section class="series">
      <h3>${chart.maps[key]}</h3>
      <small>Son nüfusun ortancası &nbsp;<b>${n(values[1])}</b></small>
      <svg viewBox="0 0 340 182" role="img" aria-label="${chart.maps[key]} nüfus grafiği">
        <g fill="#9bb8b9" font-size="11"><text x="4" y="16">${high}</text><text x="4" y="89">${high/2}</text><text x="15" y="160">0</text>
        <text x="32" y="177">0</text><text x="149" y="177">3.000</text><text x="302" y="177">6.000</text></g>
        <path d="M33 12 H332 M33 85 H332 M33 158 H332" stroke="#27444b" fill="none"/>
        ${series.map(curve).join('')}
      </svg>
      <table><thead><tr><th>Tohum</th><th>Canlı</th><th>Doğum</th><th>Nesil</th></tr></thead>
      <tbody>${series.map((r,i)=>`<tr><td style="color:${ink[i]}">● &nbsp;${r.seed}</td><td>${n(r.pop)}</td><td>${n(r.births)}</td><td>${r.gen}</td></tr>`).join('')}</tbody></table>
    </section>`
  }
  const survive=rows.filter(r=>r.end===6000&&r.pop>0).length
  const extinct=rows.filter(r=>r.end<6000).map(r=>chart.maps[r.map]+' · '+r.seed+' numaralı başlangıç '+n(r.end)+'. adımda tükendi.')
  dialog('Üç harita, üç başlangıç',`<p>Her çizgi 116 kurucuyla başlayan bir koşudaki canlı sayısını gösteriyor. Aynı renkteki koşular aynı konumlarda başlıyor. Harita tohumu 17 olarak sabit tutuldu.</p>
    <div id="trialGrid">${Object.keys(chart.maps).map(graph).join('')}</div>
    <p><b>${survive}/9</b> koşuda 6.000. adımda canlı vardı. ${extinct.join(' ')} Türleşme ölçütlerinin sağlandığı koşu sayısı <b>${rows.filter(r=>r.split!=null).length}</b>. Üç başlangıç haritaları kesin olarak sıralamak için yetersiz.</p>
    <div class="flex"><button id="backMaps">← Harita kayıtlarına dön</button>
    ${DATA.maps.recovery?'<button id="recoverBtn" class="primary">İnci Atolü · 20 canlıdan 427’ye ↗</button>':''}</div>`)
  $('backMaps').onclick=compareMaps
  if($('recoverBtn'))$('recoverBtn').onclick=()=>{$('modal').close();loadMap('recovery',1900)}
}
function cohortReport(){
  const start=sim.frames.find(f=>f.t===1900).pools[0],final=sim.frames.at(-1).pools[0]
  const cohort=new Set(start.a.map(a=>a[0]))
  const ancestryAt={},counts=new Map([...cohort].map(id=>[id,0]))
  for(const [key,meta] of Object.entries(sim.meta)){
    const id=Number(key),found=new Set()
    for(const parent of meta.parents){
      if(cohort.has(parent))found.add(parent)
      for(const ancestor of ancestryAt[parent])found.add(ancestor)
    }
    ancestryAt[id]=found
  }
  for(const [id] of final.a)for(const k of ancestryAt[id])counts.set(k,counts.get(k)+1)
  const ranked=Array.from(counts).sort((a,b)=>b[1]-a[1]||a[0]-b[0])
  const common=ranked.filter(([,count])=>count===final.a.length).length
  const surviving=ranked.filter(([,count])=>count>0).length
  const names=ranked.map(([id,count])=>`<button class="cohortPerson ${count===final.a.length?'shared':count?'':'lost'}" data-person="${id}"><b>#${id}</b><span>${count}</span></button>`)
  dialog('Toparlanan nüfusun ortak ataları',`<p>1.900. adımda yaşayan <b>${cohort.size} canlıdan ${surviving} tanesi</b> 6.000. adımda en az bir canlının soy ağacında yer alıyor. <b>${common} tanesi</b> son nüfustaki ${final.a.length} canlının da ortak atası.</p>
    <small>CANLI NUMARASI &nbsp; / &nbsp; SON NÜFUSTAKİ TORUN SAYISI</small>
    <div class="cohortList">${names.join('')}</div>
    <p>Numaraya tıklayarak o canlıyı 1.900. adımda incele. Her torun bir ata için tek kez sayılır. Aynı torunun birden çok atası olabilir. Soy ağacı, atanın genetik katkısının miktarını göstermez.</p>
    <p>Başlangıçtaki ${start.e.length} yumurta ve son karedeki ${final.e.length} yumurta bu iki nüfus sayısına dahil edilmedi.</p>`)
  document.querySelectorAll('[data-person]').forEach(btn=>btn.onclick=()=>{
    $('modal').close()
    const id=Number(btn.dataset.person)
    const a=start.a.find(r=>r[0]===id)
    camera={x:a[1]/100,y:a[2]/100,z:2.5}
    $('lifeOn').setAttribute('aria-pressed','true')
    zoomAt(2.5)
    go(1900)
    selectAnimal(id)
  })
}
