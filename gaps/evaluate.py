"""Stress-test frozen classifiers with trailing Sentinel-2 outages."""
from datetime import datetime, timedelta
import csv
import joblib
import numpy as np
from sklearn.metrics import confusion_matrix
from baselines.common import ROOT, DATES, metrics
from optical.features import extract, transform
from pilot.dataset import samples

OUT = ROOT / 'gaps/results'
SENSORS = ('optical', 'radar', 'fusion')
GAPS = (0, 14, 28)


def boundary(date, gap):
    end = datetime.strptime(str(date), '%Y%m%d')
    return int((end - timedelta(days=gap)).strftime('%Y%m%d'))


def write(name, fields, rows):
    OUT.mkdir(exist_ok=True)
    with (OUT / name).open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(fields.split())
        w.writerows(rows)


def run():
    scores, coverage, classes = [], [], []
    for date in DATES:
        base = ROOT / 'data/optical' / str(date)
        with np.load(base / 'scaler.npz') as s:
            params = tuple(s[k] for k in ('median', 'mean', 'scale'))
            names = s['names']
        stems = [ROOT / 'checkpoints' / sensor / f'logistic_{date}' for sensor in SENSORS]
        models = [joblib.load(path.with_suffix('.joblib')) for path in stems]
        patches = list(samples('validation', date))
        for gap in GAPS:
            blocks = []
            last = boundary(date, gap)
            for p in patches:
                pid, mask = p['id'], p['crop_mask']
                keep = p['dates'] <= last
                raw, fields, dates, flags, _ = extract(p['image'][keep], p['dates'][keep], date)
                np.testing.assert_array_equal(names, fields)
                np.testing.assert_array_equal(dates, p['dates'][keep])
                x = transform(raw, params)
                assert np.isfinite(x).all()
                rel = f'validation/{pid}.npz'
                with np.load(base / rel) as ref, np.load(ROOT / 'data/sar_features' / str(date) / rel) as sar:
                    np.testing.assert_array_equal(ref['labels'], p['labels'])
                    np.testing.assert_array_equal(sar['labels'], p['labels'])
                    if not gap:
                        np.testing.assert_array_equal(x, ref['X'])
                    lost = (ref['flags'][~keep][:, mask] == 0).sum()
                    blocks.append((x[mask], sar['X'][mask], p['labels'][mask], np.full(mask.sum(), pid)))
                counts = (flags[:, mask] == 0).sum(0)
                coverage.append([date, gap, pid, last, dates[-1], (~keep).sum(), lost,
                                 mask.sum(), counts.sum(), (counts == 0).sum()])
            opt, radar, y, ids = map(np.concatenate, zip(*blocks))
            assert len(y) == 26722 and len(np.unique(ids)) == 4
            for sensor, model, stem, x in zip(SENSORS, models, stems, (opt, radar, np.column_stack((opt, radar)))):
                pred = model.predict(x)
                with np.load(stem.with_suffix('.npz')) as ref:
                    np.testing.assert_array_equal(y, ref['truth'])
                    np.testing.assert_array_equal(ids, ref['patch'])
                    if not gap or sensor == 'radar':
                        np.testing.assert_array_equal(pred, ref['pred'])
                cm = confusion_matrix(y, pred, labels=np.arange(1, 19))
                scores.append([date, gap, sensor, *metrics(cm)])
                for i in np.flatnonzero(cm.sum(1)):
                    classes.append([date, gap, sensor, i+1, cm[i].sum(), cm[:, i].sum(), cm[i,i]])
        print(date, 'verified', flush=True)
    write('scores.csv', 'date gap model accuracy macro_f1 miou balanced_accuracy', scores)
    write('coverage.csv', 'date gap patch last_allowed last_retained removed_dates removed_clear_pixel_dates pixels remaining_clear_pixel_dates no_clear_pixels', coverage)
    write('classes.csv', 'date gap model class_id support predicted true_positive', classes)


if __name__ == '__main__':
    run()
