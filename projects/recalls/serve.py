import json
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import Request, urlopen


def public_data(query):
    params = parse_qs(query)
    vehicle={k:params[k][0].strip() for k in ('make','model','modelYear')}
    if any(not v or len(v)>60 for v in vehicle.values()) or not vehicle['modelYear'].isdigit():
        raise ValueError('Invalid vehicle')
    url='https://api.nhtsa.gov/recalls/recallsByVehicle?'+urlencode(vehicle)
    req = Request(url, headers={'User-Agent': 'ProductPortfolio/1.0', 'Accept':'application/json'})
    with urlopen(req,timeout=9) as response:
        data = json.loads(response.read(2_000_000))
    return data

if __name__ == '__main__':
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    from pathlib import Path

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            route = urlsplit(self.path)
            if route.path in ('/', '/index.html'):
                body = Path(__file__).with_name('index.html').read_bytes()
                mime = 'text/html; charset=utf-8'
            elif route.path == '/public-feed':
                try:
                    body = json.dumps(public_data(route.query)).encode()
                except Exception:
                    return self.send_error(502,'Public data unavailable')
                mime = 'application/json'
            else:
                return self.send_error(404)
            self.send_response(200)
            self.send_header('Content-Type',mime)
            self.send_header('Cache-Control','no-store')
            self.end_headers()
            self.wfile.write(body)

    print('Open http://127.0.0.1:8013',flush=True)
    ThreadingHTTPServer(('127.0.0.1',8013), Handler).serve_forever()
