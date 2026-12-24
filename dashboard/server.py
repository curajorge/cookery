import json, time, secrets, os, threading, subprocess
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import ipaddress
source = Path(__file__).resolve().parent
host = os.environ['CHEF_HOST']
tv = os.environ['CHEF_TV']
lan = ipaddress.ip_network(os.environ['CHEF_LAN'])
assert lan.is_private and ipaddress.ip_address(host) in lan and (ipaddress.ip_address(tv) in lan)
os.umask(63)
root = Path(os.environ['CHEF_DATA']).resolve()
root.mkdir(mode=448, parents=True, exist_ok=True)
if source == root or source in root.parents:
    raise ValueError('Keep private data outside source')
os.chdir(root)
Path('url').write_text('http://' + host + ':8080')

until_ms = int(os.environ.get('CHEF_UNTIL', time.time()+6*3600))*1000

import re
def page(name):
    return (source / name).read_text().replace('SESSION_UNTIL_MS',str(until_ms)).replace('/* INSERT_TASKS */', '\n' + (source / 'plan.js').read_text()).encode()
key = Path('key')
if not key.exists():
    key.write_text(secrets.token_urlsafe(24))
token = key.read_text()
subprocess.run(['qrencode', '-s', '9', '-o', 'pair.png', 'http://' + host + ':8080/control#' + token], check=True)
state = Path('state.json')
if not state.exists():
    state.write_text(json.dumps(dict(done=[], notes=['', ''], timers={})))
lock = threading.Lock()

def change(a):
    with lock:
        s = json.loads(state.read_text())
        k = a['id']
        op = a['op']
        v = a.get('value')
        t = s['timers']
        if op == 'task':
            assert type(k) == int and 0 <= k < 14
            s['done'] = sorted(set(s['done']) - {k} | ({k} if v else set()))
        elif op == 'note':
            assert k in [0, 1] and isinstance(v, str)
            s['notes'][k] = v[:70]
        else:
            assert isinstance(k, str) and 0 < len(k) <= 16
            now = time.time()
            if op == 'start':
                assert 0 < float(v) <= 43200 and (k in t or len(t) < 4)
                t[k] = {'end': now + float(v)}
            elif op == 'pause':
                t[k] = {'left': max(0, t[k]['end'] - now)}
            elif op == 'resume':
                t[k] = {'end': now + t[k]['left']}
            elif op == 'clear':
                t.pop(k, None)
            else:
                raise ValueError
        Path('new').write_text(json.dumps(s))
        os.replace('new', state)

def revision():
    return max(int((source / n).stat().st_mtime) for n in ['index.html', 'plan.js'])

# Keep the TV player in place while the separate headless renderer refreshes.
player_revision = int(os.environ.get('CHEF_PLAYER_REV',revision()))
class H(BaseHTTPRequestHandler):
    timeout = 5

    def log_message(self, *args):
        pass

    def allowed(self):
        return ipaddress.ip_address(self.client_address[0]) in lan and self.headers.get('Host') == host + ':8080'

    def auth(self):
        return secrets.compare_digest(self.headers.get('Authorization', '').encode(), ('Bearer ' + token).encode())

    def reply(self, b=b'ok', mime='text/plain'):
        self.send_response(200)
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        if not self.allowed():
            return self.send_error(403)
        p = self.path.split('?')[0]
        if p == '/control':
            return self.reply(page('control.html'), 'text/html')
        if self.client_address[0] not in [tv, host] and (not self.auth()):
            return self.send_error(403)
        if re.fullmatch(r'/live(?:\.m3u8|[0-9]+\.ts)',p):
            try: data=Path(p[1:]).read_bytes()
            except FileNotFoundError:return self.send_error(404)
            mime='application/vnd.apple.mpegurl' if p.endswith('.m3u8') else 'video/mp2t'
            self.reply(data,mime)
            if p.endswith('.ts') and self.client_address[0]==tv:print('TV segment',p,flush=True)
            return
        if p == '/state':
            return self.reply(json.dumps(dict(json.loads(state.read_text()), now=time.time(), rev=player_revision if self.client_address[0]==tv and os.environ.get('CHEF_PLAYER_REV') else revision())).encode(), 'application/json')
        if p == '/':
            self.reply(page('index.html'), 'text/html')
        elif p == '/render':
            self.reply()
        else:
            return self.send_error(404)
        print(self.client_address[0], self.path[:95] if p == '/render' else p, 200, flush=True)

    def do_POST(self):
        if not self.allowed() or self.path != '/edit' or (not self.auth()):
            return self.send_error(403)
        try:
            n = int(self.headers['Content-Length'])
            assert 0 < n < 1500
            change(json.loads(self.rfile.read(n)))
        except Exception:
            return self.send_error(400)
        self.reply()
ThreadingHTTPServer((host, 8080), H).serve_forever()
