"""Mix a Turkish voice, an original score and captions on a 60 s clock."""
import argparse
import json
import subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
from .minute import WORK, TITLE, OUTPUT, SILENT, FPS

RATE = 48000
VOICE = OUTPUT / (TITLE+'-anlatici.flac')
SUBS = OUTPUT / (TITLE+'.srt')
MOVIE = OUTPUT / (TITLE+'.mp4')
MODEL = WORK / 'vits-piper-tr_TR-fahrettin-medium'
LINES = [
    (0,5.2,'Bu denizde yüz on altı canlı var. Zamanla iki ayrı türe dönüşebilirler mi?'),
    (5.2,10.8,'On sekiz bininci adımda, dört yüz altmış beş canlıyı, üç boyutlu bir dünyaya taşıyoruz.'),
    (10.8,15.5,'Bir grup yüzeyde plankton süzerken, diğerleri dipte yosun yiyor.'),
    (15.5,21.5,'İki grup, türleşme eşiğini geçiyor. Ama bin yedi yüz adım sonra, üreme yalıtımı zayıflıyor.'),
    (21.5,25.8,'Zamanı hızlandıralım. Artık dört farklı gövde biçimi var.'),
    (25.8,31.2,'Şu iki avcıya bakın. Aynı balığa yaklaşıyorlar. Ve avı paylaşıyorlar.'),
    (31.2,36,'Yüz bininci adımda, boğazlarla bölünmüş yeni bir denize geçiyoruz.'),
    (36,39.8,'Şu yumurtadan çıkan küçük vatozu izleyin.'),
    (39.8,43.3,'Yüz yirmi beş adım sonra, o da bir avcı.'),
    (43.3,46.6,'Şimdi kendi yavrusu yumurtadan çıkıyor.'),
    (46.6,53.4,'Nüfus dört yüz yetmiş dörtten, altmış yediye kadar düşüyor. Sonra yeniden yükseliyor.'),
    (53.4,60,'İki yüz bin adım. Üç yüz otuz üç kuşak. Yine de, kalıcı bir tür ayrımı görülmedi.'),
]


def synthesize():
    import sherpa_onnx as so
    model=so.OfflineTtsVitsModelConfig(model=str(next(MODEL.glob('*.onnx'))),
        tokens=str(MODEL/'tokens.txt'),data_dir=str(MODEL/'espeak-ng-data'),
        noise_scale=.5,noise_scale_w=.6)
    config=so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(vits=model,num_threads=4),
                               max_num_sentences=1)
    voice=so.OfflineTts(config)
    for i,(_,_,text) in enumerate(LINES):
        audio=voice.generate(text,speed=.87 if i==11 else .96)
        wavfile.write(WORK/f'v{i:02}.wav',audio.sample_rate,np.array(audio.samples,dtype='float32'))


def stamp(seconds):
    ms=round(seconds*1000)
    return f'00:{ms//60000:02}:{ms//1000%60:02},{ms%1000:03}'


def ff(*args):
    return subprocess.run(['ffmpeg','-nostdin','-v','error','-y',*map(str,args)],
                          check=True,stdout=subprocess.PIPE).stdout


def speech():
    import textwrap
    track=np.zeros(60*RATE)
    captions=[]
    for i,(start,stop,text) in enumerate(LINES):
        file=WORK/f'v{i:02}.wav'
        rate,x=wavfile.read(file)
        offset=[.26,.10,.20,.11,.32,.13,.32,.48,.24,.40,.38,.38][i]
        start+=offset
        speed=max(.857,len(x)/rate/(stop-start-.2))
        # A small pitch drop, the rest of the timing change preserves pitch.
        raw=ff('-i',file,'-af',f'asetrate={int(rate*.966)},aresample=48000,atempo={speed/.966:.6f}',
               '-f','f32le','-ac','1','pipe:1')
        x=np.frombuffer(raw,dtype='<f4').astype(float)
        x=sosfilt(butter(2,72,btype='highpass',fs=RATE,output='sos'),x)
        x=.88*np.tanh(x*.132/np.sqrt(np.mean(x*x)))
        x[:240]*=np.linspace(0,1,240)
        x[-360:]*=np.linspace(1,0,360)
        p=round(start*RATE)
        assert p+len(x)<=stop*RATE
        track[p:p+len(x)]=x
        cue=textwrap.fill(text,width=47)
        captions.append(f'{i+1}\n{stamp(start)} --> {stamp(stop-.08)}\n{cue}\n')
    SUBS.write_bytes(('\n'.join(captions)).encode('utf8'))
    wav=WORK/'voice.wav'
    wavfile.write(wav,RATE,(track*32767).astype('int16'))
    ff('-i',wav,'-c:a','flac',VOICE)


