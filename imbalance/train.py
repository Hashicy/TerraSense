"""Match the two baseline configurations, changing only class_weight."""
import csv
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from baselines.common import run, matrix, DATES

if __name__ == '__main__':
    _, y, _, _ = matrix(DATES[0], 'train')
    ids, counts = np.unique(y, return_counts=True)
    weights = len(y)/(len(ids)*counts)
    np.testing.assert_allclose(counts*weights, len(y)/18)
    with Path(__file__).with_name('weights.csv').open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['id','pixels','weight'])
        writer.writerows(zip(ids,counts,weights))
    run('logistic_balanced', lambda: LogisticRegression(
        alpha=1.0, solver='lbfgs', max_iter=1000, tol=1e-4, class_weight='balanced'))
    run('forest_balanced', lambda: RandomForestClassifier(
        n_estimators=100, min_samples_leaf=5, max_features='sqrt',
        random_state=42, n_jobs=4, class_weight='balanced'))
