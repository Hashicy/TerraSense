# Milestone 3.3 · Radar-only classification

Radar led in May by 2.20 percentage points of macro F1. Optical led on the other five dates. June remains the best March–July optical cutoff by macro F1. October is a late-season reference.

![Validation metrics across six dates](comparison.png)

| Month-end 2019 | Optical macro F1 | Radar macro F1 | Radar minus optical (points) |
|---|---:|---:|---:|
| March | 32.43% | 19.36% | −13.07 |
| April | 30.05% | 22.67% | −7.38 |
| May | 34.15% | 36.35% | +2.20 |
| June | 42.41% | 29.52% | −12.89 |
| July | 39.21% | 28.75% | −10.46 |
| October | 46.20% | 22.41% | −23.79 |

[Four paired metrics](comparison.csv) · [Crop F1 and support](crop_f1.csv) · [Radar scores and iterations](logistic.csv)

## Experiment

1. Use the same 12 training patches (111,859 crop pixels) and four validation patches (26,722) as the [optical baseline](../../baselines/README.md). Exclude background, void and all test patches. The task assumes known agricultural pixels.
2. At each cutoff fit a fresh unweighted multinomial logistic regression to the [24 standardized radar features](../features/README.md). The optical reference uses 21 optical features. Both use L2 regularization with C = 1, L-BFGS, tolerance 0.0001 and a 1,000 iteration limit. Radar reads optical labels only to check alignment.
3. For each of 18 classes compute a score from the weighted feature sum plus intercept. Softmax divides each exponentiated score by their sum. Training minimizes penalized negative log probability of the observed classes. Predict the highest scoring class.
4. Each dated logistic CSV is an 18 × 18 count matrix with true classes in rows and predictions in columns, ordered by [class ID](../../pilot/classes.csv) from 1 through 18. Accuracy counts all correct pixels. Average F1, intersection over union and recall equally over the ten classes represented in validation. Predictions outside these ten still count as errors.
5. Replay both sets of checkpoints and compare predictions, labels, patch order and confusion matrices. Independently recompute all four metrics. Score columns are fractions and delta columns are percentage points.

## Why May stands out

May radar F1 exceeded optical by 46.56 points for soft winter wheat and 57.51 for winter rapeseed. Radar trailed by 33.98 points for grapevine and 27.01 for leguminous fodder. In June the wheat advantage narrowed to 5.25 points and radar rapeseed F1 dropped from 88.47% to 1.13%. That single class accounted for 8.73 points of downward pressure on radar macro F1, partly offset by other crops.

Rapeseed occurs in only one validation patch. Spatially correlated pixels and limited geographic support constrain generalization. Each date changes the summary features and refits the classifier. The results alone cannot attribute changes to weather or growth stage. Fusion and simulated optical gaps remain separate experiments.

## Reproduction

After [preparing both sensors](../../REPRODUCE.md), run from the project root in the pinned environment. Use only locally trained, trusted joblib files.

```sh
python -m baselines.logistic
python -m radar.logistic
python -m radar.compare
```

The first command is optional when the optical baseline and checkpoints already exist. Model files and pixel predictions remain local under checkpoints/optical and checkpoints/radar.
