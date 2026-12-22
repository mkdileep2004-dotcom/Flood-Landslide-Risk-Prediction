# Flood and Landslide

Explore Karnataka rainfall and recorded hazard history. The [dashboard](docs/index.html) works in a browser. Run `python -m http.server 8000 --directory docs` from this folder and visit http://localhost:8000.

**This research demo cannot predict the probability of tomorrow’s disaster.** Reports are incomplete and there are no verified event-free days. Use official warnings for safety decisions.

## Historical data, 2007–2023

| Data | Coverage | Dataset |
|---|---|---|
| ERA5 reanalysis | 192,479 daily district-point rows, 31 districts | [Daily panel](hazard/hazards.csv) |
| Flood | 109 district report dates in 30 districts | [Reports with source IDs](hazard/reports.csv) |
| Landslide | 39 district report dates in 11 districts | [District coverage](hazard/coverage.csv) |
| Longer inventory reports | 171 district assignments excluded from daily training | [Long reports](hazard/long_reports.csv) |

Each report day is one district, date and hazard. A storm can affect multiple districts. A blank reference or zero count means no match under our filters. It does not demonstrate absence. In particular, Bengaluru South (Ramanagara) has no usable short flood report. No historical label is generated from rainfall.

## Government records review

The latest review adds three dated observations from Karnataka Revenue Department memoranda. These are dates of documented presence. The onset may be earlier, so the observed rainfall may follow the triggering rainfall. The [observation register](hazard/observations.csv) records each interpretation.

- [Kolar flood on 2021-11-21](https://ksdma.karnataka.gov.in/storage/pdf-files/Memorandum%202021%20Karnataka.pdf#page=108) — Printed p. 100. Kolara and Mulabagalu taluks. During Floods panel marks inundation at 06:00 IST. The earlier image is explicitly before flooding.
- [Vijayanagara flood on 2020-08-16](https://ksdma.karnataka.gov.in/storage/pdf-files/MEMORANDUM_Final_31-08-2020_compressed.pdf#page=81) — Printed p. 67. Sentinel-1A red inundation patches on the Hadagali side of the Tungabhadra in then Ballari. PDF p. 97 lists Hadagali and Harapanahalli under riverine flooding. Spatial attribution to present-day Vijayanagara is a manual map interpretation.
- [Kodagu landslide on 2021-07-24](https://ksdma.karnataka.gov.in/storage/pdf-files/Flood-Memorandum%202021_compressed.pdf#page=168) — Printed p. 160. Lower photo group caption explicitly dates landslides in Kodagu. The upper group is a different district.

Bengaluru South still lacks a flood date. Twenty districts lack eligible landslide dates, including Udupi, where the [2022 tally](https://ksdma.karnataka.gov.in/storage/pdf-files/FLOOD%20MEMORANDUM%20August%202022_compressed-1-244.pdf#page=143) records three landslides or mudslips without individual dates. The state [action plan](https://ksdma.karnataka.gov.in/storage/pdf-files/Landslide%20Action%20plan%202022.pdf) also describes past activity. Neither count nor susceptibility establishes event timing.

The [review log](hazard/gap_review.csv) covers all 25 previous gaps. The first review added Chikkamagaluru. The [district disaster plan](https://cdn.s3waas.gov.in/s367d96d458abdef21792e6d8e590244e7/uploads/2023121818.pdf) lists 12 landslide and reactivation entries in tables 2.30–2.41. We used the individual History fields, including June dates despite the July–August overview. Multiple entries collapse to three days. The [ISRO atlas](https://www.isro.gov.in/media_isro/pdf/LandslideAtlas_new_2023.pdf) confirms Kodagu landslides in the third week of August 2018 (figure 40). Twenty other landslide districts remain unresolved in the screened sources.

IMD records from the India Flood Inventory list Kolar and Ramanagara in monthly multi-district summaries. UEI-IMD-FL-2008-0058 names Hadagali and Hospet in former Ballari. These are regional or period references only. The five-day 2007 report UEI-IMD-FL-2007-0070 describes inundation across a broad area without establishing local dates for the missing districts.

Four additional single-district IMD reports explicitly described inundation or submergence in the damage field. See [preparation code](hazard/prepare.py) for their IDs. Both held-out AUCs fell slightly from 0.728 and 0.761 after expanding the samples.

## What the models measure

The dashboard compares current rainfall patterns with statewide patterns on report days. It withholds the rank for districts without matching records. It refreshes Open-Meteo weather every 15 minutes while open. Report history is a fixed snapshot.

| Hazard | 2007–15 report days | 2016–23 report days | Held-out report vs background ROC AUC |
|---|---:|---:|---:|
| Flood | 39 | 70 | 0.725 |
| Landslide | 23 | 16 | 0.753 |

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
