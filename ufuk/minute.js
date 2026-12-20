// Coordinates and counters always come from an archived sample. Only adjacent
// samples in the underwater shots are interpolated.
const screenCanvas=document.querySelector('#screen'),sea=document.querySelector('#sea')
const g=screenCanvas.getContext('2d',{alpha:false}),cam=new Ocean(sea,()=>{})
const mint='#90f6d9',gold='#ffb478',ice='#ecf8ff',dim='#b7d5d7',violet='#d7adff'
const shades=[mint,gold,ice,violet]
const num=n=>Math.round(n).toLocaleString('tr-TR')
const lerp=(a,b,u)=>a+(b-a)*u
const ramp=(a,b,t)=>clamp((t-a)/(b-a),0,1)
function ease(a,b,t){const u=ramp(a,b,t);return u*u*(3-2*u)}
const at=(list,u)=>list[Math.round((list.length-1)*clamp(u,0,1))]
const dark='#041720'
function ink(x,y,str,size,color=ice,w=550,align='left',face='"Segoe UI"'){
 g.font=w+' '+size+'px '+face;g.fillStyle=color;g.textAlign=align;g.fillText(str,x,y)
}
function stroke(x1,y1,x2,y2,c,w=2){
 g.strokeStyle=c;g.lineWidth=w;g.beginPath();g.moveTo(x1,y1);g.lineTo(x2,y2);g.stroke()
}
function fade(alpha){
 g.fillStyle='rgba(2,17,28,'+clamp(alpha,0,1)+')';g.fillRect(0,0,1920,1080)
}
function vignette(){
 const grad=g.createLinearGradient(0,0,0,1080)
 for(const [t,c] of [[0,'#031723ee'],[.23,'#03172309'],[.54,'#03172300'],[.94,'#02101bf2'],[1,'#02101bfa']])grad.addColorStop(t,c)
 g.fillStyle=grad;g.fillRect(0,0,1920,1080)
}
let built=null
function terrain(key){
 if(key===built)return
 cam.build(src[key]);built=key
 cam.fit=false;cam.follow=false
 cam.scene.background=new T.Color(0x073542)
 cam.scene.fog=new T.FogExp2(0x073542,.035)
 cam.eggs.material.emissive.setHex(0xffcb75)
 cam.ground.children[0].material.color.setHex(0xbfd5c6)
 cam.ground.children.forEach((obj,i)=>{if(i>0&&(obj.isLine||key==='old'))obj.visible=false})
 cam.last=null
}
const charts={}
function map(key,sample,alpha=1,flat=false,zoom=1,offsetX=0,offsetY=0){
 const [t,points]=sample
 if(!charts[key]){
  let atlas={...src[key].atlas,pixels:key==='old'?14:8}
  for(const k of ['zone','relief'])atlas[k]=Uint8Array.from(atob(atlas[k]),v=>v.charCodeAt(0))
  charts[key]=paintShelf(key==='old'?17:53127,atlas)
 }
 const w=src[key].atlas.w,h=src[key].atlas.h
 g.save();g.globalAlpha=alpha;g.translate(960,540);g.scale(zoom,zoom);g.translate(-offsetX,-offsetY)
 g.drawImage(charts[key],-960,-576,1920,1152)
 g.fillStyle='#0323334f';g.fillRect(-960,-576,1920,1152)
 for(const p of points){
  let x=p[0]*19.2/w-960,y=p[1]*11.52/h-576
  if(flat)animal(g,x,y,p[2]/100,p[3]*.07,mint,.02,false,false)
  else{disk(g,x,y,5.8,'#022135ba');disk(g,x,y,4.1,'#e0fff4')}
 }
 g.restore();return t
}
function shifted(f){
 // The older reef occupies 150 x 90. Centre it in the camera's 300 x 180 coordinates.
 if(!f.local){
  for(const name of ['a','b','e','s']){
   const i=+(name==='a'||name==='e'),k=i?100:10
   for(const a of f[name]){a[i]+=75*k;a[i+1]+=45*k}
  }
  f.local=true
 }
 return f
}
function point(a){return new V(a[1]/100-150,-a[3]/100,a[2]/100-90)}
function dive(key,meta,u,radius,az,el,focus,colors={},groups=false){
 const list=src[key],t=clamp(u,0,1)*(list.length-1),i=Math.floor(t),m=t-i
 const f=list[i],n=list[Math.min(i+1,list.length-1)]
 cam.meta=src[meta];cam.groups=groups;cam.overlay=true
 cam.dietColors=Object.fromEntries(f.a.map(a=>[a[0],colors[a[0]]||'#87abb9']))
 if(built==='old'){shifted(f);shifted(n)}
 if(focus instanceof V)cam.focus.copy(focus)
 else{
  const pts=j=>focus.map(id=>list[j].a.find(a=>a[0]===id)||list[j].e.find(e=>e[0]===id)).filter(Boolean).map(point)
  const center=j=>{
   const points=pts(j)
   if(!points.length)throw Error('Missing focus '+key+' '+j)
   return points.reduce((v,p)=>v.add(p),new V()).divideScalar(points.length)
  }
  const smooth=j=>center(j).multiplyScalar(.6).addScaledVector(center(Math.max(0,j-1)),.2).addScaledVector(center(Math.min(list.length-1,j+1)),.2)
  cam.focus.copy(smooth(i)).lerp(smooth(Math.min(i+1,list.length-1)),m)
 }
 cam.az=az;cam.el=el;cam.radius=radius;cam.scene.fog.density=.35/radius
 cam.draw(f,n.target?{...n,a:n.a.concat([n.target])}:n,m)
 g.drawImage(sea,0,0)
 return f.m.t
}
function title(top,main,sub='',color=mint){
 ink(76,791,top,28,color,650)
 ink(72,884,main,76,'#f6fbf6',600)
 if(sub)ink(76,946,sub,34,'#d4e6ec',450)
}
function slate(t,place,step){
 ink(78,84,'L A G Ü N',30,mint,700)
 stroke(272,55,272,91,'#78bfb9',2)
 ink(303,85,place,30,ice,550)
 ink(1842,86,num(step)+'. adım',34,ice,650,'right')
 stroke(78,1013,1842,1013,'#bcece85a',3)
 stroke(78,1013,78+1764*step/200000,1013,mint,4)
 disk(g,78+1764*step/200000,1013,6,mint)
}
function graph(series,step,a,b,max,cutoff){
 const X=t=>105+(t-a)/(b-a)*1710,Y=n=>788-447*n/max
 g.lineWidth=2
 for(const y of [0,max/2,max]){
  stroke(105,Y(y),1815,Y(y),'#9ad5d230',1.8)
  ink(104,Y(y)-10,(cutoff?'%':'')+num(y),22,dim,550)
 }
 if(cutoff){
  g.setLineDash([8,10]);stroke(105,Y(cutoff),1815,Y(cutoff),gold,2);g.setLineDash([])
  ink(1814,Y(cutoff)-9,'Yalıtım eşiği   %85',25,gold,600,'right')
 }
 const rows=series.filter(([t])=>t<=step&&t>=a)
 const [time,n]=rows.at(-1)
 g.beginPath();g.moveTo(X(rows[0][0]),Y(rows[0][1]))
 for(const [t,v] of rows)g.lineTo(X(t),Y(v))
 g.strokeStyle=mint;g.lineWidth=4;g.lineJoin='round';g.stroke()
 g.lineTo(X(time),Y(0));g.lineTo(X(a),Y(0));g.closePath()
 const tint=g.createLinearGradient(0,350,0,788);tint.addColorStop(0,'#58f3c54a');tint.addColorStop(1,'#58f3c504')
 g.fillStyle=tint;g.fill()
 disk(g,X(time),Y(n),15,'#bfffff45');disk(g,X(time),Y(n),8,mint)
 ink(105,835,num(a),26,dim);ink(1815,835,num(b)+'. adım',26,dim,550,'right')
 return n
}
let previousStep=0
function drawMinute(t){
 let step,place='Sırtlar Denizi'
 g.fillStyle=dark;g.fillRect(0,0,1920,1080)
 if(t<5.2){
  const f=at(src.flat,ramp(1.25,5.2,t))
  step=map('old',f,1,true,1+.28*(1-ease(0,3,t)))
  vignette()
  if(t<3.1)title('Sırtlar Denizi   /   116 kurucu','İki yüz bin adım','Bir topluluk iki ayrı türe dönüşebilir mi?')
  else title('İki boyutlu dünya',num(f[1].length)+' canlı','Arşivden hızlandırılmış görüntüler')
 }else if(t<10.8){
  terrain('old')
  const u=ramp(5.2,10.8,t),q=ease(.03,.91,u)
  step=dive('entry','oldMeta',u,175*Math.pow(.16,q),.5*q,1.568-.94*q,new V(-3*q,-9,4*q),{},true)
  if(u<.3)map('old',src.flat.at(-1),1-ease(.01,.28,u),true,1+.33*q)
  vignette();title('18.000. adım   /   465 canlı','İlk dalış','Artık yüzey ile dip arasında hareket edebiliyorlar.')
 }else if(t<15.5){
  terrain('old')
  const u=ramp(10.8,15.5,t)
  step=dive('depth','oldMeta',u,44,.3+.31*u,.24,new V(-4,-9+3*Math.cos(Math.PI*u),4),{},true)
  vignette();title('İki beslenme biçimi','Yüzey ve dip','Turuncu grup yüzeye, mavi grup dibe daha yakın.')
 }else if(t<21.5){
  const time=t<17.45?36400:t<18.9?lerp(36400,38100,ramp(17.45,18.9,t)):lerp(38100,45000,ease(19.9,21.5,t))
  step=Math.round(time/100)*100
  map('old',src.oldMap.find(f=>f[0]===step));fade(.88)
  const n=graph(src.isolation,step,34500,45000,100,85)
  ink(102,234,'Gözlenen üreme yalıtımı',56,ice,600)
  ink(1815,234,'%'+n.toLocaleString('tr-TR',{maximumFractionDigits:1}),66,mint,650,'right')
  ink(103,932,step<38100?'36.400   /   Modelin türleşme koşulları sağlandı.':'38.100   /   Yalıtım yeniden eşiğin altına indi.',40,ice,550)
 }else if(t<23.8){
  const small=t<22.35, f=small?at(src.oldMap.slice(86),ramp(21.5,22.35,t)):at(src.mids,ramp(22.35,23.8,t))
  step=map(small?'old':'horizon',f)
  if(!small)place='Ufuk Denizi'
  vignette();title('Zaman atlaması',num(f[1].length)+' canlı')
 }else if(t<25.8){
  place='Ufuk Denizi';terrain('horizon')
  const u=ramp(23.8,25.8,t)
  step=dive('shapes','shapesMeta',.83+.17*u,16,-.1+u*.4,.85,[12475],{12475:mint})
  vignette();title('Vatoz   /   #12475','Dört gövde biçimi','Ok, vatoz, şerit ve balon')
 }else if(t<31.2){
  terrain('horizon');place='Ufuk Denizi'
  const u=ramp(25.8,31.2,t),q=ease(0,.29,u)
  const progress=u<.67?.75*(1-(1-u/.67)**1.35):.75+.25*ramp(.70,1,u)
  step=dive('pack','packMeta',progress,lerp(38,14.8,q),-.75+.62*u,1.36-.52*q,[14145,14316],{14145:mint,14316:violet,14522:gold})
  vignette();title('Besin ağı   /   #14145 ve #14316',step<77618?'İki avcı, tek hedef':'Av paylaşıldı',
      step<77618?'Turuncu balon balığını izleyin.':'İki avcı da aynı avdan enerji aldı.')
 }else if(t<36){
  const late=t>=32.52, u=late?ramp(32.52,36,t):ramp(31.2,32.52,t)
  const f=at(late?src.newMap:src.webMap,late?ease(.23,.91,u):u)
  step=map(late?'straits':'horizon',f)
  place=late?'Boğazlar Denizi':'Ufuk Denizi'
  vignette()
  if(t>35.63){
   const egg=point(src.birth[0].e.find(a=>a[0]===38794))
   g.strokeStyle=mint;g.lineWidth=3;g.beginPath()
   g.arc(960+6.4*egg.x,540+6.4*egg.z,62-30*ease(35.63,36,t),0,2*Math.PI);g.stroke()
  }
  if(late)title('100.000. adımda harita değişti','Boğazlar Denizi',num(f[1].length)+' canlı')
  else title('Hızlandırılmış kayıt','Ufuk Denizi')
 }else if(t<46.6){
  terrain('straits');place='Boğazlar Denizi'
  const colors={38794:mint,37559:gold,38942:violet}
  if(t<39.8){
   const u=ramp(36,39.8,t),q=ease(36,37.46,t),aim=ease(36,36.96,t)
   const egg=point(src.birth[0].e.find(a=>a[0]===38794))
   const zoom=Math.pow(267.61/9.5,q)
   const focus=aim===1?[38794]:new V(aim*egg.x,egg.y,aim*egg.z)
   step=dive('birth','familyMeta',ramp(36.72,39.8,t),267.61/zoom,.38*u*q,1.57-.59*q,focus,colors)
   if(t<36.75)map('straits',src.newMap.at(-1),1-ease(36.23,36.75,t),false,zoom,aim*egg.x*6.4,aim*egg.z*6.4)
   vignette();title('219. nesil   /   #38794',step<151007?'Bir yumurtanın içinde':'Küçük bir vatoz')
  }else if(t<43.3){
   const u=ramp(39.8,43.3,t)
   step=dive('hunt','familyMeta',u<.64?13/19*ramp(0,.64,u):13/19+6/19*ramp(.69,1,u),
    14,.4+.46*u,1.02,[38794],colors)
   vignette();title('Vatoz   /   #38794',step<151132?'Avın peşinde':'125 adımlık avcı',
    step<151132?'Turuncu balon balığına yaklaşıyor.':'İlk büyük avını yakaladı.')
  }else{
   const u=ramp(43.3,46.6,t)
   step=dive('child','familyMeta',u,15,1.26-.5*u,.96,[38794,38942],colors)
   vignette();title('Vatoz   /   #38794 ve yavrusu',step<151381?'Bir kuşak daha':'220. nesil',
     step<151381?'Turkuaz vatoz bu yumurtanın ebeveynlerinden biri.':'Mor yavrunun numarası 38942.',violet)
  }
 }else if(t<53.4){
  place='Boğazlar Denizi'
  const time=t<49?lerp(160000,178232,ramp(46.6,49,t)):t<50?178232:t<51.2?lerp(178232,181157,ramp(50,51.2,t)):
   t<52.1?181157:lerp(181157,181672,ramp(52.1,53.4,t))
  const f=src.lastMap.reduce((a,b)=>Math.abs(a[0]-time)<Math.abs(b[0]-time)?a:b)
  step=map('straits',f);fade(.86)
  graph(src.pop,step,160000,182000,500)
  ink(105,230,'Nüfus dalgalanması',56,ice,600)
  ink(1815,230,num(f[1].length)+' canlı',64,mint,650,'right')
  ink(105,932,step<178232?'Son kırk bin adımın başında':step<181157?'Zirve   /   474 canlı':step===181157?'En düşük sayı   /   67 canlı':'Nüfus yeniden büyüyor.',40,ice,550)
 }else{
  place='Boğazlar Denizi';terrain('straits')
  if(t<54.26){
   step=map('straits',at(src.lastMap.filter(f=>f[0]>=181672&&f[0]<199940),ramp(53.4,54.26,t)));vignette()
  }else{
   const u=ramp(54.26,60,t)
   step=dive('ending','endMeta',ease(0,.69,u),16+u*3,-1.53+.98*u,.93-.25*u,[66359],{66359:mint})
   vignette()
   if(t<56.5)title('Vatoz   /   #66359','Son sayım')
   else title('200.000. adım   /   172 canlı ve 1 yumurta','En ileri kuşak 333','Kalıcı bir tür ayrımı doğrulanmadı.')
  }
 }
 if(!Number.isFinite(step)||step<previousStep)throw Error('Invalid clock at '+t)
 previousStep=step
 slate(t,place,step)
 for(const cut of [10.8,15.5,21.5,22.35,23.8,25.8,31.2,32.52,39.8,43.3,46.6,53.4,54.26]){
  if(Math.abs(t-cut)<.13)fade(.55*(1-Math.abs(t-cut)/.13))
 }
 fade(1-ease(0,.38,t)+ease(59.62,60,t))
 return screenCanvas.toDataURL('image/jpeg',.95).split(',')[1]
}
