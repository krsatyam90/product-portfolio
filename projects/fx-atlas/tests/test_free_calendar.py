from datetime import datetime, timezone
import pytest
from fx import macro
from fx.data import FeedError

AT = datetime(2026,12,16,14,tzinfo=timezone.utc)
ROW = {'title':'CPI', 'country':'USD', 'date':'2026-12-16T09:30:00-05:00', 'impact':'High', 'forecast':'2%', 'previous':'3%'}

@pytest.fixture(autouse=True)
def setup(monkeypatch):
    macro._FF_CACHE.clear()
    monkeypatch.setenv('FX_CALENDAR_PROVIDER','forexfactory')
    yield
    macro._FF_CACHE.clear()

def test_free_feed(monkeypatch):
    calls=[]
    def get(url, params):
        calls.append(url)
        return [ROW,dict(ROW,country='JPY'),dict(ROW,impact='Low')]
    monkeypatch.setattr(macro,'get_json',get)
    result=macro.events('EUR/USD',AT)
    assert result['flags']==['CPI']
    assert result['events'][0]['time']=='2026-12-16T14:30:00+00:00'
    assert result['events'][0]['actual'] is None
    macro.events('GBP/USD',AT)
    assert calls==[macro.FF_URL]

@pytest.mark.parametrize('payload',[[],[dict(ROW,date='2024-01-01T09:30:00-05:00')],[dict(ROW,date='2026-12-16T09:30:00')],[dict(ROW,country='JPY')]])
def test_fail_closed(monkeypatch,payload):
    monkeypatch.setattr(macro,'get_json',lambda *a:payload)
    with pytest.raises(FeedError): macro.events('EUR/USD',AT)

def test_provider_failure(monkeypatch):
    def fail(*a): raise FeedError('offline')
    monkeypatch.setattr(macro,'get_json',fail)
    with pytest.raises(FeedError): macro.events('EUR/USD',AT)
