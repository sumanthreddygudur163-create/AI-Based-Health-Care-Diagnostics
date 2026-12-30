"""AI Based Health Care Diagnostics — optional API for fixed synthetic cases. Python 3.10+."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
import json
import math

PAGE = Path(__file__).with_name('index.html').read_bytes()
DATA = json.loads(PAGE.split(b'<script id="model-data" type="application/json">', 1)[1].split(b'</script>', 1)[0])


def predict(dataset, case):
    """Return estimates for a held-out synthetic row, indexed from one."""
    if dataset not in DATA or type(case) is not int or not 1 <= case <= len(DATA[dataset]['examples']):
        raise ValueError('Unknown dataset or case')
    d = DATA[dataset]
    row = d['examples'][case - 1]
    z = [(x - mean) / scale for x, mean, scale in zip(row[:-2], d['center'], d['scale'], strict=True)]

    def raw(model):
        return model['bias'] + sum(a * b for a, b in zip(z, model['coef'], strict=True))

    prob = 1 / (1 + math.exp(-raw(d['logistic'])))
    return {'synthetic': True, 'dataset': dataset, 'case': case,
            'probability': prob, 'predicted_label': int(prob >= .5), 'generated_label': int(row[-1]),
            'generated_index': row[-2], 'predictions': {m['name']: raw(m) for m in d['models']}}


def route(target):
    url = urlsplit(target)
    if url.path == '/api/health' and not url.query:
        return 200, {'status': 'ok', 'synthetic': True}
    if url.path != '/api/predict':
        return 404, {'error': 'Unknown path'}
    try:
        q = parse_qs(url.query, keep_blank_values=True, strict_parsing=True, max_num_fields=2)
        if set(q) != {'dataset', 'case'} or not q['case'][0].isascii() or not q['case'][0].isdigit():
            raise ValueError
        return 200, predict(q['dataset'][0], int(q['case'][0]))
    except ValueError:
        return 400, {'error': 'Use dataset=diabetes, heart or hypertension and case=1 through 250.'}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in ('/', '/index.html'):
            code, mime, body = 200, 'text/html', PAGE
        else:
            code, result = route(self.path)
            mime, body = 'application/json', json.dumps(result, allow_nan=False).encode()
        self.send_response(code)
        self.send_header('Content-Type', mime + '; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass  # Do not retain request URLs.


if __name__ == '__main__':
    with HTTPServer(('127.0.0.1', 8050), Handler) as server:
        print('Local demo at http://127.0.0.1:8050')
        server.serve_forever()
