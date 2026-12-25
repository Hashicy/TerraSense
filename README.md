# TerraSense

Can Sentinel-1 radar improve early crop identification when cloud cover interrupts Sentinel-2 observations?

 **Milestones 2.2 and 2.3 · Optical baselines.** [See the six-date comparison](baselines/README.md). Logistic regression led on validation macro F1 at every cutoff. The held-out test split remains unevaluated.

## Explore the maps

Open [TerraSense Spectral](gis/TerraSense_Spectral.qgz) in QGIS. The project includes eight embedded layers. Toggle the top three layers individually to compare NDVI, false colour and true colour for 23 May 2019. The [five-layer alignment project](gis/TerraSense_Portable.qgz) is also self-contained.

![NDVI in QGIS](spectral/window.png)

## Follow the growing season

Patch 30000 has 46 optical acquisitions. The exploratory quality screen retained 30 dates. The median maize NDVI rose from 0.157 on 23 May to 0.823 on 7 July while winter barley fell from 0.771 to 0.211. These are patch-level observations. Full-season screening must be replaced with cutoff-aware screening before early prediction.

![Growth curves for six agricultural classes](phenology/growth.png)

[Screening method](phenology/README.md) · [Measurements](phenology/curves.csv) · [Quality flags](phenology/quality.csv)

## Spatial pilot

| Split | Folds | Patches | Crop pixels | Classes present |
|---|---|---:|---:|---:|
| Training | 1–3 | 12 | 111,859 | 18 |
| Validation | 4 | 4 | 26,722 | 10 |
| Test | 5 | 4 | 16,963 | 12 |

The nearest cross-split bounding boxes are 4.61 km apart. All splits share four tiles. Evaluation covers only a subset of classes. Patch 40240 has weak vertical edge contrast and remains flagged for review.

![Agricultural training pixel distribution](pilot/imbalance.png)

[Split methodology](pilot/README.md) · [Manifest](pilot/manifest.csv) · [Class counts](pilot/classes.csv) · [Alignment checks](pilot/alignment.csv)

## Reproduce locally

Run from the repository root with Python 3.13 and curl with range support. The first block downloads one sample and the metadata. The second retrieves the remaining pilot patches. Allow about 1 GB of free space. Rerun the download command if a transfer fails.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python fetch.py S2_30000.npy S1A_30000.npy TARGET_30000.npy
python inspect_patch.py
python scripts/alignment.py
(cd spectral && python maps.py)
python phenology/run.py
```

```sh
python pilot/select_patches.py
python pilot/download.py
python pilot/build.py
python pilot/edges.py
```

The QGIS projects are ready to open without rebuilding. Optional PyQGIS builders target QGIS 4.0.3 on macOS and require its bundled Python environment. Raw archives, generated NPZ files and the local environment stay outside Git.

[Research roadmap](ROADMAP.md) · [Data attribution and licence](DATA.md)

## Optical preprocessing

[Build and audit the 21-feature grids](optical/README.md) for six prediction dates after creating the pilot splits. All 120 patch and cutoff combinations passed the local archive checks. [View coverage by cutoff](optical/reports/summary.csv). Generated arrays stay local.

## Milestone 2.4 · Class imbalance

[Compare weighted models, confusion matrices and spatial errors](imbalance/README.md). June unweighted logistic regression remains the early-season reference. Weighting improved sunflower identification but reduced overall June macro F1.

## Milestone 2.5 · Validation maps

[Open four portable QGIS projects and the map guide](mapping/README.md). Compare prediction, reference labels, errors, confidence and entropy for four optical classifiers across six dates.

![Patch 10467](mapping/overview_10467.png)
