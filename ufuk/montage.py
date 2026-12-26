"""Make a full-length cut with chapter marks and a separate highlights reel."""
import argparse
import base64
import json
import shutil
import subprocess

import cv2

from .dive import WORK, CUTS, FPS, LABELS
from .journal import BASE, ROOT
from .overhead import OUTPUT, catalog, frames

ORIGINAL = {'fresh': 'Yeni-genler.mp4', 'evolved': 'Devralinan-soy.mp4'}
FILMS = ('Derine.mp4', 'Derine-uzun.mp4')


def sequence(long=True):
    # Each dive covers a closed interval. Keep the surrounding map frames
    # strictly before/after its endpoints, including step 0 and the last step.
    next_step = {'parent': CUTS[0].lo, 'fresh': 0, 'evolved': 0}
    for i, cut in enumerate(CUTS):
        first = next_step[cut.origin]
        if cut.lo < first:
            raise ValueError('Overlapping scenes')
        if long and cut.lo > first:
            yield ('map', cut.origin, first, cut.lo-first, WORK/f'map{i:02}.mp4')
        yield ('shot', cut.origin, cut.lo, FPS*cut.seconds, WORK/f'dive{i:02}.mp4')
        next_step[cut.origin] = cut.hi+1
    if next_step != dict(parent=200001, fresh=2956, evolved=50001):
        raise ValueError('Missing ending')


def gaps():
    WORK.mkdir(exist_ok=True, parents=True)
    for key, name in ORIGINAL.items():
        if frames(OUTPUT/name) != catalog(key)[-1][1]+1:
            raise ValueError(f'Unexpected source {name}')
    for kind, key, first, n, dest in sequence():
        if kind != 'map' or (dest.is_file() and frames(dest)==n):
            continue
        partial = dest.with_suffix('.partial.mp4')
        subprocess.run(['ffmpeg','-nostdin','-y','-v','error','-threads','3',
            '-ss',f'{first/FPS:.9f}','-i',str(OUTPUT/ORIGINAL[key]),'-frames:v',str(n),
            '-an','-c:v','libx264','-preset','veryfast','-crf','16','-threads','4',
            '-pix_fmt','yuv420p','-maxrate','6M','-bufsize','12M',str(partial)],check=True)
        if frames(partial) != n:
            raise ValueError(f'Incomplete map {dest}')
        partial.replace(dest)
        print(dest.name, first, first+n-1, flush=True)


ARCHIVE = OUTPUT / 'Dalislar'


def index(long):
    clock = 0
    chapters = []
    for kind, key, start, count, _ in sequence(long):
        if kind=='shot':
            cut = CUTS[len(chapters)]
            chapters.append(dict(frame=clock, title=cut.title, label=LABELS[key],
                                 tick=cut.t, length=count, actor=cut.actor, start=start, end=cut.hi))
        clock += count
    return chapters, clock


def archive():
    ARCHIVE.mkdir(exist_ok=True)
    for _, _, _, n, file in sequence(False):
        if frames(file) != n:
            raise ValueError(f'Check {file.name}')
        dest = ARCHIVE / file.name
        if dest.exists():
            if dest.read_bytes() != file.read_bytes():
                raise ValueError(f'Existing shot has changed: {dest.name}')
        else:
            shutil.copyfile(file,dest)


def limited_shot(file, count):
    # The JPEG camera records full-range YUV. Some players apply the first
    # segment's range to every frame, washing out the limited-range map.
    # Match the map here, leaving the full-range highlights untouched.
    tmp = WORK / ('tv-'+file.name)
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-threads','3','-i',str(file),
                    '-vf','scale=in_range=full:out_range=limited,format=yuv420p',
                    '-color_range','tv','-c:v','libx264','-threads','6','-crf','15',
                    '-preset','veryfast',str(tmp)],check=True)
    if frames(tmp)!=count:
        raise ValueError('Incomplete range conversion')
    return tmp


def assemble(long):
    name = FILMS[int(long)]
    dest = OUTPUT/name
    chapters, count = index(long)
    sources = []
    for kind, _, _, n, file in sequence(long):
        if kind=='shot':
            file = ARCHIVE / file.name
            if long:
                file = limited_shot(file,n)
        if frames(file)!=n:
            raise ValueError(f'Incomplete segment {file}')
        # These paths come from fixed local film names. Explicit durations
        # avoid accumulating the MP4 container's millisecond rounding.
        path = file.as_posix().replace("'", "'\\''")
        sources += [f"file '{path}'", f'duration {n/FPS:.9f}']
    meta = [';FFMETADATA1', 'title=Lagün • Derine' + (' — Uzun çekim' if long else '')]
    for i, c in enumerate(chapters):
        end = chapters[i+1]['frame'] if i+1<len(chapters) else count
        meta += ['[CHAPTER]', 'TIMEBASE=1/30', f"START={c['frame']}", f'END={end}',
                 f"title={i+1:02} • {c['title']}"]
    listing = WORK / (name+'.list')
    timing = WORK / (name+'.meta')
    listing.write_text('\n'.join(sources)+'\n', encoding='utf8')
    timing.write_text('\n'.join(meta)+'\n', encoding='utf8')
    partial = WORK / (name+'.partial.mp4')
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0',
                    '-i',str(listing),'-i',str(timing),'-map','0:v','-map_metadata','1',
                    '-map_chapters','1','-c','copy','-movflags','+faststart',str(partial)],check=True)
    if frames(partial)!=count:
        raise ValueError('Missing footage')
    partial.replace(dest)
    print(name,count,'frames',flush=True)


def still(i, fraction, width):
    cap = cv2.VideoCapture(str(ARCHIVE / f'dive{i:02}.mp4'))
    try:
        cap.set(cv2.CAP_PROP_POS_FRAMES,round(FPS*CUTS[i].seconds*fraction))
        ok, frame = cap.read()
    finally:
        cap.release()
    if not ok:
        raise ValueError('Missing preview')
    crop = frame[191:785,432:1488]
    thumb = cv2.resize(crop,(width,width*9//16),interpolation=cv2.INTER_AREA)
    ok, encoded = cv2.imencode('.jpg',thumb,[cv2.IMWRITE_JPEG_QUALITY,89])
    if not ok:
        raise ValueError('Thumbnail encoding failed')
    return 'data:image/jpeg;base64,'+base64.b64encode(encoded).decode()


def player():
    short, total_short = index(False)
    full, total_full = index(True)
    for i,(s,chapter) in enumerate(zip(short,full,strict=True)):
        s['full'] = chapter['frame']
        s['image'] = still(i,.565,208)
    data = dict(chapters=short,poster=still(0,.40,1056),files=FILMS,durations=[total_short,total_full],fps=FPS)
    template = (ROOT/'derine.html').read_text('utf8')
    (BASE/'raporlar/Derine.html').write_bytes(template.replace('/*RECORD*/null',
        json.dumps(data,separators=(',',':'),ensure_ascii=False)).encode())


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--archive',action='store_true',help='Store new renders as chapters')
    parser.add_argument('--player',action='store_true',help='Update the chapter player only')
    args = parser.parse_args()
    if not args.player:
        if args.archive:
            archive()
        gaps()
        assemble(False)
        assemble(True)
    player()
