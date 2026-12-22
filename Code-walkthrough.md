# Read the project line by line

Open a file in Cloud Shell Editor and match the original line number below. Blank lines separate ideas. In Python, # begins a comment outside strings. Indentation groups instructions. An equals sign stores a value and a double equals sign compares values. Parentheses call functions and square brackets select items.

## generate.py

**Line 1**

```
import csv, random, math  # Write tables, sample weather and compute probabilities.
```

Load Python tools for CSV files, random numbers and exponential math.

**Line 2**

```
from datetime import date, timedelta  # Advance one day at a time.
```

Import calendar dates and durations so month lengths work automatically.

**Line 4**

```
r = random.Random(42)  # A fixed seed reproduces the same simulation.
```

Make a private random generator. Seed 42 repeats the same sequence on reruns.

**Line 5**

```
def event(z):
```

Define a helper. z is a score that can be negative or positive.

**Line 6**

```
    return int(r.random() < 1/(1+math.exp(-z)))  # Draw a yes/no outcome from a sigmoid.
```

Convert z into a probability, draw a number from 0 to 1 and return 1 if it falls below that probability. At z=0 the chance is half.

**Line 8**

```
sites = []  # Keep geography and population stable for each site.
```

Start an empty list for the fictional locations.

**Line 9**

```
for i in range(30):
```

Repeat 30 times. Python counts from 0 to 29.

**Line 10**

```
    sites.append((f"S{i+1:02}", r.randint(0,50), r.randint(100,10000), round(r.uniform(.1,.95),2)))
```

Append one tuple per site. The formatted ID starts at S01. Pick slope, residents and vulnerability once so they stay fixed.

**Line 12**

```
with open("hazards.csv","w",newline="") as f:
```

Create or overwrite the CSV. The with block closes it automatically. newline avoids extra blank rows.

**Line 13**

```
    out = csv.writer(f)  # Convert lists into CSV rows.
```

Create a writer that inserts commas between fields.

**Line 14**

```
    out.writerow("date site rain_mm soil_pct river_pct slope_deg population vulnerability flood landslide".split())
```

Split the header string at spaces to obtain ten column names.

**Line 15**

```
    for day in range(730):  # Two non-leap years.
```

Repeat for day offsets 0 through 729.

**Line 16**

```
        d = date(2022,1,1)+timedelta(days=day)
```

Add the offset to January 1, 2022. The final date is December 31, 2023.

**Line 17**

```
        wet = 6 <= d.month <= 9  # Simulate a rainy season.
```

Mark June through September as the simulated wet season.

**Line 18**

```
        for site,slope,pop,v in sites:
```

Unpack each site into four names. This inner loop creates 30 rows per day.

**Line 19**

```
            rain = min(200,round(r.expovariate(1/(52 if wet else 15))))  # Forecast precipitation.
```

Sample rainfall with a mean of 52 or 15 mm before rounding and capping at 200. The exponential distribution takes the reciprocal mean.

**Line 20**

```
            soil = min(100,round(r.uniform(10,70)+20*wet+.12*rain))  # Current saturation proxy.
```

Start with a random value, add 20 in wet months and a rain contribution. Cap at 100 percent.

**Line 21**

```
            river = min(130,round(r.uniform(10,80)+25*wet+.16*rain))  # Percent of bankfull stage.
```

Generate a correlated river reading. A value of 110 means 110 percent of bankfull stage.

**Line 22**

```
            flood = event(-8+.033*rain+.022*soil+.062*river-.035*slope)  # High water favors flooding.
```

Invent a flood score. More rain, moisture and river height raise it. Steeper slopes lower it in this simulation.

**Line 23**

```
            slide = event(-9+.03*rain+.045*soil+.105*slope)  # Steep wet ground favors slides.
```

Invent a slide score. Steeper slopes raise it. The separate random draw allows both events on one day.

**Line 24**

```
            out.writerow([d,site,rain,soil,river,slope,pop,v,flood,slide])  # Save both future outcomes.
```

Write the ten values in header order. The variable slide goes into the landslide column.

## train.py

**Line 1**

```
import csv,json  # Read records and save portable model parameters.
```

Load CSV input tools and JSON output tools.

**Line 2**

```
import numpy as np  # Work with numerical arrays.
```

Use np as shorthand for NumPy, which operates on tables of numbers.

**Line 3**

```
from sklearn.linear_model import LogisticRegression  # Fit a binary probability model.
```

Import a classifier that learns a probability for a yes or no outcome.

**Line 4**

