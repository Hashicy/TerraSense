import numpy as np
import warnings
from .screen import BANDS, screen

def ratio(a,b):
    return np.divide(a-b,a+b,out=np.full_like(a,np.nan),where=(a+b)>0)

def extract(image,dates,cutoff):
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore',message='All-NaN slice encountered')
        return _extract(image,dates,cutoff)

def _extract(image,dates,cutoff):
    dates,x,q,reject = screen(image,dates,cutoff)
    x = np.where(q[:,None]==0,x,np.nan)
    f = {band+'_median':np.nanmedian(x[:,j],0) for j,band in enumerate(BANDS)}
    n = x[:,6]
    v = ratio(n,x[:,2])
    f['NDMI_median'] = np.nanmedian(ratio(n,x[:,8]),0)
    f['NDRE_median'] = np.nanmedian(ratio(x[:,7],x[:,3]),0)
    f['NDVI_median'] = np.nanmedian(v,0)
    f['NDVI_min'] = np.nanmin(v,0)
    f['NDVI_max'] = np.nanmax(v,0)
    f['NDVI_range'] = f['NDVI_max']-f['NDVI_min']
    ok = np.isfinite(v)
    count = ok.sum(0)
    last = len(v)-1-ok[::-1].argmax(0)
    f['NDVI_latest'] = np.take_along_axis(v,last[None],0)[0]
    def day(d):
        return np.datetime64(f'{str(d)[:4]}-{str(d)[4:6]}-{str(d)[6:]}')
    t = np.array([(day(d)-day(cutoff)).astype(int) for d in dates])[:,None,None]
    f['days_since_valid'] = np.where(count>0,-t[:,0,0][last],np.nan)
    centered = t - (t*ok).sum(0)/np.maximum(count,1)
    denom = (centered**2*ok).sum(0)
    f['NDVI_slope_per_day'] = np.divide(np.nansum(centered*v,0),denom,
        out=np.full(count.shape,np.nan),where=count>=2)
    f['valid_count'] = count
    f['valid_fraction'] = count/len(v)
    return np.stack(list(f.values()),-1).astype('float32'),list(f),dates,q,reject

def fit(train):
    med = np.nanmedian(train,0)
    if not np.isfinite(med).all():
        raise ValueError('Training feature entirely missing')
    filled = np.where(np.isnan(train),med,train).astype(float)
    scale = filled.std(0)
    return med,filled.mean(0),np.where(scale>0,scale,1)

def transform(x,params):
    med,mean,scale = params
    return ((np.where(np.isnan(x),med,x)-mean)/scale).astype('float32')
