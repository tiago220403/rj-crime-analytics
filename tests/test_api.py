from fastapi.testclient import TestClient
from backend.app import main
client=TestClient(main.app)

def test_dashboard_bo(monkeypatch):
    calls=[]
    def fake(sql,params=()):
        calls.append((sql,params))
        if 'GROUP BY month' in sql: return [{'month':1,'total':10},{'month':2,'total':20}]
        return [{'id':1,'name':'RISP 1','total':30}]
    monkeypatch.setattr(main,'query',fake)
    response=client.get('/api/dashboard?year=2025&region=1')
    assert response.status_code==200
    assert response.json()['total']==30
    assert all(p==[2025,1] for _,p in calls)
    assert all('SEG_OCORRENCIA_MENSAL' not in s for s,_ in calls)

def test_invalid_filter(): assert client.get('/api/dashboard?region=9').status_code==422

def test_unknown_indicator(monkeypatch):
    monkeypatch.setattr(main,'query',lambda *args: [])
    assert client.get('/api/dashboard?indicator=unknown').status_code==404
