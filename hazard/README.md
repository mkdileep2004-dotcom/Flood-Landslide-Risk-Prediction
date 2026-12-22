# Flood and landslide prediction using risk assessment

Build a teaching prototype that answers two questions for one fictional site. How likely is each event tomorrow? How does the number of exposed residents and their vulnerability change the priority score? No live feeds or emergency alerts are connected.

## 1. Understand the cloud architecture

```text
Google Cloud Shell (browser terminal and editor)
  generate.py → hazards.csv → train.py → model.json + metrics.json
       │                         │             │
       └─────────────────────────┴─────────────┴──→ Cloud Storage / UTC run folder
                                              │
                 app.py + templates + model.json + Dockerfile
                                              ↓
                              Cloud Build → Artifact Registry
                                                    ↓
Browser → authenticated Cloud Run proxy → private Cloud Run revision
API client → POST /predict                → Gunicorn → Flask → two scores
                                                    ↓
                                       Cloud Logging and Monitoring
```

Cloud Shell is the training computer. NumPy handles arrays and scikit-learn fits interpretable logistic regressions. Cloud Storage archives each experiment. The deployment copies the same weights directly into a Docker image. Cloud Build assembles it and Artifact Registry stores it. Each Cloud Run revision serves its own model without reading the bucket. Gunicorn handles HTTP traffic and Flask connects the Python calculation to HTML and JSON. Requests are scored on demand without a database. Training and deployment are manual.

## 2. Run entirely in your browser

