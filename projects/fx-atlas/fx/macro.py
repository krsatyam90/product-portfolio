"""Read-only scheduled economic events; provider credentials remain server-side."""
import os
import time
from threading import Lock
from datetime import timedelta
from urllib.parse import quote
import pandas as pd
from .data import get_json, now, FeedError
COUNTRIES={'EUR':'euro area','GBP':'united kingdom','AUD':'australia','NZD':'new zealand','USD':'united states'}

FF_URL = 'https://nfs.faireconomy.media/ff_calendar_thisweek.json'
_FF_CACHE = {}
_FF_LOCK = Lock()


def free_events(pair, at):
    """Current-week public export. No actuals or future-week coverage implied."""
    local = pd.Timestamp(at).tz_convert('America/New_York')
    week = local.date() - timedelta(days=(local.dayofweek + 1) % 7)
    end_week = week + timedelta(days=7)
    # The risk window must be within the exported week.
    if any(not week <= (local + pd.Timedelta(hours=h)).date() < end_week for h in (-1, 1)):
        raise FeedError('Free calendar risk window crosses weekly export boundary.')
    with _FF_LOCK:
        cached = _FF_CACHE.get(week)
        if cached and time.monotonic() - cached[0] < 900:
            raw, retrieved = cached[1:]
        else:
            raw = get_json(FF_URL, {})
            retrieved = now().isoformat()
            # Cache only a validated, current-week payload below.
        if not isinstance(raw, list) or not raw:
            raise FeedError('Free calendar unavailable or empty.')
        rows = []
        try:
            for r in raw:
                t = pd.Timestamp(r['date'])
                if pd.isna(t) or t.tzinfo is None:
                    raise ValueError('Missing timezone')
                if not week <= t.tz_convert('America/New_York').date() < end_week:
                    raise ValueError('Outside current week')
                impact = str(r['impact']).strip().lower()
                currency = str(r['country']).strip().upper()
                title = str(r['title']).strip()
                if not title or impact not in {'high','medium','low','holiday','non-economic'}:
                    raise ValueError('Invalid event')
                if currency in pair.split('/') and impact == 'high':
                    rows.append(dict(time=t.tz_convert('UTC').isoformat(), country=currency,
                                     event=title, actual=None, forecast=r.get('forecast'),
                                     previous=r.get('previous'), estimated=False,
                                     source=FF_URL))
        except (KeyError, ValueError, TypeError, OverflowError):
            raise FeedError('Invalid or stale free calendar payload.') from None
        if not cached or time.monotonic() - cached[0] >= 900:
            _FF_CACHE.clear()
            _FF_CACHE[week] = (time.monotonic(), raw, retrieved)
    rows = [r for r in rows if (at-timedelta(days=1)).date() <= pd.Timestamp(r['time']).date() <= (at+timedelta(days=3)).date()]
    rows.sort(key=lambda r:r['time'])
    if not rows:
        raise FeedError('No relevant high-impact events returned; free calendar coverage unverified.')
    flags = [r['event'] for r in rows if abs(pd.Timestamp(r['time']) - pd.Timestamp(at)) <= pd.Timedelta(hours=1)]
    return dict(available=True, source='Forex Factory weekly export / high impact (no actuals)',
                events=rows, flags=flags, retrieved=retrieved)


def events(pair,at=None):
    at=at or now(); key=os.getenv('TRADING_ECONOMICS_API_KEY'); path=os.getenv('FX_CALENDAR_CSV'); start=(at-timedelta(days=1)).date(); end=(at+timedelta(days=3)).date(); rows=[]
    if os.getenv('FX_CALENDAR_PROVIDER','').lower() == 'forexfactory':
        return free_events(pair, at)
    if key:
        countries=','.join(COUNTRIES[c] for c in pair.split('/'))
        url=f'https://api.tradingeconomics.com/calendar/country/{quote(countries,safe=",")}/{start}/{end}'
        raw=get_json(url,{'c':key,'f':'json','importance':3})
        if not isinstance(raw,list) or not raw: raise FeedError('Calendar unavailable or empty; new connected entries blocked.')
        try:
            for r in raw:
                if str(r['Country']).lower() not in countries.split(',') or int(r['Importance'])!=3: continue
                t=pd.Timestamp(r['Date']); t=t.tz_localize('UTC') if t.tzinfo is None else t.tz_convert('UTC')
                if pd.isna(t): raise ValueError()
                rows.append(dict(time=t.isoformat(),country=r['Country'],event=str(r['Event']),actual=r.get('Actual'),forecast=r.get('Forecast'),previous=r.get('Previous'),estimated=str(r.get('DateSpan','1'))!='0',source=str(r.get('Source',''))))
        except (KeyError,ValueError,TypeError): raise FeedError('Invalid calendar payload.') from None
        if not rows: raise FeedError('No relevant high-impact events returned; coverage unverified.')
        source='Trading Economics / high importance'
    elif path:
        try:
            d=pd.read_csv(path); times=pd.to_datetime(d.time_utc,utc=True,errors='raise')
            for (_,r),t in zip(d.iterrows(),times):
                if r.currency.upper() in pair.split('/') and r.impact.lower()=='high': rows.append(dict(time=t.isoformat(),country=r.currency,event=str(r.event),actual=None,forecast=None,previous=None,estimated=False,source='Reviewed CSV'))
        except (OSError,ValueError,AttributeError,KeyError,TypeError): raise FeedError('Invalid calendar CSV.') from None
        source='Manual CSV; coverage not independently verified'
    else: raise FeedError('No economic calendar configured.')
    rows=[r for r in rows if start<=pd.Timestamp(r['time']).date()<=end]; rows.sort(key=lambda r:r['time'])
    if not rows: raise FeedError('No calendar coverage in current window.')
    flags=[r['event'] for r in rows if abs(pd.Timestamp(r['time'])-pd.Timestamp(at))<=pd.Timedelta(hours=1) or (r['estimated'] and pd.Timestamp(r['time']).date()==at.date())]
    return dict(available=True,source=source,events=rows,flags=flags,retrieved=at.isoformat())
