"""Join standardized feature vectors before fitting a single classifier."""
import numpy as np
from baselines import common
from radar import logistic as radar

REPORT = common.ROOT / 'fusion/results'
MODELS = common.ROOT / 'checkpoints/fusion'


def matrix(date, split):
    optical, y, ids, names = common.matrix(date, split)
    sar, labels, patches = radar.matrix(date, split)
    np.testing.assert_array_equal(y, labels)
    np.testing.assert_array_equal(ids, patches)
    x = np.column_stack((optical, sar))
    fields = np.concatenate((names, radar.NAMES))
    assert x.shape == (len(y), 45) and len(set(fields)) == 45
    return x, y, ids, fields


def train():
    names = matrix(common.DATES[0], 'train')[3]

    def aligned(date, split):
        x, y, ids, fields = matrix(date, split)
        np.testing.assert_array_equal(names, fields)
        return x, y, ids

    radar.train(aligned, REPORT, MODELS, names)


if __name__ == '__main__':
    train()
