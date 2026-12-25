"""Comparison panels with shared row-normalized scales and identical class order."""
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.colors import ListedColormap
import numpy as np
from .evaluate import OUT, KEYS, LABELS, DATES, RESULTS, ROOT, MODELS

NAMES=['Meadow','Soft wheat','Maize','Winter barley','Rapeseed','Spring barley',
       'Sunflower','Grapevine','Beet','Triticale','Durum wheat','Fruit / veg / flowers',
       'Potatoes','Legume fodder','Soybeans','Orchard','Mixed cereal','Sorghum']

def confusion(date):
    fig,axes=plt.subplots(2,2,figsize=(17,11),layout='constrained')
    for ax,key,title in zip(axes.flat,KEYS,LABELS):
        cm=np.loadtxt(RESULTS/f'{key}_{date}.csv',delimiter=',')
        keep=cm.sum(1)>0
        values=100*cm[keep]/cm[keep].sum(1,keepdims=True)
        image=ax.imshow(values,cmap='Blues',vmin=0,vmax=100,aspect='auto')
        ax.set_xticks(range(18),NAMES,rotation=52,ha='right',fontsize=8)
        ax.set_yticks(range(10),[f'{NAMES[i]} ({int(cm[i].sum()):,})' for i in np.flatnonzero(keep)],fontsize=9)
        ax.tick_params(length=0)
        ax.set_title(title,loc='left',weight='bold',pad=9)
        for i,j in np.argwhere(values>=.5):
            ax.text(j,i,f'{values[i,j]:.0f}',ha='center',va='center',fontsize=8,
                    color='white' if values[i,j]>54 else '#102636')
        for i,j in enumerate(np.flatnonzero(keep)):
            ax.add_patch(plt.Rectangle((j-.49,i-.49),.98,.98,fill=False,ec='#e18a2d',lw=1.5))
    fig.colorbar(image,ax=axes,shrink=.68,label='Percent of true class')
    fig.suptitle(f'Validation confusion   /   {date}     •     Rows are true classes, columns are predictions\nOrange outlines mark correct predictions. Values under 0.5% are unlabeled.',fontsize=14)
    fig.savefig(OUT/f'confusion_{date}.png',dpi=145)
    plt.close(fig)

def spatial():
    fig,axes=plt.subplots(2,4,figsize=(12,6.8))
    for row,key in enumerate(['logistic','forest']):
        with np.load(MODELS/f'{key}_20190630.npz') as a,np.load(MODELS/f'{key}_balanced_20190630.npz') as b:
            for ax,pid in zip(axes[row],np.unique(a['patch'])):
                with np.load(ROOT/f'data/optical/20190630/validation/{pid}.npz') as z:
                    y=z['labels']
                m=(y>0)&(y<19)
                take=a['patch']==pid
                np.testing.assert_array_equal(y[m],a['truth'][take])
                g=np.zeros_like(y)
                g[m]=1+(a['pred'][take]==y[m]).astype(int)+2*(b['pred'][take]==y[m])
                ax.imshow(g,cmap=ListedColormap(['#eef1f5','#45536b','#c54723','#007d70','#b9d4cc']),vmin=0,vmax=4,interpolation='nearest')
                ax.set_title(f'{key.title()} · {pid}')
                ax.axis('off')
    fig.suptitle('June validation   /   How weighting changes pixel predictions',weight='bold',fontsize=15)
    for x,c,t in zip([.05,.23,.41,.62,.82],['#eef1f5','#45536b','#c54723','#007d70','#b9d4cc'],['Excluded','Both wrong','Lost correct','Gained correct','Both correct']):
        fig.text(x,.035,'■',color=c,fontsize=17)
        fig.text(x+.022,.038,t,fontsize=10)
    fig.tight_layout(rect=(0,.07,1,.97))
    fig.savefig(OUT/'june_errors.png',dpi=140)
    plt.close(fig)

if __name__=='__main__':
    for date in DATES:
        confusion(date)
    spatial()
