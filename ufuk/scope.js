// The observer reads committed rows on demand. It never advances the world.
const logPane=el('scope'), logBody=el('scopeBody'), logContent=el('scopeContent'), logTools=el('scopeTools')
const logLabels=['Seyir','Avlar','Kaynaklar','Üreme','Gruplar','Canlılar','Olaylar','Kayıt']
const logMetrics=['Ana canlı','Yumurta','Üretici','En ileri nesil','Ortalama enerji','Ortalama derinlik','Küçük canlı','Zooplankton','Küçük yüzücü','Küçük leşçil','Ayrıştırıcı']
const logForms=['Ok yüzgeçli','Vatoz','Şerit','Balon']
const logZones=['Derin çukur','Açık deniz','Yosun ormanı','Mercan resifi','Kum sığlığı','Sıcak su bacası']
const logStates={single:'Tek nüfus',diverged:'Ayrışma var',candidate:'Aday gruplar',testing:'Yalıtım izleniyor',split:'Türleşme doğrulandı',extinct:'Nüfus tükendi'}
let logSession=null
const numberLog=(v,n=1)=>v==null||!Number.isFinite(v)?'—':v.toLocaleString('tr-TR',{maximumFractionDigits:n})
const shareLog=(v,n=1)=>v==null?'—':'%'+numberLog(100*v,n)
const totalLog=a=>a.reduce((sum,x)=>sum+x,0)
const textLog=x=>String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
const rowLog=(k,v)=>'<div class="scopeRow"><span>'+k+'</span><b>'+v+'</b></div>'
const headLog=t=>'<h3>'+t+'</h3>'
const noteLog=t=>'<p>'+t+'</p>'
const optionsLog=names=>names.map((n,i)=>'<option value="'+i+'">'+n+'</option>').join('')
function gridLog(header,rows){
 return '<div class="scopeScroll"><table><thead><tr>'+header.map(x=>'<th>'+x+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'
}
function meterLog(x,second=false){
 const w=Math.min(100,Math.max(0,100*x))
 return '<div class="scopeMeter"><i style="width:'+w+'%"></i>'+(second?'<i style="width:'+(100-w)+'%"></i>':'')+'</div>'
}
function closeScope(){
 if(!logSession)return
 const opener=logSession.opener
 clearTimeout(logSession.timer)
 logSession=null
 logPane.hidden=true
 el('scopeOpen').setAttribute('aria-expanded','false')
 opener?.focus({preventScroll:true})
}
async function openScope(archive){
 if(logSession){closeScope();return}
 if(!archive)showPanel(false)
 const s=logSession={archive,at:null,tab:0,metric:0,filter:0,page:0,opener:document.activeElement,search:'',seq:0}
 ;(archive?document.body:el('watch')).append(logPane)
 logPane.classList.toggle('archive',archive)
 el('scopeOpen').setAttribute('aria-expanded',String(!archive))
 logPane.hidden=false
 el('scopeRun').parentElement.hidden=!archive
 el('showMap').disabled=true
 el('scopeAt').value=''
 el('scopeClose').focus()
 set('scopeState','Kayıt okunuyor')
 set('scopeSource','')
 set('scopeRange','')
 el('scopeLink').hidden=true
 logContent.replaceChildren()
 if(archive){
  try{
   const names=await api('scope_runs')
   if(s!==logSession)return
   el('scopeRun').replaceChildren(...names.map(id=>new Option(id.replace('V-Bal4-Straits-','Boğazlar · Denge · ').replace('V-Bal4-Reference-','Ufuk · Denge · '),id)))
   if(!names.length){set('scopeState','Henüz kayıt yok');return}
  }catch{set('scopeState','Arşive erişilemedi');return}
 }
 selectLogTab(0)
 readScope()
}
function jumpScope(t){
 const s=logSession
 if(!s?.data)return
 s.profile=null;s.specSeq++
 s.at=t==null?null:Math.max(s.data.start,Math.min(s.data.last,Math.round(t)))
 s.page=0
 readScope()
}
async function readScope(){
 const s=logSession
 if(!s)return
 clearTimeout(s.timer)
 const token=++s.seq
 try{
  if(!document.hidden||!s.data){
   const id=s.archive?el('scopeRun').value:s.at!=null&&s.data?s.data.run:view?.id
   if(!id)return
   if(s.data?.run!==id)s.at=null
   const frameStep=s.archive?null:(view?.frame?.m?.t??view?.frame?.step)
   const at=s.at??(frameStep>=view?.run?.start?frameStep:null)
   const span=+el('scopeSpan').value
   if(s.at==null&&s.data?.run===id&&at===s.data.hi&&span===s.span&&s.showingLast){
    s.timer=setTimeout(readScope,2200)
    return
   }
   const d=await api('scope',{id,archive:s.archive||!!view?.replay,at,span})
   if(s!==logSession||token!==s.seq)return
   s.data=d
   if(s.archive)el('showMap').disabled=d.info.status!=='complete'||d.info.kind!=='experiment'
   s.span=span
   s.showingLast=s.at==null
   const pinned=s.at!=null,live=!s.archive&&d.info.status==='open'&&!pinned
   set('scopeState',live?'● Canlı':pinned?'Sabit adım':'Kayıttan')
   set('scopeLive',pinned?'Sona dön':'Sabitle')
   el('scopeAt').min=d.start
   el('scopeAt').max=d.last
   if(document.activeElement!==el('scopeAt'))el('scopeAt').value=d.hi
   el('scopeBack').disabled=d.hi===d.start
   el('scopeNext').disabled=d.hi===d.last
   set('scopeSource',d.run)
   el('scopeSource').title=d.run
   set('scopeRange',fmt(d.lo)+' – '+fmt(d.hi)+'  ·  '+fmt(d.hi-d.lo)+' adım'+(pinned&&!s.archive?' · Simülasyon etkilenmez':''))
   el('scopeLink').href='/Gecmis.html#'+new URLSearchParams({run:d.run,at:d.hi})
   el('scopeLink').hidden=false
   paintScope()
  }
 }catch(e){
  if(s===logSession&&s.seq===token){
   set('scopeState','Kayıt bekleniyor')
   if(!s.data)logContent.innerHTML=noteLog('Bu adım henüz kaydedilmedi. Son adıma dönerek tekrar deneyebilirsin.')
   console.warn(e)
  }
 }
 if(s===logSession&&token===s.seq&&s.at==null&&!s.archive)s.timer=setTimeout(readScope,2200)
}
el('showMap').onclick=async()=>{
 const d=logSession?.data
 if(!d)return
 try{await archiveMap(d.run,d.hi)}
 catch{notice('Bu kaydın haritası açılamadı.')}
}
el('scopeOpen').onclick=()=>openScope(false)
el('scopeClose').onclick=closeScope
el('scopeArchive').onclick=()=>openScope(true)
el('scopeBack').onclick=()=>jumpScope(logSession.data?.hi-1)
el('scopeNext').onclick=()=>jumpScope(logSession.data?.hi+1)
el('scopeAt').onchange=e=>{if(e.target.value)jumpScope(+e.target.value)}
el('scopeAt').onkeydown=e=>{if(e.key==='Enter')e.target.blur()}
el('scopeLive').onclick=()=>jumpScope(logSession.at!=null?null:logSession.data?.hi)
el('scopeSpan').onchange=()=>{logSession.page=0;readScope()}
el('scopeRun').onchange=()=>{el('showMap').disabled=true;logSession.data=null;logSession.at=null;logSession.page=0;logSession.search='';logContent.replaceChildren();selectLogTab(logSession.tab);readScope()}
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&logSession)closeScope()})
logLabels.forEach((name,i)=>{
 const button=document.createElement('button')
 button.textContent=name
 button.onclick=()=>selectLogTab(i)
 el('scopeTabs').append(button)
})
function selectLogTab(i){
 const s=logSession
 s.tab=i;s.page=0;s.profile=null;s.specSeq=(s.specSeq||0)+1
 ;[...el('scopeTabs').children].forEach((b,j)=>b.setAttribute('aria-pressed',String(i===j)))
 logBody.scrollTop=0
 logTools.replaceChildren()
 if(i===0||i===6){
  const sel=document.createElement('select')
  sel.ariaLabel=i===0?'Grafik göstergesi':'Olay türü'
  sel.innerHTML=optionsLog(i===0?logMetrics:['Bütün olaylar','Ana av','Ortak av','Küçük av','Sürü ve kaçış','Besin geçişi','Doğum ve ölüm','Üreme yalıtımı','Küçük canlı soyları','Diğer öğünler'])
  const key=i===0?'metric':'filter'
  sel.value=s[key]
  sel.onchange=()=>{s[key]=+sel.value;s.page=0;paintScope()}
  logTools.append(sel)
 }
 if(i===5||i===6){
  const input=document.createElement('input')
  input.type='search';input.placeholder='Kimlik ara';input.ariaLabel='Canlı kimliği';input.value=s.search
  input.oninput=()=>{s.profile=null;s.specSeq++;s.search=input.value.trim().replace(/^#/,'');s.page=0;paintScope()}
  logTools.append(input)
  if(i===5){
   const atlas=document.createElement('button')
   atlas.textContent='Tam kayıt ve nöronlar'
   atlas.id='scopeBrain'
   atlas.onclick=()=>readSpecimen(/^-?\d+$/.test(s.search)?Number(s.search):null)
   logTools.append(atlas)
  }
  if(i===5&&ocean?.id!=null&&!s.archive){
   const selected=document.createElement('button')
   selected.textContent='Seçili canlı'
   selected.onclick=()=>{input.value=ocean.id;input.oninput()}
   logTools.append(selected)
  }
 }
 if(s.data)paintScope()
}
function chartLog(s){
 const d=s.data,k=s.metric+1,rows=d.chart,values=rows.map(r=>r[k])
 if(values.every(v=>v==null))return noteLog('Bu seride ölçüm yok.')
 const lo=Math.min(...values.filter(Number.isFinite)),hi=Math.max(...values.filter(Number.isFinite))
 const W=Math.max(280,logBody.clientWidth-10),H=158,L=46,R=W-10
 const x=i=>L+(R-L)*i/Math.max(1,values.length-1),y=v=>hi===lo?70:126-(v-lo)/(hi-lo)*112
 let plot='<svg viewBox="0 0 '+W+' '+H+'" class="scopePlot" role="img" aria-label="'+logMetrics[s.metric]+' zaman çizgisi">'
 for(let j=0;j<=2;j++){
  const n=lo+j*(hi-lo)/2,h=y(n)
  plot+='<path stroke="#426579" opacity=".6" d="M'+L+' '+h+'H'+R+'"/><text x="'+(L-6)+'" y="'+(h+4)+'" text-anchor="end">'+numberLog(n)+'</text>'
  if(lo===hi)break
 }
 let line=''
 values.forEach((v,i)=>{if(v!=null)line+=(i&&values[i-1]!=null?'L':'M')+x(i).toFixed(1)+' '+y(v).toFixed(1)})
 plot+='<path stroke="#90efce" stroke-width="2" fill="none" d="'+line+'"/>'
 if(values.at(-1)!=null)plot+='<circle cx="'+x(values.length-1)+'" cy="'+y(values.at(-1))+'" r="4" fill="#ffcd83"/>'
 plot+='<text x="'+L+'" y="150">'+fmt(d.lo)+'</text><text x="'+R+'" y="150" text-anchor="end">'+fmt(d.hi)+'</text></svg>'
 const a=rows.at(-1)
 return '<div class="scopeBig"><b>'+numberLog(a[k],2)+'</b>'+logMetrics[s.metric]+'</div>'+plot+
  noteLog('Grafiğe dokunarak o adımdaki sayıları sabitle. Diğer sekmeler de bu adımı gösterir.')+
  rowLog('Ana canlı ve yumurta',fmt(a[1]+a[2])+' / '+fmt(d.info.limit))+meterLog((a[1]+a[2])/d.info.limit)+
  (d.web.small.pop?rowLog('Küçük canlılar',fmt(a[7])+(d.web.room?' / '+fmt(d.web.room[1]):'')):'')+
  rowLog('Üretici',fmt(a[3])+' / '+fmt(d.info.plant_limit))+rowLog('En ileri nesil',fmt(a[4]))+
  rowLog('Ortalama enerji / derinlik',numberLog(a[5],2)+' / '+numberLog(a[6],2))+
  headLog('Seçili aralık')+rowLog('Yumurtadan çıkan / ölen',fmt(d.births)+' / '+fmt(d.deaths))+
  rowLog('Ana / küçük av',fmt(totalLog(d.kills))+' / '+fmt(totalLog(d.meals.slice(6))))+
  rowLog('Ana sınır / ortak sınıra ulaşılan adım',fmt(d.cap)+' / '+(d.web.room?fmt(d.counts.ceiling_ticks||0):'—'))
}

function huntsLog(d){
 if(!d.kills.length)return noteLog('Bu kayıtta av girişimleri ayrıştırılmamış.')
 const c=d.counts,hit=totalLog(d.kills),caught=totalLog(d.meals.slice(6)),total=totalLog(d.gain)
 const stats=(label,n,k)=>[label,fmt(n),fmt(k),shareLog(n?k/n:null)]
 const rows=['Takip','Pusu','Ortak'].map((v,i)=>stats(v,d.attempts[i],d.kills[i]))
 if(d.causes.length)rows.push(stats('Küçük av',c.attempts||0,caught))
 return headLog('Av başarısı')+gridLog(['Yöntem','Deneme','Av','Başarı'],rows)+
  rowLog('Ana av / 100 bin canlı-adım',numberLog(d.exposure?1e5*hit/d.exposure:null))+
  rowLog('Küçük av / 100 bin canlı-adım',numberLog(d.exposure?1e5*caught/d.exposure:null))+
  noteLog('Birden çok avcının paylaştığı hedef bir kez sayılır. Canlı-adım, her adım başındaki ana nüfusların toplamıdır.')+
  (d.web.balance?headLog('Kararlar ve savunma')+
  rowLog('Alternatif arama / farklı öğün',fmt(c.switch_plans||0)+' / '+fmt(c.switch_meals||0))+
  rowLog('Av çağrısı / katılım',fmt(c.calls||0)+' / '+fmt(c.recruited||0))+
  rowLog('Tehdit / kaçış hamlesi',fmt(c.threat||0)+' / '+fmt(c.bursts||0))+
  rowLog('Sürü engeli / sığınakla kurtulma',fmt(c.confused||0)+' / '+fmt(c.shelter_escape||0))+
  rowLog('Küçük yüzücüden kaçış',fmt(c.dodge_minnow||0))+
  noteLog('Katılım bir avcının aynı hedefi takip etmesidir. Ortak av yalnızca paylaşılan yakalamayı sayar.'):'')+
  headLog('Ana canlıların beslenmesi')+
  gridLog(['Kaynak','Öğün','Enerji','Pay'],d.meals.map((n,i)=>[foodNames[i],fmt(n),numberLog(d.gain[i]/10000),shareLog(total?d.gain[i]/total:null)]))+
  noteLog('Öğün sayaçları ve alınan enerji ayrı ölçülür. Bir paylaşımlı avda enerji avcılar arasında bölünür.')
}
function resourcesLog(d){
 const w=d.web,c=d.counts,s=w.small
 if(!w.producers)return noteLog('Bu dünyada detaylı besin ağı kaydı bulunmuyor.')
 let html=headLog('Üreticiler')+gridLog(['Kaynak','Yaşayan','Küçüklerin tüketimi'],w.producers.map((n,i)=>[foodNames[i],fmt(n),s.pop?fmt(c['grazed_'+['phyto','algae','grass'][i]]||0):'—']))
 if(s.pop){
  html+=headLog('Küçük grupların bilançosu')+
   gridLog(['Grup','İlk','Son','Doğum','Av','Diğer'],d.causes.map(([a,b,n,v,o,, ,lost],i)=>[foodNames[i+6],fmt(a),fmt(b),fmt(n),fmt(v+o),fmt(lost)]))+
   rowLog('Yüzücülerin yediği zooplankton',fmt(c.minnow_zoo||0))+
   noteLog('Av sütunu ana canlıların ve küçük yüzücülerin yakaladıklarını, diğer sütunu açlık ve yaş kayıplarını içerir.')+
   gridLog(['Grup','Kuşak','Gizlenen','Açlık','Yaş'],d.causes.map((r,i)=>[foodNames[i+6],fmt(s.generation[i]),fmt(s.sheltered?.[i]),s.sheltered?fmt(r[5]):'—',s.sheltered?fmt(r[6]):'—']))
  if(w.guard)html+=headLog('Kalıtsal savunma')+gridLog(['Grup','Kamuflaj','Kaçış','Sürü'],w.guard.map((v,i)=>[foodNames[i+6],...[0,1,2].map(j=>numberLog(v[j],3))]))+
    noteLog('Yaşayanların 0–1 aralığındaki ortalaması. Tükenen gruplar için değer yok.')
  if(w.balance)html+=rowLog('Yer bulamayan bölünme girişimi',fmt(totalLog(d.causes.map(r=>r[8]))))+
   rowLog('Sürü yön değişimi',fmt(c.school_turns||0))
 }
 return html+headLog('Madde döngüsü')+rowLog('Mineral / atık',numberLog(w.minerals)+' / '+numberLog(w.waste))+
  rowLog('Mikrop kütlesi / leş sayısı',numberLog(w.microbes)+' / '+fmt(w.remains))+
  rowLog('Mikroplardan süzülen miktar',numberLog(c.filtered_microbes||0,3))+
  rowLog('Serbest kalan mineral',numberLog(c.released||0,3))
}
function isolationLog(d){
 const c=d.counts,m=d.iso
 if(!m)return noteLog('Bu bölümde henüz yalıtım ölçümü yok. Ölçümler her 100 adımda yapılır.')
 const labels={clusters:'İki ayrışmış grup',assay:'Beklenen yalıtım ≥ %85',contact:'Yeterli eşleşme fırsatı',isolation:'Gözlenen yalıtım ≥ %85',offspring:'İki grupta da soy devamı'}
 let result=headLog(logStates[m.state]||'Ölçüm')+noteLog('Son örnek '+fmt(m.step)+'. adım. Ölçümler her 100 adımda bir güncellenir.')+
  rowLog('Gözlenen yalıtım',shareLog(m.observed,2))+rowLog('Beklenen yalıtım',shareLog(m.expected,2))+
  rowLog('Kesintisiz süre',fmt(m.duration)+' / 1.200')+meterLog(m.duration/1200)+
  Object.entries(labels).map(([k,name])=>rowLog(name,m.flags[k]?'<span class="scopeGood">Sağlandı</span>':'<span class="scopeWarn">Bekliyor</span>')).join('')+
  headLog('Eşleşme fırsatları')+gridLog(['Çift','Deneme','Kabul','Oran'],['A × A','A × B','B × B'].map((label,i)=>[label,fmt(m.tries[i]),fmt(m.yes[i]),shareLog(m.tries[i]?m.yes[i]/m.tries[i]:null)]))+
  rowLog('Farklı çapraz çift',fmt(m.unique))+rowLog('Yetişkin A / B',m.sizes.map(fmt).join(' / '))+
  rowLog('Gruplar arası fark / çekirdek',numberLog(m.gap,3)+' / '+numberLog(m.core,3))+
  noteLog('Eşleşmeler modelin kendi kayan penceresindendir. Temas azlığı ve ölçülemeyen oranlar türleşme sayılmaz.')
 if(d.web.balance?.stage>=4)result+=headLog('Seçili aralıkta coğrafya')+
  rowLog('Üreme alanına yönelme',fmt(c.home_turns||0))+rowLog('Sırtın kestiği yaklaşım',fmt(c.ridge||0))+
  rowLog('Habitat farkıyla kaçan fırsat',fmt(c.habitat_gap||0))+rowLog('Farklı bölgelerden karşılaşma',fmt(c.cross_zone||0))+
  noteLog('Coğrafi engelle karşılaşan adaylar eş reddi olarak yazılmaz.')
 return result
}
function groupsLog(d){
 const w=d.web,forms=d.raw.events.forms
 let html=''
 if(d.animals.some(a=>a[4]!=null)){
  const label=d.iso?.state==='split'?'Tür ':'Ekotip '
  html=headLog('Ana nüfus')+gridLog(['Grup','Canlı','Doğum','Ölüm','Av','Kayıp','Küçük'],d.groups.map((r,i)=>[[label+'A',label+'B',...logForms][i],...r.map(fmt)]))+
   noteLog('Ekotipler ve gövde biçimleri aynı nüfusun iki ayrı dağılımıdır. Bir ortak av, katılan her grupta görünür.')
 }else if(forms)html=gridLog(['Gövde','Canlı'],forms.map((v,i)=>[logForms[i],fmt(v)]))
 if(w.balance?.zones)html+=headLog('Yaşama alanı')+w.balance.zones.map(([a,b],i)=>rowLog(logZones[i],fmt(a)+' / '+fmt(b))+(a+b?meterLog(a/(a+b),true):'')).join('')+noteLog('Yeşil A, sarı B. Sayılar o adımdaki ana canlılara aittir.')
 if(w.diets)html+=headLog('Şu anki beslenme')+gridLog(['Diyet','Canlı'],w.diets.map((n,i)=>[dietNames[i],fmt(n)]))
 if(w.traits)html+=headLog('Ana canlıların özellikleri')+gridLog(['Kalıtsal özellik','Ortalama'],w.traits.map((v,i)=>[['Filtre','Diş','Sindirim','Yumurta arama','Koku','Takip','Sabır','Takım','Tehlike algısı'][i],numberLog(v,3)]))
 return html||noteLog('Bu kayıtta grup verileri yok.')
}

function logPage(s,items,render){
 const size=40
 const pages=Math.max(1,Math.ceil(items.length/size))
 s.page=Math.max(0,Math.min(s.page,pages-1))
 const box='<div class="scopeRow"><button data-page="-1" '+(!s.page?'disabled':'')+'>Önceki</button><span>'+fmt(items.length)+' sonuç · '+(s.page+1)+' / '+pages+'</span><button data-page="1" '+(s.page+1>=pages?'disabled':'')+'>Sonraki</button></div>'
 return box+render(items.slice(s.page*size,s.page*size+size))
}
function individualsLog(s){
 if(s.profile)return specimenView(s.profile)
 const d=s.data,query=s.search
 const matches=d.animals.filter(r=>!query||String(r[0]).includes(query))
 matches.sort((a,b)=>(b[0]===+query)-(a[0]===+query)||b[7]-a[7]||b[8]-a[8]||a[0]-b[0])
 let html=noteLog('Bir kimliği seçerek konumu, kuşağı ve aralık içinde kaydedilmiş son öğünü incele.')
 const row=matches.find(r=>String(r[0])===query)
 if(row){
  const [id,x,y,z,k,f,g,hits,micro,meals,last,parents]=row
  html=headLog((logForms[f]||'Canlı')+' #'+id)+
   rowLog('X / Y / derinlik',[x,y,z].map(x=>numberLog(x,2)).join(' / '))+
   rowLog('Nesil / ekotip',fmt(g)+' / '+(['A','B'][k]||'—'))+
   rowLog('Ebeveynler',parents?parents.map(i=>'#'+i).join(' × '):'Aralıkta yok')+
   rowLog('Ana / küçük av',fmt(hits)+' / '+fmt(micro))+
   rowLog('Son öğün',last?foodNames[last[1]]+' · '+fmt(last[0]):'Aralıkta yok')
  const v=view
  if(!s.archive&&v&&!v.flat&&ocean&&s.at==null)html+='<button data-follow="'+id+'">3B görünümde takip et</button>'
  html+='<button data-history="'+id+'">Bu canlının olaylarını göster</button>'
 }
 return html+logPage(s,matches,batch=>gridLog(['Canlı','Gövde','Nesil','Ana av','Küçük av'],batch.map(([i,,,,,f,g,h,m])=>['<button data-ind="'+i+'">#'+i+'</button>',logForms[f]||'—',fmt(g),fmt(h),fmt(m)])))
}
function eventLog(e){
 const [t,key,a,b,c,d,f]=e
 if(verbs[key])return '#'+a+' · '+verbs[key]+' · '+foodNames[c]+(b?' #'+b:'')+' · '+numberLog(d,2)+' enerji'
 switch(key){
  case 'switch':return '#'+a+' · '+foodNames[b]+' yerine '+foodNames[c]+' tüketti'
  case 'join':return '#'+b+', #'+a+' ile #'+c+' hedefine yöneldi'
  case 'burst':return '#'+a+' kaçış hamlesi yaptı · Avcı #'+b+' · Yakında '+c+' komşu'
  case 'eat':return 'Yüzücü #'+a+' zooplankton #'+b+' yakaladı'
  case 'bud':return foodNames[c+6]+' #'+a+' bölündü · #'+b+' · '+d+'. kuşak'
  case 'lost':return foodNames[b+6]+' #'+a+' · Açlık veya yaş kaybı'
  case 'guard':return '#'+a+' · Kamuflaj / kaçış / sürü '+[b,c,d].map(n=>numberLog(n,3)).join(' / ')
  case 'scrap':return '#'+a+' leşten '+numberLog(b,2)+' birim tüketti'
  case 'anatomy':return '#'+a+' · Sindirim dokusu '+shareLog(b)+' · Boyut '+numberLog(c,2)
  case 'dead':case 'hatched':return (key==='dead'?'Öldü':'Yumurtadan çıktı')+' · #'+e.slice(2).join(', #')
  case 'egg':return '#'+a+' yumurtası · #'+b+' × #'+c+' · '+f+'. nesil'
  case 'mate':return '#'+c+' × #'+d+' · '+(b?'Eşleşme kabul edildi':'Eşleşme reddedildi')
  case 'isolation':return (logStates[a]||'Yalıtım')+' · '+shareLog(b)+' · '+fmt(c)+' adım'
  default:return textLog(key)
 }
}
function eventsLog(s){
 const categories=[null,['pack','pursuit','ambush'],['pack'],['snap','eat'],['join','burst'],['switch'],['hatched','dead','egg','mate'],['isolation'],['guard','lost','bud'],['filter','pluck','graze','raid','scavenge','scrap']]
 const items=s.data.events.filter(e=>{
  const key=e[1]
  if(s.filter&&!categories[s.filter].includes(key))return false
  if(!s.search)return true
  if(key==='isolation')return false
  const ids=['hatched','dead'].includes(key)?e.slice(2):key==='mate'?e.slice(4,6):
    ['join','egg'].includes(key)?e.slice(2,5):['eat','burst','bud'].includes(key)||verbs[key]?e.slice(2,4):[e[2]]
  return ids.some(id=>String(id)===s.search)
 })
 return noteLog('Olayın adımını seçerek o andaki verileri incele. Ortak avda iki avcının öğünleri ayrı listelenir.')+
  logPage(s,items,rows=>rows.map(e=>'<div class="scopeEvent"><button data-jump="'+e[0]+'">'+fmt(e[0])+'</button><span>'+eventLog(e)+'</span></div>').join(''))
}
function recordLog(d){
 const m=d.info
 return headLog('Sinir ağı')+rowLog('Model / iletim turu',(m.brain_mode==='regions'?'Beyin bölgeleri':textLog(m.brain_mode||'Standart'))+' / '+fmt(m.rounds))+
  [['spikes','Ateşleme'],['changed','Değişim'],['consolidated','Pekiştirme'],['pruned','Budama']].filter(([k])=>k in d.pulse).map(([k,v])=>rowLog(v,fmt(d.pulse[k]))).join('')+
  headLog('Deney kaydı')+rowLog('Başlangıç / son kayıt',fmt(d.start)+' / '+fmt(d.last))+
  rowLog('Dünya boyutları',m.shape?.join(' × ')||'—')+rowLog('Dünya tohumu',fmt(m.seed))+
  rowLog('Besin ağı / küçük canlı tohumu',fmt(m.web_seed)+' / '+fmt(m.web2?.seed))+
  rowLog('Sürüm',textLog(m.code?.slice(0,9)))+noteLog('Özet ve olaylar bu kayıt bölümünün sınırları içindedir. Doğrulanmış önceki bölümler arşivden açılabilir.')+
  '<details><summary>Tüm kayıt ayarları</summary><pre>'+textLog(JSON.stringify(m,null,2))+'</pre></details>'+
  '<details><summary>Bu adımın ham sayımları ve olayları</summary><pre>'+textLog(JSON.stringify(d.raw,null,2))+'</pre></details>'+
  '<button id="scopeSave">Görüntülenen veriyi JSON olarak indir</button>'
}
function paintScope(){
 const s=logSession,d=s.data,y=logBody.scrollTop
 const expanded=[...logContent.querySelectorAll('details')].map(e=>e.open)
 const page=[()=>chartLog(s),()=>huntsLog(d),()=>resourcesLog(d),()=>isolationLog(d),()=>groupsLog(d),()=>individualsLog(s),()=>eventsLog(s),()=>recordLog(d)]
 logContent.innerHTML=page[s.tab]()
 logContent.querySelectorAll('details').forEach((e,i)=>e.open=!!expanded[i])
 logBody.scrollTop=y
}
logContent.addEventListener('click',event=>{
 const s=logSession
 if(!s?.data)return
 const d=s.data,chart=event.target.closest('.scopePlot')
 if(chart){
  const rect=chart.getBoundingClientRect()
  const scale=chart.viewBox.baseVal.width
  jumpScope(d.lo+(d.hi-d.lo)*((event.clientX-rect.left)*scale/rect.width-46)/(scale-56))
  return
 }
 const b=event.target.closest('button')
 if(!b)return
 const values=b.dataset
 if(values.page){s.page+=+values.page;logBody.scrollTop=0;paintScope()}
 if(values.jump){jumpScope(+values.jump);if(view?.replay)seekReplay(+values.jump)}
 if(values.person)readSpecimen(+values.person)
 if(values.list)return selectLogTab(5)
 if(values.ind){s.search=values.ind;selectLogTab(5)}
 if(values.history){s.search=values.history;s.filter=0;selectLogTab(6)}
 if(values.follow&&ocean){closeScope();select(+values.follow,true)}
 if(b.id==='scopeSave'){
  const a=document.createElement('a')
  a.href=URL.createObjectURL(new Blob([JSON.stringify(d)],{type:'application/json'}))
  a.download='Lagun-'+d.run+'-'+d.hi+'.json';a.click()
  setTimeout(()=>URL.revokeObjectURL(a.href),2000)
 }
})

async function readSpecimen(ident){
 const s=logSession
 if(!s?.data)return
 clearTimeout(s.timer)
 s.at=s.data.hi
 s.showingLast=false
 ++s.seq
 const token=++s.specSeq
 set('scopeState','Tam kayıt okunuyor')
 set('scopeLive','Sona dön')
 try{
  const v=await api('specimen',{id:s.data.run,at:s.at,archive:s.archive||!!view?.replay,ident})
  if(s!==logSession||s.specSeq!==token)return
  s.profile=v
  logBody.scrollTop=0
  paintScope()
 }catch{if(s===logSession&&token===s.specSeq)notice('Bu tam kayıt açılamadı. Başka bir adımı seçebilirsin.')}
 finally{if(s===logSession&&token===s.specSeq)set('scopeState','Sabit adım')}
}
function brainView(b){
 const inIds=Array.from({length:b.inputs},(_,i)=>i),outIds=Array.from({length:b.outputs},(_,i)=>i+b.inputs)
 const layers=[inIds,[],[],[],outIds]
 b.ids.forEach((id,j)=>layers[b.area?.[j]||2].push(id))
 const points=new Map()
 const cols=[0,1,2,3,4].map(i=>i*90+21)
 const h=230
 layers.forEach((ids,k)=>{
  const n=Math.max(1,Math.ceil(ids.length/18)),stride=Math.ceil(ids.length/n)
  ids.forEach((id,j)=>points.set(id,[cols[k]+(Math.floor(j/stride)-(n-1)/2)*Math.min(13,63/n),16+(j%stride+.5)*(h-27)/stride]))
 })
 let svg='<svg class="networkPlot" role="img" aria-label="Nöron ağı" viewBox="0 0 402 260">'
 for(let i=0;i<b.edges.length;i++){
  const [a,c]=b.edges[i],p=points.get(a),q=points.get(c)
  if(!p||!q||b.cut?.[i])continue
  const stroke=b.weights[i]>=0?'#67e6c2':'#fe9c87'
  svg+='<path d="M'+p.join(' ')+'L'+q.join(' ')+'" stroke="'+stroke+'" opacity=".24" stroke-width="'+Math.min(1.4,.3+Math.abs(b.weights[i])*.26)+'"/>'
 }
 for(const [id,[x,y]] of points){
  const i=b.ids.indexOf(id),f=i>=0&&b.fired[i]
  const color=i<0?(id<b.inputs?'#9fd8fa':'#eee9ff'):f?'#ffdf68':b.sign?.[i]===-1?'#ff9174':'#65ddc7'
  svg+='<circle cx="'+x+'" cy="'+y+'" r="'+(f?4.9:3.3)+'" stroke="#0a2936" stroke-width=".65" fill="'+color+'"><title>#'+id+(i>=0?' · Potansiyel '+numberLog(b.voltage[i],4):'')+'</title></circle>'
 }
 svg+=['Girdi','Duyu','Bağlantı','Motor','Çıktı'].map((name,i)=>'<text x="'+cols[i]+'" y="249" text-anchor="middle" font-size="11" fill="#c2dce4">'+name+'</text>').join('')+'</svg>'
 return headLog('Sinir ağı')+rowLog('İç nöron / etkin bağlantı',fmt(b.ids.length)+' / '+fmt(b.edges.length-(b.cut?.filter(Boolean).length||0)))+svg+
 noteLog('Sarı noktalar son iletim turunda ateşledi. Yeşil çizgiler pozitif, turuncu çizgiler negatif ağırlığı gösteriyor. Budanmış bağlantılar gizli.')+
 rowLog('Karardaki ateşleme / son tur',fmt(b.spikes)+' / '+fmt(b.fired.filter(Boolean).length))+
 rowLog('Sinir maliyeti / ödül',numberLog(b.cost,6)+' / '+numberLog(b.reward,4))+
 '<details><summary>Nöron değerleri</summary>'+gridLog(['No','Bölge','Potansiyel','Eşik','Uyum'],b.ids.map((id,i)=>['#'+id,['—','Duyu','Bağlantı','Motor'][b.area?.[i]||0],numberLog(b.voltage[i],4),numberLog(b.genes[i][1],3),numberLog(b.adapted[i],3)]))+'</details>'+
 '<details><summary>Sinapslar ve gecikmeler</summary>'+gridLog(['Kaynak','Hedef','Ağırlık','Tur','Durum'],b.edges.map(([a,z],i)=>[a,z,numberLog(b.weights[i],4),fmt(b.delay?.[i]),b.cut?.[i]?'Budandı':'Etkin']))+'</details>'
}
function specimenView(v){
 const back='<button data-list="1">Adım listesini göster</button>'
 if(!v.available)return noteLog('Bu günlükte okunabilir tam kayıt yok.')+back
 let out=headLog('Tam kayıt · '+fmt(v.t)+'. adım')+noteLog('Bu bölüm en yakın önceki tam kaydı gösterir. Yeni doğan bireyler bir sonraki tam kayıtta görünebilir.')
 out+='<select aria-label="Tam kayıttaki canlı" id="specPick"><option value="">Birey seç · '+fmt(v.index.length)+' kayıt</option>'+
 v.index.map(([id,type,form])=>'<option value="'+id+'" '+(id===v.id?'selected':'')+'>#'+id+' · '+(type===2?foodNames[6+form]:(type===1?'Yumurta · ':'')+(logForms[form]||'Canlı'))+'</option>').join('')+'</select>'
 if(v.micro){
  const [id,k,x,y,z,angle,e,swim,sense,g,age]=v.micro
  out+=headLog(foodNames[k+6]+' #'+id)+rowLog('Kuşak / yaş',fmt(g)+' / '+fmt(age))+
    rowLog('Enerji',numberLog(e,2))+rowLog('X / Y / derinlik',[x,y,z].map(v=>numberLog(v,2)).join(' / '))+
    rowLog('Yüzme / algı',numberLog(swim,3)+' / '+numberLog(sense,3))
  if(v.guard)out+=rowLog('Kamuflaj / kaçış / sürü',v.guard.map(x=>numberLog(x,3)).join(' / '))
 }else if(v.fields){
  const a=v.fields
  out+=headLog((logForms[a.form]||'Canlı')+' #'+a.id)+
   (v.due?rowLog('Beklenen çıkış',fmt(v.due)):'')+
   rowLog('Ebeveynler',[a.parent,a.second_parent].map(x=>x?'#'+x:'—').join(' × '))+
   rowLog('Nesil / yaş',fmt(a.generation)+' / '+fmt(a.age))+rowLog('Enerji / yedek',numberLog(a.energy)+' / '+numberLog(a.reserve))+
   rowLog('Görüş mesafesi / açı',numberLog(a.sight)+' / '+numberLog(a.fov)+'°')+
   rowLog('Yaşam boyu ana av',fmt(a.kills))
  if(v.brain)out+=brainView(v.brain)
  out+='<details><summary>Bütün kayıtlı özellikler ve genler</summary><pre>'+textLog(JSON.stringify({özellikler:a,genler:v.genes},null,2))+'</pre></details>'
 }else if(v.id!=null)out+=noteLog('Bu kimlik o adımda bulunmuyor. Listeden yaşayan bir bireyi seç.')
 return out+back
}
logContent.addEventListener('change',e=>{if(e.target.id==='specPick')readSpecimen(e.target.value?+e.target.value:null)})
