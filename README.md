# TerraSense • 12-week research log

Does adding Sentinel-1 radar help identify crops early when prolonged cloud cover interrupts Sentinel-2 observations?

| Weeks | Milestone | Evidence to move on |
|---|---|---|
| 1–2 | Acquire and validate | Inspect optical, radar and class boundaries in QGIS. Check multiple patches across folds, record dates, ignore codes and spatial splits. |
| 3–4 | Optical baseline | Train a Random Forest on per-pixel optical summaries up to fixed calendar cutoffs. Record validation mean IoU and per-class F1. |
| 5–6 | Radar test | Compare optical, radar and combined features on identical pixels and dates. Measure paired score changes. |
| 7–9 | Architecture decision | If summaries miss growth timing, test a GRU against the forest. Keep added complexity only if validation gains justify runtime. |
| 10–11 | Research validation | Freeze settings. Evaluate held-out spatial folds under 0, 14 and 28 day optical gaps ending at each cutoff. Report variation across folds and inspect errors in QGIS. |
| 12 | Report | Reproduce one run from scratch. Archive splits, settings, maps, metrics and limitations. |

The gap lengths and baseline are starting proposals. Simulated gaps test missing observations, not actual cloud detection. Exclude future images from all features and fit preprocessing only on training folds. Keep Haryana separate until local labels are verified.

## Milestone 1 • First exercise

In QGIS drag the five TIFF files from gis into a blank project. Put S2_overlay on top of S2_median_channel0. Right-click the top layer and choose Zoom to Layer. Toggle it off and on. Yellow marks changes in label ID, including background and ignored areas. Adjacent fields of the same class can share a label. Repeat with S1A. Look for a consistent shift at several distinct corners. Record a pass, fail or uncertain for each sensor and save the project in gis.

The previews use channel zero medians across all available dates for visual inspection only. The common north-up grid approximates the supplied slightly rotated footprint with its bounding box in EPSG:2154. It cannot independently verify absolute geolocation. Never use these previews as early-season training features.

## Rebuild from this directory
```sh
.venv/bin/python fetch.py S2_30000.npy S1A_30000.npy TARGET_30000.npy
.venv/bin/python inspect_patch.py
```

Source [PASTIS-R](https://zenodo.org/records/5735646) • [Benchmark](https://github.com/VSainteuf/pastis-benchmark). The script reads selected ZIP entries and checks their CRCs. Only ascending radar is included in this pilot.
# TerraSense
