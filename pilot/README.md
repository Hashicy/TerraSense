# TerraSense • Sentinel-2 pilot
Source [PASTIS-R](https://zenodo.org/records/5735646) and [benchmark](https://github.com/VSainteuf/pastis-benchmark). Class ordering follows [TorchGeo](https://github.com/torchgeo/torchgeo/blob/main/torchgeo/datasets/pastis.py). Retain source attribution and licence when sharing.

## Use
From this directory, with NumPy installed, run in Python

```python
from dataset import samples
for patch in samples("train", cutoff=20190531):
    print(patch["id"], patch["dates"], patch["image"].shape)
```

Each file is a compressed NumPy archive. Image axes are acquisition, band, row and column. Dates are integers in YYYYMMDD format. The 128 × 128 labels are annual semantic codes. For crop-only experiments use crop_mask, which excludes 0 (background) and 19 (void). It is a target mask, never an input feature. A crop-only experiment assumes known agricultural extent. Include background explicitly for mapping unknown land cover. The number of observations varies. Use the dates to select observations and pad with an explicit mask if batching.

## Experiment design
One patch per fold and tile, seeded selection with patch 30000 included in training. Require >1.5 km projected bounding-box separation across all sampled patches. Folds 1–3 train, 4 validation, 5 test. This is a pilot within the same four tiles, not an unseen-region evaluation or a full benchmark. Train only on train. Use validation for model and threshold selection. Reserve test for reporting after freezing decisions. Class counts are descriptive. Keep unseen classes visible in reporting. Do not rebalance validation or test.

Inputs preserve the source optical measurements. Apply cloud and shadow screening using only observations available by the cutoff. Learn scaling, imputations and any class weights from training only. Radar is deferred. Do not reuse the full-season phenology masks for early prediction.

## Rebuild
From the parent folder containing fetch.py, data/raw/metadata.geojson and the ZIP directory cache, run python3 pilot/select_patches.py then python3 pilot/download.py. Run python3 pilot/build.py and python3 pilot/edges.py with NumPy and Matplotlib. The prepared split folders work without a download.
Alignment compares mean absolute red-band gradients over time at class transitions against the patch interior average. Test shifts from −4 to +4 pixels on each axis. Review if peak shift exceeds one pixel or unshifted contrast ratio falls below 1.05. This is a diagnostic, not independent geolocation evidence. No automatic shifts are applied.

## Pilot results
20 complete pairs after retrying 10137 and 40240. All archives passed a read-back comparison. The nearest cross-split bounding boxes are 4,614 m apart (20048 and 20541). Red-band edge checks peaked at zero in 36 of 40 directions and at minus one pixel in four. Training patch 40240 has weak vertical contrast. Median-over-time gradient checks peaked at zero for red, minus one for NIR and plus one for SWIR1. Keep flagged and compare with this patch omitted if needed. No systematic correction is justified. Validation covers 10 and testing 12 of 18 agricultural classes. Do not claim all-class generalization.
