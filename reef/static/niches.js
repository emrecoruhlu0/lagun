const $=id=>document.getElementById(id),n=x=>x.toLocaleString('tr-TR')
const dec=(x,d=3)=>x==null?'—':x.toFixed(d).replace('.',',')
const pct=x=>x==null?'—':'%'+dec(x*100,1)
const full=2*Math.PI,clamp=(x,a,b)=>Math.min(b,Math.max(a,x))
const arms=['control','niche'],colors=['#66e5ce','#ffc380'],titles=['Kontrol','İki besin']
const all={},start=6000
let active,chart,current=0,count=0,interval=null
async function load(encoded){
  const raw=Uint8Array.from(atob(encoded),c=>c.charCodeAt(0))
  return new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('gzip'))).json()
}
function read(source){
  const unpack=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0))
  return {...source,relief:unpack(source.relief),zone:unpack(source.zone)}
}
const idOf=arm=>$(arm+'Canvas')
function surface(el){
  const w=el.clientWidth,h=el.clientHeight,r=Math.min(2,window.devicePixelRatio||1)
  if(el.width!==Math.round(w*r)||el.height!==Math.round(h*r)){el.width=Math.round(w*r);el.height=Math.round(h*r)}
  const g=el.getContext('2d')
  g.setTransform(r,0,0,r,0,0)
  g.clearRect(0,0,w,h)
  return [g,w,h]
}
const lookup=Array.from({length:1001},(_,i)=>{
  const low=[60,233,210],mid=[254,238,178],high=[255,153,83],s=Math.abs(i/500-1)
  return 'rgb('+mid.map((v,k)=>Math.round(v*(1-s)+(i<500?low:high)[k]*s)).join(',')+')'
})
function paint(arm,f){
  const [g,w,h]=surface(idOf(arm)),k=w/chart.w
  g.drawImage(chart.base,0,0,w,h)
  for(const [x,y,angle,size,eco] of f.a){
    animal(g,x*k/100,y*k/100,angle/100,Math.max(2.2,k*size*.011),lookup[eco],0,false,false)
  }
  $(arm+'Numbers').innerHTML=['Canlı','Doğum','Nesil'].map((label,i)=>`<div><small>${label}</small><b>${n([f.a.length,f.born,f.gen][i])}</b></div>`).join('')
}
function metric(f,code){return code==='count'?f.a.length:f[code]}
function format(v,code){
  if(v==null)return '—'
  return ['obs','fit'].includes(code)?pct(v):code==='gap'?dec(v):n(v)
}
function plot(){
  const [g,w,h]=surface($('trend')),q=$('quantity').value
  const series=arms.map(k=>active[k].frames.map(f=>metric(f,q)))
  const allNumbers=series.flat().filter(v=>v!=null)
  let cut=q==='gap'?.35:['fit','obs'].includes(q)?.85:null
  let low=Math.min(0,...allNumbers),high=Math.max(.001,...allNumbers,(cut||0)*1.12)
  if(cut==null)high=Math.ceil(high/10)*10
  else{high=Math.ceil(high*10)/10;low=Math.floor(low*10)/10}
  const x=i=>54+(w-80)*i/(count-1),y=v=>h-27-(h-50)*(v-low)/(high-low||1)
  const label=v=>q==='gap'?dec(v,2):cut!=null?'%'+Math.round(v*100):n(Math.round(v))
  g.font='11px Consolas, monospace';g.fillStyle='#a6bcbc'
  for(const v of [high,(high+low)/2,low]){
    g.strokeStyle='#26404a';g.beginPath();g.moveTo(54,y(v));g.lineTo(w-25,y(v));g.stroke()
    g.textAlign='right';g.fillText(label(v),47,y(v)+3)
  }
  g.textAlign='center'
  for(let i=0;i<=4;i+=w<400?2:1){
    const index=Math.round((count-1)*i/4)
    g.fillText(n(active.control.frames[index].t),x(index),h-6)
  }
  if(cut!=null){
    g.setLineDash([6,5]);g.strokeStyle='#9ba5a9';g.beginPath();g.moveTo(54,y(cut));g.lineTo(w-25,y(cut));g.stroke();g.setLineDash([])
    g.textAlign='right';g.fillText('Eşik '+label(cut),w-26,y(cut)-6)
  }
  g.lineWidth=1;g.strokeStyle='#8eaaa999';g.beginPath();g.moveTo(x(current),14);g.lineTo(x(current),h-26);g.stroke()
  for(const [k,values] of series.entries()){
    g.strokeStyle=colors[k];g.lineJoin='round';g.lineWidth=2.2;g.beginPath()
    let jump=true
    values.forEach((v,i)=>{
      if(v==null){jump=true;return}
      if(jump)g.moveTo(x(i),y(v));else g.lineTo(x(i),y(v))
      jump=false
    })
    g.stroke()
    if(values[current]!=null)disk(g,x(current),y(values[current]),4,colors[k])
    $(k?'dVal':'cVal').textContent=format(values[current],q)
  }
  $('plotLabel').textContent=$('quantity').selectedOptions[0].text
}
function measure(rows){
  const m=rows[1].niche
  $('adults').textContent=n(m.observed)+' / '+n(m.adult)+' yetişkin için yeterli öğün kaydı var.'
  const tone=['#7bdcff','#e7d896','#92db7c']
  $('bar').innerHTML=m.diet.map((v,i)=>`<span style="background:${tone[i]};width:${100*v/(m.observed||1)}%"></span>`).join('')
  $('food').innerHTML=m.diet.map((v,i)=>`<div class="detail"><span style="color:${tone[i]}">● &nbsp;${['Plankton ağırlıklı','Karışık','Yosun ağırlıklı'][i]}</span><b>${v} &nbsp; ${pct(m.observed?v/m.observed:null)}</b></div>`).join('')
  const labels=['İki küme','Ortak alan','Temas','Yalıtım','İki nesil']
  $('testRows').innerHTML=rows.map((f,i)=>`<div class="testRow"><label style="color:${colors[i]}">${titles[i]}</label>${f.checks.map((ok,j)=>`<div class="${ok?'yes':''}">${ok?'✓':'○'} &nbsp;${labels[j]}</div>`).join('')}</div>`).join('')
  $('result').textContent=rows.map((f,i)=>titles[i]+' · '+(f.status==='split'?'Türleşme doğrulandı':f.first!=null?'Önceki doğrulama sona erdi':f.duration?'Ölçütler '+f.duration+' adımdır sağlanıyor':'Türleşme doğrulanmadı')).join('     /     ')
  $('pairs').textContent='Son 2.000 adımda gruplar arası kabul / girişim sayısı   '+rows.map((f,i)=>titles[i]+' '+f.yes[1]+' / '+f.tries[1]+' ('+f.pairs+' farklı çift)').join('   ·   ')
}
function draw(index){
  current=clamp(Math.round(index),0,count-1)
  $('scrub').value=current
  const rows=arms.map(k=>active[k].frames[current])
  $('time').textContent=n(rows[0].t)
  rows.forEach((row,i)=>paint(arms[i],row))
  measure(rows);plot()
}
function stop(){
  clearInterval(interval);interval=null;$('play').textContent='▶';$('play').setAttribute('aria-label','Oynat')
}
function choose(key){
  stop();active=all[key]
  for(const b of document.querySelectorAll('nav button'))b.setAttribute('aria-pressed',String(b.dataset.map===key))
  chart=read(active.atlas);chart.base=paintShelf(17,chart)
  count=active.control.frames.length
  $('end').textContent=n(active.control.frames.at(-1).t)
  $('scrub').max=count-1
  draw(current)
}
function guide(text){
  stop();$('copy').innerHTML=text;$('guide').showModal()
}
function criteria(){
  guide(`<h2>Türleşme nasıl sınanıyor?</h2>
  <p>100 adımda bir ölçülen beş koşulun birlikte en az 1.200 adım boyunca sürmesi gerekir. İki gözlem grubu uyum değerinin 0,5 sınırından ayrılır. Bu sınır çiftleşme kararında kullanılmaz.</p>
  <p><b>1 · İki küme.</b> Her grupta en az 6 yetişkin, ortalamalar arasında en az 0,35 fark ve içteki yüzdelik sınırları arasında en az 0,08 boşluk gerekir.</p>
  <p><b>2 · Ortak alan.</b> Uygun, yakın akraba olmayan tüm yetişkin çiftleri aynı yerde olsaydı beklenen yalıtım en az %85 olmalı.</p>
  <p><b>3 · Temas.</b> Son 2.000 adımda en az 20 çapraz girişim, 12 farklı çapraz çift ve her iki grubun kendi içinde en az sekizer kabul aranır.</p>
  <p><b>4 · Yalıtım.</b> Gözlenen yalıtım en az %85 olmalı. Grup dışı kabul oranını grup içi kabul oranına bölüp sonucu birden çıkarıyoruz. Eksi değer grup dışı kabulün daha yüksek olduğunu gösterir. Eksik veride çizgi görünür.</p>
  <p><b>5 · İki nesil.</b> Her grupta aynı açık denizdeki soy derinliği en az iki olan bir yetişkin bulunmalı. Bu sayaç ortak başlangıçtan itibaren işler.</p>
  <p>Bu deneyin eşiği, doğadaki türler için evrensel bir sınır oluşturmaz.</p>`)
}
function about(){
  guide(`<h2>Ne değişti?</h2>
  <p>Her deniz 116 kurucuyla başladı. 6.000. adımda dünyayı canlıları, yumurtaları, bitkileri ve rastgele sayı üretecinin durumuyla kopyaladık. Harita 150 × 90 birim. Bütün bölgeler geçilebilir.</p>
  <p><b>Kontrol</b> önceki bitki ve eş seçimi kurallarına devam ediyor. <b>İki besin</b> kolunda kaynaklar plankton ve yüzeye bağlı yosun olarak ayrılıyor. Bir tür besinden daha çok enerji almayı sağlayan özellik, diğerinin verimini düşürüyor.</p>
  <p>Yeni kolda besin işleme, habitat takibi, gelişim ortamının etkisi ve seçicilik kalıtsal. Başlangıçları tüm bireylerde aynı. Her yeni yavruda özellikler iki ebeveynden aktarılıyor ve mutasyonla değişebiliyor. Eş seçiminde iki kol da aynı kalıtsal uyum kuralını kullanıyor.</p>
  <p>İki kol arasındaki fark birden çok değişikliğin ortak sonucu. Her haritada tek başlangıç kullanıldı. 8.000. adıma kadar eşleşme penceresi ortak geçmişten de gözlemler içerebilir.</p>
  <p>Haritalar 100 adım arayla alınmış gerçek konumları gösterir. Balık renkleri kalıtsal uyum değerini temsil eder. Grafiğe tıklayarak o adıma git. Ayrıntılı soy ve öğün bilgilerine canlı deneyin hazır kayıtlarından ulaşabilirsin.</p>`)
}
function summary(){
  const items=Object.entries(all)
  const total=items.reduce((s,[,m])=>s+arms.filter(k=>m[k].frames.at(-1).first!=null).length,0)
  const cards=items.map(([k,m])=>{
    const [a,b]=arms.map(key=>m[key].frames.at(-1))
    return `<button data-jump="${k}"><strong>${m.atlas.name} ↗</strong>
    <span class="c">Kontrol</span> &nbsp; ${n(a.a.length)} canlı · ${a.gen}. nesil<br>
    <span class="d">İki besin</span> &nbsp; ${n(b.a.length)} canlı · ${b.gen}. nesil<br>
    <small>Besin işleme ve diyet &nbsp; r = ${dec(m.niche.extra.jawDiet,2)}</small></button>`
  }).join('')
  $('summary').innerHTML=`<h3>${n(items[0][1].control.frames.at(-1).t)}. adımda üç deniz</h3>
  <div class="strip">${cards}</div>
  <p>${total?'Türleşme ölçütlerini en az bir kez karşılayan koşu sayısı '+total+'.':'Altı koşuda da türleşme doğrulanmadı.'} Her haritada tek başlangıç kullanıldı. Nesil sayısı yumurtadan çıkan en ileri kuşağı gösterir.</p>
  <p>r, son karede en az 10 bitkisel öğünü olan yetişkinlerin besin işleme değeriyle yosun tüketim payı arasındaki Pearson korelasyonu. Pozitif değer, daha yüksek özellik değerinin daha yüksek yosun payıyla birlikte görüldüğünü gösterir.</p>`
  document.querySelectorAll('[data-jump]').forEach(b=>b.onclick=()=>{current=count-1;choose(b.dataset.jump);scrollTo(0,0)})
}
async function init(){
  $('maps').innerHTML=arms.map((key,i)=>`<article>
    <div class="routeHead"><h3 style="color:${colors[i]}">${titles[i]}</h3><div class="readings" id="${key}Numbers"></div></div>
    <canvas class="water" id="${key}Canvas" aria-label="${titles[i]} grubundaki canlılar"></canvas>
  </article>`).join('')
  for(const [k,encoded] of Object.entries(payload))all[k]=await load(encoded)
  current=Infinity;choose('atoll')
  summary()
  document.querySelectorAll('nav button').forEach(b=>b.onclick=()=>choose(b.dataset.map))
  $('scrub').oninput=e=>{stop();draw(+e.target.value)}
  $('trend').onclick=e=>{stop();draw((count-1)*(e.offsetX-54)/($('trend').clientWidth-80))}
  $('quantity').onchange=plot
  $('play').onclick=()=>{
    if(interval)return stop()
    if(current===count-1)draw(0)
    $('play').textContent='Ⅱ';$('play').setAttribute('aria-label','Duraklat')
    interval=setInterval(()=>{if(current===count-1)stop();else draw(current+1)},190)
  }
  $('first').onclick=()=>{stop();draw(0)}
  $('last').onclick=()=>{stop();draw(count-1)}
  $('criteria').onclick=criteria
  $('how').onclick=about
  $('close').onclick=()=>$('guide').close()
  window.addEventListener('resize',()=>draw(current))
  document.addEventListener('keydown',e=>{
    if($('guide').open||['INPUT','SELECT','BUTTON'].includes(e.target.tagName))return
    if(e.code==='Space'){e.preventDefault();$('play').click()}
    if(e.key==='ArrowLeft'||e.key==='ArrowRight'){stop();draw(current+(e.key==='ArrowLeft'?-1:1))}
  })
  $('loading').hidden=true
}
init().catch(e=>{console.error(e);$('loading').textContent='Bu kayıt için güncel bir tarayıcı gerekiyor.'})
