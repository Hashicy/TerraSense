"""Assemble four tile-specific comparison sheets from reopened QGIS projects."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

base=Path(__file__).resolve().parent
rows=list(csv.DictReader((base/'alignment.csv').open()))
review={(r['patch'],r['orbit']) for r in csv.DictReader((base/'boundaries.csv').open()) if r['review']=='True'}
for tile in sorted({r['tile'] for r in rows}):
    ids=sorted({r['patch'] for r in rows if r['tile']==tile})
    fig,axes=plt.subplots(len(ids),3,figsize=(8,12))
    for i,pid in enumerate(ids):
        patch={r['orbit']:r for r in rows if r['patch']==pid}
        for j,key in enumerate(['S2','S1A','S1D']):
            ax=axes[i,j]
            ax.imshow(plt.imread(base.parent/f'data/radar/renders/{pid}_{key}.png'))
            ax.set_xticks([])
            ax.set_yticks([])
            ax.spines[:].set_visible(False)
            if i==0:
                ax.set_title(['Sentinel-2 optical','Sentinel-1 ascending','Sentinel-1 descending'][j],fontsize=11)
            if j==0:
                ax.set_ylabel(pid+'   /   '+patch['S1A']['split'],fontsize=10)
            elif patch[key]['review']=='True' or (pid,key) in review:
                ax.text(.03,.04,'Review',transform=ax.transAxes,color='white',fontsize=9,
                        bbox=dict(facecolor='#923128',edgecolor='none',pad=2))
    fig.suptitle('TerraSense   /   '+tile.upper()+'     •     Spatial alignment',weight='bold',fontsize=15)
    fig.text(.07,.018,'Gold lines mark label changes. Each image uses its own contrast stretch. Review flags mark a sensor or label check.',fontsize=8)
    fig.subplots_adjust(top=.92,bottom=.045,left=.08,right=.99,wspace=.03,hspace=.07)
    fig.savefig(base/f'{tile}.png',dpi=145)
    plt.close(fig)