```
from sklearn.metrics import roc_auc_score,average_precision_score,brier_score_loss,confusion_matrix
```

Import four evaluation functions for ranking, precision, probability error and counts of correct and incorrect decisions.

**Line 5**

```
from sklearn.preprocessing import StandardScaler  # Put predictors on comparable scales.
```

Import the tool that centers and rescales numerical columns.

**Line 7**

```
with open("hazards.csv") as f:
```

Open the generated table for reading.

**Line 8**

```
    rows = list(csv.DictReader(f))  # Access values by column name.
```

Read each row as a dictionary whose keys come from the header. Collect all rows into a list.

**Line 9**

```
features = ["rain_mm","soil_pct","river_pct","slope_deg"]  # Exclude labels and impact factors.
```

Select the four measurements used for probability. Population and vulnerability enter later.

**Line 10**

```
X = np.array([[float(row[k]) for k in features] for row in rows])
```

For each row, turn the four strings into decimal numbers. X has 21,900 rows and four columns.

**Line 11**

```
train = np.array([row["date"] < "2023-01-01" for row in rows])  # Reserve the second year.
```

Create a list of true or false flags. Fixed-width year-month-day strings sort in chronological order.

**Line 12**

```
scale = StandardScaler().fit(X[train])  # Learn means and spreads only from 2022.
```

Use only the true rows to learn each column’s average and standard deviation. This prevents the test year influencing training.

**Line 13**

```
Z = scale.transform(X)  # Apply the same transformation to both years.
```

Subtract each learned mean and divide by its standard deviation for both years.

**Line 14**

```
models, report = {}, {}
```

Create two empty dictionaries to hold prediction parameters and evaluation results.

**Line 15**

```
for name in ["flood","landslide"]:
```

Repeat the same training procedure once per target.

**Line 16**

```
    y = np.array([int(row[name]) for row in rows])  # Choose one outcome.
```

Read the selected outcome as integers. The vector y holds zeros and ones.

**Line 17**

```
    fit = LogisticRegression().fit(Z[train],y[train])  # Estimate the coefficients.
```

Fit a new classifier using the 2022 measurements and corresponding outcomes.

**Line 18**

```
    p = fit.predict_proba(Z[~train])[:,1]  # Select the probability of an event.
```

The tilde reverses the flags to select 2023. The slice takes all rows and column 1, the probability of an event.

**Line 19**

```
    actual = y[~train]  # Retrieve held-out observations.
```

Keep the correct 2023 answers for comparison.

**Line 20**

```
    w = fit.coef_[0]/scale.scale_  # Convert weights back to original units.
```

Divide each learned coefficient by its input’s standard deviation so the web app can use raw units.

**Line 21**

```
    b = float(fit.intercept_[0]-w@scale.mean_)  # Account for centering.
```

Adjust the starting score for the removed means. The @ symbol multiplies corresponding values and sums them.

**Line 22**

```
    assert np.allclose(p,1/(1+np.exp(-(X[~train]@w+b))))  # Verify exported predictions.
```

Recalculate every test probability with the simplified formula. Stop if the values differ beyond numerical tolerance.

**Line 23**

```
    models[name] = dict(bias=b,weights=dict(zip(features,w.tolist())))
```

Pair each feature name with its weight using zip. Store the adjusted starting score as bias.

**Line 24**

```
    report[name] = dict(events=int(actual.sum()),n=len(actual),auc=float(roc_auc_score(actual,p)),
```

Begin a report with event count, sample count and ROC AUC. AUC measures how well events rank above non-events.

**Line 25**

```
        average_precision=float(average_precision_score(actual,p)),brier=float(brier_score_loss(actual,p)),
```

Average precision summarizes precision across recall levels. Brier is mean squared probability error, where lower is better.

**Line 26**

```
        baseline_brier=float(brier_score_loss(actual,np.full(len(p),y[train].mean()))),
```

Compare against always predicting the training year’s event fraction, even on dry days.

**Line 27**

```
        matrix=confusion_matrix(actual,p>=.5).tolist())  # Rows are actual classes, columns predicted.
```

Convert probabilities of at least 0.5 into positive classifications. Save the 2 by 2 error table as ordinary lists.

**Line 28**

```
for path,data in [("model.json",models),("metrics.json",report)]:
```

Visit the model and report with their respective output filenames.

**Line 29**

```
    with open(path,"w") as f:
```

Open each destination in write mode, replacing any earlier version.

**Line 30**

```
        json.dump(data,f,indent=2)  # Save readable files without executable objects.
```

