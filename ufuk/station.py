"""One autonomous, bounded desktop simulation. Browsers only consume snapshots."""
from contextlib import closing
from pathlib import Path
import json
import logging
import secrets
import sqlite3
import threading
import time

from .journal import LOCAL, ARCHIVES, Journal, metadata, positions, readonly, restore
from .world import frame, load, path

PRESETS = {
    'straits': ('Boğazlar Denizi', 'V', 100000, 'V-Web-98000-100000'),
    'reference': ('Ufuk Denizi · Kontrol', 'V', 100000, 'V-Web-98000-100000'),
    'web-late': ('Besin ağı', 'V', 77600, 'V-Web-77000-77600'),
    'web': ('Besin ağı · İlk adım', 'V', 77000, 'V-R6-regions-75600-77000'),
    'regions': ('Beyin bölgeleri', 'V', 77000, 'V-R6-regions-75600-77000'),
    'reward': ('Ödüllü öğrenme', 'V', 80000, 'V-R6-reward-75500-80000'),
    'hebb': ('Hebb öğrenmesi', 'V', 80000, 'V-R6-hebb-75500-80000'),
    'lif': ('Yalnız ateşleme', 'V', 80000, 'V-R6-lif-75500-80000'),
    'garden': ('Bitki evrimi', 'F2', 66000, None),
    'social': ('Sosyal öğrenme', 'G', 66000, None),
}
ECO_TITLES={'room':'Geniş sınırlar','race':'Av ve savunma'}
ECO_START={}
# Each completed 5k survival segment gets its own immutable starting option.
for key,label,sea in (('straits','Straits','Boğazlar'),('reference','Reference','Ufuk')):
    title=sea+' · Sığınaklar'
    source=f'V-{label}-147000-150000'
    if (ARCHIVES/(source+'.sqlite')).is_file():
        PRESETS[key+'-web3']=(title,'V',150000,source)
    for file in sorted(ARCHIVES.glob(f'V-Web3-{label}-*-*.sqlite')):
        end=int(file.stem.rsplit('-',1)[1])
        PRESETS[f'{key}-web3-{end}']=(title,'V',end,file.stem)
    parent=f'V-Web3-{label}-155000-160000'
    if (ARCHIVES/(parent+'.sqlite')).is_file():
        for mode,subtitle in ECO_TITLES.items():
            option=f'{key}-{mode}'
            ECO_START[option]=mode
            PRESETS[option]=(sea+' · '+subtitle,'V',160000,parent)
            final=f'V-Eco-{mode}-{label}-0-160000-162000'
            if (ARCHIVES/(final+'.sqlite')).is_file():
                PRESETS[option+'-end']=(sea+' · '+subtitle,'V',162000,final)
    if (ARCHIVES/(parent+'.sqlite')).is_file():
        PRESETS[key+'-balance']=(sea+' · Denge','V',160000,parent)
        for file in sorted(ARCHIVES.glob(f'V-Bal4-{label}-*-*.sqlite')):
            end=int(file.stem.rsplit('-',1)[1])
            if end%10000==0 or end==162000:
                PRESETS[f'{key}-balance-{end}']=(sea+' · Denge','V',end,file.stem)
# Preserve the previous preset IDs, including those saved by the desktop client.
for key,title,step,run_id in (
    ('straits-web2-end','Boğazlar · Yeni besin ağı',155000,'V-Web2-Straits-150000-155000'),
    ('reference-web2-end','Ufuk · Yeni besin ağı',155000,'V-Web2-Reference-150000-155000'),
    ('straits-web2','Boğazlar · Yeni besin ağı',150000,'V-Straits-147000-150000'),
    ('reference-web2','Ufuk · Yeni besin ağı',150000,'V-Reference-147000-150000'),
    ('straits-150000','Boğazlar Denizi · İlk besin ağı',150000,'V-Straits-147000-150000'),
    ('reference-150000','Ufuk Denizi · İlk besin ağı',150000,'V-Reference-147000-150000'),
    ('straits-latest','Boğazlar Denizi · İlk dönem',102400,'V-Straits-100000-102400'),
    ('reference-latest','Ufuk Denizi · İlk kontrol',102400,'V-Reference-100000-102400'),
):
    if (ARCHIVES/(run_id+'.sqlite')).is_file():
        PRESETS[key]=(title,'V',step,run_id)
