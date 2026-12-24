import json
from pathlib import Path
import numpy as np
import rasterio as rio
from rasterio.transform import from_bounds
from rasterio.features import bounds
raw=Path('data/raw')
out=Path('gis')
out.mkdir(exist_ok=True)
features=json.loads((raw/'metadata.geojson').read_text())['features']
f=next(x for x in features if x['properties']['ID_PATCH']==30000)
p=f['properties']
transform=from_bounds(*bounds(f['geometry']),128,128)
def load(name):
    return np.load(raw/f'{name}_30000.npy',allow_pickle=False)
labels=load('TARGET')[0]
assert labels.shape==(128,128) and labels.max()<=19
def write(name,x):
    x=np.atleast_3d(x).transpose(2,0,1)
    path=out/(name+'.tif')
    with rio.open(path,'w',driver='GTiff',width=128,height=128,count=len(x),dtype=x.dtype,crs='EPSG:2154',transform=transform) as dst:
        dst.write(x)
    with rio.open(path) as src:
        assert src.transform.almost_equals(transform) and np.array_equal(src.read(),x)
write('crop_ids',labels)
edges=np.zeros_like(labels,bool)
edges[1:] |= labels[1:]!=labels[:-1]
edges[:,1:] |= labels[:,1:]!=labels[:,:-1]
for s,c in [('S1A',3),('S2',10)]:
    a=load(s)
    dates=p['dates-'+s]
    assert a.shape==(len(dates),c,128,128) and np.isfinite(a).all()
    print(s,a.shape,min(dates.values()),max(dates.values()))
    x=np.median(a[:,0].astype('float32'),axis=0)
    write(s+'_median_channel0',x)
    lo,hi=np.percentile(x,[2,98])
    rgb=np.repeat(np.clip(255*(x-lo)/(hi-lo),0,255).astype('uint8')[:,:,None],3,axis=2)
    rgb[edges]=[255,185,0]
    write(s+'_overlay',rgb)
    with rio.open(out/(s+'_overlay.tif')) as src:
        from rasterio.shutil import copy
        copy(src,out/(s+'_overlay.png'),driver='PNG')
print(len(features),'patches. Fold',p['Fold'],'Label IDs',np.unique(labels))