Write readable JSON with two spaces of indentation per level.

## app.py

**Line 1**

```
import json,math  # Read model parameters and compute the sigmoid.
```

Load JSON support and the exponential function.

**Line 2**

```
from flask import Flask,request,render_template  # Serve a form and a JSON endpoint.
```

Import the web application class, incoming request data and HTML rendering function.

**Line 4**

```
app = Flask(__name__)  # Create the web service.
```

Create the application object. The module name tells Flask where to find templates.

**Line 5**

```
app.config["MAX_CONTENT_LENGTH"] = 8192  # Limit request size.
```

Limit incoming request bodies to 8 KiB.

**Line 6**

```
with open("model.json") as f:
```

Open the trained model file from the working directory.

**Line 7**

```
    models = json.load(f)  # Load once per worker.
```

Read both sets of weights once when the server worker starts.

**Line 8**

```
fields = {  # Each entry gives a label, lower bound, upper bound, increment and example.
```

Start a dictionary. Each entry holds a display label, minimum, maximum, step and default.

**Line 9**

```
    "rain_mm": ("Forecast rain · next 24 h (mm)",0,200,1,100),
```

Accept whole millimeters from 0 to 200 and start at 100.

**Line 10**

```
    "soil_pct": ("Soil saturation (%)",0,100,1,80),
```

Accept whole percentages from 0 to 100 and start at 80.

**Line 11**

```
    "river_pct": ("River stage (% bankfull)",0,130,1,105),
```

Allow a river above bankfull up to 130 percent and start at 105.

**Line 12**

```
    "slope_deg": ("Slope (degrees)",0,50,1,25),
```

Accept slope in whole degrees from 0 to 50 and start at 25.

**Line 13**

```
    "population": ("Exposed population",0,10000,1,8000),
```

Allow 0 to 10,000 exposed residents and start at 8,000.

**Line 14**

```
    "vulnerability": ("Vulnerability (0–1)",0,1,.01,.75)}
```

Allow vulnerability from 0 to 1. The browser steps by 0.01 and starts at 0.75. This closes the dictionary.

**Line 15**

```
def score(x):
```

Define a calculation that receives validated numbers called x.

**Line 16**

```
    result = {}
```

Prepare an empty result dictionary for this request.

**Line 17**

```
    for name,m in models.items():  # Evaluate each hazard independently.
```

Retrieve the hazard name and its model together.

**Line 18**

```
        z = m["bias"]+sum(w*x[k] for k,w in m["weights"].items())  # Add weighted inputs.
```

Multiply each measurement by its matching learned weight, sum the products and add the bias.

**Line 19**

```
        p = 1/(1+math.exp(-z))  # Convert log odds into probability.
```

Map the score to a probability between zero and one using the sigmoid function.

**Line 20**

```
        risk = round(100*p*x["population"]/10000*x["vulnerability"],2)  # Illustrative impact index.
```

Divide residents by 10,000 for exposure. Multiply by probability, vulnerability and 100. Round to two decimal places.

**Line 21**

```
        level = "High" if risk>=40 else "Moderate" if risk>=15 else "Low"
```

Check the high threshold first, then moderate. These teaching thresholds use the rounded index.

**Line 22**

```
        result[name] = dict(probability=round(p,5),risk=risk,level=level)
```

Save probability to five decimal places together with the index and category.

**Line 23**

```
    return result
```

Return both hazards after the loop finishes.

**Line 25**

```
@app.route("/",methods=["GET","POST"])  # Display a form or calculate a scenario.
```

Connect the home URL to the function below. GET opens the page and POST submits the form.

**Line 26**

```
@app.post("/predict")  # Accept machine-readable requests.
```

Connect a second URL for programs sending JSON.

**Line 27**

```
def dashboard():
```

Define the function that handles both URLs.

**Line 28**

```
    api = request.path == "/predict"
```

Check which URL the caller requested.

**Line 29**

```
    data = request.get_json(silent=True) if api else request.form.to_dict()
```

Read JSON for the API or convert submitted form fields to a dictionary. Malformed JSON yields None.

**Line 30**

```
    if request.method == "GET":
```

Check whether the visitor just opened the page.

**Line 31**

```
        data = {k:a[-1] for k,a in fields.items()}  # Start with an example.
```

Use the last value of every field tuple as the initial example. Python uses -1 for the last position.

**Line 32**

```
    if not isinstance(data,dict) or data.keys()!=fields.keys():
```

Require a dictionary with exactly the six expected keys, in any order.