WEB_PRESETS = ('web','web-late','reference','straits','straits-latest','reference-latest',
               'straits-150000','reference-150000','straits-web2','reference-web2',
               'straits-web2-end','reference-web2-end') + tuple(k for k in PRESETS if any(x in k for x in ('-web3','-room','-race','-balance')))
LENGTHS = (100, 500, 1000, 5000)
SPEEDS = (1, 4, 0)  # zero means uncapped
ACTIVE = ('loading', 'running', 'paused', 'saving')
PREFIX = 'Lag-'


def journal_row(file, detailed=False, since=None, *, at=None):
    with closing(readonly(file)) as db:
        info = metadata(db)
        if info.get('run') != file.stem or info.get('version') != 1:
            raise ValueError('Unknown journal')
        row = (db.execute('select * from steps order by t desc limit 1') if at is None
               else db.execute('select * from steps where t=?',(at,))).fetchone()
        if row is None:
            raise ValueError('Empty journal')
        item = dict(id=file.stem, arm=info['arm'], step=row['t'], start=info['start'],
                    pop=row['pop'], eggs=row['eggs'], plants=row['plants'],
                    generation=row['generation'], state=info['status'],
                    preset=info.get('desktop'), mode=info.get('brain_mode'),
                    modified=int(file.stat().st_mtime * 1000))
        if info.get('food_web') in (3,4,5):
            sea='Boğazlar' if info['survey']['geography']=='straits-v1' else 'Ufuk'
            stage=len(info['web3']['rules'])
            item['title']=sea+' · '+('Üreme','Üreme ve sığınak','Sınırlı algı','Sığınaklar')[stage-1]
            if 'ecology' in info:
                item['title']=sea+' · '+ECO_TITLES[info['ecology']['experiment']]
                if 'camouflage' in info:
                    item['title']+=' · Karışık kamuflaj, '+('etkisiz' if info['camouflage']['effect']=='neutral' else 'etkili')
            elif file.stem.startswith('V-Eco-control-'):
                item['title']=sea+' · Eski sınırlar'
            if 'balance' in info:
                rules=info['balance']['rules']
                name=('Yavru alanları','Besin geçişi','Sürü','Denge')[len(rules)-1] if len(rules)<=4 else 'Denge'
                from .balance import STAGES,PARTS,QUOTAS
                gone=[r for r in STAGES if r not in rules] if rules!=list(STAGES[:len(rules)]) else []
                other=[r for r in QUOTAS if r in rules]
                if set(rules)&set(PARTS+QUOTAS):
                    # Only some pieces of the nursery rule are missing.
                    gone=[r for r in gone if r!='nurseries']+[r for r in PARTS if r not in rules and not (r=='quota' and other)]
                if gone:
                    name='Denge · '+', '.join(gone)+' çıkarıldı'
                if 'apex' in rules:
                    name+=' · Tepe avcı'
                if 'parasite' in rules:
                    name+=' · Parazit'
                if 'filterer' in rules:
                    name+=' · Büyük süzücü'
                if 'toxin' in rules:
                    name+=' · Zehirli bitki'+(' ve tat öğrenme' if 'taste' in rules else '')
                if 'path' in rules:
                    name+=' · '+('Öğrenen devre' if 'learn' in rules else 'Yavaş öğrenen devre' if 'learn_slow' in rules else 'Öğrenmeyen devre')
                if other:
                    name+=' · '+dict(quota_soft4='Yumuşak kota, üs 4',quota_soft2='Yumuşak kota, üs 2',
                                     quota_minnow='Kota yalnız küçük yüzücüde',
                                     quota_rest='Kota küçük yüzücü dışında')[other[0]]
                item['title']=sea+' · '+name
            if info.get('founders'):
                f=info['founders']
                item['title']=sea+' · '+('Yeni genler' if f['origin']=='fresh' else '200.000 soyu')+f" · {f['n']} kurucu"
            if 'future' in info:
                item['title']+=' · Tohum '+str(info['future'])
        if 'survey' in info:
            item['geography'] = info['survey']['geography']
            if detailed and since is None:
                from reef.ocean import DETAIL, binary
                atlas = survey_atlas(info)
                item['chart'] = binary(atlas.relief[1::DETAIL,1::DETAIL])
        if detailed:
            item['shape'] = info['shape']
            if since != item['step']:
                item['positions'] = positions(row['positions'])
                if info.get('food_web') in (2,3,4,5):
                    events=json.loads(row['events'])
                    web=events['web']
                    if at is not None and at>info['start']:
                        hunts={}
                        for actor,k,victim,amount,action,_ in events['links']:
                            if k==5:
                                hit=hunts.setdefault(victim,dict(target=victim,method=action,hunters=[]))
                                hit['hunters'].append(actor)
                        item['hunts']=sorted(hunts.values(),key=lambda h:-len(h['hunters']))
                    web['small'].pop('events',None)
                    if web.get('balance',{}).get('zones'):
                        sample=db.execute('select t,state,observed from steps where t<=? and state is not null order by t desc limit 1',(row['t'],)).fetchone()
                        if sample:
                            web['census']=dict(split=sample['state']=='split',at=sample['t'],
                                isolation=sample['observed'],eco=[sum(c) for c in zip(*web['balance']['zones'])],
                                forms=events['forms'])
                    item['web']=web
            if at is None and info['status']=='complete':
                anchor = db.execute('select sha from anchors where t=?',(row['t'],)).fetchone()
                if anchor:
                    item['end_sha'] = anchor[0]
        return item


