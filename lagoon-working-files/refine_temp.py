from pathlib import Path
p=Path("lagoon_ui.html")
s=p.read_text(encoding="utf8")
s=s.replace('<hr><div id="bio">','''<div id="breeding" hidden><div class="row space" style="margin-top:8px"><button id="found">Soy kur</button><button id="genome">Genomu indir</button></div></div>
<hr><div id="bio">''')
s=s.replace('function draw(){','function draw(blend=0){')
s=s.replace('  const chosen=locate(f.a);','''  let agents=f.a;
  if(blend>0 && !live && idx+1<frames.length){
    const future=new Map(frames[idx+1].a.map(a=>[a[0],a]));
    agents=f.a.map(a=>{
      const b=future.get(a[0]);if(!b)return a;
      const temp=a.slice();
      for(const i of [1,2])temp[i]+=dist(b[i]-a[i])*blend;
      temp[3]+=Math.atan2(Math.sin(b[3]-a[3]),Math.cos(b[3]-a[3]))*blend;
      return temp
    })
  }
  const chosen=locate(agents);''')
s=s.replace('for(const a of f.a){\n    const [id','for(const a of agents){\n    const [id')
s=s.replace('body(c,a,m,r,f.t);','body(c,a,m,r,f.t+blend*(frames[idx+1]?.t-f.t||0));')
s=s.replace("  $('follow').disabled=!a;", "  $('breeding').hidden=!live||!a;\n  $('follow').disabled=!a;")
s=s.replace("if(data.op==='new'||data.op==='restore')","if(['new','restart','found','restore'].includes(data.op))")
s=s.replace("    if(['new','restart','found','restore'].includes(data.op)){","""    if(data.op==='genome')return info;
    text('badge',info.founder?'Kurucu #'+info.founder:'Canlı deney');
    if(['new','restart','found','restore'].includes(data.op)){""",1)
s=s.replace("await send({op:'new',seed,settings})","await send({op:'restart'})")
s=s.replace("    if(n&&!busy){credit-=n*stride;move(n)}","""    if(n&&!busy){credit-=n*stride;move(n)}
    else if(!live&&credit>0)draw(credit/stride)""")
s=s.replace("$('shot').onclick=", """$('found').onclick=async()=>{
  pause();await waitIdle();const a=locate(f.a);if(!a)return;
  const id=selected,n=meta[id][0]?5:24;
  dialog('Kurucu #'+id,'<p class="info">Bu bireyin genleri ve sinir ağıyla '+n+' kurucu oluşturulur. Aynı tohum ve çevre ayarlarıyla sıfırdan başlanır. Karşı grup 500. tur kaydından gelir. Önceki ana dönmek için bu oturumda kayıt alabilirsin.</p><button class="primary" id="startLine">Soyu başlat</button>');
  $('startLine').onclick=async()=>{if(await send({op:'found',id})){$('modal').close();play()}}
};
$('genome').onclick=async()=>{
  pause();await waitIdle();if(!locate(f.a))return;
  const g=await send({op:'genome',id:selected});
  if(g){
    const link=document.createElement('a');
    link.href=URL.createObjectURL(new Blob([JSON.stringify(g,null,2)],{type:'application/json'}));
    link.download='lagun-'+g.seed+'-'+g.step+'-'+g.source_id+'.json';link.click();setTimeout(()=>URL.revokeObjectURL(link.href),1200)
  }
};
$('shot').onclick=""")
s=s.replace("if($('modal').open||['INPUT','SELECT','BUTTON'].includes(e.target.tagName))return;","if($('modal').open||['INPUT','SELECT'].includes(e.target.tagName))return;")
s=s.replace('  if(e.code===\'Space\'){e.preventDefault();$(\'play\').click()}','  if(e.code===\'Space\'){e.preventDefault();$(\'play\').click()}')
s=s.replace('Canlı kalmadı. Yeni deney başlat.', 'Canlı kalmadı. Yeni deney başlat.').replace("if(!f||busy)return;\n  if(live&&ended)","if(!f||busy)return;\n  if(live&&ended)")
s=s.replace('    if(ended)pause();','    if(ended){pause();note("Tüm soylar tükendi.")}')
s=s.replace("if(!m)return;","if(!m)return;")
s=s.replace("setTimeout(()=>$(\'notice\')", "setTimeout(()=>$(\'notice\')")
p.write_text(s,encoding='utf8')
