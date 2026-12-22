from app import app,data
client=app.test_client()
assert client.get('/').status_code==200
assert client.post('/predict',json={}).status_code==400
assert len(data['history'])==31
for name,days in data['history'].items():
    payload=dict(district=name,precipitation_mm=12,previous_72h_mm=60)
    result=client.post('/predict',json=payload).json['results']
    for j,h in enumerate(['flood','landslide']):
        score=result[h]['rainfall_rank_percentile']
        assert (0<=score<=100 if days[j] else score is None)
    assert client.post('/predict',json=payload|{'precipitation_mm':-1}).status_code==400
print('31 district API checks passed')
