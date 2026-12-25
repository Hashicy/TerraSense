# Milestone 2.5 • Validation maps

Download one self-contained project and open it in QGIS 4.0.3. Each file holds 97 layers for one French PASTIS-R validation patch. The test split was excluded.

| Project | Overview | June logistic correct / crop pixels |
|---|---|---:|
| [10467](projects/TerraSense_10467.qgz) | [Preview](overview_10467.png) | 9,650 / 12,275 |
| [20541](projects/TerraSense_20541.qgz) | [Preview](overview_20541.png) | 1,482 / 4,403 |
| [30294](projects/TerraSense_30294.qgz) | [Preview](overview_30294.png) | 5,125 / 8,202 |
| [40528](projects/TerraSense_40528.qgz) | [Preview](overview_40528.png) | 1,486 / 1,842 |

![Comparison](overview_10467.png)

## Inspect a field

1. Start at Logistic → Jun 2019 → Prediction. Expand its legend to see class IDs by colour. Turn Ground truth on and off above it to compare field shapes. The annual annotation is shared across dates.
2. Turn off both layers and select Error. Teal is correct (0), vermilion incorrect (1). Transparent pixels are background or void. These maps assume known crop extent.
3. Show only Confidence. Darker blue means a higher maximum predicted class probability. These probabilities have not been calibrated. On patch 10467, 571 June logistic predictions with confidence at least 0.8 were wrong.
4. Show only Entropy. Higher values are purple. The index is minus the sum of p log p over 18 classes divided by log 18, with zero terms contributing zero. A uniform distribution gives 1. Low entropy can coexist with a wrong prediction.
5. Switch off the current raster before selecting another month or model. Use Identify Features on the selected layer for pixel values. Compare dates at the same extent. The models are independently trained by cutoff. Changing predictions are not evidence that a farmer changed crops.

## Reproduce

After training the [baselines](../baselines/README.md) and [weighted classifiers](../imbalance/README.md), run from the repository root using trusted checkpoints.

```sh
python -m mapping.generate
python -m mapping.preview
sh mapping/build.sh
```

The last command uses the macOS QGIS 4.0.3 bundle. For other installations run mapping/projects.py using the corresponding PyQGIS environment. The projects embed the GeoTIFFs. Separate generated rasters stay local under mapping/rasters. Class and error nodata is 255. Floating nodata is −9999.

Coordinates use the supplied EPSG:2154 patch ring with an affine fit from the upper left, upper right and lower left. Fourth-corner residuals must be below 0.1 m. This preserves grid rotation and does not independently verify absolute geolocation. Overview panels show native rows and columns. QGIS renders north up.

[Summary](summary.csv) records error counts, mean maximum probability, normalized entropy and high-confidence mistakes. [QGIS checks](qgis_checks.csv) report sampled nontransparent pixels from each reopened layer. The 10467 [desktop captures](captures) show the June logistic example. See [data attribution](../DATA.md).
