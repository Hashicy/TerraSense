"""Build per-pixel feature grids and auditable QA tables."""
import csv
from pathlib import Path
import numpy as np
from pilot.dataset import samples, ROOT
from .features import extract, fit, transform
from .screen import FLAGS

OUT = ROOT.parent / 'data' / 'optical'
REPORT = Path(__file__).parent / 'reports'
CUTOFFS = (20190331,20190430,20190531,20190630,20190731,20191031)
SPLITS = ('train','validation','test')

def write(name,header,rows):
    with (REPORT/name).open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(header)
        writer.writerows(rows)

def run():
    REPORT.mkdir(exist_ok=True)
    with (ROOT/'manifest.csv').open() as f:
        expected = {int(r['id']):r['split'] for r in csv.DictReader(f)}
    if len(expected)!=20:
        raise ValueError('Expected 20 pilot patches')
    quality,summary,stats = [],[],[]
    for cutoff in CUTOFFS:
        base = OUT/str(cutoff)
        rows = []
        for split in SPLITS:
            folder = base/split
            folder.mkdir(parents=True,exist_ok=True)
            seen = set()
            for p in samples(split,cutoff):
                pid = p['id']
                grid,names,dates,q,reject = extract(p['image'],p['dates'],cutoff)
                seen.add(pid)
                if split=='train':
                    rows.append(grid[p['crop_mask']])
                for date,flags,bad in zip(dates,q,reject):
                    quality.append([cutoff,split,pid,date,int(bad),*np.bincount(flags.ravel(),minlength=5)])
                counts = (q==0).sum(0)
                summary.append([cutoff,split,pid,len(dates),reject.sum(),int(counts.sum()),
                                (counts==0).sum(),(counts<2).sum(),np.median(counts)])
                np.savez_compressed(folder/f'{pid}.npz',raw=grid,dates=dates,flags=q,
                                    rejected=reject,labels=p['labels'],names=names)
            if seen!={i for i,s in expected.items() if s==split}:
                raise ValueError(f'Unexpected patch list for {split}')
        params = fit(np.vstack(rows))
        np.savez(base/'scaler.npz',median=params[0],mean=params[1],scale=params[2],names=names)
        stats.extend([cutoff,*r] for r in zip(names,*params))
        for pid,split in expected.items():
            path = base/split/f'{pid}.npz'
            with np.load(path) as z:
                fields = dict(z)
            scaled = transform(fields['raw'],params)
            assert np.isfinite(scaled).all()
            np.savez_compressed(path,**fields,X=scaled)
        print(cutoff,'complete',flush=True)
    write('observations.csv',['cutoff','split','patch','date','rejected',*FLAGS],quality)
    write('coverage.csv','cutoff split patch dates rejected retained no_valid below_two median_count'.split(),summary)
    write('training_stats.csv','cutoff feature median mean scale'.split(),stats)

if __name__=='__main__':
    run()
