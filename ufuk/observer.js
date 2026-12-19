// This file is delivered with the on-demand 3D bundle, never with the map.
class JournalOcean extends Ocean {
  constructor(canvas,pick,terrain,colors){
    super(canvas,pick)
    this.depthColor=z=>colors[Math.min(3,Math.floor(z/7.5))]
    this.renderer.setPixelRatio(Math.min(devicePixelRatio,1))
    this.plants=false
    this.resize()
    const before=quality
    try{
      quality='lite'
      this.build(terrain)
    }finally{quality=before}
    // A close following camera makes square vent particles obscure animals.
    const sprite=document.createElement('canvas')
    sprite.width=sprite.height=32
    const pen=sprite.getContext('2d'),fog=pen.createRadialGradient(16,16,0,16,16,16)
    fog.addColorStop(0,'rgba(255,255,255,.85)')
    fog.addColorStop(1,'rgba(255,255,255,0)')
    pen.fillStyle=fog;pen.fillRect(0,0,32,32)
    this.ground.traverse(point=>{
      if(point.isPoints&&!point.material.map){
        point.material.map=new T.CanvasTexture(sprite)
        point.material.needsUpdate=true
      }
    })
    this.zoom(.65)
  }
  paint(){
    super.paint()
    if(this.radius&&this.markHunt)this.markHunt()
  }
  present(record,prior){
    if(record.step===this.current?.m.t)return
    const prev=this.current
    const old=new Map((prior?.positions||[]).map(row=>[row[0],row]))
    const headings=this.headings||new Map()
    this.headings=new Map()
    // Positions are recorded, orientation is an estimate from adjacent samples.
    // Do not assign age, form, genotype or energy to these location markers.
    const a=record.positions.map(([id,x,y,z])=>{
      const last=old.get(id)
      let angle=headings.get(id)??0,vz=0
      if(last&&record.step===prior.step+1){
        const dx=wrapped(x-last[1],300),dy=wrapped(y-last[2],180)
        if(Math.hypot(dx,dy)>.025)angle=Math.atan2(dy,dx)
        vz=z-last[3]
      }
      this.headings.set(id,angle)
      return [id,Math.round(x*100),Math.round(y*100),Math.round(z*100),angle*100,vz*100,115]
    })
    const current=this.current={m:{t:record.step},a,b:[],e:[],s:[]}
    cancelAnimationFrame(this.anim)
    const now=performance.now(),elapsed=now-(this.received||now)
    this.received=now
    if(!prev||record.step!==prev.m.t+1||elapsed>2200||elapsed<90||document.hidden||
       matchMedia('(prefers-reduced-motion: reduce)').matches){
      this.draw(current)
      return
    }
    const duration=Math.min(600,elapsed*.75)
    let lastPaint=now-60
    const blend=t=>{
      if(this.retired)return
      if(document.hidden)return
      if(t>=now+duration){this.draw(current);return}
      if(t-lastPaint>=50){
        this.draw(prev,current,Math.max(0,(t-now)/duration))
        lastPaint=t
      }
      this.anim=requestAnimationFrame(blend)
    }
    this.anim=requestAnimationFrame(blend)
  }
}
function releaseOcean(scene){
  scene.retired=true
  cancelAnimationFrame(scene.anim)
  scene.observer.disconnect()
  const objects=new Set()
  scene.scene.traverse(o=>{
    if(o.isInstancedMesh)objects.add(o)
    if(o.geometry)objects.add(o.geometry)
    if(o.material)objects.add(o.material)
    if(o.material?.map)objects.add(o.material.map)
  })
  for(const item of objects)item.dispose()
  scene.scene.clear()
  scene.renderer.dispose()
  scene.renderer.forceContextLoss()
}
