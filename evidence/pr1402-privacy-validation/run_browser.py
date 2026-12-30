import argparse, json, os, time, subprocess, threading, tempfile, pathlib, urllib.request, urllib.parse, base64, shutil
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from websockets.sync.client import connect
P=pathlib.Path(__file__).resolve().parent
parser=argparse.ArgumentParser(description="Run local-only synthetic consent fixtures in Chrome.")
parser.add_argument("--chrome", default=os.environ.get("CHROME_PATH"), help="Chrome/Chromium executable (or CHROME_PATH)")
parser.add_argument("--out", type=pathlib.Path, default=P/"run-output", help="New output folder")
args=parser.parse_args()
candidates=[args.chrome] if args.chrome else [
    shutil.which("google-chrome"), shutil.which("chromium"), shutil.which("chrome"),
    str(pathlib.Path(os.environ.get("PROGRAMFILES", ""))/"Google/Chrome/Application/chrome.exe"),
    str(pathlib.Path(os.environ.get("LOCALAPPDATA", ""))/"Google/Chrome/Application/chrome.exe"),
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]
chrome=next((x for x in candidates if x and pathlib.Path(x).is_file()),None)
if not chrome: parser.error("Chrome/Chromium not found; specify --chrome or CHROME_PATH")
OUT=args.out.resolve()
OUT.mkdir(parents=True,exist_ok=False)
events=[]
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def do_GET(self):
        u=urllib.parse.urlsplit(self.path)
        if u.path=='/event':
            row={k:v[0] for k,v in urllib.parse.parse_qs(u.query).items()}
            row['http_cookie_header']=self.headers.get('Cookie','')
            events.append(row); self.send_response(204); self.end_headers()
        elif u.path=='/':
            data=(P/'fixture.html').read_bytes()
            self.send_response(200); self.send_header('Content-Type','text/html; charset=utf-8'); self.send_header('Content-Length',str(len(data))); self.end_headers(); self.wfile.write(data)
        else: self.send_response(404); self.end_headers()
server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
origin=f'http://127.0.0.1:{server.server_port}'
profile=tempfile.mkdtemp(prefix='privacy-qa-')
out=open(OUT/'chrome.log','w',encoding='utf8')
proc=subprocess.Popen([chrome,'--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-sync','--remote-debugging-port=0',f'--user-data-dir={profile}','--window-size=850,900','about:blank'],stdout=out,stderr=out)
results=[]
try:
    deadline=time.monotonic()+30
    while not (pathlib.Path(profile)/'DevToolsActivePort').exists():
        if time.monotonic()>deadline: raise RuntimeError('Chrome startup timed out')
        if proc.poll() is not None: raise RuntimeError('Chrome exited')
        time.sleep(.15)
    port=int((pathlib.Path(profile)/'DevToolsActivePort').read_text().splitlines()[0])
    tabs=json.load(urllib.request.urlopen(f'http://127.0.0.1:{port}/json/list'))
    ws=connect(next(t['webSocketDebuggerUrl'] for t in tabs if t['type']=='page'),max_size=32*1024*1024)
    callid=0
    def call(method,params=None):
        global callid
        callid+=1;i=callid;ws.send(json.dumps({'id':i,'method':method,'params':params or {}}))
        while True:
            r=json.loads(ws.recv(timeout=20))
            if r.get('id')==i:
                if 'error' in r: raise RuntimeError(r)
                return r['result']
    def js(expr):
        r=call('Runtime.evaluate',{'expression':expr,'returnByValue':True,'awaitPromise':True})
        if 'exceptionDetails' in r: raise RuntimeError(r['exceptionDetails'])
        return r['result'].get('value')
    def open_page(v,sid,tc=False,ver=1):
        call('Page.navigate',{'url':origin+'/?'+urllib.parse.urlencode({'v':v,'sid':sid,'tc':int(tc),'version':ver})})
        for _ in range(100):
            try:
                if js('typeof window.inspectFixture==="function" && location.search.includes('+json.dumps(sid)+')'): break
            except RuntimeError:pass
            time.sleep(.05)
        else:raise RuntimeError('fixture unavailable')
    def click(id):
        x,y=js(f'(()=>{{const r=document.getElementById({json.dumps(id)}).getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]}})()')
        call('Input.dispatchMouseEvent',{'type':'mousePressed','x':x,'y':y,'button':'left','clickCount':1})
        call('Input.dispatchMouseEvent',{'type':'mouseReleased','x':x,'y':y,'button':'left','clickCount':1})
        js('window.awaitNetwork()')
    def snap(v,sid,step):
        js('window.awaitNetwork()')
        state=js('window.inspectFixture()')
        rows=[x.copy() for x in events if x['sid']==sid]
        return {'step':step,'browser':state,'server_http_requests':rows}
    call('Page.enable');call('Network.enable')
    version=call('Browser.getVersion')['product']
    cases={
        'fresh_ignore':['browse'],
        'reject':['reject','browse'],
        'analytics_only':['manage','analytics','save','browse'],
        'withdraw_queue':['manage','analytics','save','enqueue','withdraw','dispatch'],
        'regrant_stale_queue':['manage','analytics','save','enqueue','withdraw','privacy','save','dispatch'],
        'tc_no_receipt':['browse'],
        'foreign_fallback':['manage','analytics','save','fallback'],
        'version_change':['manage','analytics','save','version','browse'],
    }
    for v in ['X','Y']:
        for case,steps in cases.items():
            sid=v+'_'+case
            call('Network.clearBrowserCookies')
            open_page(v,sid,case=='tc_no_receipt')
            record={'site':v,'case':case,'snapshots':[snap(v,sid,'initial')]}
            if case=='fresh_ignore':
                sc=call('Page.captureScreenshot',{'format':'png'})['data'];(OUT/f'{v}-initial.png').write_bytes(base64.b64decode(sc))
            for step in steps:
                if step=='save' and js('document.getElementById("marketing").checked'): click('marketing')
                click(step);record['snapshots'].append(snap(v,sid,step))
            results.append(record)
    evidence={'browser':version,'scope':'Synthetic local loopback real browser HTTP and storage. Recipient labels are simulated, not actual external transfer. Two fixture sites. No customer data.','cases':results}
    (OUT/'observations.json').write_text(json.dumps(evidence,indent=2),encoding='utf8')
    print('Recorded',len(results),'real Chromium user paths;',len(events),'actual loopback HTTP events;',version)
    ws.close()
finally:
    proc.terminate();proc.wait(timeout=15);server.shutdown();out.close()
    shutil.rmtree(profile,ignore_errors=True)

