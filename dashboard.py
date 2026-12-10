from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from urllib.parse import parse_qs,urlparse
from html import escape
import json
from recovery import store,brief,seed,outcome,ingest
class H(BaseHTTPRequestHandler):
 def do_GET(self):
  q=parse_qs(urlparse(self.path).query); customer=q.get('customer',['3003001'])[0]
  try:
   b=brief(store(),customer); body=f'<h2>Risk {b["score"]}/100 — {escape(b["route"])}</h2><pre>{escape(json.dumps(b,indent=2))}</pre>'
  except Exception:body='<p>History unavailable. Continue standard routing.</p>'
  self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.end_headers();self.wfile.write(('''<!doctype html><meta charset=utf-8><style>body{font:16px system-ui;max-width:1000px;margin:40px auto;background:#f4f7fa;color:#18354a}pre{white-space:pre-wrap;background:white;padding:24px}input,button{padding:8px}</style><h1>CJDS Journey Recovery | Agent / Supervisor demo</h1><form><label>Verified demo customer ID <input name=customer value="'''+escape(customer,quote=True)+'''"></label><button>Retrieve journey</button></form>'''+body).encode())
if __name__=='__main__':
 import os
 if os.getenv('MODE','demo')!='demo':raise SystemExit('Unauthenticated dashboard restricted to demo mode')
 seed(store());ThreadingHTTPServer(('127.0.0.1',8081),H).serve_forever()
