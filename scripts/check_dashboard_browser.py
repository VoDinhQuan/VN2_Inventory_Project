"""Visual smoke on installed headless Chrome via local CDP, with an isolated profile."""
from pathlib import Path
import base64
import json
import subprocess
import tempfile
import time
import urllib.request
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import websocket
from src.config import ROOT


def main() -> None:
    folder=ROOT/'reports/dashboard/browser';folder.mkdir(parents=True,exist_ok=True)
    chrome=Path('C:/Program Files/Google/Chrome/Application/chrome.exe')
    if not chrome.exists():raise FileNotFoundError('No installed Chrome; browser check unavailable')
    with tempfile.TemporaryDirectory(prefix='vn2-dashboard-browser-') as profile:
        process=subprocess.Popen([str(chrome),'--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check',
            '--disable-background-networking','--remote-debugging-port=9223','--remote-allow-origins=http://localhost:9223',
            f'--user-data-dir={profile}','http://127.0.0.1:8765'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW)
        socket=None
        try:
            target=None
            for _ in range(50):
                try:
                    pages=json.load(urllib.request.urlopen('http://127.0.0.1:9223/json/list',timeout=2))
                    target=next(p for p in pages if p['type']=='page');break
                except (OSError,StopIteration):time.sleep(.2)
            if target is None:raise RuntimeError('Chrome CDP endpoint unavailable')
            socket=websocket.create_connection(target['webSocketDebuggerUrl'],origin='http://localhost:9223',timeout=30)
            sequence=0;events=[]
            def call(method: str,params: dict | None=None):
                nonlocal sequence
                sequence+=1;command=sequence
                socket.send(json.dumps({'id':command,'method':method,'params':params or {}}))
                while True:
                    result=json.loads(socket.recv())
                    if result.get('id')==command:
                        if 'error' in result:raise RuntimeError(result['error'])
                        return result.get('result',{})
                    if result.get('method')=='Runtime.exceptionThrown':events.append(result)
            def evaluate(expression: str):
                return call('Runtime.evaluate',{'expression':expression,'returnByValue':True})['result'].get('value')
            call('Page.enable');call('Runtime.enable')
            call('Emulation.setDeviceMetricsOverride',{'width':1512,'height':1100,'deviceScaleFactor':1,'mobile':False})
            pages=[('', 'Tổng quan hệ thống'),('explore','Khám phá dữ liệu'),('quality','Chất lượng dữ liệu'),
                ('demand','Phân tích nhu cầu'),('forecast','Dự báo nhu cầu'),('inventory','Quản lý tồn kho'),
                ('orders','Đề xuất đặt hàng'),('policies','Mô phỏng và tối ưu chính sách'),('compare','So sánh mô hình'),
                ('whatif','Phân tích What-if'),('explain','Giải thích mô hình'),('export','Xuất báo cáo và giới thiệu')]
            checks=[]
            for route,title in pages:
                call('Page.navigate',{'url':'http://127.0.0.1:8765/'+route})
                for _ in range(100):
                    current=evaluate("document.querySelector('h1')?.innerText || ''")
                    busy=evaluate("document.querySelectorAll('[data-testid=\"stSpinner\"]').length")
                    complete=evaluate("!!document.querySelector('.st-key-page_complete')")
                    if current==title and not busy and complete:break
                    time.sleep(.2)
                assert current==title and complete and not busy,(route,current,complete,busy)
                # Force lazy charts below the fold to mount, then return to the page top.
                evaluate("document.querySelector('[data-testid=\"stMain\"]').scrollTop=100000")
                time.sleep(.6)
                evaluate("document.querySelector('[data-testid=\"stMain\"]').scrollTop=0")
                expected={'':1,'explore':2,'quality':1,'demand':4,'forecast':1,'inventory':1,'policies':1,'compare':2}.get(route,0)
                for _ in range(50):
                    if evaluate("document.querySelectorAll('.js-plotly-plot').length")>=expected:break
                    time.sleep(.2)
                time.sleep(.5)
                state=evaluate('''JSON.stringify({title:document.querySelector('h1')?.innerText,
                    errors:document.querySelectorAll('[data-testid="stException"],[data-testid="stAlertContentError"]').length,
                    plotly:document.querySelectorAll('.js-plotly-plot').length,
                    viewport:window.innerWidth,width:document.documentElement.scrollWidth,
                    downloads:[...document.querySelectorAll('[data-testid="stDownloadButton"] button')].map(x=>x.innerText)})''')
                state=json.loads(state);assert state['errors']==0 and state['plotly']>=expected,state
                screen=call('Page.captureScreenshot',{'format':'png','captureBeyondViewport':False})
                name=route or 'overview';(folder/f'{name}_desktop.png').write_bytes(base64.b64decode(screen['data']))
                checks.append({'page':name,**state});print('browser',name,'rendered',flush=True)
            # Mobile responsive check of the primary overview with real browser rendering.
            call('Emulation.setDeviceMetricsOverride',{'width':390,'height':844,'deviceScaleFactor':1,'mobile':True})
            call('Page.navigate',{'url':'http://127.0.0.1:8765/'})
            for _ in range(100):
                if evaluate("document.querySelector('h1')?.innerText || ''")==pages[0][1] and evaluate("!!document.querySelector('.st-key-page_complete')"):break
                time.sleep(.2)
            time.sleep(1)
            mobile=json.loads(evaluate('JSON.stringify({viewport:window.innerWidth,width:document.documentElement.scrollWidth})'))
            assert mobile['width']<=mobile['viewport']+2,mobile
            screen=call('Page.captureScreenshot',{'format':'png','captureBeyondViewport':False})
            (folder/'overview_mobile.png').write_bytes(base64.b64decode(screen['data']))
            report={'status':'passed','browser':'Installed Chrome, isolated headless profile','desktop':checks,'mobile':mobile,
                    'runtime_js_exceptions':events,'screenshots':13,'visual_inspection':'Screenshots require separate human/agent image inspection; DOM checks alone do not prove visual quality.'}
            assert not events,events
            (folder/'checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
            try:call('Browser.close')
            except Exception:pass
        finally:
            if socket:socket.close()
            try:process.wait(timeout=15)
            except subprocess.TimeoutExpired:process.terminate();process.wait(timeout=10)


if __name__=='__main__':main()
