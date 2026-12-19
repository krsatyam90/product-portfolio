import os
import tempfile
from pathlib import Path

# Always isolate test records from the workspace database.
_tmp = tempfile.TemporaryDirectory()
os.environ['AUTOPULSE_DB'] = str(Path(_tmp.name) / 'test.db')
os.environ['AUTOPULSE_EDITOR_PASSWORD'] = 'editor-test-only'
os.environ['AUTOPULSE_VIEWER_PASSWORD'] = 'viewer-test-only'
from fastapi.testclient import TestClient
from server import app
client = TestClient(app)

def headers(role='editor'):
    r=client.post('/api/login',json={'role':role,'password':role+'-test-only'})
    assert r.status_code==200
    return {'Authorization':'Bearer '+r.json()['token']}

def test_health_and_pages():
    for url in ['/', '/healthz','/analytics','/assets/app.js','/assets/style.css']:
        assert client.get(url).status_code==200
    assert client.get('/api/pilot').status_code==401
    assert client.post('/api/login',json={'role':'editor','password':'bad'}).status_code==401

def test_viewer_cannot_write_and_logout():
    h=headers('viewer')
    assert client.get('/api/demo-data',headers=h).status_code==200
    body={'participant':'T-01','rating':4,'comment':'test only'}
    assert client.post('/api/feedback',headers=h,json=body).status_code==403
    assert client.post('/api/logout',headers=h).status_code==200
    assert client.get('/api/pilot',headers=h).status_code==401

def test_opportunity_lifecycle():
    h=headers(); p=dict(title='Test opportunity',evidence='Test-only evidence',source='Test',reach=100,impact=2,confidence=.8,effort=4,owner='QA',metric='complaint rate',baseline=24,target=10,observed=None,status='Discovery')
    r=client.post('/api/opportunities',headers=h,json=p); assert r.status_code==200
    i=r.json()['id']; assert next(x for x in client.get('/api/opportunities',headers=h).json() if x['id']==i)['score']==40
    p['status']='Closed'; assert client.put(f'/api/opportunities/{i}',headers=h,json=p).status_code==422
    p['observed']=9; assert client.put(f'/api/opportunities/{i}',headers=h,json=p).status_code==200
    assert any(x['opportunity']==i and x['action']=='Closed' for x in client.get('/api/audit',headers=h).json())

def test_release_validation():
    h=headers(); p=dict(version='test',cohort='test',attempted=1000,successful=1001,blocker='No',decision='Recommend review',rationale='test only')
    assert client.post('/api/release-reviews',headers=h,json=p).status_code==422
    p['successful']=980; assert client.post('/api/release-reviews',headers=h,json=p).status_code==422
    p['decision']='Hold'; assert client.post('/api/release-reviews',headers=h,json=p).status_code==201
    p['successful']=999;p['decision']='Recommend review';p['blocker']='Unknown';assert client.post('/api/release-reviews',headers=h,json=p).status_code==422
    p['blocker']='No'; assert client.post('/api/release-reviews',headers=h,json=p).status_code==201

def test_pilot_metrics():
    h=headers(); before=client.get('/api/pilot',headers=h).json(); assert before['metrics']['median_time_saved_pct'] is None
    interview=dict(participant='Test-P01',persona='Product',problem='test problem',workaround='spreadsheet',severity=4,minutes=30,evidence='test only')
    assert client.post('/api/interviews',headers=h,json=interview).status_code==201
    trial=dict(participant='Test-P01',scenario='test case',baseline_minutes=20,product_minutes=10,baseline_quality=4,product_quality=4,notes='test only')
    assert client.post('/api/trials',headers=h,json=trial).status_code==201
    trial['baseline_minutes']=0;assert client.post('/api/trials',headers=h,json=trial).status_code==422
    assert client.post('/api/feedback',headers=h,json=dict(participant='Test-P01',rating=4,comment='test only')).status_code==201
    m=client.get('/api/pilot',headers=h).json()['metrics'];assert m==dict(interviews=1,participants=1,median_time_saved_pct=50.0,quality_noninferior_pct=100.0,feedback_mean=4.0)
