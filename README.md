# Flood and Landslide

Explore Karnataka rainfall and recorded hazard history. The [dashboard](docs/index.html) works in a browser. Run `python -m http.server 8000 --directory docs` from this folder and visit http://localhost:8000.

**This research demo cannot predict the probability of tomorrow’s disaster.** Reports are incomplete and there are no verified event-free days. Use official warnings for safety decisions.

## Historical data, 2007–2023

| Data | Coverage | Dataset |
|---|---|---|
| ERA5 reanalysis | 192,479 daily district-point rows, 31 districts | [Daily panel](hazard/hazards.csv) |
| Flood | 107 district start dates in 28 districts | [Reports with source IDs](hazard/reports.csv) |
| Landslide | 38 district report dates in 10 districts | [District coverage](hazard/coverage.csv) |
| Longer inventory reports | 171 district assignments excluded from daily training | [Long reports](hazard/long_reports.csv) |

Each report day is one district, date and hazard. A storm can affect multiple districts. A blank reference or zero count means no match under our filters. It does not demonstrate absence. In particular, Bengaluru South, Kolar and Vijayanagara have no usable short flood report. No historical label is generated from rainfall.

## Government records review

The [review log](hazard/gap_review.csv) covers all 25 previous gaps. Only Chikkamagaluru gained training dates. The [district disaster plan](https://cdn.s3waas.gov.in/s367d96d458abdef21792e6d8e590244e7/uploads/2023121818.pdf) lists 12 landslide and reactivation entries in tables 2.30–2.41. We used the individual History fields, including June dates despite the July–August overview. Multiple entries collapse to three days. The [ISRO atlas](https://www.isro.gov.in/media_isro/pdf/LandslideAtlas_new_2023.pdf) confirms Kodagu landslides in the third week of August 2018 (figure 40). Twenty other landslide districts remain unresolved in the screened sources.

IMD records from the India Flood Inventory list Kolar and Ramanagara in monthly multi-district summaries. UEI-IMD-FL-2008-0058 names Hadagali and Hospet in former Ballari. These are regional or period references only. The five-day 2007 report UEI-IMD-FL-2007-0070 describes inundation across a broad area without establishing local dates for the missing districts.

Four additional single-district IMD reports explicitly described inundation or submergence in the damage field. See [preparation code](hazard/prepare.py) for their IDs. Both held-out AUCs fell slightly from 0.737 and 0.778 after expanding the samples.

## What the models measure

The dashboard compares current rainfall patterns with statewide patterns on report days. It withholds the rank for districts without matching records. It refreshes Open-Meteo weather every 15 minutes while open. Report history is a fixed snapshot.

| Hazard | 2007–15 report days | 2016–23 report days | Held-out report vs background ROC AUC |
|---|---:|---:|---:|
| Flood | 39 | 68 | 0.728 |
| Landslide | 23 | 15 | 0.761 |

This tests retrospective ranking with reanalysis, not future forecast accuracy. The landslide test is especially small. Multiple districts can share one event and reporting varies by year. Both final models are refitted on the entire panel. No district-specific calibration, exposure, damage or vulnerability estimate is available.

## Reproduce

- [Python setup and training](hazard/README.md)
- [Source selection, model and validation walkthrough](Code-walkthrough.md)
- [Cloud Run deployment](Google-Cloud-Lab.md)

## Sources

- Saharia et al., [India Flood Inventory v3](https://github.com/hydrosenselab/India-Flood-Inventory/tree/db1d8f8321e8dfaebc87369f77474a6e8d66f5fa/v3.0), [paper](https://doi.org/10.1007/s11069-021-04698-6). UEI references identify inventory entries.
- NASA Global Landslide Catalog, [CSV mirror](https://github.com/abhaychaudhary18/Global-Landslide-Data-Analysis-using-Python/blob/ef5b50db30f0281df2cf70bd2270e21b9d5759ab/Global_Landslide_Catalog_Export.csv). GLC references identify event IDs. This export covers only part of the analysis period.
- [LGD district polygons](https://github.com/ramSeraph/indian_admin_boundaries/releases/tag/districts) used for point matching and simplified for display.
- [Open-Meteo historical weather](https://open-meteo.com/en/docs/historical-weather-api) and [forecast](https://open-meteo.com/) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Contains modified Copernicus Climate Change Service information from ECMWF ERA5. Daily totals, location matching and derived ranks are project calculations.
