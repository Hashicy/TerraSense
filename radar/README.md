# Sentinel-1 acquisition and alignment

The [PASTIS-R](../DATA.md) pilot now includes ascending (S1A) and descending (S1D) radar observations for the same 20 patches as Sentinel-2. These are dataset direction codes. All 40 arrays passed ZIP CRC and size checks. The training, validation and test assignments are unchanged. No model was fitted or scored in this stage.

| Direction | Patch observations | In shared time windows | Zero-shift peaks | Peaks within one pixel per axis |
|---|---:|---:|---:|---:|
| Ascending | 1,389 | 1,224 | 9/20 | 20/20 |
| Descending | 1,395 | 1,245 | 11/20 | 20/20 |

## Portable QGIS projects

Each project contains a label overlay and three independently stretched grayscale previews. Leave Label transitions visible and enable one image at a time. The yellow lines show changes in annual label ID, including transitions to background or void. They do not mark every field boundary. Use Zoom Full to restore the patch extent. The comparison sheets below use the same extent for each row.

| Tile and comparison sheet | Training | Validation | Test |
|---|---|---|---|
| [T30UXV](t30uxv.png) | [10137](projects/Radar_10137.qgz), [10184](projects/Radar_10184.qgz), [10351](projects/Radar_10351.qgz) | [10467](projects/Radar_10467.qgz) | [10067](projects/Radar_10067.qgz) |
| [T31TFJ](t31tfj.png) | [20048](projects/Radar_20048.qgz), [20060](projects/Radar_20060.qgz), [20234](projects/Radar_20234.qgz) | [20541](projects/Radar_20541.qgz) | [20502](projects/Radar_20502.qgz) |
| [T31TFM](t31tfm.png) | [30000](projects/Radar_30000.qgz), [30070](projects/Radar_30070.qgz), [30126](projects/Radar_30126.qgz) | [30294](projects/Radar_30294.qgz) | [30391](projects/Radar_30391.qgz) |
| [T32ULU](t32ulu.png) | [40063](projects/Radar_40063.qgz), [40113](projects/Radar_40113.qgz), [40240](projects/Radar_40240.qgz) | [40528](projects/Radar_40528.qgz) | [40345](projects/Radar_40345.qgz) |

![Five T31TFM patches rendered in QGIS](t31tfm.png)

## What the checks measure

1. **Calendar and source.** Each radar file has shape (dates, 3, 128, 128). Dates must be valid, distinct and ordered. All channels must be finite and spatially variable. The [calendar](calendar.csv) keeps the source index and date for each orbit. Each patch uses the intersection of its three observation periods for spatial comparisons. Acquisition days can differ. The radar data extend into December 2019. These full-window previews are never early-season model inputs.
2. **Native array comparison.** The [alignment table](alignment.csv) compares horizontal and vertical image gradients before georeferencing. For each channel the script takes the median absolute adjacent-pixel difference over time, caps it at its 99th percentile and normalizes by its mean. It averages radar channels 0 and 1 and optical red and near infrared separately. The mean of two directional Pearson correlations scores 81 candidate radar shifts in a fixed interior. Positive dx is right and positive dy is down. Review if either offset exceeds one pixel or zero-shift correlation is below 0.10. This pilot rule is a diagnostic, not a confidence interval.
3. **Boundary comparison.** The [label check](boundaries.csv) measures contrast at class changes divided by mean interior contrast while shifting one axis at a time. Ratios near one provide little evidence. Twelve of 80 directional checks peaked beyond one pixel across nine patches (10067, 10137, 10184, 10351, 20502, 20541, 30070, 40345 and 40528). The sheets mark the affected orbit views. For example, descending patch 40528 peaked at −2 horizontally and +3 vertically against labels, but at (−1, 0) against optical imagery. No automatic shift was applied.
4. **QGIS rendering.** The source footprint supplies the rotated EPSG:2154 affine transform. QGIS reopens every project, verifies four valid layers with matching extents and CRS, and checks for both grayscale image content and yellow overlay pixels in each [render](qgis_checks.csv). Previews show temporal medians of radar channel 0 or optical red with separate 2nd–98th percentile stretches. The common grid cannot independently establish absolute geolocation or exclude date-specific drift. Original arrays remain unchanged.

## Rebuild

After the [pilot data build](../REPRODUCE.md), run from the repository root with the Python environment active. The QGIS script targets the macOS QGIS 4.0.3 bundle.

```sh
python -m radar.download
python -m unittest radar.test_check
python -m radar.check
sh radar/build.sh
python -m radar.atlas
```

Raw arrays stay in data/raw. The local data/radar directory holds intermediate GeoTIFFs and renders. The projects embed all four layers. Use original arrays and a prediction cutoff for subsequent feature extraction.

Continue to [radar features and crop profiles](features/README.md) for Milestone 3.2.

[Milestone 3.3](results/README.md) compares six radar-only models with the optical baseline.
