"""Reconstruct crop-only validation rasters from trusted local checkpoints."""
import csv,json
from pathlib import Path
import joblib,numpy as np,rasterio as rio
from affine import Affine
from baselines.common import ROOT,MODELS,DATES

OUT=ROOT/'mapping'
PATCHES=(10467,20541,30294,40528)
MODELS_USED=('logistic','forest','logistic_balanced','forest_balanced')

def transform(f):
    ring=f['geometry']['coordinates']
    while isinstance(ring[0][0],list):
        ring=ring[0]
    a,b,c,d=np.asarray(ring[:4])[:,:2]
    u,v=(b-a)/128,(d-a)/128
    assert u[0]>9 and v[1]<-9 and np.linalg.norm(a+128*(u+v)-c)<.1
    return Affine(u[0],v[0],a[0],u[1],v[1],a[1])

def save(file,values,mask,tr):
    nodata=255 if values.dtype==np.uint8 else -9999
    grid=np.full(mask.shape,nodata,dtype=values.dtype)
    grid[mask]=values
    with rio.open(file,'w',driver='GTiff',width=128,height=128,count=1,
                  dtype=grid.dtype,crs='EPSG:2154',transform=tr,nodata=nodata,compress='deflate') as dst:
        dst.write(grid,1)
    with rio.open(file) as src:
        assert src.transform.almost_equals(tr) and src.crs.to_epsg()==2154
        np.testing.assert_array_equal(src.read(1),grid)
        np.testing.assert_array_equal(src.read_masks(1)>0,mask)

def run():
    meta=json.loads((ROOT/'data/raw/metadata.geojson').read_text())
    transforms={int(f['id']):transform(f) for f in meta['features'] if int(f['id']) in PATCHES}
    rows=[]
    for date in DATES:
        for key in MODELS_USED:
            stem=MODELS/f'{key}_{date}'
            model=joblib.load(stem.with_suffix('.joblib'))
            np.testing.assert_equal(model.classes_,np.arange(1,19))
            with np.load(stem.with_suffix('.npz')) as z:
                for pid in PATCHES:
                    folder=OUT/'rasters'/str(pid)
                    folder.mkdir(parents=True,exist_ok=True)
                    with np.load(ROOT/f'data/optical/{date}/validation/{pid}.npz') as data:
                        labels=data['labels']
                        mask=(labels>0)&(labels<19)
                        X=data['X'][mask]
                        np.testing.assert_equal(data['names'],z['names'])
                    take=z['patch']==pid
                    truth=labels[mask]
                    np.testing.assert_equal(z['truth'][take],truth)
                    tr=transforms[pid]
                    if date==DATES[0] and key==MODELS_USED[0]:
                        save(folder/'truth.tif',truth.astype('uint8'),mask,tr)
                    p=model.predict_proba(X).astype(float)
                    np.testing.assert_allclose(p.sum(1),1,atol=1e-6)
                    pred=model.classes_[p.argmax(1)].astype('uint8')
                    np.testing.assert_equal(pred,z['pred'][take])
                    error=(pred!=truth).astype('uint8')
                    confidence=p.max(1)
                    entropy=-(p*np.log(np.maximum(p,1e-300))).sum(1)/np.log(18)
                    assert np.all((entropy>=0)&(entropy<=1.000001))
                    for name,x in [('prediction',pred),('error',error),('confidence',confidence.astype('float32')),('entropy',entropy.astype('float32'))]:
                        save(folder/f'{key}_{date}_{name}.tif',x,mask,tr)
                    rows.append([pid,date,key,len(truth),error.sum(),1-error.mean(),confidence.mean(),entropy.mean(),int(((confidence>=.8)&(error==1)).sum())])
    with (OUT/'summary.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('patch date model pixels errors accuracy mean_confidence mean_entropy wrong_confidence_ge_80'.split())
        w.writerows(rows)
    print(len(rows),'verified combinations')

if __name__=='__main__':
    run()
