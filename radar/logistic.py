"""Fit radar-only baselines on the optical experiment's exact crop mask."""
import csv
import warnings
import joblib
import numpy as np
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix
from threadpoolctl import threadpool_limits
from baselines.common import ROOT, DATES, metrics
from .features import NAMES, OUT

REPORT = ROOT / 'radar/results'
MODELS = ROOT / 'checkpoints/radar'


def matrix(date, split):
    if split not in ('train', 'validation'):
        raise ValueError('Test data excluded')
    with (ROOT / 'pilot/manifest.csv').open() as f:
        ids = sorted(r['id'] for r in csv.DictReader(f) if r['split'] == split)
    chunks = []
    for pid in ids:
        path = f'{date}/{split}/{pid}.npz'
        with np.load(OUT / path) as z, np.load(ROOT / 'data/optical' / path) as ref:
            y = z['labels']
            np.testing.assert_array_equal(y, ref['labels'])
            np.testing.assert_array_equal(z['names'], NAMES)
            assert max(z['S1A'].max(), z['S1D'].max()) <= date
            mask = (y > 0) & (y < 19)
            chunks.append((z['X'][mask], y[mask], np.full(mask.sum(), int(pid))))
    x, y, ids = map(np.concatenate, zip(*chunks))
    assert x.shape == (dict(train=111859, validation=26722)[split], 24)
    assert np.isfinite(x).all()
    return x, y, ids


def train(matrix=matrix, results=REPORT, models=MODELS, names=NAMES):
    warnings.simplefilter('error', ConvergenceWarning)
    results.mkdir(exist_ok=True)
    models.mkdir(exist_ok=True, parents=True)
    rows = []
    for date in DATES:
        x, y, patches = matrix(date, 'train')
        v, truth, ids = matrix(date, 'validation')
        assert not np.intersect1d(patches, ids).size
        model = LogisticRegression(C=1., solver='lbfgs', max_iter=1000, tol=1e-4)
        with threadpool_limits(limits=1, user_api='blas'):
            model.fit(x, y)
            pred = model.predict(v)
        np.testing.assert_array_equal(model.classes_, np.arange(1, 19))
        cm = confusion_matrix(truth, pred, labels=model.classes_)
        assert cm.sum() == len(truth) and (cm.sum(1) > 0).sum() == 10
        stem = models / f'logistic_{date}'
        joblib.dump(model, stem.with_suffix('.joblib'), compress=1)
        np.savez_compressed(stem.with_suffix('.npz'), truth=truth, pred=pred, patch=ids, names=names)
        np.savetxt(results / f'logistic_{date}.csv', cm, delimiter=',', fmt='%d')
        rows.append([date, *map(float, metrics(cm)), int(model.n_iter_.max())])
        print(rows[-1], flush=True)
    with (results / 'logistic.csv').open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow('date accuracy macro_f1 miou balanced_accuracy iterations'.split())
        w.writerows(rows)


if __name__ == '__main__':
    train()
