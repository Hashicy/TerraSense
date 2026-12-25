# Spatial pilot and labels

The [20 selected patches](ids.json) contain 940 Sentinel-2 observations. Each patch belongs to one of four satellite tiles and one of five PASTIS-R folds. A tile is a geographic image region. A fold groups samples for splitting the data.

| Split | Folds | Patches | Crop pixels | Classes present |
|---|---|---:|---:|---:|
| Train | 1–3 | 12 | 111,859 | 18 |
| Validation | 4 | 4 | 26,722 | 10 |
| Test | 5 | 4 | 16,963 | 12 |

[Selection](select_patches.py) takes one patch per fold and tile using seed 30000. Previously explored patch 30000 stays in training. The minimum permitted gap between patch bounding boxes was 1.5 km. The nearest pair across splits was 4.61 km apart. This reduces overlap, but the splits still share tiles.

## Reading a patch

After the [pilot build](../REPRODUCE.md), this example runs from the repository root.

```python
from pilot.dataset import samples

patch = next(samples("train", cutoff=20190531))
print(patch["id"], patch["image"].shape, patch["dates"][-1])
```

The loader reads one compressed NumPy archive at a time. Each archive contains the following arrays.

| Stored key | Loader key | Meaning |
|---|---|---|
| s2 | image | Acquisition × 10 bands × 128 rows × 128 columns |
| dates | dates | Acquisition dates in YYYYMMDD format, inclusive of the cutoff |
| labels | labels | Annual 128 × 128 crop class IDs |

The loader also returns the patch ID and a boolean crop mask. IDs 1–18 are agricultural classes, 0 is background and 19 is void. The mask selects pixels for fitting and scoring. It is never a predictor.

## Coverage and quality

![Training pixel counts](imbalance.png)

Meadow and maize account for about 61% of training crop pixels. Winter rapeseed occurs in just one training patch. The [class table](classes.csv) reports both patch and pixel counts. The [manifest](manifest.csv) records the source tile, split, date range and image checksum.

The [edge check](alignment.csv) compares mean red-band contrast at class boundaries with the patch interior. Of 40 directional checks, 36 peaked at zero shift and four at minus one pixel. A shift over one pixel or contrast ratio below 1.05 triggers review. Patch 40240 had weak vertical contrast. Additional bands did not indicate a consistent displacement, so the patch remains flagged without correction.

[Data source](../DATA.md) · [Optical preprocessing](../optical/README.md)
