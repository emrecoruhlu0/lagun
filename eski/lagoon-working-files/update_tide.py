from pathlib import Path
import re
data=re.search(r'const fileData=("[^"]+")',Path('tide-data-tmp.html').read_text(encoding='utf8')).group(1)
Path('Serbest.html').write_text(Path('lagoon_ui.html').read_text(encoding='utf8').replace("/*RECORDING*/null",data),encoding='utf8')
