from app import app,fields
client = app.test_client()  # Exercise HTTP routes in memory.
x = {k:a[-1] for k,a in fields.items()}
def predict(**changes):
    return client.post("/predict",json=x|changes)
assert client.get("/").status_code==200
assert client.post("/",data=x).status_code==200
assert predict(rain_mm=-1).status_code==400
assert predict(population=1.5).status_code==400
assert predict(soil_pct="nan").status_code==400
assert client.post("/predict",json={}).status_code==400
for name,r in predict().json["results"].items():
    assert 0<=r["probability"]<=1 and 0<=r["risk"]<=100
    zero = predict(population=0).json["results"][name]
    assert zero["risk"]==0 and zero["probability"]==r["probability"]
    assert predict(rain_mm=10).json["results"][name]["probability"]<r["probability"]
print(predict().json)
