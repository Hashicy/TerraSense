# Research roadmap

**Question.** Does adding Sentinel-1 radar improve early crop identification during prolonged gaps in Sentinel-2 optical imagery?

| Milestone | Status | Evidence or planned comparison |
|---|---|---|
| 1 · Data and geography | Pilot complete | [Spatial splits and alignment](pilot/README.md) across 20 patches |
| 2 · Optical reference | Pilot complete | [Six month-end comparisons](baselines/README.md), [class weighting](imbalance/README.md) and [validation maps](mapping/README.md) |
| 3 · Radar integration | [Outage experiments complete](gaps/README.md) | Compare radar alone, optical alone and combined inputs on identical pixels and dates. Use ascending and descending acquisitions where available. |
| 4 · Model selection | Planned | Test temporal models if summary features lose useful growth timing. Compare validation gains with training and inference costs. |
| 5 · Research validation | Planned | Expand spatial coverage, freeze settings, then report held-out scores, per-class support and variation across folds. |
| 6 · Research report | Planned | Publish reproducible methods, maps, limitations and findings, including negative results. |

## Design for the radar experiment

June logistic regression is the early optical reference. The [stress test](gaps/README.md) removes optical observations during the final 14 or 28 days before each cutoff, alongside a control with no added gap. Recompute the optical features after removing dates. Simulated gaps measure sensitivity to missing observations and cannot validate cloud detection.

Both radar directions are available for all 20 pilot patches. Fusion led on May validation macro F1 by 5.01 points over radar. Radar alone led at five of six cutoffs under simulated 28-day optical gaps. A separate regional study in Haryana would require independently verified local labels.