def survey_atlas(info):
    from .straits import STRAITS, ORIGINAL, straits
    from .geography import basin
    factory = {STRAITS:straits, ORIGINAL:basin}.get(info['survey']['geography'])
    if not factory:
        raise ValueError('Unknown geography')
    return factory(info['contrast'])


def observer_terrain(file):
    # Only the fixed Ufuk geography is reconstructed. No simulation or RNG restore.
    from .geography import Basin, SEED, W, H
    from pelagic.volume import D, seabed
    with closing(readonly(file)) as db:
        info = metadata(db)
    if (info.get('version')!=1 or info.get('run')!=file.stem or info.get('seed')!=SEED
            or info.get('shape')!=[W,H,D]):
        raise ValueError('Unsupported geography')
    atlas = survey_atlas(info) if 'survey' in info else Basin(.8)
    return dict(atlas=atlas.public(None), bed=atlas.bed if hasattr(atlas,'bed') else seabed(atlas))


def safe_file(folder, key):
    if not isinstance(key, str) or not key.isascii() or not key.replace('-', '').replace('_','').isalnum():
        raise ValueError('Invalid journal')
    f = folder / (key + '.sqlite')
    if f.is_symlink() or not f.is_file():
        raise ValueError('Missing journal')
    return f


def archive_chain(file):
    """Only join directly related, complete segments of a single experiment."""
    def read_part(path):
        with closing(readonly(path)) as db:
            m=metadata(db)
            if (m['run']!=path.stem or m['arm']!='V' or m['status']!='complete'
                    or m['kind']!='experiment' or m['version']!=1):
                raise ValueError('Expected archived experiment')
            digest=db.execute('select sha from anchors where t=?',(m['end'],)).fetchone()
            return dict(id=m['run'],start=m['start'],end=m['end'],parent=m.get('parent'),
                        source=m['source_sha'],digest=digest[0] if digest else None)
    selected=read_part(file)
    if not file.stem.startswith(('V-Bal4-','V-Wild-')):
        return [selected]
    chain=[]
    matching=file.parent.glob(file.stem.rsplit('-',2)[0]+'-*-*.sqlite')
    for part in sorted((p for p in matching if p.stem.split('-')[-2].isdigit()),
                       key=lambda p:int(p.stem.split('-')[-2])):
        if part.is_symlink():
            continue
        item=read_part(part)
        if chain:
            last=chain[-1]
            if (item['parent'],item['source'],item['start'])!=(last['id'],last['digest'],last['end']):
                if selected in chain:
                    break
                chain=[]
        chain.append(item)
    return chain if selected in chain else [selected]


