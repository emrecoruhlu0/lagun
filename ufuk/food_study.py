"""Compare two verified continuations of the 77,000 regions checkpoint."""
from collections import Counter
from contextlib import closing
import json
from statistics import fmean, median

from .foodweb import TRAITS, FOODS, DIETS, TACTICS, install
from .journal import ARCHIVES, BASE, metadata, readonly, sha
from .world import load, pack

ORIGIN = 'V-R6-regions-75600-77000'
START, END = 77000, 77600


def read(label):
    file = ARCHIVES/f'V-{label}-{START}-{END}.sqlite'
    with closing(readonly(file)) as db:
        info = metadata(db)
        assert info['status']=='complete' and info['parent']==ORIGIN
        assert (info['start'],info['end'])==(START,END)
        a,b = [row['content'] for row in db.execute('select content from anchors order by t')]
        assert sha(a)==info['source_sha']
        rows = [dict(row) for row in db.execute('select * from steps order by t')]
    assert [r['t'] for r in rows]==list(range(START,END+1))
    return info,a,b,rows


def comparison(rows,final):
    first, last = rows[0], rows[-1]
    return dict(pop=last['pop'], eggs=last['eggs'], plants=last['plants'],
                mean_energy=last['energy'], births=last['births']-first['births'],
                deaths=last['deaths']-first['deaths'], peak_generation=last['generation'],
                median_generation=median(a.generation for a in final.prey),
                min_pop=min(r['pop'] for r in rows), min_plants=min(r['plants'] for r in rows),
                isolation=Counter(r['state'] for r in rows[1:] if r['state']))


def study():
    old,raw,base_end,control = read('Base')
    new,web_start,web_end,rows = read('Web')
    for k in ('seed','arm','limit','plant_limit','rounds','brain_mode','code','source_hash'):
        assert old[k]==new[k], k
    with closing(readonly(ARCHIVES/(ORIGIN+'.sqlite'))) as db:
        assert db.execute('select sha from anchors where t=?',(START,)).fetchone()[0]==sha(raw)
    r = load(raw)
    p = install(r.w.pools[0])
    assert pack(r)==web_start, 'Unexpected differences in founder state'
    end = load(web_end).w.pools[0]
    original = {a.id:a for a in p.prey}
    final = {a.id:a for a in end.prey}
    receipts, gains, attacks, parents = Counter(), Counter(), {}, {}
    diets = {}
    mutated, hatched, egg_losses, hunters = set(), set(), set(), set()
    levels = {i:0 for i in original}
    levels.update({e.child.id:0 for e in p.eggs})
    snapshots = []
    for row in rows:
        ev = json.loads(row['events'])
        t = row['t']
        if t%100==0:
            snapshots.append(dict(t=t, diets=ev['web']['diets'], traits=ev['web']['traits'],
                                  meals=ev['web']['meals'], tactics=ev['web']['tactics']))
        for child,a,b,_,_ in ev.get('eggs',[]):
            parents[child]=(a,b)
            levels[child]=1+max(levels[a],levels[b])
        for child,changes,_ in ev['inherit']:
            if changes:
                mutated.add(child)
        hatched.update(ev.get('hatched',[]))
        for who,k,victim,gain,method,_ in ev['links']:
            receipts[FOODS[k]]+=1
            gains[FOODS[k]]+=gain
            diet = diets.setdefault(who,[0.]*len(FOODS))
            diet[k]+=gain
            if k==4:
                assert victim not in egg_losses and victim not in hatched
                egg_losses.add(victim)
            elif k==5:
                hunters.add(who)
                assert victim in ev['dead'] and who!=victim
                when,how,group = attacks.setdefault(victim,(t,method,[]))
                assert (when,how)==(t,method) and who not in group
                group.append(who)
    assert not egg_losses & hatched
    assert all((method=='pack')==(len(group)>1) for _,method,group in attacks.values())
    assert len(parents)==len(hatched)+len(egg_losses)+len(end.eggs)-len(p.eggs)
    assert len(parents)==end.tally['laid']-p.tally['laid']
    w = end.web_stats()
    assert [receipts[k] for k in FOODS]==w['meals']
    assert len(attacks)==sum(w['tactics'])==end.hunts
    groups = {'initial':set(original), 'survivors':original.keys() & final.keys(),
              'hunted_founders':original.keys() & attacks.keys(), 'new_survivors':final.keys()-original.keys(),
              'final':set(final)}
    traits = {}
    for key,ids in groups.items():
        pool = final if key in ('new_survivors','final') else original
        traits[key] = dict(n=len(ids),means={k:round(fmean(getattr(pool[i],k) for i in ids),5)
                                            for k in TRAITS} if ids else {})
    meals_by_hunters = {str(i):[round(v,3) for v in diets[i]] for i in sorted(hunters)}
    kills = [[t,method,group,victim] for victim,(t,method,group) in attacks.items()]
    assert sum(victim in hunters for victim in attacks)==w['predator_eaten']
    return dict(kills=kills, hunter_intake=meals_by_hunters, origin=ORIGIN, period=[START,END], version=old['code'], source=sha(raw),
                seed=old['seed'], web_seed=new['web_seed'], capacity=old['limit'], plant_limit=old['plant_limit'],
                brain=old['brain_mode'], rounds=old['rounds'],
                base=comparison(control,load(base_end).w.pools[0]), web=comparison(rows,end),
                final_diet=dict(zip(DIETS,w['diets'])), tactics=dict(zip(TACTICS,w['tactics'])),
                attempts=dict(zip(TACTICS,w['attempts'])), hunters=len(hunters),
                previous_hunters_eaten=w['predator_eaten'], meals=receipts,
                digested_input={k:round(v,3) for k,v in gains.items()}, traits=traits,
                mutated_eggs=len(mutated), mutated_hatchlings=len(mutated & hatched),
                mutated_survivors=len(mutated & hatched & final.keys()), mutations=w['mutations'],
                deepest_new_line=max(levels[i] for i in final), snapshots=snapshots)


if __name__=='__main__':
    result=study()
    target=BASE/'history'/'food_web.json'
    target.write_bytes((json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode())
    report=(BASE/'ufuk'/'food.html').read_text(encoding='utf8')
    payload=json.dumps(result,ensure_ascii=False,allow_nan=False,separators=(',',':')).replace('<','\\u003c')
    (BASE/'raporlar/Besin-Agi.html').write_bytes(report.replace('/*RESULT*/null',payload).encode())
    print(target, result['hunters'], len(result['kills']), result['deepest_new_line'])