Open [Cloud Shell](https://shell.cloud.google.com/). Use the terminal menu to upload hazard.zip to your home directory. The first exercise needs no paid deployment. Run each command in order. The text after # explains the line.

```bash
cd ~                                # Go to the upload location.
unzip hazard.zip                    # Extract the project folder once.
cd hazard                           # Run all programs from here.
python3 --version                   # Use Python 3.11 or newer, preferably 3.12.
python3 -m venv .venv               # Isolate project packages.
source .venv/bin/activate           # Select this environment in the current terminal.
python -m pip install -r training.txt  # Install web and machine learning tools.
python generate.py                  # Reproduce the supplied CSV, replacing the previous copy.
head -n 4 hazards.csv               # Inspect column names and three examples.
python train.py                     # Fit, evaluate and export both models.
cat metrics.json                    # Read the test results.
python test.py                      # Check input validation and prediction behavior.
gunicorn --bind 0.0.0.0:8080 app:app  # Start the web interface.
```

Choose Web Preview → Preview on port 8080 in Cloud Shell. Try the default example. Reduce population from 8,000 to 4,000 and calculate again. Both indices should halve within rounding while probabilities stay fixed. Press Ctrl+C in the terminal to stop the server before using the cloud proxy. In a new terminal, return with `cd ~/hazard` and `source .venv/bin/activate`.

## 3. Read the data and code

Open the files in Cloud Shell Editor. Read generate.py, train.py, app.py, templates/index.html and deploy.sh in that order. Inline comments explain the calculations. The following notes explain the syntax and design.

| CSV column | Meaning at the beginning of a day |
|---|---|
| date, site | ISO forecast date and fictional location S01–S30 |
| rain_mm | Forecast total for the coming 24 hours, 0–200 mm |
| soil_pct | Simulated current saturation, 0–100% |
| river_pct | Current river level relative to bankfull, 0–130%. Values above 100 exceed bankfull |
| slope_deg | Fixed terrain angle, 0–50 degrees |
| population | Exposed people, generated between 100 and 10,000 |
| vulnerability | Fictional susceptibility from 0 to 1, higher means more vulnerable |
| flood, landslide | Separate next-day labels. 1 means an event within the forecast window and 0 means none |

**generate.py** uses 730 dates × 30 sites. The site tuple stores four values together. The outer loop changes the date and the inner loop visits every site. June through September have higher average rain. The exponential draw gives many light showers and a few heavy storms. Rain also drives the simulated river and soil variables to create correlation. This simplification does not model water movement. The event function compares a random draw with a probability so identical conditions can produce different outcomes. Coefficients are invented for teaching.

**train.py** builds X with one row per site-day and four columns. The Boolean mask train selects 2022. The tilde in ~train selects the remaining year. StandardScaler subtracts the training mean and divides by the training standard deviation. The model learns an intercept and four weights per hazard. The slice [:,1] takes the event column for every row. Dividing weights by standard deviations and adjusting the intercept reverses standardization for deployment. The @ operator calculates a dot product. The assertion checks every exported test probability against scikit-learn.

**app.py** reads model.json at startup. Each field tuple controls input limits and the default value. The score function multiplies each input by its learned weight, adds the intercept and applies 1/(1+exp(-z)). The result p is between zero and one. The second calculation is an illustrative index, rounded before banding.

```text
Exposure = population / 10,000
Risk index = 100 × p × exposure × vulnerability
Low < 15      Moderate 15 to below 40      High ≥ 40
```

The denominator is a chosen scale for this demo. The index is neither a probability nor an estimate of casualties. The two events can co-occur. Do not add their probabilities. With the included example, flood p ≈ 0.93028 gives 100 × 0.93028 × 0.8 × 0.75 ≈ 55.82. Landslide p ≈ 0.54117 gives 32.47.

The decorators above dashboard connect URLs to the function. GET loads sample values. POST reads the form or JSON. The validation loop rejects invalid numbers and returns HTTP 400. The HTML template uses a loop to create six inputs and another to show the two result cards. Double braces insert values into HTML. CSS controls spacing, color and the small-screen layout.

## 4. Evaluate before deployment

The test year contains 10,950 site-days at the same sites. These results measure recovery of simulated rules only.

| Hazard | Events | ROC AUC | Average precision | Brier / constant baseline | Missed events at 0.5 | False positives |
|---|---:|---:|---:|---:|---:|---:|
| Flood | 1,489 | 0.941 | 0.791 | 0.055 / 0.118 | 557 | 244 |
| Landslide | 1,313 | 0.907 | 0.669 | 0.064 / 0.106 | 742 | 191 |

ROC AUC measures ranking. Average precision summarizes precision across recall levels. Lower Brier scores mean smaller squared probability errors. The baseline predicts the training event rate every day. The matrix in metrics.json lists [[true negatives, false positives], [false negatives, true positives]]. A 0.5 probability cutoff misses over half of simulated landslides. It is used only to illustrate errors. The dashboard bands use the separate index.

## 5. Deploy to Google Cloud

Use a fresh dedicated project with billing linked. Set a budget alert first. Builds, image storage, logs, buckets and requests can incur costs. Alerts and instance limits do not cap total spending. Use an account authorized to enable services, create storage, deploy from source, set service access and act as the runtime service account. See [source deployment IAM](https://cloud.google.com/run/docs/deploying-source-code) for the Cloud Run Source Developer, Service Usage Consumer, Service Account User and build account Cloud Run Builder roles. If a build fails with permission denied, check the identity shown in Cloud Build history and grant only the missing role through your administrator.

```bash
export PROJECT="replace-with-your-project-id"  # Enter the project ID, not its display name.
export REGION="us-central1"                    # Choose a supported region.
bash deploy.sh                                 # Enable APIs, archive outputs and deploy the image.
gcloud run services proxy hazard-lab --region "$REGION" --port 8080  # Use only in your private Cloud Shell.
```

Use Web Preview on port 8080 again. The proxy authenticates as you. Keep its preview private and stop it with Ctrl+C when finished. In a second Cloud Shell terminal test the API while the proxy runs.

```bash
cd ~/hazard  # Locate the sample JSON.
curl -fsS -H 'Content-Type: application/json' -d @example.json http://localhost:8080/predict  # Send six inputs and receive both results.
```

The Dockerfile starts with Python 3.12, sets /service as the working directory, copies the dependency list, installs only web packages, copies the app and model, adds HTML, switches to an unprivileged user and starts Gunicorn on the platform port. The CSV stays out of the runtime image.

## 6. Maintain and close the project

Open Cloud Run → hazard-lab → Logs to inspect request status codes. In Metrics watch request count, latency and server errors. Use Cloud Monitoring to alert on repeated 5xx responses. To update, rerun training and tests, compare metrics and rerun deploy.sh. To roll back, use Manage traffic to route 100% to the previous working revision. A revision contains its original weights.

After the demo, delete the service with `gcloud run services delete hazard-lab --region "$REGION"`. Inspect Cloud Storage and Artifact Registry for archived runs, build source and images. Remove only resources you no longer need. If the entire project was created solely for this exercise, shutting it down in project settings removes its resources after the recovery period.

## 7. Move toward a real study

Choose a watershed and forecast time zone. Collect archived forecasts as issued, gauge observations, soil moisture, terrain from a digital elevation model, local population data and verified flood and landslide inventories. Match observations available at issue time to events in the following 24 hours. Distinguish unknown outcomes from verified negatives. Replace the generator and revisit units, input bounds and vulnerability measures. Hold out both later years and unseen watersheds. Check calibration, missed events, false alarms and regional performance with hydrologists and geologists before considering operational use.

For automated ingestion, Cloud Scheduler can trigger a Cloud Run Job to validate timestamped files in Cloud Storage. BigQuery can join geographic records at larger scale. These are extensions. The included project uses manual batch training and interactive scoring.
