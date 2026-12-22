# Flood and Landslide

Explore how rainfall, terrain and population exposure affect flood and landslide risk estimates. The interactive map currently covers all 31 districts in Karnataka, India.

## Open the dashboard

Run the following command from the repository root and open [localhost:8000](http://localhost:8000).

```bash
python -m http.server 8000 --directory docs
```

- **Weather** retrieves modelled conditions from Open-Meteo at one point per district every 15 minutes while the page is open. The two models use the 24-hour rainfall forecast. The dashboard also displays temperature, humidity and recent rainfall.
- **Simulation** lets you change rainfall, soil saturation, river level, slope, exposed population and vulnerability. Switch between the flood and landslide layers to compare results.

**Educational use only.** Both models learned from 21,900 synthetic records split into training and test years. Only forecast rainfall updates automatically in Weather mode. The remaining risk inputs are simulated. Never rely on these estimates for emergency decisions.

## Project files

| Path | Contents |
| --- | --- |
| [docs/index.html](docs/index.html) | Interactive weather and risk map |
| [hazard](hazard/README.md) | Python training pipeline, dataset, Flask API and offline demo |
| [Code walkthrough](Code-walkthrough.md) | Line-by-line explanations |
| [Cloud deployment guide](Google-Cloud-Lab.md) | Google Cloud setup for the Flask demo |

Retraining updates the Python model file. The interactive map uses a separate embedded copy of the weights.

## Data sources

[Open-Meteo](https://open-meteo.com/) supplies weather data under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The dashboard sums hourly rainfall for the 24-hour forecast. District boundaries are adapted from [LGD district boundaries](https://github.com/ramSeraph/indian_admin_boundaries/releases/tag/districts). Bengaluru South is shown with its former name, Ramanagara.
