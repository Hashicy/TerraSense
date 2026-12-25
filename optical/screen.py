"""Cut off observations before estimating any temporal reference."""
import numpy as np

BANDS = ('B2','B3','B4','B5','B6','B7','B8','B8A','B11','B12')
FLAGS = ('kept','invalid','bright','dark','scene_remainder')

def screen(image, dates, cutoff):
    dates = np.asarray(dates)
    if image.shape != (len(dates),10,128,128) or not np.all(np.diff(dates)>0):
        raise ValueError('Expected ordered Sentinel-2 patch')
    use = dates <= cutoff
    if not use.any():
        raise ValueError('No acquisition by cutoff')
    x = image[use].astype('float32')
    b,g,r,n,s = (x[:,j] for j in (0,1,2,6,8))
    invalid = (~np.isfinite(x).all(1)) | (x.min(1)<0) | (r+n<=0)
    # Raw PASTIS units. Ignore invalid measurements in temporal references.
    def ref(v):
        return np.nanmedian(np.where(invalid,np.nan,v),axis=0)
    bright = (b>1000) & (b>1.65*ref(b)) & (g>1000)
    cloud = (b>1800) | (bright & (b>.75*r))
    dark = (b<=0) | ((n<.55*ref(n)) & (s<.65*ref(s)) & (g<.75*ref(g)))
    flags = np.select([invalid,cloud,dark],[1,2,3],0).astype('uint8')
    reject = (((flags!=0)|bright).mean((1,2))>.4) | (np.median(b,(1,2))>950)
    flags[(flags==0)&reject[:,None,None]] = 4
    return dates[use], x, flags, reject
