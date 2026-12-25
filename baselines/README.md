# Optical baselines • Milestones 2.2 and 2.3

![Paired validation scores](results/comparison.png)

Run from the repository root after [optical preprocessing](../optical/README.md) with the pinned dependencies. CPU training is sufficient. Ask the project owner for GPU access before launching heavier training.

```sh
python -m baselines.logistic
python -m baselines.forest
python -m baselines.compare
```

1. For each cutoff, load the standardized grids from that date only. Keep agricultural IDs 1–18. Use 111,859 training pixels from 12 patches and 26,722 validation pixels from four other patches. Background and void are excluded, so this assumes known agricultural extent. No test patches are read.
2. Fit an independent unweighted multinomial classifier per cutoff. L-BFGS minimizes softmax cross-entropy with L2 regularization (C = 1, tolerance 0.0001, maximum 1,000 iterations). Convergence warnings stop the run.
3. Fit an unweighted forest with 100 bootstrapped Gini trees, square-root feature sampling, minimum leaf size five, seed 42 and four CPU workers. Average class probabilities and choose the maximum. No hyperparameter search.
4. Save models and pixel predictions locally under checkpoints/optical. Only reload trusted local joblib files. The comparison script reproduces predictions, confusion matrices and metrics from each run.

| 2019 cutoff | Logistic accuracy | Forest accuracy | Logistic macro F1 | Forest macro F1 | Logistic mIoU | Forest mIoU |
|---|---:|---:|---:|---:|---:|---:|
| March | 53.36% | 48.29% | 32.43% | 20.61% | 22.94% | 14.48% |
| April | 57.85% | 52.21% | 30.05% | 25.05% | 21.70% | 18.54% |
| May | 55.41% | 56.84% | 34.15% | 26.20% | 24.79% | 20.11% |
| June | 66.40% | 64.50% | 42.41% | 33.45% | 32.71% | 26.68% |
| July | 69.03% | 64.10% | 39.21% | 31.53% | 31.90% | 25.18% |
| October | 66.10% | 58.70% | 46.20% | 31.82% | 35.81% | 24.44% |

Dates are month ends. October is retrospective. June is the strongest early cutoff for both models on macro F1 and mIoU. The July logistic model correctly classified 613 more maize pixels than June but 354 fewer winter barley pixels and 352 fewer leguminous fodder pixels.

Dated CSV matrices have true IDs 1–18 down rows and predicted IDs across columns. Macro F1, mIoU and balanced accuracy average class F1, IoU and recall over the ten classes present in validation. Predictions into absent classes count as errors for the true classes. Missing support is blank in [per-class results](results/per_class.csv). Only four validation patches and shared geographical tiles limit generalization. Pixels within a field are correlated. These scores cannot establish a universal best prediction month.

[Logistic scores](results/logistic.csv) · [Forest scores](results/forest.csv)
