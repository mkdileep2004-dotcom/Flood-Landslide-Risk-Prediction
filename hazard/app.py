import json,math  # Read model parameters and compute the sigmoid.
from flask import Flask,request,render_template  # Serve a form and a JSON endpoint.

app = Flask(__name__)  # Create the web service.
app.config["MAX_CONTENT_LENGTH"] = 8192  # Limit request size.
with open("model.json") as f:
    models = json.load(f)  # Load once per worker.
fields = {  # Each entry gives a label, lower bound, upper bound, increment and example.
    "rain_mm": ("Forecast rain · next 24 h (mm)",0,200,1,100),
    "soil_pct": ("Soil saturation (%)",0,100,1,80),
    "river_pct": ("River stage (% bankfull)",0,130,1,105),
    "slope_deg": ("Slope (degrees)",0,50,1,25),
    "population": ("Exposed population",0,10000,1,8000),
    "vulnerability": ("Vulnerability (0–1)",0,1,.01,.75)}
def score(x):
    result = {}
    for name,m in models.items():  # Evaluate each hazard independently.
        z = m["bias"]+sum(w*x[k] for k,w in m["weights"].items())  # Add weighted inputs.
        p = 1/(1+math.exp(-z))  # Convert log odds into probability.
        risk = round(100*p*x["population"]/10000*x["vulnerability"],2)  # Illustrative impact index.
        level = "High" if risk>=40 else "Moderate" if risk>=15 else "Low"
        result[name] = dict(probability=round(p,5),risk=risk,level=level)
    return result

@app.route("/",methods=["GET","POST"])  # Display a form or calculate a scenario.
@app.post("/predict")  # Accept machine-readable requests.
def dashboard():
    api = request.path == "/predict"
    data = request.get_json(silent=True) if api else request.form.to_dict()
    if request.method == "GET":
        data = {k:a[-1] for k,a in fields.items()}  # Start with an example.
    if not isinstance(data,dict) or data.keys()!=fields.keys():
        return {"required":list(fields)},400  # Reject missing or extra keys.
    x = {}
    for k,(_,lo,hi,step,_) in fields.items():
        try:
            n = float(data[k])  # Convert form strings to numbers.
            if isinstance(data[k],bool) or not lo<=n<=hi or (step==1 and not n.is_integer()):
                raise ValueError
            x[k] = n
        except (ValueError,TypeError,OverflowError):
            return {"error":f"Check {k} between {lo} and {hi}"},400
    results = score(x)
    if api:
        return {"synthetic":True,"results":results}  # Flask converts dictionaries to JSON.
    return render_template("index.html",fields=fields,x=x,results=results)
