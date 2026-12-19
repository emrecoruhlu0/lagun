"""Extend one validated balance pilot. One independent process per sea."""
import argparse
from contextlib import closing
import json
import subprocess
import sys
import time
from .journal import BASE, ARCHIVES, LOCAL, metadata, readonly
from .web2 import KINDS
from .balance import STAGES
from .survival import anchor

START=160000
STOP=200000
SPAN=2000
SEAS=('Straits','Reference')


def run_name(sea,lo):
    if sea not in SEAS or not START<=lo<STOP or (lo-START)%SPAN:
        raise ValueError('Unknown sea or interval')
    return f'V-Bal4-{sea}-{lo}-{lo+SPAN}'


def proof_of_chain(db,sea,lo,previous):
    m=metadata(db)
    hi=lo+SPAN
    name=run_name(sea,lo)
    parent=run_name(sea,lo-SPAN) if lo>START else f'V-Web3-{sea}-155000-160000'
    if (m['run'],m['kind'],m['status'],m['start'],m['end'],m['parent'],m['balance'])!=(
            name,'experiment','complete',lo,hi,parent,dict(version=1,rules=list(STAGES))):
        raise ValueError('Wrong branch or interrupted interval '+name)
    first=anchor(db,lo)[0]
    if first!=m['source_sha'] or (previous is not None and previous!=first):
        raise ValueError('Checkpoint chain mismatch '+name)
    if tuple(db.execute('select min(t),max(t),count(*) from steps').fetchone())!=(lo,hi,SPAN+1):
        raise ValueError('Missing steps '+name)
    return anchor(db,hi)[0]


def balance_gate(low,last,counts,births):
    return low>=25 and last>=60 and min(counts)>0 and min(births)>0


def pilot(db):
    low=db.execute('select min(pop) from steps').fetchone()[0]
    (old,last)=[db.execute('select pop,events from steps where t=?',(t,)).fetchone()
                for t in (START+1000,START+SPAN)]
    a,b=[json.loads(row['events'])['web']['small'] for row in (old,last)]
    born=[b['counts'].get('born_'+k,0)-a['counts'].get('born_'+k,0) for k in KINDS]
    result=dict(low=low,end=last['pop'],small=b['pop'],births=born)
    return dict(result,passed=balance_gate(low,last['pop'],b['pop'],born))


def simulate(sea,lo):
    name=run_name(sea,lo)
    source=ARCHIVES/(run_name(sea,lo-SPAN)+'.sqlite')
    file=LOCAL/(name+'.sqlite')
    python=[sys.executable,'-X','utf8','-u','-m']
    if file.exists():
        with closing(readonly(file)) as db:
            if metadata(db).get('status')!='complete':
                raise ValueError('Preserving existing local journal '+name)
        writer=None
    else:
        writer=subprocess.Popen(python+['ufuk.experiment','--journal',str(source),'--at',str(lo),
                                        '--steps',str(SPAN),'--name',name],cwd=BASE)
        while not file.exists():
            if writer.poll() is not None:
                raise RuntimeError('No journal '+name)
            time.sleep(.4)
    try:
        # The verifier loads the saved initial snapshot and independently
        # calculates every step. It publishes only after a complete comparison.
        subprocess.run(python+['ufuk.freeze_run',name,'--until',str(lo+SPAN)],cwd=BASE,check=True)
    finally:
        if writer is not None and writer.wait()!=0:
            raise RuntimeError('Simulation error '+name)


def extend(sea):
    previous=None
    for lo in range(START,STOP,SPAN):
        name=run_name(sea,lo)
        path=ARCHIVES/(name+'.sqlite')
        if lo>START and not path.exists():
            simulate(sea,lo)
        with closing(readonly(path)) as db:
            previous=proof_of_chain(db,sea,lo,previous)
            if lo==START:
                info=pilot(db)
                print('pilot',sea,info,flush=True)
                if not info['passed']:
                    raise ValueError('Pilot did not meet balance criteria')
            n,raw=db.execute('select pop,events from steps where t=?',(lo+SPAN,)).fetchone()
            print('verified',sea,lo+SPAN,n,json.loads(raw)['web']['small']['pop'],previous[:12],flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('sea',choices=SEAS)
    extend(parser.parse_args().sea)