**Line 33**

```
        return {"required":list(fields)},400  # Reject missing or extra keys.
```

Return the expected names and HTTP 400 for a bad request.

**Line 34**

```
    x = {}
```

Start a clean dictionary for converted values.

**Line 35**

```
    for k,(_,lo,hi,step,_) in fields.items():
```

Loop over the field definitions. Underscores indicate the unused label and default positions.

**Line 36**

```
        try:
```

Begin a block that catches invalid numeric input.

**Line 37**

```
            n = float(data[k])  # Convert form strings to numbers.
```

Convert a string such as 80 to a numeric value.

**Line 38**

```
            if isinstance(data[k],bool) or not lo<=n<=hi or (step==1 and not n.is_integer()):
```

Reject true or false, out-of-range numbers and fractional values for whole-number inputs. The API allows any in-range vulnerability decimal.

**Line 39**

```
                raise ValueError
```

Trigger the error handler if validation fails.

**Line 40**

```
            x[k] = n
```

Save the value when it passes.

**Line 41**

```
        except (ValueError,TypeError,OverflowError):
```

Catch invalid strings, unsuitable types and numbers too large to convert.

**Line 42**

```
            return {"error":f"Check {k} between {lo} and {hi}"},400
```

Return a message naming the problem field, its limits and HTTP 400.

**Line 43**

```
    results = score(x)
```

Call the scoring function once all six values pass.

**Line 44**

```
    if api:
```

Check whether the caller wants JSON.

**Line 45**

```
        return {"synthetic":True,"results":results}  # Flask converts dictionaries to JSON.
```

Return the synthetic data flag and both scores as a JSON object.

**Line 46**

```
    return render_template("index.html",fields=fields,x=x,results=results)
```

For a browser, fill the HTML template with field definitions, current inputs and results.

## templates/index.html

**Line 1**

```
<!doctype html><html lang="en"><meta charset="utf-8">
```

Declare HTML5, English and UTF-8 so symbols display correctly.

**Line 2**

```
<meta name="viewport" content="width=device-width, initial-scale=1">
```

Use the device width for mobile screens and start at normal zoom.

**Line 3**

```
<title>Watershed | Scenario lab</title>
```

Set the browser tab title.

**Line 4**

```
<style>
```

Begin CSS, the rules for visual appearance.

**Line 5**

```
body{background:#eef3f1;color:#143536;font:16px/1.5 system-ui;margin:6vw auto;width:min(92%,960px)}
```

Set the page background, text color, font and margins. Limit width to 960 pixels or 92 percent of the window.

**Line 6**

```
small{font-weight:700;letter-spacing:.14em;color:#126b60}h1{font:clamp(30px,5vw,52px) Georgia;margin:10px 0}
```

Style the small heading and give the main heading a responsive font size between 30 and 52 pixels.

**Line 7**

```
main,form{display:grid;grid-template-columns:1fr 1fr;gap:18px}
```

Arrange the main area and form in two equal columns separated by 18 pixels.

**Line 8**

```
form,article{background:white;border-radius:16px;padding:24px}label{font-size:14px}
```

Give the form and cards white backgrounds, rounded corners and padding. Set label text size.

**Line 9**

```
input,button{box-sizing:border-box;width:100%;font:inherit;padding:12px;border:1px solid #abc4bd;border-radius:8px;margin-top:6px}
```

Make inputs and buttons fill their cells with borders and padding included in the width.

**Line 10**

```
button{grid-column:1/-1;background:#15564d;color:white;cursor:pointer}
```

Span both columns with the button and show a pointer when hovered.

**Line 11**

```
article{margin-bottom:14px;border-top:5px solid var(--tone)}strong{font-size:32px;display:block}
```

Use the current hazard color for the top border and enlarge the probability.

**Line 12**

```
meter{width:100%;height:20px}h2{margin:0;color:var(--tone)}@media(max-width:750px){main{display:block}form{margin-bottom:18px}}
```

Size the meter, color card headings and stack the layout on screens at most 750 pixels wide.

**Line 13**

```
</style>
```

End the CSS rules.

**Line 14**

```
<small>WATERSHED &nbsp; / &nbsp; SCENARIO LAB</small>
```

Show a small brand line with nonbreaking spaces around the slash.

**Line 15**

```
<h1>Flood &amp; landslide risk</h1>
```

Display the main heading. The ampersand is encoded for HTML.

**Line 16**

```
<p>Next 24 hours · Synthetic training data · Never use for emergency decisions</p>
```

