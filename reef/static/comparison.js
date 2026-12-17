async function setupMovie(){
  stop()
  const setups=[]
  for(const k of ['channel','channel_any']){
    const r=await inflate(DATA[k])
    const meta={...head.meta,...r.meta}
    collectChildren(meta)
    // Use the exact two-bit pedigree classification for the last scene,
    // consistent with the three groups in each bar.
    for(const [id,record] of Object.entries(meta)){
      record.origin=roots[id]===1?0:roots[id]===2?1:.5
    }
    setups.push({...r,meta,ancestry:roots,frames:head.frames.concat(r.frames),history:head.history.concat(r.history)})
  }
  const style=document.createElement('style')
  style.textContent=[
    'body{margin:0;padding:40px 50px 25px;color:#f2f9f3}',
    '.shell{position:absolute;top:-2200px;width:960px;visibility:hidden}',
    '.filmHead,.filmLine,.filmKpis{display:flex;align-items:center;justify-content:space-between}',
    '.filmHead{padding:0 0 24px;border-bottom:1px solid #2f494f}',
    '.filmHead h1{font-size:43px;letter-spacing:-1.3px}.filmHead .eyebrow{display:block;margin:0 0 8px;color:#72dcce;font-size:13px;letter-spacing:2px}',
    '.filmCount{text-align:right}.filmCount b{display:block;font:38px var(--mono);color:#8fead8}',
    '.filmCount small{font-size:15px}',
    '.movie{display:grid;grid-template-columns:1fr 1fr;gap:34px}',
    '.filmLine{margin:23px 0 15px}.filmLine strong{font-size:25px;font-weight:550;letter-spacing:-.5px}',
    '.filmLine span{font:16px var(--mono);color:#b3cdce}',
    '.waterPair{display:grid;grid-template-columns:1fr 1fr;gap:10px}',
    '.waterPair figure{position:relative;margin:0}.waterPair canvas{width:100%;height:auto;aspect-ratio:1;display:block;border:1px solid #2c5053;border-radius:18px}',
    '.waterPair figcaption{position:absolute;top:12px;left:12px;background:#081b20d8;color:#e2f2ee;font-size:14px;padding:3px 10px;border-radius:6px}',
    '.filmKpis{margin-top:18px}.filmKpis b{display:block;margin-top:5px;font:27px var(--mono)}',
    '.filmKpis small{font-size:15px}.filmKpis>div:last-child{text-align:right}',
    '.barTrack{border-radius:6px;overflow:hidden;display:flex;height:9px;background:#1c3339;margin:22px 0 9px}',
    '.barTrack i:nth-child(1){background:var(--mint)}.barTrack i:nth-child(2){background:#fae9b0}.barTrack i:nth-child(3){background:var(--apricot)}',
    '.filmFoot{margin-top:30px;display:flex;align-items:center;gap:26px;background:#10272b;border:1px solid #2b474b;border-radius:16px;padding:19px 24px}',
    '.filmFoot b{font:27px Georgia,serif;color:var(--mint);white-space:nowrap}.filmFoot p{font-size:19px;color:#e6eee8}',
    '.barCaption{font-size:14px;color:#b8cfcc;display:flex;justify-content:space-between}',
    '.filmLegend{font-size:15px;display:flex;gap:12px;align-items:center;justify-content:space-between;color:var(--sub);margin:21px 0 0}.filmLegend span{display:flex;align-items:center;gap:8px}',
    '.filmLegend i{display:inline-block;width:13px;height:13px;border-radius:50%}'
  ].join('\n')
  document.head.append(style)
  const parts=[0,1].map(i=>`<div>
    <div class="filmLine"><strong>${i?"Rastgele eşleşme":"Uyuma göre eş seçimi"}</strong><span id="status${i}"></span></div>
    <div class="waterPair">${["Batı","Doğu"].map((label,j)=>`<figure><canvas id="map${i}${j}"></canvas><figcaption>${label}</figcaption></figure>`).join("")}</div>
    <div class="filmKpis">
      <div><small>Özellik farkı</small><b id="diff${i}"></b></div>
      <div><small>Gruplar arası kabul</small><b id="ok${i}"></b></div>
      <div><small>Üreme yalıtımı</small><b id="isolation${i}"></b></div>
    </div>
    <div class="barTrack" id="bars${i}"><i></i><i></i><i></i></div>
    <div class="barCaption"><span>Kurucu soyları</span><span id="group${i}"></span></div>
  </div>`).join('')
  document.body.insertAdjacentHTML('beforeend','<div class="filmHead"><div><span class="eyebrow">BOĞAZ &nbsp; / &nbsp; DAR GEÇİT &nbsp; • &nbsp; TOHUM 120</span><h1>Aynı iki koy, farklı eş seçimleri</h1></div><div class="filmCount"><small>Simülasyon adımı</small><b id="moment"></b></div></div><div class="movie">'+parts+'</div><div class="filmLegend"><span id="legendText"></span><span>Eşleşmeler son 2.000 adımı kapsıyor</span></div><div class="filmFoot"><b id="story"></b><p id="remark"></p></div>')
  window.filmFrame=([t,headline,message,layer])=>{
    mode=layer;chosen=null;tween=null
    for(const [i,tape] of setups.entries()){
      sim=tape;roots=tape.ancestry;current=previousOrEqual(tape.frames,t,'t')
      const f=at(),m=latest(),all=f.pools.flatMap(p=>p.a)
      if(i===0)show('moment',n(f.t))
      const target=[0,1].map(j=>'map'+i+j)
      drawWaters(target)
      show('status'+i,all.length+' canlı · '+f.gen+'. nesil')
      show('diff'+i,dec(m.gap))
      show('ok'+i,m.tries[1]?m.yes[1]+' / '+m.tries[1]:'—')
      show('isolation'+i,pct(m.observed))
      const counts=originCounts(all)
      show('group'+i,counts[0]+' batı  ·  '+counts[1]+' karma  ·  '+counts[2]+' doğu')
      $('bars'+i).querySelectorAll('i').forEach((el,j)=>el.style.width=100*counts[j]/all.length+'%')
    }
    $('legendText').innerHTML=layer?'<i style="background:#62e3ce"></i>Batı soyu &nbsp; <i style="background:#fae9b0"></i>Karma soy &nbsp; <i style="background:#ffc07c"></i>Doğu soyu':'<i style="background:#62e3ce"></i>Düşük uyum değeri &nbsp; <i style="background:#ffc07c"></i>Yüksek uyum değeri'
    show('story',headline);show('remark',message)
  }
}
