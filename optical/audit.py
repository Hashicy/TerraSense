"""Reopen every archive and check it against its pilot patch and training statistics."""
import numpy as np
from .prepare import CUTOFFS,SPLITS,OUT,write
from .features import fit,transform,extract
from pilot.dataset import samples

def audit():
    summary=[]
    for cutoff in CUTOFFS:
        base=OUT/str(cutoff)
        with np.load(base/'scaler.npz') as z:
            params=tuple(z[k] for k in ('median','mean','scale'))
            names=z['names'].tolist()
        train=[]
        totals=np.zeros(8,dtype=int)
        for split in SPLITS:
            for p in samples(split):
                with np.load(base/split/f"{p['id']}.npz") as z:
                    raw,q,dates=z['raw'],z['flags'],z['dates']
                    assert z['names'].tolist()==names and raw.shape==(128,128,21)
                    np.testing.assert_equal(dates,p['dates'][p['dates']<=cutoff])
                    np.testing.assert_equal(z['labels'],p['labels'])
                    assert q.shape==(len(dates),128,128) and q.max()<=4
                    assert (q[z['rejected']]>0).all()
                    counts=(q==0).sum(0)
                    np.testing.assert_equal(counts,raw[:,:,names.index('valid_count')])
                    assert np.isfinite(z['X']).all()
                    np.testing.assert_equal(transform(raw,params),z['X'])
                    if split=='train':
                        train.append(raw[p['crop_mask']])
                    if p['id']==30000 and cutoff==20190531:
                        x=p['image'].copy()
                        x[p['dates']>cutoff]=0
                        altered=extract(x,p['dates'],cutoff)
                        np.testing.assert_equal(altered[0],raw)
                        np.testing.assert_equal(altered[3],q)
                    totals += [1,len(dates),int(z['rejected'].sum()),q.size,int(counts.sum()),
                               int((counts==0).sum()),int((counts<2).sum()),int((counts[p['crop_mask']]==0).sum())]
        assert totals[0]==20
        for actual,expected in zip(params,fit(np.vstack(train))):
            np.testing.assert_allclose(actual,expected,atol=1e-8)
        summary.append([cutoff,*totals])
        print(summary[-1],flush=True)
    write('summary.csv','cutoff patches patch_dates rejected pixel_dates kept no_valid below_two crop_no_valid'.split(),summary)

if __name__=='__main__':
    audit()