Tell users the time horizon and simulation limitation.

**Line 17**

```
<main>
```

Begin the main content area.

**Line 18**

```
<!-- Build all controls from the same limits used by the server. -->
```

A hidden comment explains why the page and API share input definitions.

**Line 19**

```
<form method="post">
```

Submit the form back to this same page using POST.

**Line 20**

```
{% for key,(label,lo,hi,step,default) in fields.items() %}
```

Use Flask’s Jinja template language to repeat the next line for each field and unpack its settings.

**Line 21**

```
<label>{{label}}<input type="number" required name="{{key}}" min="{{lo}}" max="{{hi}}" step="{{step}}" value="{{x[key]}}"></label>
```

Create a labeled required number input. Double braces insert the field name, limits, increment and current value.

**Line 22**

```
{% endfor %}
```

Finish repeating the input.

**Line 23**

```
<button>Calculate both risks →</button></form>
```

Add a submit button and close the form.

**Line 24**

```
<section aria-live="polite">
```

Start a results area with a polite screen reader announcement setting.

**Line 25**

```
<!-- Show the probability separately from the impact-weighted index. -->
```

A hidden comment distinguishes probability from the index.

**Line 26**

```
{% for name,r in results.items() %}
```

Loop over the two calculated results.

**Line 27**

```
<article style="--tone:{{loop.cycle('#106889','#995227')}}"><h2>{{name|title}}</h2>
```

Start a card, alternate blue and brown and capitalize the hazard name.

**Line 28**

```
<strong>{{'%.1f'|format(100*r.probability)}}%</strong> event probability
```

Convert a fraction into a percent and format to one decimal place.

**Line 29**

```
<p>{{r.level}} risk · {{r.risk}} / 100<br><meter aria-label="Risk index" max="100" value="{{r.risk}}"></meter></p></article>
```

Show the category, numeric index and a meter with a maximum of 100. Close the card.

**Line 30**

```
{% endfor %}
```

End the results loop.

**Line 31**

```
</section></main>
```

Close the results section and main area.

**Line 32**

```
<p>Risk index = probability × population ÷ 10,000 × vulnerability × 100. Moderate starts at 15 and high at 40. These thresholds are illustrative.</p></html>
```

Explain the formula and teaching thresholds, then finish the page.

## test.py

**Line 1**

```
from app import app,fields
```

Import the application and field settings, which also loads the trained model.

**Line 2**

```
client = app.test_client()  # Exercise HTTP routes in memory.
```

Create a simulated browser that works without starting a network server.

**Line 3**

```
x = {k:a[-1] for k,a in fields.items()}
```

Build the default scenario from the final value in each field definition.

**Line 4**

```
def predict(**changes):
```

Define a helper accepting any number of named changes.

**Line 5**

```
    return client.post("/predict",json=x|changes)
```

Merge changes over defaults with the vertical bar and send the result as JSON.

**Line 6**

```
assert client.get("/").status_code==200
```

Check that opening the dashboard returns HTTP 200, meaning success.

**Line 7**

```
assert client.post("/",data=x).status_code==200
```

Check that submitting the default form succeeds.

**Line 8**

```
assert predict(rain_mm=-1).status_code==400
```

Negative rainfall should produce HTTP 400.

**Line 9**

```
assert predict(population=1.5).status_code==400
```

A fractional number of people should fail.

**Line 10**

```
assert predict(soil_pct="nan").status_code==400
```

The special value NaN is not a valid measurement.

**Line 11**

```
assert client.post("/predict",json={}).status_code==400
```

An empty JSON object should fail.

**Line 12**

```
for name,r in predict().json["results"].items():
```

Read each hazard from the default API response.

**Line 13**

```
    assert 0<=r["probability"]<=1 and 0<=r["risk"]<=100
```

Check that probability and index are within their expected ranges.

**Line 14**

```
    zero = predict(population=0).json["results"][name]
```

Calculate a second scenario with no residents exposed.

**Line 15**

```
    assert zero["risk"]==0 and zero["probability"]==r["probability"]
```

Confirm that zero exposure gives zero risk while the hazard probability stays the same.

**Line 16**

```
    assert predict(rain_mm=10).json["results"][name]["probability"]<r["probability"]
```

Check that reducing rainfall to 10 mm lowers each default probability for this model.

**Line 17**

```
print(predict().json)
```

Print the successful example. A failed assertion would have stopped execution earlier.

## requirements.txt

**Line 1**

```
Flask==3.1.3
```

