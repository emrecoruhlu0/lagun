from pathlib import Path
p=Path("lagoon_ui.html")
s=p.read_text(encoding='utf-8-sig')
s=s.replace('</style>','''
#dietCounts{display:grid;grid-template-columns:repeat(4,1fr);gap:5px;margin:15px 0 9px}
#dietCounts small{display:block;color:inherit;font-size:13px}
#dietCounts b{font:500 29px Bahnschrift,"Segoe UI",sans-serif}
#evidence{color:#ffe8d7;background:#392c29;border:1px solid #63443a;display:flex;justify-content:space-between;align-items:center;padding:10px 12px;border-radius:12px;margin-top:17px;gap:10px}
#evidence button{background:#ffd8bc;color:#42251f;flex-shrink:0;font-size:14px;padding:7px}
#evidence small{color:#ffc69e}
#macro{display:flex;border-radius:5px;height:8px;overflow:hidden;background:var(--edge);margin:10px 0}
#eventNav button{width:100%;margin-top:6px;justify-content:space-between;font-size:14px}
#eventNav button:hover{border-color:var(--av)}
#clue{position:absolute;top:16px;left:16px;pointer-events:none;background:#091a24ed;border-radius:11px;padding:10px 14px;max-width:90%;font-size:14px;line-height:1.5}
#clue b{color:var(--hunter)}
.tide #graph{height:97px}.tide hr{margin:15px 0}.tide .legend{margin:12px 0}.tide .data .row{line-height:1.7}
@media(max-width:540px){.tide #shot{display:none}.tide #events{font-size:12px}}
</style>''')
s=s.replace('<button id="settings"', '<button id="events" hidden>Av anları</button><button id="settings"')
s=s.replace('<div id="zoom">','<div id="clue" hidden></div><div id="zoom">')
s=s.replace('<canvas id="graph"', '''<div id="dietCounts" hidden></div><div class="row space dim" id="intakeHint" hidden><small>Son 200 adımdaki beslenme</small><b id="popCount"></b></div>
<canvas id="graph"''')
s=s.replace('<div class="legend">','''<div id="evidence" hidden><div><b>İlk avlanma</b><br><small id="firstStat"></small></div><button id="jump">İlk avı izle</button></div>
<div class="legend">''')
s=s.replace('<div class="data" id="meals"></div>', '<div class="data" id="meals"></div><div id="dietInfo" hidden></div>')
s=s.replace('function body(c,a,m,size,phase){','''let tide=false,clips=[],clip=null;
const foodColours=[av,'#ffd071',hunter,'#b4c8d7'];
const foodNames=['Bitkisel','Karma','Et ağırlıklı','Öğün yok'];
const dietKeys=['green','mixed','meat','waiting'];
function setupTide(){
  if(tide || !('diet_mutation' in settings))return;
  tide=true;
  document.body.classList.add('tide');
  document.title='Lagün · Serbest beslenme';
  document.querySelector('.brand span').textContent='Serbest beslenme';
  document.querySelector('.counts').hidden=true;
  $('dietCounts').hidden=$('intakeHint').hidden=false;
  $('graph').setAttribute('aria-label','Beslenme biçimine göre canlı sayıları');
  $('dietCounts').innerHTML=foodNames.map((name,i)=>'<div style="color:'+foodColours[i]+'"><small>'+name+'</small><b id="count'+i+'"></b></div>').join('');
  fields.prey_diet=['Et eğilimi',0,1,.01];
  delete fields.predator_diet;
  fields.diet_mutation=['Beslenme geni evrimleşsin'];
  if(!live){
    clips=frames.flatMap((r,i)=>(r.events||[]).map(e=>({e,i})));
    $('events').hidden=clips.length===0;
    $('evidence').hidden=clips.length===0;
    if(clips.length)text('firstStat',fmt(clips[0].e[0])+'. adım · #'+clips[0].e[1]);
  }
}
function body(c,a,m,size,phase){''')
s=s.replace('let pred=m[0],colour=pred?hunter:av;', '''const pred=tide?a[13]===2:m[0],colour=tide?foodColours[a[13]]:pred?hunter:av;''')
s=s.replace("c.fillStyle=pred?'#ff957785':'#64fde999';","c.fillStyle=colour+'90';")
s=s.replace("c.fillStyle=pred?'#b74937':'#138680';","c.fillStyle=tide?['#138680','#c18435','#b74937','#5c7589'][a[13]]:pred?'#b74937':'#138680';")
s=s.replace('function sizeOf(a){return (meta[a[0]][0]?1.34:1.03)*a[8]}','function sizeOf(a){return (tide?1.13:meta[a[0]][0]?1.34:1.03)*a[8]}')
s=s.replace('  const chosen=locate(agents);','''  const chosen=locate(agents);
  if(clip){
    const [step,actor,victim]=clip.e;
    $('clue').hidden=false;
    $('clue').innerHTML='<b>#'+actor+' ve #'+victim+'</b><br>'+(f.t<step?'Avlanmaya '+(step-f.t)+' adım':'#'+actor+' avı yakaladı · '+fmt(step)+'. adım');
  }else $('clue').hidden=true;''')
