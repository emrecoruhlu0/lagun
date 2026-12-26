from pathlib import Path
import numpy as np
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from arena_eval import ROOT,checkpoint

rows=list(csv.DictReader((ROOT/'arena-test.csv').open()))
def values(key,metric):
    return np.array([int(r[metric]) for r in rows if r['team']==key])

fig,axes=plt.subplots(2,2,figsize=(12,7.6))
fig.subplots_adjust(left=.08,right=.96,top=.82,bottom=.12,wspace=.26,hspace=.53)
fig.set_facecolor('#0c1825')
fig.text(.08,.925,'500 tur sonunda ne değişti?',color='white',size=24,weight='bold')
fig.text(.08,.87,'Açık alan    /    20 eşleşmiş test ortamı    /    24 av ve 5 avcı    /    150 adım',color='#adbed0',size=12)
blue,red='#53dbed','#ff876c'
for ax in axes.flat:
    ax.set_facecolor('#0c1825')
    ax.spines[:].set_visible(False)
    ax.tick_params(colors='#aabccf',length=0,pad=7)
    ax.grid(axis='y',color='#283b50')
    ax.set_axisbelow(True)
for ax,title,keys,m,c in [
(axes[0,0],'İlk avcılara karşı hayatta kalan avlar',['base','prey'],'prey_alive',blue),
(axes[0,1],'İlk avlara karşı yakalanan avlar',['base','pred'],'kills',red)]:
    ax.set_title(title,loc='left',color='white',pad=14)
    ax.set_ylim(0,24)
    ax.set_yticks([0,6,12,18,24])
    a,b=[values(k,m) for k in keys]
    for u,v in zip(a,b):
        ax.plot([0,1],[u,v],color=c,alpha=.2,lw=1)
    ax.plot([0,1],[a.mean(),b.mean()],color=c,lw=3,marker='o')
    ax.set_xlim(-.24,1.24)
    ax.set_xticks([0,1],['Başlangıç','500. tur'])
    for x,num in [(-.12,a.mean()),(1.12,b.mean())]:
        ax.text(x,num,f'{num:.2f}'.replace('.',','),ha='center',va='center',color=c,weight='bold',size=12)
for ax,title,measure in [(axes[1,0],'Görsel hafıza katsayısı',lambda a:a.memory),(axes[1,1],'Beyindeki bağlantı sayısı',lambda a:len(a.brain.connections))]:
    ax.set_title(title,loc='left',color='white',pad=14)
    steps=list(range(0,501,50))
    for i,c,label in [(0,blue,'Av'),(1,red,'Avcı')]:
        ax.plot(steps,[np.mean([measure(a) for a in checkpoint(n)[i]]) for n in steps],color=c,marker='.',lw=2,label=label)
    ax.set_ylim(bottom=0)
    ax.set_xticks(steps[::2])
    ax.set_xlabel('Seçilim turu',color='#adbed0')
    ax.legend(frameon=False,labelcolor='white',ncol=2,loc='upper left')
fig.savefig(ROOT.parent/'medya/arena-report.png',dpi=125)
