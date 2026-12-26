from pathlib import Path
p=Path('lagoon_view.py')
s=p.read_text(encoding='utf8').replace('import argparse','import argparse\nimport csv')
s=s.replace('def export(seed, steps, interval, output, tide=False):','''def comparison():
    """Embed the paired 12k benchmark separately from the selected recording."""
    trials=ROOT/'tide-long.csv'
    history=ROOT/'tide-long-history.csv'
    if not trials.exists() or not history.exists():
        return {}
    data={}
    with trials.open(encoding='utf-8-sig') as file:
        for row in csv.DictReader(file):
            name=int(row['seed'])
            data.setdefault(name,{})[int(row['mutable'])]=dict(
                stop=int(row['step']),first=int(row['first_hunt'] or 0),
                hunts=int(row['hunts']),pop=int(row['pop']),points=[])
    with history.open(encoding='utf-8-sig') as file:
        for row in csv.DictReader(file):
            result=data[int(row['seed'])][int(row['mutable'])]
            result['points'].append([int(row['step']),int(row['pop'])])
    return {k:v for k,v in data.items() if len(v)==2}


def export(seed, steps, interval, output, tide=False):''')
s=s.replace('    b64 = base64','    if tide:\n        data["comparison"]=comparison()\n    b64 = base64')
s=s.replace("p.add_argument('--interval',type=int,default=2)","p.add_argument('--interval',type=int)").replace("    if args.export:\n        export", "    if args.interval is None: args.interval=1 if args.tide else 2\n    if args.export:\n        export")
s=s.replace('        if t%interval==0 or t==steps:', '        if t%interval==0 or t==steps:')
s=s.replace('    if steps<1 or interval<1:', '    if tide and interval!=1: raise ValueError("Use --interval 1 to retain hunt events")\n    if steps<1 or interval<1:')
p.write_text(s,encoding='utf8')
p=Path('lagoon_ui.html')
s=p.read_text(encoding='utf8')
s=s.replace('<div id="evidence"','<button id="compare" hidden class="plain" style="width:100%;margin-top:10px;color:var(--av)">12.000 adımı karşılaştır</button><div id="evidence"')
s=s.replace('let tide=false,clips=[],clip=null;', '''let tide=false,clips=[],clip=null,comparison={};
function showComparison(){
  dialog('Beslenme geni ve nüfus','<p class="info">Aynı başlangıçtan iki koşu. Turkuaz çizgide et eğilimi yavrularda değişebilir. Mor çizgide %30’da sabit kalır. Diğer kalıtsal özellikler iki koşuda da evrimleşebilir.</p><div class="row space"><label for="trialSeed">Başlangıç tohumu</label><select id="trialSeed">'+Object.keys(comparison).map(k=>'<option>'+k+'</option>').join('')+'</select></div><div id="report"></div>');
  const picker=$('trialSeed');
  if(comparison[seed])picker.value=seed;
  function plot(){
    const pair=comparison[picker.value],a=pair[1],b=pair[0],w=424,h=196;
    const x=t=>35+375*t/12000;
    const max=20*Math.ceil(Math.max(...[...a.points,...b.points].map(p=>p[1]))/20);
    const y=n=>161-136*n/max;
    let svg='<svg width="100%" viewBox="0 0 424 196" font-size="12" role="img" aria-label="İki koşuda yaşayan canlı sayısı">';
    for(let n of [0,max/2,max])svg+='<line x1="35" x2="410" y1="'+y(n)+'" y2="'+y(n)+'" stroke="#35505e"/><text x="29" y="'+(y(n)+4)+'" fill="#a9c0ca" text-anchor="end">'+n+'</text>';
    for(let t of [0,3000,6000,9000,12000])svg+='<text x="'+x(t)+'" y="185" text-anchor="'+(t===12000?'end':'middle')+'" fill="#a9c0ca">'+fmt(t)+'</text>';
    for(let [sim,col] of [[b,purple],[a,av]]){
      const pts=sim.points.map(([t,n])=>x(t)+','+y(n)).join(' ');
      svg+='<polyline points="'+pts+'" fill="none" stroke="'+col+'" stroke-linejoin="round" stroke-width="2.2"/><circle fill="'+col+'" cx="'+x(sim.stop)+'" cy="'+y(sim.pop)+'" r="3.4"/>';
    }
    if(a.first)svg+='<path d="M'+x(a.first)+' 19V161" stroke="'+hunter+'" stroke-dasharray="4 3"/><text x="'+x(a.first)+'" y="13" fill="'+hunter+'" text-anchor="middle">İlk av</text>';
    $('report').innerHTML='<div class="row space" style="margin:14px 0"><b>Canlı sayısı</b><span style="color:'+av+'">Değişken</span><span style="color:'+purple+'">Sabit</span></div>'+svg+'</svg><div class="data">'+rows([['İlk avlanma',a.first?fmt(a.first)+'. adım':'Yok'],['Toplam av · değişken / sabit',a.hunts+' / '+b.hunts],['Son nüfus · değişken / sabit',a.pop+' / '+b.pop]])+'</div><p class="info">'+(a.stop<12000?'Değişken koşuda '+fmt(a.stop)+'. adımda canlı veya yumurta kalmadı. ':'')+'Çizgiler 100 adım aralıklı nüfus ölçümlerini birleştirir. Avlanma için gereken %42 eşiği modelin kuralıdır.</p>'
  }
  picker.onchange=plot;plot()
}
$('compare').onclick=showComparison;''')
s=s.replace("    clips=frames.flatMap","    $('compare').hidden=!Object.keys(comparison).length;\n    clips=frames.flatMap")
s=s.replace("    ({frames,meta,seed,settings}=recording);", "    comparison=recording.comparison||{};\n    ({frames,meta,seed,settings}=recording);")
s=s.replace("function watchEvent(pos){","function watchEvent(pos){")
s=s.replace("  idx=Math.max(0,clip.i-14);","  idx=Math.max(0,clip.i-14);")
s=s.replace("if(clip && !['play','speed'].includes(e.target.closest('button,select')?.id)){clip=null;$('clue').hidden=true}", "if(!['play','speed'].includes(e.target.closest('button,select')?.id)){clip=null;$('clue').hidden=true}")
s=s.replace("  $('modal').open", "  $('modal').open")
p.write_text(s,encoding='utf8')
