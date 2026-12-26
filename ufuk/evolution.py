"""Export only sealed continuation data to the portable comparison."""
import json
from .journal import BASE,ROOT,ARCHIVES,sha
from .adaptation import cases


def build():
    data=json.loads((BASE/'history'/'adaptation.json').read_bytes())
    expected=list(cases())
    if [r['name'] for r in data['runs']]!=[f.stem for f in expected]:
        raise ValueError('Unexpected experiments')
    for r in data['runs']:
        file=ARCHIVES/(r['name']+'.sqlite')
        if r['sha']!=sha(file.read_bytes()):
            raise ValueError(file)
    raw=json.dumps(data,ensure_ascii=False,allow_nan=False,separators=(',',':')).replace('<','\\u003c')
    html=(ROOT/'evolution.html').read_text(encoding='utf8').replace('/*DATA*/null',raw)
    dest=BASE/'raporlar/Evrim-75000.html'
    tmp=dest.with_suffix('.partial')
    tmp.write_bytes(html.encode())
    tmp.replace(dest)
    print(dest,dest.stat().st_size)


if __name__=='__main__':
    build()
