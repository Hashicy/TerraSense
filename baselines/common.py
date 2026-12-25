from pathlib import Path
import csv
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATES = (20190331, 20190430, 20190531, 20190630, 20190731, 20191031)
RESULTS = ROOT / 'baselines/results'
MODELS = ROOT / 'checkpoints/optical'


def matrix(date, split):
    if split not in ('train', 'validation'):
        raise ValueError('Held-out test data excluded')
    chunks, labels, ids = [], [], []
    with (ROOT/'pilot/manifest.csv').open() as f:
        patches = sorted(r['id'] for r in csv.DictReader(f) if r['split']==split)
    for pid in patches:
        with np.load(ROOT/'data/optical'/str(date)/split/(pid+'.npz')) as z:
            assert z['dates'].max() <= date
            y = z['labels']
            crop = (y > 0) & (y < 19)
            chunks.append(z['X'][crop])
            labels.append(y[crop])
            ids.append(np.full(crop.sum(),int(pid)))
            if len(chunks)==1:
                names = z['names']
            np.testing.assert_array_equal(names,z['names'])
    X = np.vstack(chunks)
    assert X.shape == (dict(train=111859,validation=26722)[split],21)
    assert np.isfinite(X).all()
    return X, np.concatenate(labels), np.concatenate(ids), names


def metrics(cm):
    tp = cm.diagonal()
    actual, predicted = cm.sum(1), cm.sum(0)
    keep = actual > 0
    denom = actual[keep] + predicted[keep]
    return (tp.sum()/cm.sum(), np.mean(2*tp[keep]/denom),
            np.mean(tp[keep]/(denom-tp[keep])), np.mean(tp[keep]/actual[keep]))


def run(key, factory):
    import warnings, joblib
    from sklearn.exceptions import ConvergenceWarning
    from sklearn.metrics import confusion_matrix
    from threadpoolctl import threadpool_limits
    warnings.simplefilter('error', ConvergenceWarning)
    RESULTS.mkdir(exist_ok=True)
    MODELS.mkdir(parents=True,exist_ok=True)
    with (RESULTS/(key+'.csv')).open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow('date accuracy macro_f1 miou balanced_accuracy iterations_or_trees'.split())
        for date in DATES:
            X,y,train_ids,names = matrix(date,'train')
            V,v,ids,vnames = matrix(date,'validation')
            assert not np.intersect1d(train_ids,ids).size
            np.testing.assert_array_equal(names,vnames)
            model = factory()
            with threadpool_limits(limits=1,user_api='blas'):
                model.fit(X,y)
                pred = model.predict(V)
            cm = confusion_matrix(v,pred,labels=np.arange(1,19))
            assert cm.sum()==len(v) and (cm.sum(1)>0).sum()==10
            stem = MODELS/f'{key}_{date}'
            joblib.dump(model,stem.with_suffix('.joblib'),compress=1)
            np.savez_compressed(stem.with_suffix('.npz'),truth=v,pred=pred,patch=ids,names=names)
            np.savetxt(RESULTS/f'{key}_{date}.csv',cm,delimiter=',',fmt='%d')
            size = int(model.n_iter_.max()) if hasattr(model,'n_iter_') else model.n_estimators
            row = [date,*map(float,metrics(cm)),size]
            print(key,row,flush=True)
            writer.writerow(row)
            f.flush()
