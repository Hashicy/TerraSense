# Milestone 2.4 · Class weighting and validation errors

The unweighted June logistic model is the early-season reference for the planned radar comparison. Its 42.41% macro F1 and 32.71% mean IoU lead the March–July paired runs. July weighted logistic regression is worth retaining for minority-class comparisons. October is retrospective.

## Paired macro F1 (%)

| Month end | Logistic | Weighted logistic | Forest | Weighted forest |
|---|---:|---:|---:|---:|
| March | 32.43 | 25.36 | 20.61 | 22.40 |
| April | 30.05 | 29.19 | 25.05 | 27.22 |
| May | 34.15 | 28.69 | 26.20 | 27.43 |
| June | 42.41 | 37.40 | 33.45 | 32.12 |
| July | 39.21 | 41.79 | 31.53 | 32.09 |
| October | 46.20 | 38.96 | 31.82 | 29.22 |

Each model uses 111,859 training pixels from 12 patches. Balanced weights equal N/(18 × class count) using training labels only. Logistic regression weights the loss (alpha 1 equals the baseline C 1 in the pinned scikit-learn). Forests weight class contributions and retain 100 trees, minimum leaf size five and seed 42. No manual downsampling. Compare on the same 26,722 validation crop pixels. Test remains held out.

[Overall scores](results/scores.csv) · [Training weights](weights.csv) · [Class metrics](results/classes.csv) · [Directed errors](results/errors.csv) · [Patch accuracy](results/patches.csv)

Macro scores use the ten supported validation classes. Minority F1 averages the four supported classes with under 2% of training crop pixels each (winter barley, winter rapeseed, sunflower and orchard). This descriptive threshold is a pilot choice. Orchard has only 32 validation pixels. Absent-class predictions count against the true class. Precision is blank for no predictions, recall/F1/IoU are blank without ground truth. A single validation split across four patches cannot establish a general benefit. Neighbouring pixels are correlated.

## Read the confusion matrices

Rows represent actual classes and include pixel counts. Columns include all 18 possible predictions. Each row sums to 100% before rounding. Outlines show correct predictions. A blank cell can represent less than 0.5%. Raw counts are in [baseline results](../baselines/results), ordered by class ID 1–18 on both axes.

[March](results/confusion_20190331.png) · [April](results/confusion_20190430.png) · [May](results/confusion_20190531.png) · [June](results/confusion_20190630.png) · [July](results/confusion_20190731.png) · [October](results/confusion_20191031.png)

![June confusion](results/confusion_20190630.png)

June logistic sunflower recall rose from 1.06% to 20.75%, but weighting assigned 1,733 meadow pixels to sorghum. Across all classes, predictions into classes missing from validation rose from 2,408 to 9,878. For the forest, winter barley misclassified as mixed cereal increased from 941 to 1,284 pixels.

![Validation patches in native array orientation](results/june_errors.png)

## Feature checks

[Feature table](results/features.csv) contains signed coefficients on standardized inputs for each logistic class and forest impurity importance. Coefficients describe class logits relative to the other logits. Correlated features can share signal. Neither measure establishes causality.

[June ablation](results/availability.csv) removed valid count, valid fraction and days since last valid observation together. Unweighted logistic macro F1 fell from 42.41% to 38.52%. Forest macro F1 rose from 33.45% to 37.25%. This is a one-date sensitivity check. It cannot establish whether the features encode location.

## Reproduce

Run the [optical pipeline](../optical/README.md) and both [original baselines](../baselines/README.md) first. Use the project environment and trusted local checkpoints only.

```sh
python -m imbalance.train
python -m imbalance.evaluate
python -m imbalance.plots
python -m imbalance.ablation
```

The comparison script reloads both model families and verifies predictions, labels, feature order, patch IDs, confusion matrices and aggregate scores. The ablation records scores only. Generated checkpoints stay local.
