"""Retrospective training-only crop profiles. No interpolation or test labels."""
import csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from .features import ROOT, DATA, REPORT, source, table

MONTHS=[201810,201811,201812]+list(range(201901,201911))
VARS=['NDVI','A_VV','A_VH','A_ratio','D_VV','D_VH','D_ratio']

def corr(x,y):
    if len(x)<4 or min(np.ptp(x),np.ptp(y))==0:
        return np.nan
    return np.corrcoef(x,y)[0,1]

def run():
    with (ROOT/'pilot/classes.csv').open() as f:
        names={int(r['id']):r['name'] for r in csv.DictReader(f)}
    records=[]
    for pid,split,y,series in source():
        if split!='train':
            continue
        with np.load(ROOT/f'pilot/train/{pid}.npz') as z,np.load(DATA/f'optical/20191031/train/{pid}.npz') as qa:
            dates=z['dates']
            np.testing.assert_equal(dates,qa['dates'])
            red,nir=z['s2'][:,[2,6]].astype(float).transpose(1,0,2,3)
            ndvi=np.divide(nir-red,nir+red,out=np.full_like(red,np.nan),where=(qa["flags"]==0)&((nir+red)>0))
        for c in range(1,19):
            mask=y==c
            if not mask.any():
                continue
            optical=ndvi[:,mask]
            valid=np.isfinite(optical).mean(1)>=.5
            radar=[(d,np.median(x[:,:,mask],axis=2)) for d,x in series]
            for m in MONTHS:
                sel=(dates//100==m)&valid
                v=np.median(np.nanmedian(optical[sel],1)) if sel.any() else np.nan
                parts=[x[d//100==m] for d,x in radar]
                values=[np.median(a,0) if len(a) else [np.nan]*3 for a in parts]
                records.append([c,pid,m,mask.sum(),sel.sum(),*map(len,parts),v,*values[0],*values[1]])
    header=' '.join(VARS)
    table('patch_month.csv','id patch month pixels optical_dates asc_dates desc_dates '+header,records)
    data=np.array(records)
    curves,associations=[],[]
    for c in range(1,19):
        a=data[data[:,0]==c]
        for month in MONTHS:
            obs=a[a[:,2]==month,7:]
            vals=[np.nanmedian(x) if np.isfinite(x).any() else np.nan for x in obs.T]
            curves.append([c,names[c],month,*np.isfinite(obs[:,[0,1,4]]).sum(0),*vals])
        for j in range(1,7):
            matched=a[np.isfinite(a[:,7])&np.isfinite(a[:,7+j])]
            bypatch=[]
            for pid in np.unique(a[:,1]):
                z=matched[matched[:,1]==pid]
                bypatch.append(corr(z[:,7],z[:,7+j]))
            usable=[r for r in bypatch if np.isfinite(r)]
            associations.append([c,names[c],VARS[j],len(matched),len(usable),
                                 np.median(usable) if usable else np.nan])
    table('monthly.csv','id crop month optical_patches asc_patches desc_patches '+header,curves)
    table('correlations.csv','id crop radar matched_patch_months usable_patches median_within_patch_r',associations)
    for page in range(3):
        fig,axes=plt.subplots(6,4,figsize=(14,12))
        for i,axs in enumerate(axes):
            c=page*6+i+1
            arr=np.array([r[6:] for r in curves if r[0]==c])
            count=int((data[:,0]==c).sum()/len(MONTHS))
            for j,ax in enumerate(axs):
                for idx,color,sym in ([(0,'#137a50','o')] if j==0 else [(j,'#1765a4','o'),(j+3,'#cb5b23','^')]):
                    ax.plot(range(13),arr[:,idx],color=color,marker=sym,ms=3.5,lw=1.6)
                ax.set_ylim([(-.1,1),(-20,0),(-28,-6),(0,16)][j])
                ax.set_xticks([0,3,6,9,12],['Oct','Jan','Apr','Jul','Oct'] if i==5 else [])
                ax.tick_params(length=0,labelsize=9)
                ax.spines[:].set_visible(False)
                ax.grid(axis='y',alpha=.24)
                if i==0:ax.set_title(['NDVI','VV  (dB)','VH  (dB)','VV / VH  (dB)'][j],weight='bold')
                if j==0:ax.text(-.24,.5,names[c].replace('Fruits, vegetables & flowers','Fruits, vegetables\n& flowers')+f'\n{count} patch'+('es' if count>1 else ''),transform=ax.transAxes,ha='right',va='center',fontsize=10)
        fig.subplots_adjust(left=.185,right=.98,bottom=.07,top=.875,hspace=.32,wspace=.28)
        fig.text(.045,.95,'Seasonal crop profiles   /   October 2018 – October 2019',fontsize=19,weight='bold')
        for x,label,color in [(.045,'●  Optical NDVI','#137a50'),(.23,'●  Ascending radar','#1765a4'),(.44,'▲  Descending radar','#cb5b23')]:
            fig.text(x,.916,label,color=color,fontsize=12)
        fig.text(.045,.014,'Training patches only. Points show monthly medians across patches with data. Gaps indicate missing observations.   •   '+str(page+1)+' / 3',fontsize=10)
        fig.savefig(REPORT/f'profiles_{page+1}.png',dpi=140)
        plt.close(fig)

if __name__=='__main__':
    run()
