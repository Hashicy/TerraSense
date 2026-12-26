# Milestone 3.2 · Radar features and crop seasonality

[Profiles 1–6](profiles_1.png) · [Profiles 7–12](profiles_2.png) · [Profiles 13–18](profiles_3.png)

## Read the curves

Each row follows one agricultural class from October 2018 through October 2019. Read down a column to compare crops on the same scale. Green shows NDVI. Blue and orange distinguish ascending and descending passes. Gaps show missing data. The patch count by each row is total support. [Monthly values](monthly.csv) give the support for each point.

| Crop | Training patches | May → July NDVI | Ascending VH (dB) | Ascending VV/VH (dB) |
|---|---:|---:|---:|---:|
| Maize | 7 | 0.175 → 0.786 | −21.00 → −17.89 | 8.30 → 5.60 |
| Winter barley | 5 | 0.887 → 0.266 | −18.45 → −21.17 | 5.45 → 7.21 |

Maize became greener as cross-polarized return strengthened. Winter barley showed the reverse over these two months. Across the full season the median within-patch NDVI correlation with ascending VH was 0.51 for maize and only 0.08 for winter barley. Two endpoints can hide different timing during the rest of the season.

## From radar power to features

1. Sentinel-1 transmits vertically polarized microwaves. VV receives vertical polarization and VH receives horizontal polarization. Vegetation can redirect energy into VH. Soil moisture, roughness, canopy structure and viewing geometry also affect the signal. Keeping directions separate preserves these differences. See the [NASA SAR Handbook](https://earthdata.nasa.gov/s3fs-public/2025-04/SARHB_CH5_Content.pdf) and [dataset](https://zenodo.org/records/5735646).
2. Power in decibels is 10 log₁₀(P) for normalized power P. The supplied ratio channel agrees with VV_dB − VH_dB to within 0.02344 dB across [40 series](ratio_check.csv). Use the supplied channel directly. Compute ratios before aggregation because the median of differences can differ from the difference of medians.
3. For each pixel, retain observations through each [cutoff](coverage.csv) inclusive. For each direction and channel compute the median, interquartile range (75th minus 25th percentile), median of the latest three acquisitions and linear slope. Medians limit sensitivity to isolated fluctuations and preserve field boundaries. The recent window spans a variable number of days.
4. With elapsed days t and dB values x, the slope is Σ((t − mean(t)) x) / Σ(t − mean(t))² in dB/day. It captures overall direction and can miss a peak followed by decline.
5. Two directions × three channels × four summaries give 24 features. At each cutoff use the 111,859 agricultural training pixels to [estimate](scaling.csv) mean and population standard deviation. Apply (x − mean) / SD to every split. No class identity enters the feature vector.

## Compare with optical greenness

Compute NDVI as (B8 − B4) / (B8 + B4) on screened optical pixels with positive denominator. Require at least half the crop pixels in a patch to be valid for that optical date. Take the median over pixels per crop and acquisition, then over dates per [patch and month](patch_month.csv), then over available training patches. Each patch contributes once per point. The sensors can have different available patches and dates.

[Correlations](correlations.csv) pair observations by patch and month. For each crop and radar variable calculate Pearson r (covariance divided by the product of standard deviations) within each patch with at least four paired months and variation in both series. Report the median r across eligible patches. Matched counts include pairs before this eligibility check.

These retrospective summaries use only the 12 training patches and never enter the predictor grids. Annual labels can cover earlier vegetation or bare soil. Winter rapeseed and beet each occur in one training patch. [Boundary flags](../README.md) still apply. These results cannot establish harvest dates or classifier gains.

## Rebuild and verify

Follow [setup](../../REPRODUCE.md), including optical preparation and [radar acquisition](../README.md). From the repository root run with the environment active.

```sh
python -m radar.features
python -m radar.audit_features
python -m radar.curves
```

Local data/sar_features/YYYYMMDD/split/patch.npz files contain raw and standardized X grids (128 × 128 × 24), labels, names and acquisition dates S1A and S1D. Each date directory also contains scaler.npz. The audit verifies the 120 archives, recomputes training statistics, checks one pixel per archive against independent calculations and perturbs future measurements at those pixels.
