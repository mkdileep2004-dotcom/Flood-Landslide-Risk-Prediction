"""Fit a presence-background ranking for each catalogue using matched calendar months."""
import csv,json
from collections import defaultdict
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

groups=defaultdict(list)
history=defaultdict(lambda:[[],[]])
previous=[]
with open('hazards.csv') as f:
    for row in csv.DictReader(f):
        day,name=row['date'],row['district']
        if day=='2007-01-01': previous=[]
        rain=float(row['precipitation_mm'])
        if len(previous)==3:
            groups[name,day[:7]].append(([rain,sum(previous)],row))
            for j,key in enumerate(['flood_refs','landslide_refs']):
                if row[key]: history[name][j].append(day)
        previous=(previous+[rain])[-3:]
        history[name]
assert len(history)==31
data={'history':history,'models':{}}
report={}
for hazard in ['flood','landslide']:
    X,y,weights,test=[],[],[],[]
    for (name,month),group in groups.items():
        events=[x for x,r in group if r[hazard+'_refs']]
        if not events:continue
        # Include all days in the background, even the report dates.
        for label,values in [(1,events),(0,[x for x,r in group])]:
            for x in values:
                X.append(x)
                y.append(label)
                weights.append(len(events)/len(values))
                test.append(month>='2016-01')
    X=np.log1p(X)
    y,w,hold=map(np.array,(y,weights,test))
    def fit(mask):
        return LogisticRegression(C=0.5).fit(X[mask],y[mask],sample_weight=w[mask])
    trial=fit(~hold)
    report[hazard]=dict(train_reports=int(y[~hold].sum()),test_reports=int(y[hold].sum()),
        report_background_auc=float(roc_auc_score(y[hold],trial.decision_function(X[hold]),sample_weight=w[hold])))
    final=fit(np.ones(len(y),bool))
    # Bias cancels when comparing scores with the same model.
    coef=final.coef_[0]
    data['models'][hazard]=dict(weights=coef.tolist(),reference=sorted((X[y==1]@coef).round(8).tolist()))
for filename,obj in [('model.json',data),('metrics.json',report)]:
    Path(filename).write_text(json.dumps(obj,indent=2)+'\n')
print(report)
with open('coverage.csv','w',newline='') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['district','flood_report_days','landslide_report_days'])
    for name,pair in history.items():
        writer.writerow([name,*map(len,pair)])
with open('hazards.csv') as source, open('reports.csv','w',newline='') as out:
    reader=csv.DictReader(source)
    writer=csv.DictWriter(out,fieldnames=reader.fieldnames,lineterminator='\n')
    writer.writeheader()
    writer.writerows(r for r in reader if r['flood_refs'] or r['landslide_refs'])