class Station:
    def __init__(self, folder=LOCAL, presets=PRESETS, lengths=LENGTHS):
        from .scope import Scope
        self.scope=Scope()
        self.folder = Path(folder)
        self.presets, self.lengths = presets, lengths
        self.lock = threading.Condition()
        self.status = dict(state='idle', id=None)
        self.picture = self.terrain = None
        self.worker = None
        self.last_visit = time.monotonic()
        self.outside = {}
        self.sweep_at = 0.

    def sources(self):
        # Old open files can survive a crash. Only list another writer after
        # observing a new committed step. Never infer activity from a file name.
        recent, other = [], []
        now = time.time()
        files = []
        for f in self.folder.glob('*.sqlite'):
            try:
                if not f.is_symlink():
                    files.append((f.stat().st_mtime, f))
            except OSError:
                continue
        for mtime, file in sorted(files, reverse=True):
            desktop = file.stem.startswith(PREFIX)
            if now - mtime > 25 and (not desktop or len(recent) >= 4):
                continue
            if file.stem == self.status['id'] and self.status['state'] in ACTIVE:
                continue
            try:
                item = journal_row(file)
            except (OSError, sqlite3.Error, ValueError, KeyError):
                continue
            if item['state'] == 'open' and now-mtime<25:
                t, last = self.outside.get(item['id'], (item['step'], 0))
                if item['step'] > t:
                    last = now
                self.outside[item['id']] = item['step'], last
                if now - last < 20:
                    other.append(item)
                continue
            if desktop and item.get('preset') in self.presets and len(recent)<4:
                recent.append(item)
        return dict(recent=recent, other=other)

    def continuation(self, item):
        # A segmented experiment can roll over while somebody is watching.
        # Only cross a verified boundary with a unique, live child.
        if not item.get('end_sha'):
            return
        candidates = []
        for file in self.folder.glob('*.sqlite'):
            try:
                if file.is_symlink() or time.time()-file.stat().st_mtime > 25:
                    continue
                with closing(readonly(file)) as db:
                    info = metadata(db)
                if (info.get('parent')==item['id'] and info.get('source_sha')==item['end_sha']
                        and info.get('start')==item['step'] and info.get('status')=='open'
                        and info.get('kind')=='experiment' and info.get('arm')==item['arm']
                        and info.get('shape')==item['shape'] and info.get('run')==file.stem):
                    candidates.append(file.stem)
            except (OSError, ValueError, sqlite3.Error, KeyError):
                continue
        if len(candidates)==1:
            key = candidates[0]
            self.outside[key] = item['step'], time.time()
            item['next'] = key

    def home(self):
        if time.monotonic() >= self.sweep_at:
            self.listing = self.sources()
            self.sweep_at = time.monotonic() + 1.3
        return {**self.listing, 'run':self.status.copy(),
                'presets':[[k, name, step] for k, (name, arm, step, key) in self.presets.items()]}

    def command(self, q):
        if not isinstance(q, dict):
            raise ValueError('Invalid request')
        if q.get('op') in ('archive_chain','archive_frame','archive_terrain'):
            self.last_visit=time.monotonic()
            file=safe_file(ARCHIVES,q.get('id'))
            if not file.stem.startswith('V-'):
                raise ValueError('Unknown archived world')
            try:
                if q['op']=='archive_chain':
                    return archive_chain(file)
                if q['op']=='archive_terrain':
                    return observer_terrain(file)
                if type(q.get('at')) is not int:
                    raise ValueError('Invalid archive step')
                return journal_row(file,True,None if q.get('first') else -1,at=q['at'])
            except sqlite3.Error as exc:
                raise ValueError('Unavailable archive') from exc
        if q.get('op')=='scope_runs':
            self.last_visit=time.monotonic()
            return sorted((p.stem for p in ARCHIVES.glob('V-*.sqlite') if not p.is_symlink()),
                          key=lambda s:(s.startswith('V-Bal4-'),s.split('-')[-1],s),reverse=True)
        if q.get('op') in ('scope','specimen'):
            self.last_visit=time.monotonic()
            key=q.get('id')
            if q.get('archive'):
                file=safe_file(ARCHIVES,key)
            else:
                with self.lock:
                    if key!=self.status.get('id') and key not in self.outside:
                        raise ValueError('Unknown observer')
                    file=safe_file(self.folder,key)
            try:
                if q['op']=='specimen':
                    from .scope import read_specimen
                    return read_specimen(file,q.get('at'),q.get('ident'))
                return self.scope.read(file,q.get('span',500),q.get('at'))
            except sqlite3.Error as exc:
                raise ValueError('Unavailable journal') from exc
        if q.get('op')=='terrain':
            with self.lock:
                key = q.get('id')
                self.last_visit = time.monotonic()
                if key not in self.outside:
                    raise ValueError('Unknown observer')
                file = safe_file(self.folder, key)
            try:
                return observer_terrain(file)
            except sqlite3.Error as exc:
                raise ValueError('Unavailable journal') from exc
        if q.get('op') in ('timeline', 'positions'):
            from .timeline import query
            self.last_visit = time.monotonic()
            return query(q, self.folder)
        with self.lock:
            self.last_visit = time.monotonic()
            op = q.get('op')
            if op == 'home':
                return self.home()
            if op == 'other':
                key = q.get('id')
                if key not in self.outside:
                    raise ValueError('Unknown observer')
                try:
                    item = journal_row(safe_file(self.folder, key), True, q.get('since'))
                    if item['state']=='complete':
                        self.continuation(item)
                    return item
                except sqlite3.Error as exc:
                    raise ValueError('Unavailable journal') from exc
            if op == 'start':
                if self.status['state'] in ACTIVE:
                    return dict(conflict=True, run=self.status.copy())
                mode, length, speed = q.get('preset','regions'), q.get('steps',500), q.get('speed',4)
                if (type(length) is not int or length not in self.lengths or type(speed) is not int
                        or speed not in SPEEDS or mode not in self.presets):
                    raise ValueError('Settings')
                restart = q.get('resume')
                if restart is not None:
                    if not isinstance(restart, str) or not restart.startswith(PREFIX):
                        raise ValueError('Invalid source')
                    saved = journal_row(safe_file(self.folder, restart))
                    mode, start = saved['preset'], saved['step']
                    if mode not in self.presets or not (saved['pop'] or saved['eggs']):
                        raise ValueError('No viable population')
                else:
                    start = self.presets[mode][2]
                name = PREFIX + secrets.token_hex(10)
                self.status = dict(state='loading', id=name, preset=mode, title=self.presets[mode][0],
                                   speed=speed, start=start, step=start, target=start+length, rate=0.)
                self.picture = self.terrain = None
                self.sweep_at = 0.
                self.worker = threading.Thread(target=self.simulate, args=(self.status, restart),
                                               name='lagun-world', daemon=True)
                self.worker.start()
                return dict(run=self.status.copy())
            if q.get('id') != self.status['id'] or self.status['id'] is None:
                return dict(stale=True)
            if op == 'watch':
                result = dict(run=self.status.copy())
                if self.picture is not None and (q.get('since') != self.picture['m']['t'] or q.get('first')):
                    result['picture'] = self.picture
                    if q.get('first'):
                        result['terrain'] = self.terrain
                return result
            state = self.status['state']
            if op == 'stop' and state in ('running','paused','loading'):
                self.status['state'] = 'saving'
            elif op == 'pause' and state == 'running':
                self.status['state'] = 'paused'
            elif op == 'play' and state == 'paused':
                self.status['state'] = 'running'
            elif op == 'speed' and state in ('running','paused'):
                speed = q['speed']
                if type(speed) is not int or speed not in SPEEDS:
                    raise ValueError('Speed')
                self.status['speed'] = speed
            else:
                return dict(run=self.status.copy(), conflict=True)
            self.lock.notify_all()
            return dict(run=self.status.copy())

    def publish(self, r, run, rate, terrain=False):
        # Render data is detached. Observer threads never touch a mutable world or RNG.
        p, = r.w.pools
        meta = {}
        f = frame(r, meta)
        f['meta'] = {k: [v[0], v[12] if p.fork['arm']=='V' else -1] for k,v in meta.items()}
        web = f['m'].get('web')
        f['m'] = dict(t=p.step, pop=len(p.prey), eggs=len(p.eggs), plants=len(p.plants),
                      generation=p.peak[0], births=p.births[0], deaths=p.tally['natural'])
        if web:
            from .foodweb import TRAITS, diet
            f['m'].update(web=web, deaths=p.tally['natural']+p.hunts)
            f['minerals'] = [round(x,2) for x in p.minerals]
            sample = r.history[-1]
            web['census'] = dict(split=sample['state']=='split',at=sample['step'],
                                 isolation=sample['observed'],eco=[0,0],forms=[0]*4)
            for a in p.prey:
                side=int(a.eco>=.5)
                web['census']['eco'][side]+=1
                web['census']['forms'][a.form]+=1
                f['meta'][a.id].extend([p.diets.index(diet(a)),a.last_food,round(a.level,2),
                    [round(getattr(a,k)*100) for k in TRAITS],a.last_action,
                    [round(x,1) for x in a.receipts],side])
                if 'small' in web:
                    f['meta'][a.id].extend([round(a.gland*100),[round(v*100) for v in a.nutrition]])
            if 'small' in web:
                f['micro']=[[round(b.x*100),round(b.y*100),round(b.z*100),b.kind,
                             round(b.angle*100)] for b in p.micro]
        for k in list(f):
            if k not in ('m','meta','a','b','e','s','minerals','micro'):
                del f[k]
        if p.fork['arm'] == 'V':
            f['m']['forms'] = True
        with self.lock:
            if terrain:
                self.terrain = dict(atlas=p.atlas.public(r.w.cfg), bed=p.bed)
                if run['state']=='loading':
                    run['state']='running'
            self.picture = f
            run.update(step=p.step, pop=len(p.prey), generation=p.peak[0], rate=round(rate,1))
            self.lock.notify_all()

    def simulate(self, run, restart):
        log = None
        result = 'error'
        try:
            name, arm, at, origin = self.presets[run['preset']]
            if restart:
                r = restore(safe_file(self.folder, restart), run['start'])
            elif origin:
                r = restore(ARCHIVES / (origin+'.sqlite'), at)
            else:
                r = load(path(arm, at).read_bytes())
            if r.w.step != run['start'] or r.w.pools[0].fork['arm'] != arm:
                raise ValueError('Origin mismatch')
            if run['preset']=='web' and not restart:
                from .foodweb import install
                install(r.w.pools[0])
            if run['preset'] in ('straits','reference') and not restart:
                from .straits import start_survey, STRAITS, ORIGINAL
                start_survey(r,STRAITS if run['preset']=='straits' else ORIGINAL)
            if run['preset'] in ('straits-web2','reference-web2') and not restart:
                from .web2 import install
                install(r.w.pools[0])
            if run['preset'] in ('straits-web3','reference-web3') and not restart:
                from .web3 import install
                install(r.w.pools[0])
            if run['preset'] in ECO_START and not restart:
                from .ecology import install
                install(r.w.pools[0],ECO_START[run['preset']])
            if run['preset'].endswith('-balance') and not restart:
                from .balance import install
                install(r.w.pools[0],4)
            if (run['preset'] in WEB_PRESETS) != hasattr(r.w.pools[0],'web_rng'):
                raise ValueError('Wrong food web checkpoint')
            log = Journal(r, directory=self.folder, name=run['id'], kind='live',
                          parent=restart or origin or path(arm, at).name)
            log.set(desktop=run['preset'], target=run['target'])
            log.db.commit()
            self.publish(r, run, 0., True)
            p, = r.w.pools
            rate = 0.
            while p.step < run['target'] and (p.prey or p.eggs):
                with self.lock:
                    while run['state'] == 'paused':
                        self.lock.wait()
                        rate = 0.
                    if run['state'] == 'saving':
                        break
                    speed = run['speed']
                then = time.monotonic()
                log.advance(r, 1)
                if (p.step-run['start']) % 250 == 0 and p.step != run['target']:
                    log.anchor(r)
                elapsed = max(.001, time.monotonic() - then)
                cost = max(elapsed, 1./speed if speed else 0.)
                rate = .8*rate + .2/cost if rate else 1./cost
                self.publish(r, run, rate)
                if speed and p.step < run['target']:
                    with self.lock:
                        if run['state']=='running':
                            self.lock.wait(max(0., 1./speed - (time.monotonic()-then)))
            with self.lock:
                run['state']='saving'
            log.anchor(r)
            log.close('complete')
            log = None
            result = 'done' if p.prey or p.eggs else 'extinct'
        except Exception:
            logging.exception('World stopped')
        finally:
            if log is not None:
                try:
                    log.close('interrupted')
                except Exception:
                    logging.exception('Journal close failed')
            with self.lock:
                run['state'] = result
                self.sweep_at = 0.
                self.lock.notify_all()
