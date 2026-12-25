# Seasonal vegetation patterns on patch 30000

The 46 observations span 20 September 2018 to 25 October 2019. Each point summarizes the greenness of pixels carrying the same annual crop label. Larger fields contribute more pixels.

![Seasonal greenness by class](growth.png)

Grey crosses show raw median NDVI. Coloured points show screened medians and shading spans the middle half of retained values. Gaps indicate less than 50% usable coverage for the class. The screen retained 30 dates. No gaps were filled.

Between 23 May and 7 July 2019, median maize NDVI rose from 0.157 to 0.823 while winter barley fell from 0.771 to 0.211. These trajectories motivate temporal features. They do not establish planting or harvest dates.

## Files and quality codes

[Raw NDVI](raw.tif), [screened NDVI](screened.tif) and [quality flags](flags.tif) each contain 46 bands in [date order](quality.csv). NDVI uses −9999 for missing pixels. The [curve table](curves.csv) records class coverage and quartiles for every date. Background and void are excluded.

Flag priority in source units, using temporal medians at each pixel
- 1 invalid red or NIR, or zero denominator
- 2 blue above 1800, or blue above 1000 and 1.65 times its median with green above 1000 and blue above 75% of red
- 3 blue at or below zero, or NIR, SWIR1 and green below 55%, 65% and 75% of their medians respectively
- 4 remaining pixels of a rejected scene. Reject if scene median blue exceeds 950 or over 40% are flagged using the broader brightness test without the blue/red condition.
- 0 retained


Snow, soil, haze and shadows can be confused. This exploration uses full-season references. The [prediction pipeline](../optical/README.md) recalculates references at each cutoff to prevent future information entering the features.

[Rebuild instructions](../REPRODUCE.md)
