"""Isolated QA outputs for Graduation Edition: tests, real HTTP, browser and frozen SHA."""
from pathlib import Path
import base64
import argparse
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import traceback
import urllib.request
from urllib.parse import urljoin
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.data_audit import sha256
from scripts.smoke_dashboard import nodes


def port() -> int:
    with socket.socket() as sock:sock.bind(('127.0.0.1',0));return sock.getsockname()[1]


def browser(base: str, out: Path) -> dict:
    """Installed Chrome CDP, isolated profile; screenshots need separate visual inspection."""
    import websocket
    chrome=Path('C:/Program Files/Google/Chrome/Application/chrome.exe')
    if not chrome.exists():return {'status':'not_run','reason':'Chrome not installed'}
    with tempfile.TemporaryDirectory(prefix='vn2-graduation-chrome-') as profile:
        p=port();proc=subprocess.Popen([str(chrome),'--headless=new','--disable-gpu','--no-first-run',
            '--no-default-browser-check','--disable-background-networking',f'--remote-debugging-port={p}',
            f'--remote-allow-origins=http://localhost:{p}',f'--user-data-dir={profile}','about:blank'],
            stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
        ws=None
        try:
            for _ in range(60):
                try:
                    targets=json.load(urllib.request.urlopen(f'http://127.0.0.1:{p}/json/list'))
                    target=next(t for t in targets if t['type']=='page');break
                except (OSError,StopIteration):time.sleep(.2)
            ws=websocket.create_connection(target['webSocketDebuggerUrl'],origin=f'http://localhost:{p}',timeout=40)
            seq=0;errors=[];records=[]
            def call(method,params=None):
                nonlocal seq
                seq+=1;identity=seq;ws.send(json.dumps({'id':identity,'method':method,'params':params or {}}))
                while True:
                    msg=json.loads(ws.recv())
                    if msg.get('method')=='Runtime.exceptionThrown':errors.append(msg)
                    if msg.get('id')==identity:
                        if 'error' in msg:raise RuntimeError(msg['error'])
                        return msg.get('result',{})
            def js(expression):return call('Runtime.evaluate',{'expression':expression,'returnByValue':True})['result'].get('value')
            call('Page.enable');call('Runtime.enable')
            for width,height in [(1440,900),(390,844)]:
                call('Emulation.setDeviceMetricsOverride',{'width':width,'height':height,'deviceScaleFactor':1,'mobile':False})
                for route in ['', 'analysis','forecast','compare','inventory','orders']:
                    call('Page.navigate',{'url':base+'/'+route})
                    complete=False
                    for _ in range(180):
                        complete=js("!!document.querySelector('.st-key-graduation_complete')")
                        if complete:break
                        time.sleep(.2)
                    assert complete,route
                    js("document.querySelector('[data-testid=\"stMain\"]').scrollTop=100000")
                    time.sleep(.3)
                    js("document.querySelector('[data-testid=\"stMain\"]').scrollTop=0")
                    expected={'':2,'analysis':1,'forecast':1,'compare':2,'inventory':1,'orders':0}[route]
                    for _ in range(100):
                        charts=js("document.querySelectorAll('.js-plotly-plot .main-svg').length")
                        if charts>=expected:break
                        time.sleep(.2)
                    assert charts>=expected,(route,'Plotly charts not rendered',charts,expected)
                    time.sleep(.4)
                    state=js("({title:document.querySelector('h1')?.innerText,width:innerWidth,scroll:document.documentElement.scrollWidth,errors:document.querySelectorAll('[data-testid=\"stException\"]').length})")
                    assert state['errors']==0 and state['scroll']<=state['width']+2,(route,state)
                    picture=call('Page.captureScreenshot',{'format':'png','captureBeyondViewport':False})
                    name=f'{route or "overview"}_{width}.png';(out/name).write_bytes(base64.b64decode(picture['data']))
                    records.append({'page':route or 'overview','viewport':[width,height],**state,'rendered_svg_count':charts,'screenshot':name})
            assert not errors,errors
            call('Browser.close')
            return {'status':'passed','records':records,'js_exceptions':errors}
        finally:
            if ws:ws.close()
            try:proc.wait(timeout=15)
            except subprocess.TimeoutExpired:proc.terminate();proc.wait(timeout=10)


def main(out: Path) -> None:
    start=time.perf_counter();summary={}
    cmd=[sys.executable,'-m','pytest','-q','tests','audit_tools/phase13_1/tests','--junitxml='+str(out/'full_tests.xml')]
    tick=time.perf_counter();test=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True,encoding='utf-8',timeout=1200)
    (out/'pytest.log').write_text(test.stdout+test.stderr,encoding='utf-8')
    summary['pytest']={'command':cmd,'exit_code':test.returncode,'seconds':time.perf_counter()-tick}
    assert test.returncode==0,test.stdout[-3000:]
    p=port();base=f'http://127.0.0.1:{p}'
    with (out/'server.log').open('w',encoding='utf-8') as log:
        server=subprocess.Popen([sys.executable,'-m','streamlit','run','dashboard/graduation_app.py',
            '--server.address=127.0.0.1',f'--server.port={p}','--server.headless=true','--server.enableAgentApi=true'],
            cwd=ROOT,stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            for _ in range(100):
                try:
                    if urllib.request.urlopen(base+'/_stcore/health',timeout=1).read()==b'ok':break
                except OSError:pass
                time.sleep(.2)
            api=json.load(urllib.request.urlopen(base+'/_stcore/agent/openapi.json'))
            (out/'agent_openapi.json').write_text(json.dumps(api,indent=2),encoding='utf-8')
            session=None;records=[]
            for route in ['overview','analysis','forecast','compare','inventory','orders']:
                payload={} if route=='overview' else {'page':route}
                if session:payload['session_id']=session
                req=urllib.request.Request(base+'/_stcore/agent/interact',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
                snapshot=json.load(urllib.request.urlopen(req,timeout=120));session=snapshot['session_id']
                flat=list(nodes(snapshot.get('tree',{})))
                assert snapshot['status']=='ready' and not [n for n in flat if n.get('type') in {'exception','error'}],route
                (out/f'agent_{route}.json').write_text(json.dumps(snapshot,ensure_ascii=False,indent=2),encoding='utf-8')
                download=None
                if route=='orders':
                    item=next(n for n in flat if n.get('key')=='ge_orders_csv')
                    response=urllib.request.urlopen(urljoin(base+'/_stcore/agent/interact',item['props']['url']))
                    data=response.read();assert response.status==200 and data
                    (out/'http_orders.csv').write_bytes(data);download={'status':response.status,'bytes':len(data)}
                records.append({'page':route,'status':snapshot['status'],'download':download})
            summary['http']=records
            summary['browser']=browser(base,out)
        finally:
            subprocess.run(['taskkill','/PID',str(server.pid),'/T','/F'],capture_output=True,check=False);server.wait(timeout=20)
    baseline=json.loads((out.parent/'frozen_before.json').read_text(encoding='utf-8'))
    changed=[p for p,h in baseline.items() if not (ROOT/p).is_file() or sha256(ROOT/p)!=h]
    summary['frozen']={'checked':len(baseline),'changed':changed}
    assert not changed,changed
    summary['seconds']=time.perf_counter()-start;summary['status']='passed'
    (out/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(summary,ensure_ascii=True,indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir',type=Path,default=ROOT/'reports/graduation_edition/20261202_graduation/acceptance')
    args=parser.parse_args();args.output_dir.mkdir(parents=True,exist_ok=False)
    try:main(args.output_dir)
    except Exception as error:
        (args.output_dir/'failure.log').write_text(traceback.format_exc(),encoding='utf-8')
        (args.output_dir/'failure.json').write_text(json.dumps({'status':'failed','error':str(error)}),encoding='utf-8')
        raise
