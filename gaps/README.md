# Milestone 3.5 · Sensitivity to missing optical observations

Fusion led on average macro F1 after a two-week optical outage. Radar alone led after four weeks, winning every cutoff from March through July. Optical led in October under both outages.

![Validation macro F1 by date and gap](results/comparison.png)

| Added gap | Optical | Radar | Fusion | Optical loss | Fusion loss |
|---|---:|---:|---:|---:|---:|
| None | 37.41% | 26.51% | 39.24% | — | — |
| 14 days | 27.02% | 26.51% | 30.96% | 10.39 pp | 8.28 pp |
| 28 days | 19.36% | 26.51% | 22.83% | 18.05 pp | 16.41 pp |

Each entry averages six cutoff scores equally. Loss is the same model's control minus its outage score in percentage points, computed before rounding. Fusion reduced the average loss relative to optical by 2.11 points at 14 days and 1.64 at 28 days.

## Design

1. Freeze the [18 fitted classifiers](../fusion/README.md) and their training scalers. Evaluate the same 26,722 agricultural pixels on four validation patches. This measures an unexpected outage at prediction time. No retraining or test-set selection occurs.
2. For prediction date D and gap g, retain Sentinel-2 acquisitions through D minus g calendar days inclusive. For 30 June the 14-day run removes 17–30 June and the 28-day run removes 3–30 June. The control includes all available dates through D with normal screening.
3. Remove acquisitions before cloud and shadow screening. Recompute the screening references, indices and temporal summaries. Earlier quality flags may change. Measure days since last valid observation against D, then use the original training medians and scaling parameters.
4. Leave Sentinel-1 unchanged. Score the 21 optical features, 24 radar features and 45 combined features. Verify that all control predictions match saved outputs and radar predictions stay identical throughout.
5. For each supported class compute F1 as twice the true positives divided by the sum of actual and predicted counts. Average over the ten supported classes. The report also verifies accuracy, mean IoU and balanced accuracy from class counts.

## Interpretation

July's 28-day gap removed 88,525 previously clear crop pixel observations, compared with 17,828 in October. A pixel observed on three dates counts three times. Every crop pixel retained at least one earlier usable observation. The frozen fusion model still uses optical summaries when they become stale. Radar alone is a useful fallback candidate for long outages, subject to independent validation.

The outages remove entire acquisition windows uniformly. They do not reproduce spatially varying cloud cover or evaluate cloud detection. Four patches and repeated observations of the same pixels limit generalization. The experiment does not establish a universal switching threshold.

## Reproduce

Complete the [model workflows](../REPRODUCE.md) first. Use the pinned environment and trusted local checkpoints. Run from the project root.

```sh
python -m gaps.evaluate
python -m gaps.report
```

[54 evaluations](results/scores.csv) · [Six-date means](results/means.csv) · [Patch coverage](results/coverage.csv) · [Class counts](results/classes.csv)

Scores are fractions except for loss in percentage points. Coverage counts removed clear pixel observations using control flags and remaining observations using recomputed flags. Class counts list supported classes only. Predictions of unsupported classes still count as errors.
