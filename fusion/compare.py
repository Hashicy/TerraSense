"""Verify all 18 models against saved predictions and compare identical pixels."""
import csv
import numpy as np
from baselines import common
from radar import logistic as radar
from radar.compare import KEYS, replay, plot
from . import logistic

GROUPS = ['optical', 'radar', 'fusion', 'gain_over_best_single_pp']


def compare():
    with (common.ROOT / 'pilot/classes.csv').open() as f:
        crops = {int(r['id']): r['name'] for r in csv.DictReader(f)}
    rows, classes = [], []
    for date in common.DATES:
        runs = [replay(module, date) for module in (common, radar, logistic)]
        truth, ids = runs[0][:2]
        for y, patches, *_ in runs[1:]:
            np.testing.assert_array_equal(y, truth)
            np.testing.assert_array_equal(patches, ids)
        a, b, c = [run[2] for run in runs]
        rows.append([date, *a, *b, *c, *(100 * (c - np.maximum(a, b)))])
        for label, u, v, w in zip(np.unique(truth), *(run[3] for run in runs)):
            classes.append([date, crops[label], (truth == label).sum(),
                            u, v, w, 100 * (w - max(u, v))])
    header = ['date'] + [s+'_'+k for s in GROUPS for k in KEYS]
    crop_header = 'date crop support optical_f1 radar_f1 fusion_f1 gain_over_best_single_pp'.split()
    for name, fields, values in [('comparison', header, rows), ('crop_f1', crop_header, classes)]:
        with (logistic.REPORT / (name+'.csv')).open('w', newline='') as f:
            writer = csv.writer(f, lineterminator='\n')
            writer.writerow(fields)
            writer.writerows(values)
    plot(rows, logistic.REPORT, [(1, 'Optical', '#10765b', 'o'), (5, 'Radar', '#b94d20', 's'),
                                 (9, 'Fusion', '#4944bb', 'D')])


if __name__ == '__main__':
    compare()
