"""Start a fresh, fully logged continuation. Original series are immutable."""
import argparse
from contextlib import closing
from pathlib import Path
from .world import path,load,configure_capacity,configure_rounds,ROUNDS
from .memory import configure,MODES
from .journal import LOCAL,Journal,readonly,restore,metadata


def continue_run(r,steps,*,limit=None,rounds=None,brain_mode=None,food_web=False,directory=LOCAL,name=None,parent=None,fast=False):
    """fast: native networks and a disk write every 50 steps. Same observations."""
    p=r.w.pools[0]
    if fast:
        from .native import accelerate
        engine=accelerate()
    if limit is not None:
        configure_capacity(p,limit)
    if rounds is not None:
        if getattr(p,'brain_mode','plain')=='inherit' and brain_mode in (None,'inherit'):
            raise ValueError('Select fixed mode before assigning a common round count')
        configure_rounds(p,rounds)
    if brain_mode is not None:
        configure(p,brain_mode)
    if food_web:
        from .foodweb import install
        install(p)
    log=Journal(r,directory=directory,name=name,kind='experiment',parent=parent)
    print(log.file,flush=True)
    if fast:
        import gc
        log.set(engine=engine)
        # The loaded world is permanent. Spare the collector from rescanning it.
        gc.collect()
        gc.freeze()
    end=r.w.step+steps
    try:
        while r.w.step<end:
            log.advance(r,min(100,end-r.w.step),durable=not fast)
            print(p.fork['arm'],p.step,len(p.prey),len(p.eggs),len(p.plants),p.peak[0],flush=True)
            if not (p.prey or p.eggs):
                break
            if (end-r.w.step)%1000==0 and r.w.step<end:
                log.anchor(r)
        log.anchor(r)
    except BaseException:
        log.close('interrupted')
        raise
    log.close('complete')
    return log.file


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--arm',choices=['A','F2','G','V'],default='A')
    ap.add_argument('--at',type=int)
    ap.add_argument('--limit',type=int)
    ap.add_argument('--rounds',type=int,choices=ROUNDS)
    ap.add_argument('--brain-mode',choices=MODES)
    ap.add_argument('--food-web',action='store_true',help='Enable trophic dynamics for V and descendants')
    ap.add_argument('--steps',type=int,default=1000)
    ap.add_argument('--survey',choices=['ufuk','straits-v1'],help='Survey the original or fixed straits map from 100000')
    from .web3 import STAGES
    mobile=ap.add_mutually_exclusive_group()
    mobile.add_argument('--web3',type=int,nargs='?',const=len(STAGES),choices=range(1,len(STAGES)+1),
                        help='Restart at 150000 with cumulative mobile food changes')
    from .balance import STAGES as BALANCE
    mobile.add_argument('--balance',type=int,choices=range(1,len(BALANCE)+1),help='Cumulative balanced food web at 160000')
    from .balance import RULES,PARTS,without_parts
    ap.add_argument('--without',action='append',choices=BALANCE,default=[],help='With --balance 4: remove one rule (ablation)')
    ap.add_argument('--without-part',action='append',choices=PARTS,default=[],
                    help='With --balance 4 or --rearrange: remove one piece of the nursery rule')
    ap.add_argument('--apex',action='store_true',help='With --balance 4: add the top predator')
    ap.add_argument('--parasite',action='store_true',help='With --balance 4 or --rearrange: add the contagious parasite')
    mobile.add_argument('--rearrange',action='store_true',
                        help='Branch a saved balanced world at any step with the four rules, --without, --apex, --parasite and a new --future')
    from .ecology import MODES as ECOLOGY
    mobile.add_argument('--ecology',choices=ECOLOGY,help='Branch from a 160000 shelter checkpoint')
    ap.add_argument('--future',type=int,default=0,help='Future food and mobile RNG streams only')
    from .defense import CAMOUFLAGE
    ap.add_argument('--camouflage',choices=CAMOUFLAGE,
                    help='With --ecology race: reshuffle camouflage among individuals by --future, with or without its effect')
    mobile.add_argument('--web2',action='store_true',help='Extend a 150000 survey with a second food web')
    ap.add_argument('--name',help='Unique local journal name')
    ap.add_argument('--fast',action='store_true',help='Rust networks (needs rustc) and a disk write every 50 steps, identical results')
    ap.add_argument('--journal',type=Path,help='Branch from a journal instead of an archived checkpoint')
    args=ap.parse_args()
    if args.steps<1:
        ap.error('Choose a positive number of steps')
    if args.future and not (args.ecology or args.balance or args.rearrange):
        ap.error('--future requires --ecology, --balance or --rearrange')
    if args.rearrange and not (args.journal and args.future):
        ap.error('--rearrange requires --journal and --future')
    if (args.without or args.without_part or args.apex or args.parasite) and args.balance!=len(BALANCE) and not args.rearrange:
        ap.error('--without, --without-part, --apex and --parasite require --balance 4 or --rearrange')
    if args.without_part and 'nurseries' in args.without:
        ap.error('--without nurseries already removes every part')
    if args.camouflage and (args.ecology!='race' or not args.future):
        ap.error('--camouflage requires --ecology race and --future')
    if (args.ecology or args.balance or args.rearrange) and any((args.limit is not None,args.rounds,args.brain_mode,args.food_web,args.survey)):
        ap.error('Ecology conditions use their own parameters')
    if args.journal:
        with closing(readonly(args.journal)) as db:
            parent=metadata(db)['run']
        r=restore(args.journal,args.at)
    else:
        origin=path(args.arm,args.at if args.at is not None else (69000 if args.arm=='V' else 66000))
        if not origin.is_file():
            ap.error('No checkpoint at this step. Select a journal for intermediate steps.')
        parent=origin.name
        r=load(origin.read_bytes())
    if args.name is not None:
        import re
        if not re.fullmatch('[A-Za-z0-9_-]+',args.name):
            ap.error('Invalid journal name')
    if args.survey:
        from .straits import start_survey
        start_survey(r,args.survey)
    rules=[k for k in RULES if (k in BALANCE and k not in args.without) or (k=='apex' and args.apex)
           or (k=='parasite' and args.parasite)]
    if args.without_part:
        rules=without_parts(rules,args.without_part)
    if args.rearrange:
        from .balance import rearrange
        rearrange(r.w.pools[0],rules,args.future)
    if args.balance:
        from .balance import install
        if args.without or args.without_part or args.apex or args.parasite:
            install(r.w.pools[0],rules=rules,future=args.future)
        else:
            install(r.w.pools[0],args.balance,future=args.future)
    if args.ecology:
        from .ecology import install
        install(r.w.pools[0],args.ecology,future=args.future,camouflage=args.camouflage)
    if args.web3:
        from .web3 import install
        install(r.w.pools[0],stage=args.web3)
    if args.web2:
        from .web2 import install
        install(r.w.pools[0])
    continue_run(r,args.steps,limit=args.limit,rounds=args.rounds,brain_mode=args.brain_mode,
                 food_web=args.food_web,parent=parent,name=args.name,fast=args.fast)


if __name__=='__main__':
    main()
