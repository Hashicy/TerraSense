"""Verify both orbits, keep independent calendars, and compare native pixel edges."""
import csv
from datetime import datetime
import json
from pathlib import Path
import numpy as np
import rasterio as rio
from mapping.generate import transform
from .download import ROOT, DATA, IDS

OUT=ROOT/'radar'
ORBITS=('S1A','S1D')

def dates(meta, key):
    values=meta['dates-'+key]
    d=np.array([int(values[str(j)]) for j in range(len(values))])
    assert np.all(np.diff(d)>0)
    for t in d:
        datetime.strptime(str(t),'%Y%m%d')
    return d

def export(path, image, tr):
    with rio.open(path,'w',driver='GTiff',width=128,height=128,count=1,
                  dtype='uint8',transform=tr,crs='EPSG:2154',compress='deflate') as dst:
        dst.write(image,1)
    with rio.open(path) as src:
        assert src.transform.almost_equals(tr) and src.crs.to_epsg()==2154
        np.testing.assert_array_equal(src.read(1),image)

def stretch(x):
    lo,hi=np.percentile(x,[2,98])
    assert hi>lo
    return np.clip((x-lo)*255/(hi-lo),0,255).astype('uint8')

def gradients(x,bands):
    # Median across dates limits isolated speckle and transient optical artifacts.
    result=[]
    for axis in (2,1):
        fields=[]
        for j in bands:
            g=np.median(np.abs(np.diff(x[:,j].astype('float32'),axis=axis)),0)
            g=np.minimum(g,np.percentile(g,99))
            fields.append(g/g.mean())
        result.append(np.mean(fields,axis=0))
    return result

def compare(ref,radar):
    # Direct S1/S2 comparison, independent of the assigned CRS and labels.
    scores=[]
    for dy in range(-4,5):
        for dx in range(-4,5):
            correlations=[]
            for a,b in zip(ref,radar):
                u=a[5:-5,5:-5].ravel()
                v=np.roll(b,(dy,dx),(0,1))[5:-5,5:-5].ravel()
                correlations.append(np.corrcoef(u,v)[0,1])
            scores.append((float(np.mean(correlations)),dx,dy))
    best,dx,dy=max(scores)
    zero=scores[40][0]
    assert np.isfinite([best,zero]).all()
    return dx,dy,zero,best,abs(dx)>1 or abs(dy)>1 or zero<.1

def run():
    geo=json.loads((DATA/'raw/metadata.geojson').read_text())
    assert geo['crs']['properties']['name'].endswith('2154')
    features={int(f['id']):f for f in geo['features']}
    with (ROOT/'pilot/manifest.csv').open() as f:
        split={int(r['id']):r['split'] for r in csv.DictReader(f)}
    assert set(split)==set(IDS) and len(IDS)==20
    rows,cal,edges=[],[],[]
    for pid in sorted(IDS):
        f=features[pid]
        meta=f['properties']
        tr=transform(f)
        times={s:dates(meta,s) for s in ('S2',*ORBITS)}
        start=max(t[0] for t in times.values())
        stop=min(t[-1] for t in times.values())
        common={s:(t>=start)&(t<=stop) for s,t in times.items()}
        folder=DATA/'radar'/str(pid)
        folder.mkdir(exist_ok=True,parents=True)
        with np.load(ROOT/f'pilot/{split[pid]}/{pid}.npz') as z:
            np.testing.assert_array_equal(z['dates'],times['S2'])
            y=z['labels']
            opt=z['s2'][common['S2']]
        assert opt.shape[1:]==(10,128,128) and y.shape==(128,128)
        ref=gradients(opt,[2,6])
        export(folder/'S2.tif',stretch(np.median(opt[:,2],0)),tr)
        boundaries=np.zeros_like(y,dtype='uint8')
        boundaries[1:] |= y[1:]!=y[:-1]
        boundaries[:,1:] |= y[:,1:]!=y[:,:-1]
        export(folder/'edges.tif',boundaries,tr)
        for key in ORBITS:
            x=np.load(DATA/f'raw/{key}_{pid}.npy',allow_pickle=False)
            t=times[key]
            assert x.shape==(len(t),3,128,128) and np.isfinite(x).all()
            assert np.all(x.std(axis=(2,3),dtype=float)>0),(pid,key)
            cal.extend([pid,key,i,d,int(use)] for i,(d,use) in enumerate(zip(t,common[key])))
            a=x[common[key]]
            export(folder/f'{key}.tif',stretch(np.median(a[:,0].astype(float),0)),tr)
            grad=gradients(a,[0,1])
            rows.append([pid,split[pid],meta['TILE'],key,len(t),t[0],t[-1],start,stop,
                         len(a),len(opt),*compare(ref,grad)])
            for axis,g in zip((1,0),grad):
                m=(np.diff(y,axis=axis)!=0)[5:-5,5:-5]
                ratios=[np.roll(g,k,axis=axis)[5:-5,5:-5][m].mean()/g[5:-5,5:-5].mean()
                        for k in range(-4,5)]
                edges.append([pid,key,'x' if axis else 'y',m.sum(),np.argmax(ratios)-4,ratios[4],max(ratios),abs(np.argmax(ratios)-4)>1])
    for name,header,records in [
        ('alignment','patch split tile orbit dates first last common_start common_end radar_used optical_used dx dy zero_corr peak_corr review',rows),
        ('calendar','patch orbit index date in_comparison',cal),
        ('boundaries','patch orbit axis transitions peak_shift zero_ratio peak_ratio review',edges)]:
        with (OUT/f'{name}.csv').open('w',newline='') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(header.split())
            w.writerows(records)

if __name__=='__main__':
    run()
