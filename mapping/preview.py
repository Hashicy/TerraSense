"""Plot the native grid for each validation patch without resampling labels."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap,LinearSegmentedColormap
from matplotlib.patches import Patch
import numpy as np
import rasterio
import csv
from pathlib import Path
base=Path(__file__).resolve().parent
colors=['#'+s for s in '23875f e8b04c e56a35 97743c ead932 b49c62 f6cd78 864b99 c45279 87bccc c4aa89 5587c2 8b4c38 91c85d 4ab5ac 245831 727bb6 c68cbf'.split()]
names=[r['name'] for r in csv.DictReader((base.parent/'pilot/classes.csv').open())][1:19]
for folder in sorted((base/'rasters').iterdir()):
    if not folder.is_dir():continue
    def read(name):
        with rasterio.open(folder/(name+'.tif')) as f:return f.read(1,masked=True)
    truth=read('truth')
    fig,axes=plt.subplots(2,5,figsize=(16,8))
    def draw(ax,x,title,cmap,low,high):
        im=ax.imshow(x,cmap=cmap,vmin=low,vmax=high,interpolation='nearest')
        ax.set_title(title,loc='left',fontsize=12,weight='bold')
        ax.set_axis_off()
        return im
    def pred(date):return read(f'logistic_{date}_prediction')
    crops=ListedColormap(colors)
    draw(axes[0,0],truth,'Ground truth',crops,1,18)
    draw(axes[0,1],pred(20190630),f'June   {float((pred(20190630)==truth).mean()):.1%}',crops,1,18)
    draw(axes[0,2],read('logistic_20190630_error'),'Teal correct · Red wrong',ListedColormap(['#16796f','#e14a2b']),0,1)
    for ax,k,title,stops in zip(axes[0,3:],['confidence','entropy'],['Confidence','Entropy'],['f7fbff b8dff1 5db2cf 2174ac 08306b','fff8e8 ffc66a f47d4e b53779 490b60']):
        cm=LinearSegmentedColormap.from_list(k,['#'+s for s in stops.split()])
        im=draw(ax,read('logistic_20190630_'+k),title,cm,0,1)
        fig.colorbar(im,cax=ax.inset_axes([.05,-.075,.9,.04]),orientation='horizontal',ticks=[0,.5,1])
    for ax,date,title in zip(axes[1],[20190331,20190430,20190531,20190731,20191031],['March','April','May','July','October']):
        y=pred(date)
        draw(ax,y,f'{title}   {float((y==truth).mean()):.1%}',crops,1,18)
    fig.subplots_adjust(left=.025,right=.975,top=.87,bottom=.17,hspace=.35,wspace=.08)
    fig.text(.025,.963,f'TerraSense   /   {folder.name}     •     Logistic regression   /   2019',fontsize=19,weight='bold')
    fig.text(.025,.924,'June diagnostics above   •   Other cutoffs and crop accuracy below   •   White pixels excluded   •   Native patch orientation',fontsize=11)
    fig.legend(handles=[Patch(color=c,label=n) for c,n in zip(colors,names)],loc='lower center',ncol=6,frameon=False,fontsize=10)
    fig.savefig(base/f'overview_{folder.name}.png',dpi=135)
    plt.close(fig)