def score():
    # Original, slowly breathing string-like partials. No stock sounds.
    out=np.zeros((60*RATE,2),dtype='float64')
    rand=np.random.default_rng(53127)
    def wave(at,d):
        p=round(at*RATE)
        q=min(len(out),p+round(d*RATE))
        return out[p:q],np.arange(q-p)/RATE
    def note(at,midi,d,level,attack,pan):
        part,t=wave(at,d)
        freq=440*2**((midi-69)/12)
        phase=2*np.pi*freq*t+.045*np.sin(2*np.pi*2*t)
        env=np.minimum(t/attack,1)**1.4*np.exp(-1.8*t/d)*np.minimum(1,(d-t)/min(d*.4,2))
        for ch,gain in enumerate((1-pan,pan)):
            v=np.sin(phase*(1+ch*.0018))+.22*np.sin(phase*2.004)+.10*np.sin(phase*3.01)
            part[:,ch]+=level*np.sqrt(gain)*v*env
    for at,notes in [(0,[38,45,57,64]),(5,[34,41,53,60]),(10,[41,48,57,64]),(15,[36,43,52,62]),
                     (20,[38,45,53,64]),(25,[34,41,50,57]),(30,[36,43,55,62]),(35,[41,48,57,67]),
                     (40,[38,45,53,60]),(45,[34,41,53,62]),(50,[36,43,52,60]),(54,[38,45,57,64])]:
        for j,m in enumerate(notes):
            note(at+.155*j,m,7,.033/(1+.34*j),1.08,.22+.18*j)
    for at,m in [(1,74),(5.7,69),(8.4,65),(10.9,72),(15.5,76),(19.1,69),(25.8,62),(29.45,65),
                 (32.5,67),(37.92,76),(38.33,81),(42.05,62),(45.1,77),(45.5,81),(49.1,74),
                 (51.2,60),(53.4,64),(55.1,69),(57.8,74)]:
        note(at,m,2.9,.014,.021,rand.uniform(.25,.75))
    for ch in range(2):
        white=rand.normal(size=len(out))
        low=sosfilt(butter(2,[90,550],fs=RATE,btype='bandpass',output='sos'),white)
        swell=sosfilt(butter(2,[315,1500],fs=RATE,btype='bandpass',output='sos'),white)
        out[:,ch]+=.024*low
        for at in (5.8,10.65,21.8,26.05,29.36,32.5,36.42,42.06,46.6,54.26):
            part,t=wave(at-.65,1.3)
            j=round((at-.65)*RATE)
            part[:,ch]+=.047*swell[j:j+len(t)]*np.sin(np.pi*t/1.3)**4
    out[:RATE]*=np.linspace(0,1,RATE)[:,None]
    out[-RATE*2:]*=np.linspace(1,0,RATE*2)[:,None]
    return out


def mix():
    voice=np.frombuffer(ff('-i',VOICE,'-f','f32le','-ac','1','pipe:1'),dtype='<f4')
    assert len(voice)==60*RATE
    y=score()+voice[:,None]
    wav=WORK/'mix.wav'
    wavfile.write(wav,RATE,y.astype('float32'))
    dest=WORK/'complete.mp4'
    ff('-i',SILENT,'-i',wav,'-i',SUBS,'-map','0:v','-map','1:a','-map','2:s',
        '-metadata','title=Lagün • İki yüz bin adım','-metadata:s:a:0','language=tur',
        '-metadata:s:s:0','language=tur','-disposition:s:0','0',
        '-af','loudnorm=I=-16:TP=-1.5:LRA=9,aresample=48000,apad=whole_dur=60,atrim=end=60',
        '-c:v','copy','-c:a','aac','-b:a','192k','-c:s','mov_text','-movflags','+faststart',dest)
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(dest)]))
    video,audio,subs=info['streams']
    assert int(video['nb_frames'])==60*FPS and float(video['duration'])==60
    assert abs(float(audio['duration'])-60)<.001 and subs['codec_name']=='mov_text'
    ff('-xerror','-i',dest,'-map','0:v','-map','0:a','-f','null','-')
    dest.replace(MOVIE)
    print(MOVIE,MOVIE.stat().st_size,flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--synthesize',action='store_true')
    p.add_argument('--speech',action='store_true')
    args=p.parse_args()
    WORK.mkdir(exist_ok=True,parents=True)
    if args.synthesize:
        synthesize()
    if args.speech or args.synthesize:
        speech()
    mix()
