import json,math
from bisect import bisect_right
from flask import Flask,request,send_file

app=Flask(__name__)
app.config['MAX_CONTENT_LENGTH']=8192
with open('model.json') as f:
    data=json.load(f)

@app.get('/')
def home():
    return send_file('Dashboard.html')

@app.post('/predict')
def predict():
    body=request.get_json(silent=True)
    if not isinstance(body,dict) or not isinstance(body.get('district'),str) or body['district'] not in data['history']:
        return {'error':'Select a district from model.json'},400
    x=[body.get(k) for k in ['precipitation_mm','previous_72h_mm']]
    if any(type(v) not in (float,int) or not 0<=v<=10000 for v in x):
        return {'error':'Provide two nonnegative precipitation measurements in mm, each at most 10000'},400
    result={}
    for j,key in enumerate(['flood','landslide']):
        days=data['history'][body['district']][j]
        model=data['models'][key]
        score=round(sum(c*math.log1p(v) for c,v in zip(model['weights'],x)),8)
        ref=model['reference']
        rank=100*bisect_right(ref,score)/len(ref) if days else None
        result[key]={'report_days':len(days),'rainfall_rank_percentile':rank}
    return {'results':result,'meaning':'Rainfall score percentile among statewide reported events. No event probability.'}
