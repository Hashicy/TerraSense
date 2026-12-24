# Patch 30000 · exploratory phenology
Run run.py using Python with numpy, matplotlib and rasterio. Keep this folder beside data and gis. Open raw.tif, screened.tif or flags.tif as multiband rasters in QGIS. Bands 1–46 correspond to quality.csv rows in date order. NDVI nodata is -9999. Class codes follow https://github.com/torchgeo/torchgeo/blob/main/torchgeo/datasets/pastis.py . Excluded codes are 0 background and 19 void.

Flag priority in source units, using temporal medians at each pixel
- 1 invalid red or NIR, or zero denominator
- 2 blue above 1800, or blue above 1000 and 1.65 times its median with green above 1000 and blue above 75% of red
- 3 blue at or below zero, or NIR, SWIR1 and green below 55%, 65% and 75% of their medians respectively
- 4 remaining pixels of a rejected scene. Reject if scene median blue exceeds 950 or over 40% are flagged using the broader brightness test without the blue/red condition.
- 0 retained

Thresholds are exploratory. Snow, soil, thin haze and shadow can be confused. For forecasting recompute references using only prior observations. Curves pool class pixels, weighting larger fields more. Suppress dates below 50% retained class coverage. No gap filling.
