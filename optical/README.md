# Milestone 2.1 • Optical features

After building the pilot splits, run these commands from the repository root with the project environment active.

```sh
python -m unittest optical.test_features
python -m optical.prepare
python -m optical.audit
```

## Inputs and time boundaries

Each of the 20 Sentinel-2 patches is processed independently through 31 March, 30 April, 31 May, 30 June, 31 July and 31 October 2019, inclusive. The last date is a retrospective reference. No label enters feature extraction. Scenes after the requested day are excluded before computing the patch-specific temporal medians. An earlier observation can change status as more context becomes available. Use a separate archive per cutoff. Never truncate the October product to simulate May.

## Cloud and shadow screening

In raw PASTIS units, apply these flags in priority order. References are temporal pixel medians excluding invalid observations.
1. Invalid. Nonfinite or negative band, or nonpositive red plus NIR.
2. Bright. Blue exceeds 1800, or a bright candidate has blue above 75% of red. Candidates have blue above 1000 and 1.65 times its reference, with green above 1000.
3. Dark. Blue at or below zero, or NIR, SWIR1 and green simultaneously below 55%, 65% and 75% of their respective references.
4. Scene remainder. Reject the entire patch-date if more than 40% of pixels are flagged or bright candidates combined, or if median blue exceeds 950. Flag 4 counts only previously unflagged pixels in these scenes.
5. Remaining observations carry code 0 and contribute to features.

These pilot heuristics can confuse bare soil, snow, water and shadows. No independent cloud truth was available. Retention measures coverage. The validity check covers all ten bands.

## Feature grids

Each data/optical/YYYYMMDD/SPLIT/PATCH.npz contains raw and X (128 × 128 × 21), names, labels, dates, flags (time × 128 × 128), and rejected (one boolean per patch-date). The ten band medians are in source units. For each usable observation compute normalized differences (a − b)/(a + b), leaving a zero denominator missing. Use B8/B4 for NDVI, B8/B11 for NDMI and B8A/B5 for NDRE.

The eleven additional features are median NDMI and NDRE, NDVI median, minimum, maximum, range, latest value, linear slope per calendar day, days since last usable observation, count and fraction usable. The slope requires two dates. No temporal interpolation is used. Extrema may be sensitive to residual contamination. Availability features can encode tile or acquisition schedules. The [June experiment](../imbalance/README.md) measures the effect of removing them.

For each cutoff, fit medians to fill missing features on training crop pixels (IDs 1–18) only. Standardize using the filled training means and population standard deviations, substituting one for a zero scale. Apply these parameters unchanged to every split. Raw features preserve missing values. Each cutoff has a scaler.npz file. For a crop-only classifier, mask background and void before fitting or scoring. Known agricultural extent is assumed.

```python
import numpy as np
with np.load('data/optical/20190531/train/30000.npz') as patch:
    y = patch['labels']
    crop = (y > 0) & (y < 19)
    X_train_patch, y_train_patch = patch['X'][crop], y[crop]
    print(X_train_patch.shape, patch['names'])
```

[Cutoff totals](reports/summary.csv) · [Patch coverage](reports/coverage.csv) · [Observation flags](reports/observations.csv) · [Training statistics](reports/training_stats.csv)

At the October cutoff 286 of 940 patch-dates were rejected as whole scenes. The screen retained 10,305,772 of 15,400,960 pixel observations. The six cutoff windows overlap. Do not sum their counts. The [classifiers](../baselines/README.md) use only training and validation grids.
