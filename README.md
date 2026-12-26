# TerraSense

TerraSense studies how early satellite imagery can identify the crop growing at a known agricultural pixel. The first experiment uses Sentinel-2 optical images of French farmland from 2018–2019. The [outage experiment](gaps/README.md) tests how the classifiers respond when recent optical observations are missing.

**Current result.** [Optical and radar fusion](fusion/README.md) led on validation macro F1 in March, April, May and July. July fusion scored 43.44%, the best March–July result among the three unweighted logistic models. Optical alone led in June and October. These scores use four validation patches. With simulated 14-day optical gaps, fusion led on six-date mean macro F1 (30.96%). With 28-day gaps, radar alone led (26.51%). Final testing remains pending.

[Explore the maps](mapping/README.md) · [Reproduce the analysis](REPRODUCE.md) · [Data and licence](DATA.md) · [Research roadmap](ROADMAP.md)

![Patch 10467 showing reference crops, predictions, errors, confidence and uncertainty](mapping/overview_10467.png)

The top row compares June predictions with the annual crop labels. Red marks errors. Dark blue indicates high model confidence, while purple indicates uncertainty spread across several crops. White areas are outside the labelled crop mask. The lower row shows how the predicted classes change as more images become available.

## What the pilot measures

Each model predicts one of 18 agricultural classes from the observations available by a given month end. All classifiers use the same 21 features and patch splits. Different dates have different models. October provides a retrospective comparison.

| June model | Accuracy | Macro F1 | Mean IoU |
|---|---:|---:|---:|
| Logistic regression | 66.40% | 42.41% | 32.71% |
| Weighted logistic regression | 40.55% | 37.40% | 25.41% |
| Random forest | 64.50% | 33.45% | 26.68% |
| Weighted random forest | 53.74% | 32.12% | 24.02% |

Accuracy counts correct pixels. Macro F1 gives each observed crop equal weight when combining precision and recall. Mean IoU measures the overlap of predicted and reference pixels for each crop, then averages across crops. Only 10 of the 18 training classes occur in validation. Predictions into absent classes still count as mistakes.

The distinction matters. In June, weighting helped logistic regression identify 255 of 1,229 sunflower pixels, up from 13. It also increased predictions into absent classes from 2,408 to 9,878. [See the confusion matrices and class-level results](imbalance/README.md).

## From imagery to predictions

| Stage | What it produces |
|---|---|
| [1 · Satellite imagery and alignment](gis/README.md) | A paired optical and radar example, colour composites and a vegetation index map |
| [1 · Seasonal crop patterns](phenology/README.md) | Greenness curves for six classes on patch 30000 |
| [1 · Spatial sampling](pilot/README.md) | Twenty labelled patches across four satellite tiles |
| [2.1 · Optical preprocessing](optical/README.md) | Cloud and shadow flags, spectral features and training-only scaling |
| [2.2–2.3 · Classification](baselines/README.md) | Logistic regression and random forest results at six cutoffs |
| [2.4 · Error analysis](imbalance/README.md) | Class weighting, spatial errors and a feature removal experiment |
| [2.5 · Mapping](mapping/README.md) | Four portable QGIS projects with 97 layers each |

## Radar coverage

[Milestone 3.1](radar/README.md) adds 2,784 radar patch observations and 20 portable alignment projects. Direct sensor comparisons peaked within one pixel per axis. Nine patches have separate label-boundary review flags.

[Milestone 3.2](radar/features/README.md) adds 24 radar features at six cutoffs and compares seasonal radar returns with NDVI for 18 agricultural classes.

[Milestone 3.3](radar/results/README.md) compares radar and optical logistic regression on identical validation pixels.

## Limits of the evidence

- The input mask identifies agricultural pixels in advance. The models do not locate farmland or delineate field boundaries.
- The splits share four satellite tiles. Nearby pixels within a field are correlated, and four validation patches provide limited evidence about other regions.
- Cloud and shadow flags use heuristics. Confidence values are uncalibrated. In June, 1,897 incorrect logistic predictions had confidence of at least 80%.
- The held-out test patches have been prepared and checked for integrity. Model selection and reported scores use validation data only.