s=s.replace('    body(c,a,m,r,','''    if(clip&&id===clip.e[2]){
      c.strokeStyle=yellow;c.lineWidth=.13;c.setLineDash([.28,.20]);c.beginPath();c.arc(0,0,r*1.8,0,TAU);c.stroke();c.setLineDash([])
    }
    body(c,a,m,r,''')
s=s.replace("const end=frames.length-1,top=Math.max(30,...frames.map(r=>Math.max(r.s.prey,r.s.hunters)));","const end=frames.length-1,top=Math.max(30,...frames.map(r=>tide?r.s.pop:Math.max(r.s.prey,r.s.hunters)));")
s=s.replace("for(const [k,color] of [['prey',av],['hunters',hunter]]){","for(const [k,color] of (tide?dietKeys.map((k,i)=>[k,foodColours[i]]):[['prey',av],['hunters',hunter]])){")
s=s.replace("  text('age',m[3]", """  if(tide){
    text('name',(a?foodNames[a[13]]:'Canlı')+' #'+selected);
    $('name').style.color=a?foodColours[a[13]]:av
  }
  text('age',m[3]""")
s=s.replace("a.slice(10).join(' · ')", "a.slice(10,13).join(' · ')")
s=s.replace("  text('family','Soy #'+m[1]);","""  $('dietInfo').hidden=!tide||!a;
  if(tide&&a){
    const sums=a.slice(14),total=sums.reduce((a,b)=>a+b,0);
    $('dietInfo').innerHTML='<p class="info">Son 200 adımda alınan enerji</p><div id="macro">'+sums.map((v,i)=>'<i style="width:'+100*v/(total||1)+'%;background:'+ [av,hunter,purple][i]+'"></i>').join('')+'</div><div class="row space dim">'+sums.map((v,i)=>'<span style="color:'+[av,hunter,purple][i]+'">'+['Bitki','Av','Leş'][i]+' '+fmt(Math.round(v))+'</span>').join('')+'</div>';
  }
  text('family','Soy #'+m[1]);""")
s=s.replace("  $('stats').innerHTML=rows([['Yumurtadan çıkan av',","""  if(tide){
    dietKeys.forEach((k,i)=>text('count'+i,s[k]));
    text('popCount',s.pop+' canlı');
    $('stats').innerHTML=rows([['Doğan yavru',fmt(s.births)],['Av yakalayan birey',fmt(s.individuals)],['Başarılı avlanma',fmt(s.hunts)],['Leşten beslenme',fmt(s.scavenged)],['En ileri kuşak',s.peak]]);
    if(live && s.first){$('evidence').hidden=false;$('jump').hidden=true;text('firstStat',fmt(s.first[0])+'. adım · #'+s.first[1])}
    else if(live)$('evidence').hidden=true
  }else $('stats').innerHTML=rows([['Yumurtadan çıkan av',""")
