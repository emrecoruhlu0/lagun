// Render only on request. The map and the perspective camera use the same
// x/z pixel scale and focal plane throughout the handover.
let take, maps
async function prepareDive(s){
 take=s
 maps=await Promise.all(s.maps.map(async src=>{
  const img=new Image();img.src=src;await img.decode();return img
 }))
 cam.meta={}
 for(const f of s.frames)for(const a of f.a)cam.meta[a[0]]={12:a[12]}
 cam.traces.clear();cam.last=null
}
const ramp=(a,b,v)=>clamp((v-a)/(b-a),0,1)
function smooth(a,b,v){
 const x=ramp(a,b,v)
 return x*x*(3-2*x)
}
const blend=(a,b,x)=>a+(b-a)*x
function frameTime(u,hit,end){
 // The camera pauses at the bookends. Ease down to each event, then
 // increase speed as the participants separate. Never interpolate across cuts.
 const a=ramp(.15,.61,u),b=ramp(.645,.85,u)
 const lead=hit<24?1.28:1.80
 return hit*(1-Math.pow(1-a,lead))+(end-hit)*Math.pow(b,1.4)
}
function mapLayer(img,x,y,z,q){
 ctx.fillStyle='#061622';ctx.fillRect(0,0,1920,1080)
 ctx.save()
 ctx.translate(960,540);ctx.scale(z,z);ctx.translate(-x,-y)
 ctx.globalAlpha=1-smooth(.08,.31,q)
 ctx.drawImage(img,0,0)
 ctx.globalAlpha=1
 ctx.drawImage(img,42,110,1500,900,42,110,1500,900)
 ctx.restore()
}
function reticle(x,y,v){
 if(v<=0)return
 ctx.save();ctx.globalAlpha=v;ctx.strokeStyle=mint;ctx.lineWidth=2.4
 ctx.beginPath();ctx.arc(x,y,31+14*v,0,2*Math.PI);ctx.stroke()
 for(let i=0;i<4;i++){
  ctx.save();ctx.translate(x,y);ctx.rotate(Math.PI/2*i)
  ctx.beginPath();ctx.moveTo(0,26);ctx.lineTo(0,54);ctx.stroke();ctx.restore()
 }
 ctx.restore()
}
// A thick school obscures both contacts at 43,001 and 43,004 from every
// camera angle. Split the existing instance matrices into two depth layers.
// The focal animals remain opaque, the rest are labelled as translucent.
let school
function thinSchool(s){
 if(!school){
  const glass=cam.fish.material.clone()
  glass.transparent=true;glass.opacity=.15;glass.depthWrite=false;glass.side=T.FrontSide
  glass.onBeforeCompile=cam.fish.material.onBeforeCompile
  school=cam.morphs.map(body=>instance(body.geometry,glass,slots))
  cam.scene.add(...school)
 }
 const read=[0,0,0,0],kept=[0,0,0,0]
 let eyes=0
 for(const layer of school){layer.count=0;layer.visible=true}
 const matrix=new T.Matrix4(),color=new T.Color()
 cam.visible.forEach(({id},index)=>{
  const form=cam.meta[id][12],body=cam.morphs[form],j=read[form]++
  const active=id===s.actor||id===s.partner||id===97946
  const layer=active?body:school[form],k=active?kept[form]++:layer.count++
  body.getMatrixAt(j,matrix);body.getColorAt(j,color)
  layer.setMatrixAt(k,matrix);layer.setColorAt(k,color)
  if(active)for(let i=0;i<2;i++){
   cam.eyes.getMatrixAt(2*index+i,matrix);cam.eyes.setMatrixAt(eyes++,matrix)
  }
 })
 cam.eyes.count=eyes
 cam.morphs.forEach((body,i)=>body.count=kept[i])
 for(const layer of school){
  layer.instanceMatrix.needsUpdate=true
  if(layer.instanceColor)layer.instanceColor.needsUpdate=true
 }
}
const drawScene=cam.paint.bind(cam)
cam.paint=()=>{
 if(take?.t===43004)thinSchool(take)
 else if(school)for(const layer of school)layer.visible=false
 drawScene()
}
function info(s,f,t,u,fade){
 ctx.save()
 const dark=ctx.createLinearGradient(0,0,0,1080)
 for(const [p,c] of [[0,'#03151ef4'],[.20,'#03151e00'],[.64,'#03151e00'],[.94,'#02121cf7'],[1,'#02121c']])dark.addColorStop(p,c)
 ctx.globalAlpha=fade;ctx.fillStyle=dark;ctx.fillRect(0,0,1920,1080)
 txt(66,72,'L A G Ü N     /     B O Ğ A Z L A R',22,mint,700)
 txt(66,122,s.origin+'    ·    '+fmt(f.n)+' canlı',28,pale,500)
 txt(1852,76,fmt(f.m.t)+'. adım',36,'#f6fbfc',650,true)
 txt(1852,120,s.parent?'ATA KAYDI    /    3B':'YAKIN ÇEKİM    /    3B',19,pale,600,true)
 if(s.t===43004)txt(1852,160,'Çevredeki sürü saydam gösteriliyor',21,pale,500,true)
 const a=f.a.find(a=>a[0]===s.actor),egg=f.e.find(e=>e[0]===s.actor)
 const hud=smooth(.12,.19,u)*smooth(.88,.81,u)
 ctx.globalAlpha=hud
 if(a||egg){
  const values=a?[['Derinlik',fmt(a[3]/100,1)],['Enerji',fmt(a[7]/100,1)]]:[]
  if(a&&!s.parent)values.push(['Oksijen','%'+a[9]],['Yorgunluk','%'+a[10]],['Yara','%'+a[11]])
  panel(66,182,345,130+37*values.length,'#021922cd',12)
  txt(91,228,(a?forms[a[12]]:'Yumurta')+'  #'+s.actor,30,mint,650)
  txt(91,268,a?fmt(a[13])+'. nesil    ·    '+fmt(a[8])+' adımlık':'Çıkışa '+fmt(s.t-f.m.t)+' adım',23,pale)
  values.forEach(([name,value],i)=>{
   const y=318+37*i
   txt(91,y,name,23,pale)
   txt(385,y,value,24,i===4&&a[11]?amber:'#fff',650,true)
  })
  if(a&&moves[a[14]]){
   panel(66,326+37*values.length,345,54,'#021922ca',11)
   txt(91,361+37*values.length,moves[a[14]],23,'#f6fbfc',550)
  }
 }
 badge(s.partner,amber,-1)
 if(s.ally)badge(s.ally,'#d4b7ff',1,true)
 badge(s.actor,mint,1)
 if(s.key==='raid'||egg){
  const e=egg||f.e.find(e=>e[0]===s.partner)
  if(e){
   const p=target(e.slice(1)).project(cam.camera),x=960*(1+p.x),y=540*(1-p.y)
   if(p.z<1&&x>425&&x<1760&&y>175&&y<750){
    ctx.beginPath();ctx.arc(x,y,43,0,Math.PI*2);ctx.lineWidth=2;ctx.strokeStyle='#ffe4a8';ctx.stroke()
    if(!egg)txt(x+55,y+7,'#'+e[0],24,'#fff2c7',700)
   }
  }
 }
 ctx.globalAlpha=fade
 const two=v=>String(v).padStart(2,'0')
 txt(68,844,'D E R İ N E      /      '+two(s.number)+'   —   '+two(s.total),21,mint,700)
 txt(65,922,s.title,61,'#fff',700)
 const line=u>=.61?s.after:u>=.40?s.middle:s.first
 const reveal=Math.min(1,Math.abs(.61-u)*110+.2,Math.abs(.4-u)*110+.2)
 ctx.globalAlpha=fade*reveal
 txt(68,997,line,32,'#edf8f7',500)
 ctx.globalAlpha=fade
 panel(67,1036,1785,3,'#ffffff38',1);panel(67,1036,1785*u,3,mint,1)
 ctx.restore()
}
function shoot(u){
 const s=take,list=s.frames,end=list.length-1,hit=s.t-list[0].m.t
 const t=frameTime(u,hit,end),i=Math.floor(t),k=Math.min(end,i+1),m=t-i,f=list[i],n=list[k]
 const q=clamp(Math.min(u,1-u)/.15,0,1),travel=smooth(.03,1,q)
 const close=smooth(.42,1,q),water=smooth(.22,.54,q)
 const focus=followPoint(s,i).lerp(followPoint(s,k),m)
 const endpoint=target(s.focus[u<.5?0:end])
 if(q<1)focus.lerp(endpoint,1-close)
 const px=792+focus.x*5,py=560+focus.z*5
 const approach=smooth(.02,.54,q)
 const x=blend(960,px,approach),y=blend(540,py,approach)
 const radius=s.radius*(1.23-.26*Math.sin(u*Math.PI))
 const fullRadius=540/Math.tan(cam.camera.fov*Math.PI/360)/5
 const zoom=Math.pow(fullRadius/radius,travel)
 if(water<1)mapLayer(maps[u<.5?0:1],x,y,zoom,q)
 if(water>0){
  cam.focus.set((x-792)/5,focus.y,(y-560)/5)
  cam.radius=fullRadius/zoom
  cam.az=close*(s.az+1.12*(u-.59))
  cam.el=blend(Math.PI/2-.00001,s.el+.115*Math.cos(u*Math.PI),close)
  cam.scene.fog.density=.34/cam.radius
  cam.dietColors=Object.fromEntries(f.a.map(a=>[a[0],a[0]===s.actor?mint:a[0]===s.partner?amber:a[0]===s.ally?'#c5a4ff':s.t===43004&&a[0]===97946?'#e4cafa':'#87a5b2']))
  cam.draw(f,n.contact.length?{...n,a:n.a.concat(n.contact)}:n,m)
  ctx.globalAlpha=water;ctx.drawImage(sea,0,0);ctx.globalAlpha=1
 }
 reticle(960+(px-x)*zoom,540+(py-y)*zoom,smooth(.02,.18,q)*smooth(.64,.4,q))
 if(q>.49)info(s,f,t,u,smooth(.49,.96,q))
 return screenCanvas.toDataURL('image/jpeg',.94).split(',')[1]
}
