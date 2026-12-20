"""Verify and publish one selected local run, without removing its source."""
from contextlib import closing
import os
from time import monotonic,sleep
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from .journal import ARCHIVES,LOCAL,metadata,readonly
from .audit import inspect


def wait_for_initial_commit(file,timeout=60):
    # The file and empty tables can be visible while Journal is still
    # packing the first checkpoint. Metadata and the first row commit together.
    deadline=monotonic()+timeout
    while True:
        with closing(readonly(file)) as db:
            if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='meta'").fetchone():
                info=metadata(db)
                if info:
                    if 'start' not in info:
                        raise ValueError('Invalid journal metadata')
                    return info
        if monotonic()>=deadline:
            raise TimeoutError('Journal has no committed initial checkpoint')
        sleep(.25)


def replay_ahead(file,stop,fast=False):
    """Generate the expected observations in a separate process while a long run finishes."""
    from .world import load,pack
    from .journal import observation,sha
    info=wait_for_initial_commit(file)
    with closing(readonly(file)) as db:
        t=info['start']
        if info['kind']!='experiment' or type(stop) is not int or stop<=t:
            raise ValueError('Expected a positive experiment interval')
        raw=db.execute('select content from anchors where t=?',(t,)).fetchone()[0]
    if sha(raw)!=info['source_sha']:
        raise ValueError('Corrupt source')
    r=load(raw)
    if fast:
        from .rays import compile_rays,enable
        enable(r.w.pools[0],compile_rays())
    if r.w.step!=t or r.w.pools[0].rounds!=info.get('rounds',3):
        raise ValueError('Invalid start')
    alive=None
    expected=[]
    anchors={t:sha(raw)}
    while True:
        alive,row=observation(r,alive)
        expected.append(row)
        t=r.w.step
        if t==stop or not (alive or r.w.pools[0].eggs):
            anchors[t]=sha(pack(r))
            break
        if len(expected)>1 and (stop-t)%1000==0:
            anchors[t]=sha(pack(r))
            print('independent replay',t,flush=True)
        r.advance(1)
    return expected,anchors


def verify_copy(file,proof):
    expected,anchors=proof
    with closing(readonly(file)) as db:
        got=dict(db.execute('select t,sha from anchors'))
        if got!=anchors or db.execute('select count(*) from steps').fetchone()[0]!=len(expected):
            raise ValueError('Checkpoint or length mismatch')
        for row,ref in zip(db.execute('select * from steps order by t'),expected,strict=True):
            if tuple(row)!=ref:
                raise ValueError(('Observation mismatch',row['t']))


def publish(name,local=LOCAL,archive=ARCHIVES,*,until=None,fast=False):
    source=next((f for f in local.glob('*.sqlite') if f.stem==name and not f.is_symlink()),None)
    if source is None:
        raise ValueError('Unknown local run')
    work=archive/'.work'
    work.mkdir(parents=True,exist_ok=True)
    dest=archive/source.name
    if dest.exists():
        raise FileExistsError(dest)
    if until is not None:
        proof=replay_ahead(source,until,fast=True) if fast else replay_ahead(source,until)
        deadline=monotonic()+900
        while True:
            with closing(readonly(source)) as db:
                if metadata(db)['status']!='open':
                    break
            if monotonic()>deadline:
                raise TimeoutError('Source is still open')
            sleep(2)
    with TemporaryDirectory(dir=work) as folder:
        tmp=Path(folder)/dest.name
        with closing(readonly(source)) as db:
            info=metadata(db)
            if info['status'] not in ('closed','complete') or info['kind'] not in ('live','batch','experiment'):
                raise ValueError('Only completed local runs can be archived')
            with closing(sqlite3.connect(tmp)) as copy:
                db.backup(copy)
        inspect(tmp,simulate=until is None)
        if until is not None:
            verify_copy(tmp,proof)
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
    parser.add_argument('--until',type=int,help='Replay ahead to the expected final step of an ongoing experiment')
    parser.add_argument('--fast-rays',action='store_true')
    args=parser.parse_args()
    if args.fast_rays and args.until is None:
        parser.error('--fast-rays needs --until')
    if args.until is not None:
        from reef.trials import priority
        priority()
    print(publish(args.name,until=args.until,fast=args.fast_rays))
