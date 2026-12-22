import csv,json  # Read records and save portable model parameters.
import numpy as np  # Work with numerical arrays.
from sklearn.linear_model import LogisticRegression  # Fit a binary probability model.
from sklearn.metrics import roc_auc_score,average_precision_score,brier_score_loss,confusion_matrix
from sklearn.preprocessing import StandardScaler  # Put predictors on comparable scales.

with open("hazards.csv") as f:
    rows = list(csv.DictReader(f))  # Access values by column name.
features = ["rain_mm","soil_pct","river_pct","slope_deg"]  # Exclude labels and impact factors.
X = np.array([[float(row[k]) for k in features] for row in rows])
train = np.array([row["date"] < "2023-01-01" for row in rows])  # Reserve the second year.
scale = StandardScaler().fit(X[train])  # Learn means and spreads only from 2022.
Z = scale.transform(X)  # Apply the same transformation to both years.
models, report = {}, {}
for name in ["flood","landslide"]:
    y = np.array([int(row[name]) for row in rows])  # Choose one outcome.
    fit = LogisticRegression().fit(Z[train],y[train])  # Estimate the coefficients.
    p = fit.predict_proba(Z[~train])[:,1]  # Select the probability of an event.
    actual = y[~train]  # Retrieve held-out observations.
    w = fit.coef_[0]/scale.scale_  # Convert weights back to original units.
    b = float(fit.intercept_[0]-w@scale.mean_)  # Account for centering.
    assert np.allclose(p,1/(1+np.exp(-(X[~train]@w+b))))  # Verify exported predictions.
    models[name] = dict(bias=b,weights=dict(zip(features,w.tolist())))
    report[name] = dict(events=int(actual.sum()),n=len(actual),auc=float(roc_auc_score(actual,p)),
        average_precision=float(average_precision_score(actual,p)),brier=float(brier_score_loss(actual,p)),
        baseline_brier=float(brier_score_loss(actual,np.full(len(p),y[train].mean()))),
        matrix=confusion_matrix(actual,p>=.5).tolist())  # Rows are actual classes, columns predicted.
for path,data in [("model.json",models),("metrics.json",report)]:
    with open(path,"w") as f:
        json.dump(data,f,indent=2)  # Save readable files without executable objects.
