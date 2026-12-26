"""Cross-check class counts and controls before plotting the outage experiment."""
import csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from .evaluate import ROOT, OUT, DATES, GAPS, SENSORS, write

KEYS = ['accuracy', 'macro_f1', 'miou', 'balanced_accuracy']


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def report():
    baseline = {int(r['date']): r for r in read(ROOT / 'fusion/results/comparison.csv')}
    classes = read(OUT / 'classes.csv')
    values = {}
    for row in read(OUT / 'scores.csv'):
        d, g, s = int(row['date']), int(row['gap']), row['model']
        scores = [float(row[k]) for k in KEYS]
        matches = [r for r in classes if all(r[k] == row[k] for k in ('date','gap','model'))]
        n, p, t = np.array([[int(r[k]) for k in ('support','predicted','true_positive')]
                            for r in matches]).T
        assert len(n) == 10 and n.sum() == 26722
        check = [t.sum()/n.sum(), (2*t/(n+p)).mean(), (t/(n+p-t)).mean(), (t/n).mean()]
        np.testing.assert_allclose(scores, check, rtol=0, atol=1e-12)
        if not g or s == 'radar':
            np.testing.assert_allclose(scores, [float(baseline[d][s+'_'+k]) for k in KEYS])
        values[d,g,s] = scores
    assert len(values) == 54
    rows = []
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.6), sharey=True)
    for ax, g in zip(axes, GAPS):
        for sensor, color, mark in zip(SENSORS, ['#0b7856','#be5119','#4944bb'], 'osD'):
            a = np.array([values[d,g,sensor] for d in DATES])
            control = np.array([values[d,0,sensor] for d in DATES])
            loss = 100*(control[:,1]-a[:,1])
            rows.append([g, sensor, *a.mean(0), loss.mean()])
            ax.plot([3,4,5,6,7,10], a[:,1]*100, color=color, marker=mark, lw=2, label=sensor.title())
        ax.set_title(f'{g}-day gap' if g else 'No added gap', loc='left', weight='bold')
        ax.set_xticks([3,4,5,6,7,10], ['Mar','Apr','May','Jun','Jul','Oct'])
        ax.set_ylim(0,50)
        ax.grid(axis='y', alpha=.25)
        ax.spines[:].set_visible(False)
    axes[0].set_ylabel('Validation macro F1 (%)')
    fig.legend(*axes[0].get_legend_handles_labels(), loc='upper right', ncol=3, frameon=False)
    fig.suptitle('Crop classification with missing optical observations', x=.05, ha='left', weight='bold')
    fig.text(.05,.03,'2019 month-end cutoffs   •   26,722 pixels in four validation patches   •   Radar coverage unchanged')
    fig.tight_layout(rect=(0,.08,1,.92))
    fig.savefig(OUT / 'comparison.png', dpi=160)
    plt.close(fig)
    write('means.csv', 'gap model accuracy macro_f1 miou balanced_accuracy macro_f1_loss_pp', rows)


if __name__ == '__main__':
    report()
