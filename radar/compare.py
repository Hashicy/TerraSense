"""Replay trusted local checkpoints and independently verify paired scores."""
import csv
import joblib
import numpy as np
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from sklearn.metrics import accuracy_score, f1_score, jaccard_score, recall_score, confusion_matrix
from baselines import common
from . import logistic

KEYS = ['accuracy', 'macro_f1', 'miou', 'balanced_accuracy']


def replay(module, date):
    x, y, ids, *_ = module.matrix(date, 'validation')
    stem = module.MODELS / f'logistic_{date}'
    model = joblib.load(stem.with_suffix('.joblib'))
    p = model.predict(x)
    with np.load(stem.with_suffix('.npz')) as saved:
        for key, arr in zip(['truth', 'patch', 'pred'], [y, ids, p]):
            np.testing.assert_array_equal(saved[key], arr)
    folder = common.RESULTS if module is common else module.REPORT
    cm = confusion_matrix(y, p, labels=np.arange(1, 19))
    np.testing.assert_array_equal(cm, np.loadtxt(folder / f'logistic_{date}.csv', delimiter=','))
    labels = np.unique(y)
    scores = [accuracy_score(y, p)] + [
        fn(y, p, labels=labels, average='macro') for fn in (f1_score, jaccard_score, recall_score)]
    with (folder / 'logistic.csv').open() as f:
        row = next(r for r in csv.DictReader(f) if int(r['date']) == date)
    np.testing.assert_allclose(scores, [float(row[k]) for k in KEYS], atol=1e-12, rtol=0)
    return y, ids, np.array(scores), f1_score(y, p, labels=labels, average=None)


def compare():
    with (common.ROOT / 'pilot/classes.csv').open() as f:
        crops = {int(r['id']): r['name'] for r in csv.DictReader(f)}
    rows, classes = [], []
    for date in common.DATES:
        y, ids, opt, a = replay(common, date)
        truth, patches, sar, b = replay(logistic, date)
        np.testing.assert_array_equal(y, truth)
        np.testing.assert_array_equal(ids, patches)
        rows.append([date, *opt, *sar, *(100*(sar-opt))])
        for c, u, v in zip(np.unique(y), a, b):
            classes.append([date, crops[c], (y == c).sum(), u, v, 100*(v-u)])
    header = ['date'] + [s+'_'+k for s in ['optical', 'radar', 'delta_pp'] for k in KEYS]
    for name, fields, values in [('comparison', header, rows), ('crop_f1',
            'date crop support optical_f1 radar_f1 delta_pp'.split(), classes)]:
        with (logistic.REPORT / (name+'.csv')).open('w', newline='') as f:
            w = csv.writer(f, lineterminator='\n')
            w.writerow(fields)
            w.writerows(values)
    plot(rows, logistic.REPORT, [(1, 'Optical', '#10765b', 'o'), (5, 'Radar', '#b94d20', 's')])


def plot(rows, folder, series):
    fig, axes = plt.subplots(2, 2, figsize=(10, 7), sharex=True, sharey=True)
    for j, (ax, title) in enumerate(zip(axes.flat, ['Accuracy', 'Macro F1', 'Mean IoU', 'Balanced accuracy'])):
        for offset, label, color, marker in series:
            ax.plot([3,4,5,6,7,10], np.array(rows)[:, offset+j]*100, marker=marker,
                    color=color, label=label, lw=2)
        ax.set_title(title, loc='left', weight='bold')
        ax.set_xticks([3,4,5,6,7,10], ['Mar','Apr','May','Jun','Jul','Oct'])
        ax.set_yticks(range(0,81,20), [f'{v}%' for v in range(0,81,20)])
        ax.grid(axis='y', alpha=.22)
        ax.spines[:].set_visible(False)
    fig.legend(*axes[0,0].get_legend_handles_labels(), loc='upper right', ncol=len(series), frameon=False)
    fig.suptitle('Crop classification · 2019', x=.08, ha='left', weight='bold')
    fig.text(.08,.02,'Unweighted logistic regression  •  26,722 validation pixels  •  4 patches  •  10 supported classes')
    fig.tight_layout(rect=(0,.06,1,.94))
    fig.savefig(folder / 'comparison.png', dpi=160)
    plt.close(fig)


if __name__ == '__main__':
    compare()
