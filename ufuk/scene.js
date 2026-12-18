let quality='normal'
const slots=4096
const full=2*Math.PI, clamp=(v,l,h)=>Math.max(l,Math.min(h,v))
const bands=['#ffb465','#ffe882','#79f3da','#70caff','#a39bff','#ef9eff']
const T=THREE, V=T.Vector3
function band(z){return bands[clamp(Math.floor(z/5),0,5)]}
function wrapped(d,n){return d>n/2?d-n:d< -n/2?d+n:d}
function fishShape(form=-1){
  // Tapered rings around the long axis. Positive local X is the snout.
  const rings=form===1?[[-1.57,.025,.025],[-.65,.06,.08],[-.43,.105,.31],[-.18,.15,.48],[.13,.2,.54],[.45,.148,.37],[.7,.06,.14],[.76,.01,.012]]:
    form===2?[[-1.64,.02,.015],[-1.32,.068,.05],[-.85,.105,.081],[-.31,.15,.104],[.05,.173,.142],[.54,.166,.134],[.85,.11,.084],[.97,.015,.024]]:
    form===3?[[-.67,.088,.064],[-.5,.289,.22],[-.23,.49,.43],[.09,.54,.47],[.34,.46,.39],[.52,.32,.25],[.63,.076,.096]]:
    form===0?[[-.99,.045,.058],[-.6,.13,.10],[-.14,.197,.16],[.19,.24,.191],[.44,.194,.146],[.78,.112,.10],[1,.012,.015]]:
    [[-.87,.065,.055],[-.56,.14,.105],[-.18,.276,.17],[.18,.31,.23],[.46,.232,.193],[.64,.125,.103],[.70,.01,.009]]
  const p=[],c=[],ix=[]
  const vert=(x,y,z,h)=>{p.push(x,y,z);c.push(h,h,h);return p.length/3-1}
  for(let i=0;i<rings.length;i++){
    const [x,h,w]=rings[i]
    for(let k=0;k<10;k++){
      let a=k*full/10,j=vert(x,Math.sin(a)*h,w*Math.cos(a),k===0||k===5?1.6:(k<5?.8:1.14))
      if(form!==-1){
        const shade=k>=6?1.48:k===0||k===5?.55:k===2||k===3?.83:1.05
        const stripe=(form===2&&i%2===1)||(form===3&&(i+k)%4===1)
        c.splice(-3,3,shade*(stripe?.44:1),shade*(stripe?.55:1),shade*(stripe?.72:1))
      }
      if(i){let n=k===9?j-9:j+1;ix.push(j-10,j,n,n-10,j-10,n)}
    }
  }
  function fin(a,b,c0,d,s=.84){
    let i=vert(...a,s),j=vert(...b,s*.75),k=vert(...c0,s*1.15),l=vert(...d,s)
    ix.push(i,j,k,i,k,l)
  }
  if(form===1){
    for(let s of [-1,1]){
      fin([.6,.04,s*.14],[.01,.07,s*1.34],[-.43,-.04,s*.88],[-.5,0,s*.07],1.18)
      fin([-.29,.04,s*.27],[-.78,.04,s*.42],[-.6,-.06,s*.12],[0,.07,s*.2],.85)
    }
    fin([-.42,.05,0],[-.97,.26,0],[-1.13,.09,0],[-1.54,0,0])
  }else if(form===2){
    fin([.4,.1,0],[-.29,.29,0],[-1.64,.14,0],[-1.55,-.04,0],1.41)
    fin([-1.1,0,0],[-1.76,.14,0],[-1.81,-.095,0],[-.46,-.18,0])
    for(let s of [-1,1])fin([.46,.08,s*.09],[.14,.03,s*.32],[.03,0,s*.29],[.34,-.04,s*.13])
  }else if(form===3){
    fin([-.54,.02,0],[-.99,.27,0],[-1.04,-.2,0],[-.54,-.05,0],1.35)
    fin([-.11,.4,0],[-.41,.62,0],[-.52,.5,0],[-.47,.22,0])
    for(let s of [-1,1])fin([.22,.01,s*.38],[-.08,-.06,s*.66],[-.36,-.14,s*.5],[-.23,-.09,s*.22],1.48)
  }else if(form===0){
    fin([-.83,0,0],[-1.38,.51,0],[-1.16,0,0],[-1.36,-.5,0])
    fin([.31,.18,0],[-.28,.59,0],[-.2,.16,0],[-.52,.09,0])
    for(let s of [-1,1])fin([.33,.01,s*.1],[-.36,-.01,s*.53],[-.49,-.08,s*.47],[-.02,-.07,s*.09])
  }else{
  fin([-.77,.03,0],[-1.32,.39,.03],[-1.2,0,0],[-1.32,-.39,-.04])
  fin([-.8,.06,0],[-.48,.45,0],[.06,.28,0],[-.45,.12,0],.73)
  for(let s of [-1,1])fin([.28,.01,s*.15],[-.03,-.08,s*.46],[-.38,-.12,s*.48],[-.15,-.09,s*.11])
  }
  const geo=new T.BufferGeometry()
  geo.setAttribute('position',new T.Float32BufferAttribute(p,3))
  geo.setAttribute('color',new T.Float32BufferAttribute(c,3))
  geo.setIndex(ix);geo.computeVertexNormals()
  return geo
}
function instance(g,m,n){
  const obj=new T.InstancedMesh(g,m,n)
  obj.frustumCulled=false
  obj.instanceMatrix.setUsage(T.DynamicDrawUsage)
  obj.count=0
  return obj
}
function line(points,color,alpha=1){
  return new T.Line(new T.BufferGeometry().setFromPoints(points),
    new T.LineBasicMaterial({color,transparent:true,opacity:alpha,depthWrite:false}))
}
class Ocean{
  constructor(canvas,pick){
    this.canvas=canvas
    this.pick=pick
    this.renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:true,powerPreference:'high-performance'})
    this.renderer.setPixelRatio(Math.min(devicePixelRatio,1.30))
    this.scene=new T.Scene()
    this.camera=new T.PerspectiveCamera(35,1,.12,1500)
    this.scene.add(new T.HemisphereLight(0xeafaff,0x4e9bc8,1.92))
    this.sun=new T.DirectionalLight(0xfff3d4,2.2)
    this.sun.position.set(-60,100,30);this.scene.add(this.sun)
    this.focus=new V(0,-13,0)
    this.tmp=new T.Object3D()
    this.fish=instance(fishShape(),new T.MeshStandardMaterial({vertexColors:true,roughness:.5,side:T.DoubleSide}),slots)
    this.food=instance(new T.IcosahedronGeometry(1,0),new T.MeshBasicMaterial(),3752+slots*2)
    this.eggs=instance(new T.IcosahedronGeometry(.48,1),new T.MeshStandardMaterial({color:0xfffced,emissive:0x999066}),slots)
    this.eyes=instance(new T.SphereGeometry(.057,6,4),new T.MeshBasicMaterial({color:0x022032}),slots*2)
    this.phase={value:0}
    this.fish.material.onBeforeCompile=shader=>{
      shader.uniforms.phase=this.phase
      shader.vertexShader='uniform float phase;\n'+shader.vertexShader.replace('#include <begin_vertex>',`
      #include <begin_vertex>
      float waving=sin(phase+float(gl_InstanceID)*1.93+position.x*2.75);
      transformed.z+=.25*waving*smoothstep(.22,1.4,-position.x);
      transformed.y+=.08*waving*smoothstep(.26,.48,abs(position.z));
      `)
    }
    this.morphs=[0,1,2,3].map(k=>instance(fishShape(k),this.fish.material,slots))
    this.scene.add(this.fish,this.food,this.eggs,this.eyes,...this.morphs)
    this.halo=new T.Mesh(new T.RingGeometry(1.58,1.65,64),new T.MeshBasicMaterial({color:0xffffff,side:T.DoubleSide,transparent:true,opacity:.85,depthTest:false}))
    this.halo.renderOrder=3
    this.scene.add(this.halo)
    this.tracks=new T.LineSegments(new T.BufferGeometry(),new T.LineBasicMaterial({transparent:true,opacity:.56,vertexColors:true}))
    this.tracks.frustumCulled=false
    this.scene.add(this.tracks)
    this.traces=new Map()
    this.plants=true;this.trails=false
    this.bind()
    this.resize()
    this.observer=new ResizeObserver(()=>this.resize())
    this.observer.observe(canvas)
  }
  resize(){
    let w=this.canvas.clientWidth,h=this.canvas.clientHeight
    if(!w||!h)return
    this.camera.aspect=w/h;this.camera.updateProjectionMatrix()
    this.renderer.setSize(w,h,false)
    if(this.fit)this.home(this.pose)
    else this.paint()
  }
  home(pose='orbit'){
    this.pose=pose;this.fit=true;this.follow=false
    this.focus.set(0,pose==='orbit'?-28:-14,0)
    this.az=pose==='orbit'?.31:0
    this.el=pose==='orbit'?.645:pose==='top'?1.569:.10
    let aspect=this.camera.aspect
    this.radius=1.94*Math.max(pose==='orbit'?219:174,(pose==='orbit'?337:301)/aspect)
    if(pose==='top')this.radius=Math.max(374,550/aspect)
    this.paint()
  }
  bind(){
    const c=this.canvas
    let drag
    c.addEventListener('pointerdown',e=>{
      c.setPointerCapture(e.pointerId)
      drag={x:e.clientX,y:e.clientY,ox:e.clientX,oy:e.clientY,pan:e.button===2||e.shiftKey}
    })
    c.addEventListener('pointermove',e=>{
      if(!drag)return
      const dx=e.clientX-drag.x,dy=e.clientY-drag.y
      if(drag.pan){
        let s=.0016*this.radius
        this.focus.add(new V(-dx*s,dy*s,0).applyQuaternion(this.camera.quaternion));this.follow=false
      }else{
        this.az-=dx*.008;this.el=clamp(this.el+dy*.007,.045,1.569)
      }
      drag.x=e.clientX;drag.y=e.clientY;this.fit=false;this.paint()
    })
    c.addEventListener('pointerup',e=>{
      if(drag&&!drag.pan&&Math.hypot(e.clientX-drag.ox,e.clientY-drag.oy)<4)this.hit(e)
      drag=null
    })
    c.onpointercancel=()=>drag=null
    c.oncontextmenu=e=>e.preventDefault()
    c.addEventListener('wheel',e=>{e.preventDefault();this.zoom(Math.exp(clamp(e.deltaY,-250,250)*.0017))},{passive:false})
  }
  zoom(f){
    this.fit=false;this.radius=clamp(this.radius*f,6,1250);this.paint()
  }
  hit(e){
    const b=this.canvas.getBoundingClientRect(),x=e.clientX-b.left,y=e.clientY-b.top
    let best=16,id=null
    for(let a of this.visible||[]){
      const v=a.pos.clone().project(this.camera)
      if(v.z<0||v.z>1)continue
      const d=Math.hypot((v.x+1)*b.width/2-x,(1-v.y)*b.height/2-y)
      if(d<best){best=d;id=a.id}
    }
    this.pick(id,false)
  }
  select(id,focus){
    this.id=id;this.follow=!!(id&&focus)
    if(this.follow){
      this.fit=false;this.radius=23;this.el=.28
    }
    this.paint()
  }
  build(data){
    if(this.ground){
      this.scene.remove(this.ground)
      this.ground.traverse(o=>{o.geometry?.dispose();o.material?.map?.dispose();o.material?.dispose();o.dispose?.()})
    }
    this.id=null;this.visible=[];this.traces.clear();this.last=null
    const group=this.ground=new T.Group(),atlas={...data.atlas}
    this.scene.add(group)
    const w=atlas.w,h=atlas.h
    for(const k of ['relief','zone'])atlas[k]=Uint8Array.from(atob(atlas[k]),c=>c.charCodeAt(0))
    atlas.pixels=quality==='high'?12:quality==='lite'?6:8
    const tex=new T.CanvasTexture(paintShelf(53127,atlas))
    tex.flipY=false;tex.colorSpace=T.SRGBColorSpace;tex.anisotropy=4
    const z=(i,j)=>-data.bed[j%h][i%w]/100
    const mesh=new T.BufferGeometry(),pts=[],uv=[],idx=[]
    for(let j=0;j<=h;j++)for(let i=0;i<=w;i++){
      pts.push(i-w/2,z(i,j),j-h/2)
      uv.push(i/w,j/h)
      if(i<w&&j<h){
        let a=j*(w+1)+i,b=a+1,c=a+w+1,d=c+1
        idx.push(a,c,b,b,c,d)
      }
    }
    mesh.setAttribute('position',new T.Float32BufferAttribute(pts,3))
    mesh.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
    mesh.setIndex(idx);mesh.computeVertexNormals()
    const land=new T.Mesh(mesh,new T.MeshStandardMaterial({map:tex,roughness:.96,side:T.DoubleSide}))
    group.add(land)
    // Cutaway strata close the exposed edge of the bathymetric mesh.
    const edge=[]
    for(let i=0;i<w;i++)edge.push([i,0])
    for(let i=0;i<h;i++)edge.push([w,i])
    for(let i=w;i>0;i--)edge.push([i,h])
    for(let i=h;i>=0;i--)edge.push([0,i])
    const side=[],tint=[],si=[],border=[]
    for(let [x,y] of edge){
      let b=z(x,y),i=side.length/3
      border.push(new V(x-w/2,b+.04,y-h/2))
      side.push(x-w/2,b,y-h/2,x-w/2,-32,y-h/2)
      tint.push(.035,.146,.147,.004,.017,.042)
      if(i)si.push(i-2,i-1,i,i,i-1,i+1)
    }
    const wall=new T.BufferGeometry()
    wall.setAttribute('position',new T.Float32BufferAttribute(side,3))
    wall.setAttribute('color',new T.Float32BufferAttribute(tint,3))
    wall.setIndex(si)
    group.add(new T.Mesh(wall,new T.MeshBasicMaterial({vertexColors:true,side:T.DoubleSide})))
    group.add(line(border,0x93ffdb,.40))
    const rim=y=>[[-150,-90],[150,-90],[150,90],[-150,90],[-150,-90]].map(([x,z])=>new V(x,y,z))
    group.add(line(rim(0),0x93eaff,.46),line(rim(-32),0x5292ab,.31))
    for(let v of rim(0).slice(0,4)){
      group.add(line([v,new V(v.x,-32,v.z)],0x75d9ed,.27))
      for(let i=5;i<=30;i+=5)group.add(line([new V(v.x,-i,v.z),new V(v.x+1.4*Math.sign(v.x),-i,v.z)],0x9cd6e4,.57))
    }
    
    
    const water=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({color:0x62dbee,transparent:true,opacity:.046,side:T.DoubleSide,depthWrite:false}))
    water.rotation.x=-Math.PI/2;group.add(water)
    let seed=53127
    const rand=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296)
    // Low-poly fronds and branching corals are scenery, with no collision volume.
    const leaves=instance(new T.ConeGeometry(.15,1,5),new T.MeshLambertMaterial(),8500)
    const color=new T.Color(),o=this.tmp
    const count=quality==='high'?6400:quality==='lite'?750:3900
    for(let k=0;k<count&&leaves.count<8497;k++){
      let i=Math.floor(rand()*w),j=Math.floor(rand()*h),biome=atlas.zone[j*w+i]
      if(biome!==2&&biome!==3)continue
      let height=biome===2?1+rand()*2.5:.6+rand()*1.15
      for(let n=-1;n<=1;n++){
        o.position.set(i-150+.2*n,z(i,j)+height*.33,j-90)
        o.rotation.set(rand()*.4,-rand(),n*.35)
        o.scale.set(.8,height*(.8+.4*rand()),1)
        o.updateMatrix()
        leaves.setMatrixAt(leaves.count,o.matrix)
        color.set(biome===2?(rand()>.5?0x40b885:0x118672):(rand()>.5?0xed816e:0xfeaf78))
        leaves.setColorAt(leaves.count++,color)
      }
    }
    group.add(leaves)
    const clouds=[]
    for(const [x,y] of atlas.vents){
      for(let i=-1;i<=1;i++){
        let h=i?1.8:3.2
        let vent=new T.Mesh(new T.CylinderGeometry(.55,1.1,h,8),new T.MeshStandardMaterial({color:0x513943}))
        vent.position.set(x-150+1.2*i,z(x+i,y)+h*.4,y-90);group.add(vent)
        let glow=new T.Mesh(new T.TorusGeometry(.43,.105,6,12),new T.MeshBasicMaterial({color:0xffb46b}))
        glow.position.copy(vent.position);glow.position.y+=h/2;glow.rotation.x=Math.PI/2;group.add(glow)
      }
      for(let i=0;i<42;i++){
        const f=rand()
        clouds.push(x-150+(rand()-.5)*(1+f*3),z(x,y)+3+f*6,y-90+(rand()-.5)*(1+f*3))
      }
    }
    const vapor=new T.BufferGeometry()
    vapor.setAttribute('position',new T.Float32BufferAttribute(clouds,3))
    group.add(new T.Points(vapor,new T.PointsMaterial({color:0xffbe8b,size:.46,opacity:.5,transparent:true,depthWrite:false})))
    this.home()
  }

  draw(f,next=f,mix=0){
    const t=f.m.t
    this.phase.value=(t+mix)*1.18
    let adjacent=next.m.t-t===1
    const targets=adjacent?new Map(next.a.map(a=>[a[0],a])):null
    const o=this.tmp,col=new T.Color()
    this.visible=[]
    const change=this.last!==f
    if(change&&(this.last?.m.t!==t-1))this.traces.clear()
    this.fish.count=this.eyes.count=0
    for(let obj of this.morphs)obj.count=0
    const light=(1+Math.cos(full*t/600))*.5
    this.sun.intensity=1.45+1.10*light
    for(const a of f.a){
      const id=a[0],b=targets?.get(id)||a
      const x=(a[1]+mix*wrapped(b[1]-a[1],30000))/100,z=(a[2]+mix*wrapped(b[2]-a[2],18000))/100
      const depth=(a[3]+mix*(b[3]-a[3]))/100
      const angle=a[4]/100+mix*wrapped((b[4]-a[4])/100,full)
      const s=a[6]/100
      let pos=new V(x-150,-depth,z-90)
      let color=this.groups?(this.meta[id][3]<.5?'#ffb066':'#62e5ff'):band(depth)
      const form=f.m.forms?this.meta[id][12]:-1,body=this.morphs[form]||this.fish
      if(form>=0&&this.overlay)color=this.dietColors?.[id]||shades[form]
      if(this.depthColor)color=this.depthColor(depth)
      o.position.copy(pos)
      o.scale.setScalar(s*(clamp(this.radius/168,1.02,1.85)))
      o.rotation.set(0,-angle,-Math.atan(a[5]/88),'YXZ')
      o.updateMatrix()
      body.setMatrixAt(body.count,o.matrix)
      body.setColorAt(body.count++,col.set(color).multiplyScalar(1.14))
      for(let side of [-1,1]){
        let [ex,ey,ez]=[[.52,.079,.129],[.39,.139,.182],[.70,.065,.095],[.44,.168,.284]][form]||[.4,.075,.187]
        o.position.set(ex,ey,side*ez).applyQuaternion(o.quaternion).multiplyScalar(o.scale.x).add(pos)
        o.updateMatrix()
        this.eyes.setMatrixAt(this.eyes.count++,o.matrix)
      }
      this.visible.push({id,pos,color})
      if(change){
        const track=this.traces.get(id)||[]
        if(track.length&&track.at(-1).distanceTo(pos)>15)track.length=0
        track.push(pos);if(track.length>19)track.shift()
        this.traces.set(id,track)
      }
    }
    if(change){
      this.last=f
      const alive=new Set(this.visible.map(a=>a.id))
      for(let id of this.traces.keys())if(!alive.has(id))this.traces.delete(id)
      this.paths()
      this.food.count=this.eggs.count=0
      o.rotation.set(0,0,0)
      for(let [x,y,z,k] of f.b){
        o.position.set(x/10-150,-z/10,y/10-90);o.scale.setScalar(k?.32:.24);o.updateMatrix()
        this.food.setMatrixAt(this.food.count,o.matrix)
        this.food.setColorAt(this.food.count++,col.set(f.m.web?[0x9af2dc,0x82df56,0xecc55a][k]:k?0x8bdd66:0xb6ff89))
      }
      for(let [x,y,z] of f.s){
        o.position.set(x/10-150,-z/10,y/10-90);o.scale.setScalar(.32);o.updateMatrix()
        this.food.setMatrixAt(this.food.count,o.matrix)
        this.food.setColorAt(this.food.count++,col.set(0xfa8466))
      }
      for(let [x,y,z,k,angle] of f.micro||[]){
        o.position.set(x/100-150,-z/100,y/100-90)
        o.rotation.set(0,-angle/100,0)
        o.scale.set(k===1?.48:.27,.14,k===0?.15:.21)
        o.updateMatrix()
        this.food.setMatrixAt(this.food.count,o.matrix)
        this.food.setColorAt(this.food.count++,col.set([0xa1d9ff,0xffaa53,0xcf9dff,0xe99b8c][k]))
      }
      o.rotation.set(0,0,0)
      for(let [,x,y,z] of f.e){
        o.position.set(x/100-150,-z/100,y/100-90);o.scale.setScalar(1);o.updateMatrix()
        this.eggs.setMatrixAt(this.eggs.count++,o.matrix)
      }
    }
    for(let obj of [this.fish,this.food,this.eggs,this.eyes,...this.morphs]){
      obj.instanceMatrix.needsUpdate=true
      if(obj.instanceColor)obj.instanceColor.needsUpdate=true
    }
    this.paint()
  }
  paths(){
    let xyz=[],rgb=[]
    if(this.trails||this.id)for(let a of this.visible){
      if(!this.trails&&a.id!==this.id)continue
      let path=this.traces.get(a.id)||[],c=new T.Color(a.color)
      for(let i=1;i<path.length;i++){
        xyz.push(...path[i-1].toArray(),...path[i].toArray())
        let f=i/path.length
        rgb.push(c.r*f,c.g*f,c.b*f,c.r*f,c.g*f,c.b*f)
      }
    }
    this.tracks.geometry.dispose()
    const g=this.tracks.geometry=new T.BufferGeometry()
    g.setAttribute('position',new T.Float32BufferAttribute(xyz,3))
    g.setAttribute('color',new T.Float32BufferAttribute(rgb,3))
    this.tracks.visible=!!xyz.length
  }
  paint(){
    if(!this.radius)return
    const a=this.visible.find(e=>e.id===this.id)
    if(this.follow&&a)this.focus.copy(a.pos)
    let d=this.radius*Math.cos(this.el)
    this.camera.position.set(Math.sin(this.az)*d,Math.sin(this.el)*this.radius,Math.cos(this.az)*d).add(this.focus)
    this.camera.lookAt(this.focus)
    this.camera.updateMatrixWorld()
    this.food.visible=this.plants
    this.eyes.visible=this.radius<145
    this.halo.visible=!!a&&(!this.follow||this.radius>18)
    const pin=document.getElementById('pin')
    pin.hidden=!a
    if(a){
      this.halo.position.copy(a.pos);this.halo.quaternion.copy(this.camera.quaternion)
      this.halo.scale.setScalar(Math.max(1.03,this.radius/99))
      const p=a.pos.clone().project(this.camera)
      pin.hidden=(this.follow&&this.radius<=18)||Math.abs(p.x)>.96||Math.abs(p.y)>.96||p.z>1
      pin.style.left=clamp((p.x+1)*this.canvas.clientWidth/2+15,0,this.canvas.clientWidth-145)+'px'
      pin.style.top=clamp((1-p.y)*this.canvas.clientHeight/2-42,5,this.canvas.clientHeight-40)+'px'
      pin.textContent=`#${a.id} · ${(-a.pos.y).toFixed(1).replace('.',',')} derinlik`
    }
    this.renderer.render(this.scene,this.camera)
    this.placeLabels?.()
  }
}
