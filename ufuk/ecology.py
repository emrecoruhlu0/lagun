"""Continue the two saved seas at 160000. The baseline stays in Web3."""
from .web3 import Web3, STAGES, install as restore_mobile
from .world import configure_capacity

START=160000
MAIN=1024
MOBILE=3072
MODES=('control','room','race')


def configuration(mode):
    return dict(version=1,experiment=mode,start=START,main=MAIN,mobile=MOBILE)


def install(p,mode=None,*,state=None,future=0,camouflage=None):
    if state is None:
        if (type(p) is not Web3 or p.step!=START or p.stage!=len(STAGES)
                or p.limit!=506 or 'future' in p.fork or mode not in MODES):
            raise ValueError('Use the original 160000 shelter checkpoint')
        if type(future) is not int or not 0<=future<2**32:
            raise ValueError('Invalid future stream')
        if camouflage is not None and (mode!='race' or not future):
            raise ValueError('Camouflage treatments need the defence arm and a stream')
        if future:
            p.fork['future']=future
            p.web_rng.seed(f'{future}/web')
            p.small_rng.seed(f'{future}/micro')
        if mode=='control':
            return p
        configure_capacity(p,MAIN)
        p.fork['ecology']=configuration(mode)
    else:
        config=p.fork['ecology']
        mode=config['experiment']
        restart=('wild' in p.fork and p.fork.get('founders',{}).get('source_step')==200000
                 and mode=='race' and p.step>=0)
        if (mode not in MODES[1:] or config!=configuration(mode) or p.limit!=MAIN
                or (p.step<START and not restart)):
            raise ValueError('Unrecognized ecology checkpoint')
        restore_mobile(p,state)
        if p.stage!=len(STAGES) or len(p.micro)>MOBILE:
            raise ValueError('Unexpected mobile layer')
    p.__class__=OpenWeb
    if mode=='race':
        from .defense import arm
        arm(p,state,(camouflage,future) if camouflage is not None else None)
    return p


class OpenWeb(Web3):
    def has_space(self,b,counts):
        # update_small appends one child at a time. No quota by kind.
        if len(self.micro)<MOBILE:
            return True
        self.small_counts['blocked']+=1
        return False

    def update_small(self):
        super().update_small()
        if len(self.micro)>=MOBILE:
            self.small_counts['ceiling_ticks']+=1

    def web_stats(self):
        w=super().web_stats()
        w['room']=[self.limit,MOBILE]
        return w
