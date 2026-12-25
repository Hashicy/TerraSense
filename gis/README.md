# Satellite imagery and alignment

Patch 30000 covers about 1.64 km² in France. Each 128 × 128 image samples the same area at roughly 10 m per pixel. Both projects contain their own rasters and were built with QGIS 4.0.3.

| Project | Layers | Purpose |
|---|---|---|
| [Alignment](TerraSense_Portable.qgz) | 5 | Compare 46 Sentinel-2 optical dates and 71 ascending Sentinel-1 radar dates with crop labels |
| [Spectral analysis](TerraSense_Spectral.qgz) | 8 | Adds three views of 23 May 2019 to the alignment project |

![Spectral project in QGIS](../spectral/window.png)

## Reading the five alignment layers

- `crop_ids` contains annual class IDs. The [class table](../pilot/classes.csv) maps them to names.
- `S2_median_channel0` and `S1A_median_channel0` summarize the first channel of each sensor over all its dates. Brightness has a different physical meaning for optical reflectance and radar backscatter.
- `S2_overlay` and `S1A_overlay` mark class changes in yellow. Adjacent fields of the same class can have no visible label boundary. Overlays include target information and are excluded from training.

The [alignment check](../reports/alignment.txt) compares image contrast at class transitions over shifts of up to four pixels. Optical contrast peaked at zero displacement. The radar median favoured a one-pixel vertical shift, but both radar channels peaked at zero when averaged across dates. The original arrays were retained.

The preview grid approximates the source footprint with a north-up EPSG:2154 bounding box. This checks relative alignment only. The later [prediction maps](../mapping/README.md) preserve each patch’s rotation.

## Reading the spectral layers

| View | Inputs | Interpretation |
|---|---|---|
| [True colour](../spectral/True%20colour.png) | Red, green, blue (B4, B3, B2) | Visible appearance with display contrast adjusted |
| [False colour](../spectral/False%20colour.png) | Near infrared, red, green (B8, B4, B3) | Strong near-infrared response appears red |
| [NDVI](../spectral/NDVI.png) | (B8 − B4) / (B8 + B4) | Higher values often correspond to greener vegetation |

The normalized difference vegetation index (NDVI) uses the original pixel values before display adjustments. The date was selected for visual inspection without a dedicated cloud mask. A single index cannot identify a crop reliably. The [seasonal analysis](../phenology/README.md) follows the same fields over time.

[Rebuild instructions](../REPRODUCE.md)
