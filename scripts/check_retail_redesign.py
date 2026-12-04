"""Chrome verification of the redesigned six-page retail workspace."""
from pathlib import Path
import argparse,base64,json,subprocess,sys,tempfile,time,urllib.request
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.verify_graduation_edition import port


def main() -> None:
    import websocket
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--phase',choices=['before','after'],required=True)
    parser.add_argument('--widths',type=int,nargs='+',default=[1280,1440,1920,768,390])
    parser.add_argument('--routes',nargs='+',default=['overview','analysis','forecast','compare','inventory','orders'])
    parser.add_argument('--skip-selection',action='store_true')
    parser.add_argument('--sidebar',action='store_true',help='Navigate using actual sidebar links after the initial root load')
    args=parser.parse_args();out=args.output;out.mkdir(parents=True,exist_ok=False)
    p=port();cp=port();base=f'http://127.0.0.1:{p}'
    log=(out/'server.log').open('w',encoding='utf-8')
    server=subprocess.Popen([sys.executable,'-m','streamlit','run','dashboard/graduation_app.py',
        '--server.address=127.0.0.1',f'--server.port={p}','--server.headless=true','--server.enableAgentApi=true'],cwd=ROOT,
        stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
    chrome=None;ws=None;checks=[];events=[];start=time.perf_counter()
    try:
        for _ in range(100):
            try:
                if urllib.request.urlopen(base+'/_stcore/health',timeout=1).read()==b'ok':break
            except OSError:pass
            time.sleep(.2)
        api=json.load(urllib.request.urlopen(base+'/_stcore/agent/openapi.json'))
        (out/'openapi.json').write_text(json.dumps(api,indent=2),encoding='utf-8')
        with tempfile.TemporaryDirectory(prefix='vn2-retail-analytics-') as profile:
            chrome=subprocess.Popen(['C:/Program Files/Google/Chrome/Application/chrome.exe','--headless=new','--disable-gpu',
                '--no-first-run','--disable-background-networking','--no-default-browser-check',f'--remote-debugging-port={cp}',
                f'--remote-allow-origins=http://localhost:{cp}',f'--user-data-dir={profile}','about:blank'],
                stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
            for _ in range(60):
                try:
                    target=next(x for x in json.load(urllib.request.urlopen(f'http://127.0.0.1:{cp}/json/list')) if x['type']=='page');break
                except (OSError,StopIteration):time.sleep(.2)
            ws=websocket.create_connection(target['webSocketDebuggerUrl'],origin=f'http://localhost:{cp}',timeout=45);seq=0
            def call(method,params=None):
                nonlocal seq
                seq+=1;identity=seq;ws.send(json.dumps({'id':identity,'method':method,'params':params or {}}))
                while True:
                    msg=json.loads(ws.recv())
                    if msg.get('method')=='Runtime.exceptionThrown':events.append(msg)
                    if msg.get('id')==identity:
                        if 'error' in msg:raise RuntimeError(msg['error'])
                        return msg.get('result',{})
            def js(code):return call('Runtime.evaluate',{'expression':code,'returnByValue':True})['result'].get('value')
            call('Page.enable');call('Runtime.enable')
            for w in args.widths:
                h={1280:800,1440:900,1920:1080,768:1024,390:844}[w]
                call('Emulation.setDeviceMetricsOverride',{'width':w,'height':h,'deviceScaleFactor':1,'mobile':False})
                for name in args.routes:
                    route='' if name=='overview' else name
                    tick=time.perf_counter()
                    if args.sidebar and checks:
                        wanted='/'+route
                        clicked=js("(()=>{const a=[...document.querySelectorAll('a')].find(a=>new URL(a.href).pathname==="+json.dumps(wanted)+");if(!a)return false;a.click();return true})()")
                        assert clicked,('sidebar link absent',route)
                    else:
                        call('Page.navigate',{'url':base+'/'+route})
                    for _ in range(240):
                        if js("!!document.querySelector('.st-key-graduation_complete')"):break
                        time.sleep(.2)
                    assert js("!!document.querySelector('.st-key-graduation_complete')"),route
                    title={'':'Tổng quan' if args.phase=='before' else 'Tổng quan hệ thống','analysis':'Phân tích dữ liệu','forecast':'Dự báo nhu cầu','compare':'So sánh mô hình','inventory':'Quản lý tồn kho','orders':'Đề xuất đặt hàng'}[route]
                    for _ in range(150):
                        ready=js("document.querySelector('h1')?.innerText==="+json.dumps(title)+" && document.querySelector('.stApp')?.getAttribute('data-test-script-state')==='notRunning'")
                        if ready:break
                        time.sleep(.2)
                    assert ready,('app still running or wrong page',route)
                    js("document.querySelector('[data-testid=\"stMain\"]').scrollTop=100000");time.sleep(.2)
                    js("document.querySelector('[data-testid=\"stMain\"]').scrollTop=0")
                    expected=({'':3,'analysis':3,'forecast':1,'compare':4,'inventory':3,'orders':0} if args.phase=='before' else
                              {'':3,'analysis':3,'forecast':1,'compare':4,'inventory':4,'orders':0})[route]
                    for _ in range(150):
                        if js("document.querySelectorAll('.js-plotly-plot').length")>=expected:break
                        time.sleep(.2)
                    time.sleep(1.2)
                    for _ in range(100):
                        if js("(document.querySelector('.st-key-pro_filter')?.getBoundingClientRect().height || 0)>50 && ['ge_store','ge_product','ge_dates'].every(k=>document.querySelector('.st-key-'+k)?.getBoundingClientRect().height>0)"):break
                        time.sleep(.2)
                    state=js("({title:document.querySelector('h1')?.innerText,viewport:innerWidth,width:document.documentElement.scrollWidth,errors:document.querySelectorAll('[data-testid=\"stException\"]').length,charts:document.querySelectorAll('.js-plotly-plot').length,filter_height:document.querySelector('.st-key-pro_filter')?.getBoundingClientRect().height || 0,filter_rect:document.querySelector('.st-key-pro_filter')?.getBoundingClientRect().toJSON(),main_scroll:document.querySelector('[data-testid=\"stMain\"]').scrollTop,filter_visibility:getComputedStyle(document.querySelector('.st-key-pro_filter')).visibility,filter_opacity:getComputedStyle(document.querySelector('.st-key-pro_filter')).opacity})")
                    assert state['errors']==0 and state['charts']>=expected and state['width']<=w+2,(route,w,state)
                    assert state['filter_height']>50,('global filters not rendered',route,w,state)
                    call('Runtime.evaluate',{'expression':'new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve(true))))','awaitPromise':True,'returnByValue':True})
                    assert not js("!!document.querySelector('[role=dialog]')"),('unexpected browser dialog',route)
                    name=f'{route or "overview"}_{w}.png'
                    (out/name).write_bytes(base64.b64decode(call('Page.captureScreenshot',{'format':'png','captureBeyondViewport':False})['data']))
                    checks.append({'page':route or 'overview','size':[w,h],'seconds':time.perf_counter()-tick,**state,'image':name})
                    js("document.querySelector('[data-testid=\"stMain\"]').scrollTop=650")
                    time.sleep(.5)
                    detail=f'{route or "overview"}_{w}_detail.png'
                    (out/detail).write_bytes(base64.b64decode(call('Page.captureScreenshot',{'format':'png','captureBeyondViewport':False})['data']))
                    checks[-1]['detail_image']=detail
                    js("document.querySelector('[data-testid=\"stMain\"]').scrollTop=0")
                    print(route or 'overview',w,round(checks[-1]['seconds'],2),flush=True)
            selection=None
            if args.phase=='after' and not args.skip_selection:
                call('Emulation.setDeviceMetricsOverride',{'width':1440,'height':900,'deviceScaleFactor':1,'mobile':False})
                call('Page.navigate',{'url':base+'/orders'})
                for _ in range(180):
                    if js("!!document.querySelector('.st-key-graduation_complete')"):break
                    time.sleep(.2)
                js("document.querySelector('.st-key-ge_order_table').scrollIntoView({block:'center'})")
                time.sleep(.5)
                box=js("(()=>{const r=document.querySelector('.st-key-ge_order_table canvas').getBoundingClientRect();return {x:r.x,y:r.y,width:r.width,height:r.height}})()")
                x=box['x']+18;y=box['y']+84
                call('Input.dispatchMouseEvent',{'type':'mousePressed','x':x,'y':y,'button':'left','clickCount':1})
                call('Input.dispatchMouseEvent',{'type':'mouseReleased','x':x,'y':y,'button':'left','clickCount':1})
                for _ in range(100):
                    title=js("document.querySelector('.st-key-pro_decision_ge h3')?.innerText || ''")
                    if '182' in title:break
                    time.sleep(.2)
                assert '182' in title,('row selection not connected to explanation',title,box)
                selection={'status':'passed','expected_product':182,'detail_title':title,'gesture':'real Chrome canvas second-row click'}
                js("document.querySelector('.st-key-pro_decision_ge').scrollIntoView({block:'center'})");time.sleep(.3)
                (out/'order_selected.png').write_bytes(base64.b64decode(call('Page.captureScreenshot',{'format':'png'})['data']))
            assert not events,events
            call('Browser.close');chrome.wait(timeout=20)
        (out/'checks.json').write_text(json.dumps({'status':'passed','phase':args.phase,'records':checks,'js_exceptions':events,
            'seconds':time.perf_counter()-start,'row_selection':selection,'navigation_mode':'sidebar links' if args.sidebar else 'Page.navigate',
            'conditions':'fresh local server, fresh isolated Chrome profile'},ensure_ascii=False,indent=2),encoding='utf-8')
    except Exception as error:
        (out/'failure.json').write_text(json.dumps({'error':str(error),'records':checks},ensure_ascii=False,indent=2),encoding='utf-8');raise
    finally:
        if ws:ws.close()
        if chrome and chrome.poll() is None:chrome.terminate();chrome.wait(timeout=20)
        subprocess.run(['taskkill','/PID',str(server.pid),'/T','/F'],capture_output=True);server.wait(timeout=20);log.close()


if __name__=='__main__':main()
