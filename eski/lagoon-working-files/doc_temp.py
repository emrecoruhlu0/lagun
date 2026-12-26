from pathlib import Path
p=Path('README.md')
s=p.read_text(encoding='utf-8-sig')
p.write_text(s.replace('# NeuroEcosystem deney laboratuvarı','# NeuroEcosystem deney laboratuvarı\n\n**Lagün** · [Kullanım ve sonuçlar](LAGUN.md) · [Tek dosyalık kayıt](Lagun.html) · [Canlı deneyi başlat](Lagun.cmd)\n\nYeni sürümde sürü davranışı, yumurtalar, yağ rezervleri ve leşle beslenme bulunur. Aşağıdaki eski deneyler kendi kurallarını korur.'),encoding='utf8')