s=s.replace("function pause(){playing=false;","""function watchEvent(pos){
  pause();
  if($('modal').open)$('modal').close();
  clip=clips[pos];
  idx=Math.max(0,clip.i-14);
  f=frames[idx];select(clip.e[1]);
  follow=true;updateFollow();magnify(2);
  $('speed').value=.25;
  $('water').scrollIntoView({block:'nearest'});
  play()
}
$('jump').onclick=()=>watchEvent(0);
$('events').onclick=()=>{
  dialog('Av anları','<p class="info">Yakalamadan 14 adım önce başlar. Beyaz halka takip edilen bireyi, sarı kesikli halka hedefi gösterir.</p><div id="eventNav">'+clips.map(({e},i)=>'<button data-clip="'+i+'"><span>'+fmt(e[0])+'. adım</span><b>#'+e[1]+' → #'+e[2]+'</b><small>'+e[3]+'. kuşak</small></button>').join('')+'</div>');
  $('eventNav').onclick=e=>{const btn=e.target.closest('button');if(btn)watchEvent(+btn.dataset.clip)}
};
function pause(){playing=false;""")
s=s.replace("    seed=info.seed;settings=info.settings;Object.assign(meta,info.meta);","    seed=info.seed;settings=info.settings;setupTide();Object.assign(meta,info.meta);")
s=s.replace("  idx=clamp(idx+n,0,frames.length-1);refresh();if(idx===frames.length-1)pause()", """  idx=clamp(idx+n,0,frames.length-1);
  if(clip && idx>=clip.i){
    idx=clip.i;refresh();pause();clip=null;return
  }
  refresh();if(idx===frames.length-1)pause()""")
s=s.replace("  const id=selected,n=meta[id][0]?5:24;", "  const id=selected,n=tide?29:meta[id][0]?5:24;")
s=s.replace("Karşı grup 500. tur kaydından gelir.", "'+(tide?'Tüm bireyler bu soydan gelir.':'Karşı grup 500. tur kaydından gelir.')+'")
s=s.replace("Turkuaz canlılar av, mercan renkliler avcı.","'+(tide?'Renkler son 200 adımda alınan enerjiye göre değişir. Av ve leş payı %25 altında turkuaz, %25 ile %75 arasında sarı, %75 ve üstünde mercan olur. Öğün yoksa gri görünür. Et eğilimi en az %42 olan yetişkinler, koşullar elverdiğinde avlanabilir.':'Turkuaz canlılar av, mercan renkliler avcı.')+'")
s=s.replace('Simu klasöründeki Lagun.cmd', "Simu klasöründeki '+(tide?'Lagun-Serbest.cmd':'Lagun.cmd')+'")
s=s.replace('<p class="info">500. turdan 24 av ve 5 avcıyla başlayan, ','''<p class="info">'+(tide?'Aynı genomu taşıyan 29 kurucuyla başlayan, ':'500. turdan 24 av ve 5 avcıyla başlayan, ')+''').replace(")+' +fmt(frames.at(-1).t)",")+fmt(frames.at(-1).t)").replace(")+' +fmt(",")+fmt(")
s=s.replace("başlayan, ')+\'+fmt", "başlayan, ')+fmt")
s=s.replace("için Lagun.cmd dosyasını", "için '+(tide?'Lagun-Serbest.cmd':'Lagun.cmd')+' dosyasını")
s=s.replace('Seçilen genom kendi grubunun kurucu özelliklerini belirler. Karşı grup yukarıdaki ayarları kullanır.',"'+(tide?'Tüm kurucular seçilen genomu kullanır.':'Seçilen genom kendi grubunun kurucu özelliklerini belirler. Karşı grup yukarıdaki ayarları kullanır.')+'")
s=s.replace('=recording);$(\'scrub\')','=recording);setupTide();$(\'scrub\')')
s=s.replace("document.addEventListener('keydown',e=>{","""document.addEventListener('pointerdown',e=>{
  if(clip && !['play','speed'].includes(e.target.closest('button,select')?.id)){clip=null;$('clue').hidden=true}
},true);
document.addEventListener('keydown',e=>{""")
p.write_text(s,encoding='utf8')
