"""Read-only comparison. Never move, remove or modify journals or Git objects."""
from contextlib import closing
import hashlib
from itertools import zip_longest
import json
import subprocess

from .journal import LOCAL, ARCHIVES, BASE, metadata, readonly


def checksum(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def same_tables(a,b):
    schema = 'SELECT name,type,sql FROM sqlite_master ORDER BY name,type'
    left,right = list(a.execute(schema)),list(b.execute(schema))
    keys = dict(meta='key',steps='t',anchors='t')
    if left!=right or {r[0] for r in left if r[1]=='table'}!=keys.keys():
        return False
    for table,key in keys.items():
        query=f'SELECT * FROM {table} ORDER BY {key}'
        if any(x!=y for x,y in zip_longest(a.execute(query),b.execute(query))):
            return False
    return True


def audit():
    tracked=set(subprocess.check_output(['git','ls-files','history/runs'],cwd=BASE).decode().splitlines())
    verified=[]
    other=[]
    for src in sorted(LOCAL.glob('*.sqlite')):
        dst=ARCHIVES/src.name
        if not dst.exists() or dst.relative_to(BASE).as_posix() not in tracked:
            other.append(src.name)
            continue
        with closing(readonly(src)) as a,closing(readonly(dst)) as b:
            if (metadata(a).get('status')!='complete' or metadata(b).get('status')!='complete'
                    or not same_tables(a,b)):
                other.append(src.name)
                continue
        verified.append(dict(name=src.name,size=src.stat().st_size,source=checksum(src),
                             archive=checksum(dst)))
    return dict(identical_tables=len(verified),bytes=sum(r['size'] for r in verified),
                identical_files=sum(r['source']==r['archive'] for r in verified),
                excluded=len(other),matched=verified)


if __name__=='__main__':
    print(json.dumps(audit(),ensure_ascii=False,indent=2))
