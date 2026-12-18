"""Rebuild the static comparison figure from the exported census (optional Matplotlib)."""
import json
from pathlib import Path

from matplotlib.figure import Figure
from matplotlib.lines import Line2D
import numpy as np

HISTORY=Path(__file__).resolve().parents[1]/'history'
INK, MUTED, OCEAN, RULE='#ecf8f5','#afd1d6','#071e29','#30515b'


def draw(data):
    fig=Figure(figsize=(12,8.4),dpi=140,facecolor=OCEAN)
    fig.text(.055,.946,'İki denizde 47.600 adım',size=22,weight='bold',color=INK)
    fig.text(.945,.95,'LAGÜN     /     102.400 – 150.000',ha='right',size=11,color=MUTED)
    axes=fig.subplots(3,2)
    fig.subplots_adjust(left=.075,right=.96,bottom=.10,top=.80,wspace=.15,hspace=.60)
    palettes=[['#78ead7','#ffbc73'],['#53cde5','#ae90e5','#f8ce67','#f77d76'],
              ['#82f4ce','#d5a5ff','#ff9884']]
    labels=[['Ekotip A','Ekotip B'],data[0]['series'][0]['labels'][3:],
            ['Gözlenen','Beklenen','Eşik %85']]
    for col,arm in enumerate(data):
        x=np.array([s['t'] for s in arm['series']])
        groups=np.array([[g['pop'] for g in s['groups']] for s in arm['series']]).T
        for row,axis in enumerate(axes[:,col]):
            axis.set_facecolor(OCEAN)
            axis.spines[:].set_visible(False)
            axis.set_xlim(x[0],x[-1])
            axis.set_axisbelow(True)
            axis.grid(axis='y',color=RULE,linewidth=.7)
            axis.tick_params(colors=MUTED,labelsize=9,length=0,pad=6)
            ticks=[x[0],115000,127000,139000,x[-1]]
            axis.set_xticks(ticks,[f'{v:,}'.replace(',','.') for v in ticks] if row==2 else [])
            if row==0:
                axis.text(0,1.44,arm['atlas'],size=16,weight='bold',color=INK,transform=axis.transAxes)
                axis.set_ylim(0,300)
                axis.set_yticks([0,100,200,300])
                for values,color in zip(groups[1:3],palettes[0]):
                    axis.plot(x,values,color=color,lw=1.45)
            else:
                axis.set_ylim(0,100)
                axis.set_yticks([0,50,100],['%0','%50','%100'])
                if row==1:
                    axis.stackplot(x,100*groups[3:]/groups[0],colors=palettes[1],lw=0)
                else:
                    series=arm['series']
                    axis.plot(x,[s['observed']*100 for s in series],color=palettes[2][0],lw=1.5)
                    axis.plot(x,[s['isolation']['expected']*100 for s in series],color=palettes[2][1],lw=1.4)
                    axis.axhline(85,color=palettes[2][2],ls='--',lw=1.2)
            axis.set_title(['Canlı sayısı','Gövde biçimlerinin payı','Üreme yalıtımı'][row],
                           loc='left',color=INK,size=11,pad=10)
            handles=[Line2D([],[],color=c,ls='--' if row==2 and i==2 else '-',lw=4 if row==1 else 2)
                     for i,c in enumerate(palettes[row])]
            axis.legend(handles,labels[row],loc='lower right',bbox_to_anchor=(1.01,1.048),
                        frameon=False,ncol=len(handles),labelcolor=INK,fontsize=8.5,
                        handlelength=1.1,columnspacing=.9,handletextpad=.45,borderpad=.15)
    fig.text(.075,.029,'Her 100 adımda bir ölçüm  ·  Yalıtım son 2.000 adımı kapsar. Ekotipler ve gövde biçimleri aynı canlıları farklı özelliklere göre gruplar.',
             size=9,color=MUTED)
    fig.savefig(HISTORY/'Iki-Deniz-150000.png')


if __name__=='__main__':
    draw(json.loads((HISTORY/'straits_150000.json').read_bytes()))