Install this exact version of Flask to handle web requests.

**Line 2**

```
gunicorn==23.0.0
```

Install this exact version of Gunicorn to run the application.

## training.txt

**Line 1**

```
-r requirements.txt
```

Read all packages listed in requirements.txt so training and testing share one environment.

**Line 2**

```
scikit-learn==1.8.0
```

Install the specified scikit-learn release. Its dependencies include NumPy.

## example.json

**Line 1**

```
{"rain_mm":100,"soil_pct":80,"river_pct":105,"slope_deg":25,"population":8000,"vulnerability":0.75}
```

This single JSON object sends the six default measurements. Quoted keys must match the server’s expected names.

## Dockerfile

**Line 1**

```
FROM python:3.12-slim
```

Start from a small Linux image containing Python 3.12.

**Line 2**

```
WORKDIR /service
```

Create and enter the directory used for all remaining steps.

**Line 3**

```
COPY requirements.txt .
```

Copy the web package list into that directory.

**Line 4**

```
RUN pip install --no-cache-dir -r requirements.txt
```

Install dependencies without storing the download cache in the image.

**Line 5**

```
COPY app.py model.json ./
```

Copy the server and trained model. Training data is unnecessary for prediction.

**Line 6**

```
COPY templates/ templates/
```

Copy the HTML directory where Flask expects it.

**Line 7**

```
USER 1000
```

Run the application as numeric user 1000 to avoid root privileges.

**Line 8**

```
CMD ["sh","-c","exec gunicorn --bind 0.0.0.0:${PORT:-8080} app:app"]
```

Start a shell to expand PORT, defaulting to 8080. Replace the shell with Gunicorn. The first app means app.py and the second means the Flask object inside it.

## .gcloudignore

**Line 1**

```
.venv
```

Exclude the local Python installation from the build upload.

**Line 2**

```
__pycache__
```

Exclude generated Python bytecode.

**Line 3**

```
.git
```

Exclude Git history.

**Line 4**

```
hazards.csv
```

Exclude the large CSV from build uploads. The storage archive is a separate copy.

## deploy.sh

**Line 1**

```
#!/bin/bash
```

Select Bash as the shell interpreter.

**Line 2**

```
set -euo pipefail # Stop if any step fails or a required variable is missing.
```

Stop on unhandled failures, unset variables or failed steps in pipelines.

**Line 3**

```
: "${PROJECT:?Export PROJECT first}" # Select an authorized Google Cloud project.
```

Check PROJECT before creating resources. The colon is a shell command that does nothing after expansion.

**Line 4**

```
REGION=${REGION:-us-central1} # Keep storage and compute together.
```

Keep your region if supplied or use us-central1.

**Line 5**

```
BUCKET="gs://${PROJECT}-hazard-lab" # Use a project-specific archive.
```

Build a Cloud Storage address from the project ID. Bucket names must be globally unique.

**Line 6**

```
gcloud config set project "$PROJECT" # Set the active project in this shell.
```

Set the active gcloud project. This setting remains after the script finishes.

**Line 7**

```
gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com storage.googleapis.com # Enable hosting, builds, image storage and data storage.
```

Ask Google to enable the four project APIs. Already enabled services can stay enabled.

**Line 8**

```
if ! gcloud storage buckets describe "$BUCKET" >/dev/null 2>&1; then
```

Check whether the bucket is accessible. The exclamation mark reverses success. Redirects hide output, so permission errors can look like missing buckets.

**Line 9**

```
  gcloud storage buckets create "$BUCKET" --location="$REGION" --uniform-bucket-level-access --public-access-prevention # Keep the archive private.
```

Create a regional bucket with access controlled by IAM and public access prevention. An existing bucket skips this step.

**Line 10**

```
fi
```

End the conditional block.

**Line 11**

```
RUN=$(date -u +%Y%m%dT%H%M%SZ) # Give this training run a unique UTC folder.
```

Use UTC year, month, day and time down to seconds as the run folder name.

**Line 12**

```
gcloud storage cp hazards.csv model.json metrics.json "$BUCKET/$RUN/" # Archive data, weights and evaluation.
```

Copy the generated table, model and evaluation report to that folder.

**Line 13**

```
gcloud run deploy hazard-lab --source . --region "$REGION" --no-allow-unauthenticated --max-instances 2 --min-instances 0 --quiet # Build and deploy privately.
```

Deploy the current directory as hazard-lab. Cloud Build reads Dockerfile. Require authentication, request zero minimum and two maximum instances per revision, and accept default prompts.

