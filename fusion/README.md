# Milestone 3.4 · Optical and radar fusion

Fusion led on validation macro F1 at four cutoffs. May saw the largest gain over the stronger single sensor. July achieved the highest March–July macro F1 across all three approaches. Optical alone led in June and October.

![Validation scores by prediction date](results/comparison.png)

| 2019 month-end | Optical F1 | Radar F1 | Fusion F1 | Fusion gain (points) |
|---|---:|---:|---:|---:|
| March | 32.43% | 19.36% | 32.97% | +0.54 |
| April | 30.05% | 22.67% | 32.25% | +2.20 |
| May | 34.15% | 36.35% | 41.36% | +5.01 |
| June | 42.41% | 29.52% | 41.32% | −1.09 |
| July | 39.21% | 28.75% | 43.44% | +4.23 |
| October | 46.20% | 22.41% | 44.08% | −2.12 |

[Four metrics](results/comparison.csv) · [Per-crop F1](results/crop_f1.csv) · [Training iterations](results/logistic.csv)

## Method

1. Use the same twelve training patches (111,859 crop pixels) and four validation patches (26,722). Both loaders use sorted patch IDs and the same row-major agricultural mask. Check matching label grids, patch order and dates through each cutoff. The four test patches are excluded.
2. Join 21 standardized optical features and 24 standardized radar features at each pixel. Each sensor uses its own acquisition calendar and training-only scaling. A shared month-end cutoff allows different acquisition days.
3. Fit one fresh unweighted logistic regression per cutoff. Each class score is the sum of an intercept and two learned dot products, one per sensor. Softmax converts the 18 scores to probabilities. L-BFGS minimizes cross-entropy with L2 regularization (C = 1, tolerance 0.0001, maximum 1,000 iterations). Each class can weight the sensors differently. The linear model has no explicit cross-sensor interaction terms.
4. Replay all 18 checkpoints. Verify saved predictions, labels, patch IDs and confusion matrices, then independently recompute the four metrics. Dated matrices use true classes in rows and predictions in columns, ordered by IDs 1–18. Accuracy counts correct pixels. Macro F1, mean IoU and balanced accuracy average F1, intersection over union and recall across the ten classes present in validation.
5. CSV scores are fractions. Each gain is 100 × (fusion − max(optical, radar)) for that row and metric. Per-crop gains use the stronger sensor for each crop, so their average need not equal the overall gain.

## Reading the results

In May, fusion improved grapevine F1 to 82.79% and maize to 74.73%. Radar retained a large advantage on soft winter wheat (67.85% versus 53.65% fusion). Fusion achieved higher macro F1 while radar achieved higher accuracy. The metrics weight crops and pixels differently.

In June, winter rapeseed F1 fell from 37.41% optical to 9.03% fusion. This class alone reduced the difference in macro F1 by 2.84 points before gains elsewhere. Rapeseed occurs in only one validation patch. Nearby pixels are correlated, and four patches provide limited evidence of geographic generalization. These comparisons use observed optical availability. The [controlled outage experiment](../gaps/README.md) measures sensitivity to missing recent acquisitions.

## Reproduction

Complete the [single-sensor workflows](../REPRODUCE.md) first. From the repository root with the pinned environment active, use only trusted local checkpoints.

```sh
python -m fusion.logistic
python -m fusion.compare
```

Models and pixel predictions stay under checkpoints/fusion locally. The comparison uses checkpoints/optical and checkpoints/radar as references.
