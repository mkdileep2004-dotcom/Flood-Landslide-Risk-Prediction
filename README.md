# Kerala flood and landslide scenario lab

Open docs/index.html in a browser or serve docs with python -m http.server 8000 --directory docs. The dashboard can be hosted using GitHub Pages from /docs.

Weather mode requests one Open-Meteo model point per district on load and every 15 minutes while open. It shows temperature, humidity, 15-minute rain and 24 hourly rainfall totals summed from the current UTC hour. Only forecast rain changes the model inputs. Remaining factors are fictional. Unavailable, expired or out-of-range forecasts are gray. Simulation mode keeps manual scenarios separate. Data from https://open-meteo.com/ under CC BY 4.0. Check provider terms before commercial use. District shapes adapted from https://github.com/udit-001/india-maps-data.

The hazard directory contains the separate Python training and Flask demo. See hazard/README.md for setup. Retraining does not replace the weights embedded in docs/index.html automatically. The Google Cloud guide covers the original Flask demo.

Educational only. Neither model is validated for Kerala. Never use these scores to decide whether an area is safe.
