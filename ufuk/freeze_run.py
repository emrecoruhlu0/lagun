"""Verify and publish one selected local run, without removing its source."""
from contextlib import closing
import os
import sqlite3
from tempfile import TemporaryDirectory
from .journal import ARCHIVES,LOCAL,metadata,readonly
from .audit import inspect


def publish(name,local=LOCAL,archive=ARCHIVES):
    source=next((f for f in local.glob('*.sqlite') if f.stem==name and not f.is_symlink()),None)
    if source is None:
        raise ValueError('Unknown local run')
    work=archive/'.work'
    work.mkdir(parents=True,exist_ok=True)
    dest=archive/source.name
    if dest.exists():
        raise FileExistsError(dest)
    with TemporaryDirectory(dir=work) as folder:
        from pathlib import Path
        tmp=Path(folder)/dest.name
        with closing(readonly(source)) as db:
            info=metadata(db)
            if info['status'] not in ('closed','complete') or info['kind'] not in ('live','batch','experiment'):
                raise ValueError('Only completed local runs can be archived')
            with closing(sqlite3.connect(tmp)) as copy:
                db.backup(copy)
        inspect(tmp,simulate=True)
        # Create the final entry atomically, never replace an existing run.
        if os.name=='nt':
            os.rename(tmp,dest)
        else:
            os.link(tmp,dest)
    return dest


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('name',help='Local run identifier without .sqlite')
    print(publish(parser.parse_args().name))
