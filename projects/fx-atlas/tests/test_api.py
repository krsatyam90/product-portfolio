from fastapi.testclient import TestClient
import server
from fx.agent import Agent

def test_api(tmp_path,monkeypatch):
    monkeypatch.setattr(server,'agent',Agent(tmp_path/'api.sqlite')); c=TestClient(server.app)
    assert c.get('/').status_code==200 and c.get('/health').json()['execution']=='local paper only'
    assert c.post('/api/scan',json={'pair':'USD/JPY'}).status_code==422
    r=c.post('/api/scan',json={'pair':'EUR/USD','mode':'demo'}); assert r.status_code==200; assert r.json()['mode']=='demo'
    assert c.post('/api/pause',json={'pair':'EUR/USD','paused':True}).json()['paused']
