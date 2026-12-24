import json, sys, urllib.request, os
from pathlib import Path
root = Path(os.environ.get('CHEF_DATA', '.'))
url = (root / 'url').read_text().strip()
headers = {'Authorization': 'Bearer ' + (root / 'key').read_text()}

def request(path, data=None):
    return urllib.request.urlopen(urllib.request.Request(url + path, data, headers), timeout=4).read()
if len(sys.argv) > 1:
    op, k, *rest = sys.argv[1:]
    if op in ('task', 'note'):
        k = int(k)
    v = ' '.join(rest)
    if op == 'task':
        if v not in ('done', 'open'):
            raise SystemExit('Use done or open')
        v = v == 'done'
    request('/edit', json.dumps(dict(op=op, id=k, value=v)).encode())
print(request('/state').decode())
