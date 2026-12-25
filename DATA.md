# Data attribution

Vivien Sainte Fare Garnot and Loic Landrieu, [PASTIS-R](https://doi.org/10.5281/zenodo.5735646), Zenodo, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [benchmark](https://github.com/VSainteuf/pastis-benchmark) for the original task and papers.

TerraSense derives raster previews, spectral composites, NDVI time series, quality flags, plots and split statistics from these data. The QGIS projects embed derived rasters. The original satellite archive and local training arrays are excluded. This attribution applies to the data and derived products.

## Data conventions

The [class definitions](https://github.com/torchgeo/torchgeo/blob/main/torchgeo/datasets/pastis.py) follow the PASTIS ordering. [Local class counts](pilot/classes.csv) include background (0), agricultural classes (1–18) and void (19).

The optical arrays store B2, B3, B4, B5, B6, B7, B8, B8A, B11 and B12 in that order. NIR means near infrared and SWIR means shortwave infrared. The [optical feature specification](optical/README.md) describes how these channels become model inputs. All date cutoffs refer to 2019 and include the final day.

The [sample maps](gis/README.md) include radar imagery for alignment. All reported model predictions use Sentinel-2 only.
