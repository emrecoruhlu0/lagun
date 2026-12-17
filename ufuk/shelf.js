function disk(c,x,y,r,fill){
  c.fillStyle=fill;c.beginPath();c.arc(x,y,r,0,full);c.fill()
}
function animal(c,x,y,angle,r,color,s,selected,match){
  c.save();c.translate(x,y);c.rotate(angle)
  if(selected||match){
    c.strokeStyle=selected?'#fffdf2':'#ffdc9d';c.lineWidth=selected?1.8:1
    c.beginPath();c.arc(0,0,r+5,0,full);c.stroke()
    if(selected){c.shadowColor=color;c.shadowBlur=12}
  }
  c.scale(r,r)
  c.fillStyle=color;c.strokeStyle='#02181b';c.lineWidth=.11
  c.beginPath();c.moveTo(-.42,-.19);c.quadraticCurveTo(-1.03,-.33,-1.6,-.67+s)
  c.quadraticCurveTo(-1.42,s,-1.6,.67+s);c.quadraticCurveTo(-1.14,.38,-.42,.19);c.fill();c.stroke()
  for(const f of [-1,1]){
    c.beginPath();c.moveTo(.36,.22*f);c.quadraticCurveTo(-.17,1.05*f,-.64,.88*f)
    c.lineTo(-.29,.22*f);c.fill();c.stroke()
  }
  c.beginPath();c.moveTo(-.95,0);c.bezierCurveTo(-.27,-.9,.89,-.77,1.03,0)
  c.bezierCurveTo(.89,.77,-.27,.9,-.95,0);c.fill();c.stroke()
  disk(c,-.14,.02,.28,'#05252763')
  for(const f of [-1,1]){disk(c,.61,f*.26,.19,'#062225');disk(c,.68,.23*f,.066,'#fefff4')}
  c.restore()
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
  const scale=source.pixels||8,el=canvasOf(w*scale,h*scale),g=el.getContext('2d')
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
  for(let i=0;i<44000;i++){
    let x=rand()*w,y=rand()*h,k=zone[Math.floor(y)*w+Math.floor(x)]
    disk(g,x,y,.025+rand()*.076,rand()<.4?'#defced41':'#03192346')
    if(k===4&&rand()<.11){
      g.lineWidth=.077;g.strokeStyle='#ffe4a759';g.beginPath();g.moveTo(x-.6,y)
      g.quadraticCurveTo(x,y-.25,x+.7,y-.15);g.stroke()
    }
  }
  for(let i=0;i<1450;i++){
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
    for(let dx of Array.from({length:1+Math.floor(rand()*4)},()=>3.6*rand()-1.8)){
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
