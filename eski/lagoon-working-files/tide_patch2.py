from pathlib import Path
p=Path('lagoon_view.py')
s=p.read_text(encoding='utf-8-sig')
i=s.index("    trials=ROOT/")
j=s.index('def export(',i)
s=s[:i]+'''    data={}
    for prefix in ('tide-long','tide-no-hunts'):
        trials=ROOT/(prefix+'.csv')
        history=ROOT/(prefix+'-history.csv')
        if not trials.exists() or not history.exists():
            continue
        with trials.open(encoding='utf-8-sig') as file:
            for row in csv.DictReader(file):
                key=2 if prefix=='tide-no-hunts' else int(row['mutable'])
                data.setdefault(int(row['seed']),{})[key]=dict(
                    stop=int(row['step']),first=int(row['first_hunt'] or 0),
                    hunts=int(row['hunts']),pop=int(row['pop']),points=[])
        with history.open(encoding='utf-8-sig') as file:
            for row in csv.DictReader(file):
                key=2 if prefix=='tide-no-hunts' else int(row['mutable'])
                result=data[int(row['seed'])][key]
                result['points'].append([int(row['step']),int(row['pop'])])
    return {k:v for k,v in data.items() if 0 in v and 1 in v}


'''+s[j:]
p.write_text(s,encoding='utf8')
p=Path('lagoon_ui.html')
s=p.read_text(encoding='utf-8-sig')
s=s.replace('Aynı başlangıçtan iki koşu. Turkuaz çizgide et eğilimi yavrularda değişebilir. Mor çizgide %30’da sabit kalır. Diğer kalıtsal özellikler iki koşuda da evrimleşebilir.', 'Turkuaz çizgide et eğilimi evrimleşebilir ve avlanma mümkündür. Mor çizgi, aynı tohumla başlayan seçili kontrol grubudur.')
s=s.replace('''</select></div><div id="report"></div>''','''</select></div><div class="row space"><label for="controlGroup">Kontrol</label><select id="controlGroup"><option value="0">Et eğilimi sabit</option><option value="2">Canlı avı kapalı</option></select></div><div id="report"></div>''')
s=s.replace('const pair=comparison[picker.value],a=pair[1],b=pair[0],w=424,h=196;',"""const pair=comparison[picker.value],a=pair[1],control=$('controlGroup');
    control.options[1].disabled=!pair[2];
    if(!pair[2])control.value='0';
    const b=pair[control.value];""")
s=s.replace('>Değişken</span>','>Tam model</span>').replace('>Sabit</span>','>Kontrol</span>').replace('değişken / sabit','model / kontrol').replace('Değişken koşuda','Tam modelde')
s=s.replace("+'Çizgiler 100 adım aralıklı", """+(control.value==='0'?'Kontrolde et eğilimi %30’da kalır. ':'Kontrolde et eğilimi değişebilir ve leş yenebilir, canlı avı yoktur. ')+'Çizgiler 100 adım aralıklı""")
s=s.replace('  picker.onchange=plot;plot()', "  picker.onchange=$('controlGroup').onchange=plot;plot()")
s=s.replace("  fields.diet_mutation=['Beslenme geni evrimleşsin'];", """  fields.diet_mutation=['Beslenme geni evrimleşsin'];
  fields.allow_hunts=['Canlı avına izin ver'];""")
s=s.replace("  dialog('Deney ayarları','<div class=\"settings\">'+Object.keys(fields).slice(0,4).map(field).join('')", """  const options=Object.keys(fields).filter(k=>k!=='allow_hunts');
  if(tide)options.splice(4,0,'allow_hunts');
  const split=tide?5:4;
  dialog('Deney ayarları','<div class="settings">'+options.slice(0,split).map(field).join('')""")
s=s.replace('Object.keys(fields).slice(4).map(field)','options.slice(split).map(field)').replace('Object.keys(fields).slice(0,n).map(k=>','options.slice(0,n).map(k=>').replace('changes:read(4)','changes:read(split)').replace('settings:read(9)','settings:read(options.length)')
p.write_text(s,encoding='utf8')
p=Path('check_tide_ui.py')
s=p.read_text(encoding='utf-8-sig').replace("        page.screenshot(path='Tide-compare.png')","""        page.select_option('#controlGroup','2')
        assert 'leş yenebilir' in page.inner_text('#report')
        page.screenshot(path='Tide-compare.png')""")
s=s.replace("        page.uncheck('#f-diet_mutation')","""        page.uncheck('#f-allow_hunts')
        page.uncheck('#f-diet_mutation')""").replace("        assert not page.is_checked('#f-diet_mutation')","""        assert not page.is_checked('#f-diet_mutation')
        assert not page.is_checked('#f-allow_hunts')""")
p.write_text(s,encoding='utf8')
