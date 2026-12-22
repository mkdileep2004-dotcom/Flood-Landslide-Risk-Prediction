# Flood and Landslide

Run these commands from the hazard directory with Python 3.12.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r training.txt
python train.py
python offline.py
python test.py
gunicorn --bind 0.0.0.0:8080 app:app
```

Open http://localhost:8080 or use the API in another terminal.

```bash
curl -H 'Content-Type: application/json' -d @example.json http://localhost:8080/predict
```

The included panel runs without downloading more historical data. To rebuild it, run `python prepare.py` before training. This downloads two event catalogues, LGD boundaries and a daily ERA5 series for each of 31 points. If the service rate limits your requests, wait and rerun. The cache saves completed requests. Start with a fresh cache after changing points or dates. The model uses both daily precipitation and its preceding three-day sum. The returned values are statewide event-relative rainfall percentiles. A null rank means no historical match for that district. See the root README for limitations.
