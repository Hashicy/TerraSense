"""Run after radar.features to verify every archive against the input series."""
import datetime as dt
import numpy as np
from .features import OUT, ORBIT, CUTOFFS, NAMES, source, extract


def audit():
    train = {c: [] for c in CUTOFFS}
    count = 0
    for pid, split, labels, series in source():
        for cutoff in CUTOFFS:
            base = OUT / str(cutoff)
            with np.load(base / split / f'{pid}.npz') as z, np.load(base / 'scaler.npz') as s:
                raw = z['raw']
                assert raw.shape == (128, 128, 24) and np.isfinite(raw).all()
                np.testing.assert_equal(z['labels'], labels)
                np.testing.assert_equal(z['names'], NAMES)
                np.testing.assert_equal(s['names'], NAMES)
                np.testing.assert_allclose(z['X'], (raw-s['mean'])/s['scale'], atol=1e-6)
                if split == 'train':
                    train[cutoff].append(raw[(labels > 0) & (labels < 19)])
                row, col = divmod(pid % 16384, 128)
                expected = []
                for orbit, (dates, x) in zip(ORBIT, series):
                    t = dates[dates <= cutoff]
                    np.testing.assert_equal(z[orbit], t)
                    days = [dt.datetime.strptime(str(d), '%Y%m%d').toordinal() for d in t]
                    for v in x[:len(t), :, row, col].astype(float).T:
                        q1, med, q3 = np.percentile(v, [25, 50, 75])
                        slope = np.polyfit(np.subtract(days, days[0]), v, 1)[0]
                        expected.extend([med, q3-q1, np.median(v[-3:]), slope])
                    pixel = x[:, :, row:row+1, col:col+1].copy()
                    before = extract(dates, pixel, cutoff)[0]
                    pixel[dates > cutoff] = 999
                    np.testing.assert_equal(extract(dates, pixel, cutoff)[0], before)
                np.testing.assert_allclose(raw[row, col], expected, atol=1e-6)
                count += 1
    for cutoff, blocks in train.items():
        a = np.vstack(blocks).astype(float)
        assert a.shape == (111859, 24)
        with np.load(OUT / str(cutoff) / 'scaler.npz') as s:
            for key, fn in [('median', np.median), ('mean', np.mean), ('scale', np.std)]:
                np.testing.assert_allclose(s[key], fn(a, axis=0), atol=1e-7)
    assert count == 120
    print(count, 'archives verified including dates, sampled statistics and training scaling')


if __name__ == '__main__':
    audit()
