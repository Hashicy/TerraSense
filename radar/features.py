"""Orbit-specific summaries, retaining independent acquisition calendars."""
from collections import defaultdict
import csv
import numpy as np
from .download import ROOT, DATA
from optical.features import fit, transform
from optical.prepare import CUTOFFS

OUT = DATA / 'sar_features'
REPORT = ROOT / 'radar' / 'features'
ORBIT = ('S1A', 'S1D')
CHANNEL = ('VV', 'VH', 'VV_over_VH')
STATS = ('median_db','iqr_db','last3_median_db','slope_db_per_day')
NAMES = [f'{o}_{c}_{s}' for o in ORBIT for c in CHANNEL for s in STATS]

def table(name, header, rows):
    REPORT.mkdir(exist_ok=True)
    with (REPORT/name).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)

def source():
    with (ROOT/'pilot/manifest.csv').open() as f:
        splits={int(r['id']):r['split'] for r in csv.DictReader(f)}
    times=defaultdict(list)
    with (ROOT/'radar/calendar.csv').open() as f:
        for r in csv.DictReader(f):
            seq=times[int(r['patch']),r['orbit']]
            assert len(seq)==int(r['index'])
            seq.append(int(r['date']))
    assert len(splits)==20 and len(times)==40
    for pid,split in splits.items():
        with np.load(ROOT/f'pilot/{split}/{pid}.npz') as patch:
            labels=patch['labels']
        series=[]
        for o in ORBIT:
            t=np.array(times[pid,o])
            x=np.load(DATA/f'raw/{o}_{pid}.npy').astype('float32')
            assert x.shape==(len(t),3,128,128) and np.all(np.diff(t)>0)
            assert np.isfinite(x).all()
            delta=np.abs(x[:,0]-x[:,1]-x[:,2]).max()
            assert delta < .03, (pid,o,delta)
            series.append((t,x))
        yield pid,split,labels,series

def extract(dates,x,cutoff):
    keep=dates<=cutoff
    t=dates[keep]
    if len(t)<3:
        raise ValueError('At least three dates required for a recent median')
    x=x[keep]
    days=np.array([np.datetime64(f'{str(d)[:4]}-{str(d)[4:6]}-{str(d)[6:]}') for d in t]).astype(float)
    days-=days.mean()
    lower,med,upper=np.percentile(x,[25,50,75],axis=0)
    latest=np.median(x[-3:],axis=0)
    slope=np.einsum('i,ijkl->jkl',days,x)/(days@days)
    out=np.stack([med,upper-lower,latest,slope],axis=-1)
    return out.transpose(1,2,0,3).reshape(*med.shape[1:],12).astype('float32'),t

def build():
    checks,stats,coverage=[],[],[]
    for pid,split,y,series in source():
        for o,(d,x) in zip(ORBIT,series):
            checks.append([pid,o,len(d),float(abs(x[:,0]-x[:,1]-x[:,2]).max())])
        for cutoff in CUTOFFS:
            folder=OUT/str(cutoff)/split
            folder.mkdir(parents=True,exist_ok=True)
            (a,ta),(b,tb)=[extract(d,x,cutoff) for d,x in series]
            grid=np.concatenate([a,b],axis=-1)
            assert np.isfinite(grid).all()
            coverage.append([cutoff,split,pid,len(ta),ta[-1],len(tb),tb[-1]])
            np.savez(folder/f'{pid}.npz',raw=grid,labels=y,names=NAMES,S1A=ta,S1D=tb)
    for cutoff in CUTOFFS:
        base=OUT/str(cutoff)
        rows=[]
        paths=sorted(base.glob('*/*.npz'))
        assert len(paths)==20
        for path in paths:
            if path.parent.name=='train':
                with np.load(path) as z:
                    y=z['labels']
                    rows.append(z['raw'][(y>0)&(y<19)])
        train=np.vstack(rows)
        assert train.shape==(111859,24)
        params=fit(train)
        np.savez(base/'scaler.npz',median=params[0],mean=params[1],scale=params[2],names=NAMES)
        stats.extend([cutoff,*r] for r in zip(NAMES,*params))
        for path in paths:
            with np.load(path) as z:
                fields=dict(z)
            np.savez_compressed(path,**fields,X=transform(fields['raw'],params))
        print(cutoff,'complete',flush=True)
    table('ratio_check.csv','patch orbit dates max_abs_error_db',checks)
    table('coverage.csv','cutoff split patch ascending last_ascending descending last_descending',coverage)
    table('scaling.csv','cutoff feature median mean scale',stats)

if __name__=='__main__':
    build()
