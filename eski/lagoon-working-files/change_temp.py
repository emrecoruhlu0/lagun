from pathlib import Path
p=Path('lagoon_view.py')
s=p.read_text()
s=s.replace('from lagoon import Lagoon, Settings','from lagoon import Lagoon, Settings\nfrom lagoon_genome import decode')
s=s.replace('            self.world = Lagoon(seed,Settings(**data[\'settings\']))\n            self.founder = None',"""            source=decode(data['genome']) if 'genome' in data else None
            self.world = Lagoon(seed,Settings(**data['settings']))
            self.founder = source
            if source:
                self.world.seed_line(source)""")
s=s.replace('if not 0<n<4096:', 'if not 0<n<=262144:').replace('except (TypeError,KeyError,ValueError):','except (TypeError,KeyError,ValueError,RecursionError):')
p.write_text(s)
p=Path('lagoon_ui.html')
s=p.read_text()
s=s.replace('''<button id="new" class="primary">Yeni deney başlat</button>''','''<details id="fromFile"><summary>Kayıtlı genom kullan</summary><p class="info">Seçilen genom kendi grubunun kurucu özelliklerini belirler. Karşı grup yukarıdaki ayarları kullanır.</p><input type="file" id="import" accept=".json" style="max-width:100%"></details><p class="info" role="alert" id="fault"></p><button id="new" class="primary">Yeni deney başlat</button>''')
s=s.replace("""  $('new').onclick=async()=>{if(!$('f-seed').value||!$('f-seed').reportValidity())return;if(await send({op:'new',seed:+$('f-seed').value,settings:read(9)})){$('modal').close();play()}}""","""  $('new').onclick=async()=>{
    if(!$('f-seed').value||!$('f-seed').reportValidity())return;
    const data={op:'new',seed:+$('f-seed').value,settings:read(9)};
    const file=$('import').files[0];
    if(file){
      try{
        if(file.size>262144)throw Error();
        data.genome=JSON.parse(await file.text())
      }catch{ text('fault','Lagün tarafından kaydedilen bir JSON dosyası seç.');return }
    }
    if(await send(data)){$('modal').close();play()}
    else text('fault','Deney başlatılamadı. Dosyayı ve ayarları kontrol et.')
  }""")
p.write_text(s)
p=Path('check_lagoon_ui.py')
s=p.read_text().replace("        click('new')","        page.set_input_files('#import',file.value.path())\n        click('new')").replace("        click('play')\n    else:", "        assert page.locator('#badge').inner_text().startswith('Kurucu')\n        click('play')\n    else:")
p.write_text(s)
