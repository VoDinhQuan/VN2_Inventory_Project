"""Real HTTP verification for retail analytics filters and unchanged VN2 exports."""
from pathlib import Path
import argparse
import json,subprocess,sys,time,urllib.request
from urllib.parse import urljoin
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from scripts.verify_graduation_edition import port
from scripts.smoke_dashboard import nodes


def main() -> None:
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True)
    out=parser.parse_args().output;out.mkdir(exist_ok=False)
    p=port();base=f'http://127.0.0.1:{p}';session=None;checks=[]
    with (out/'server.log').open('w',encoding='utf-8') as log:
        proc=subprocess.Popen([sys.executable,'-m','streamlit','run','dashboard/graduation_app.py','--server.address=127.0.0.1',
            f'--server.port={p}','--server.headless=true','--server.enableAgentApi=true'],cwd=ROOT,stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            for _ in range(100):
                try:
                    if urllib.request.urlopen(base+'/_stcore/health',timeout=1).read()==b'ok':break
                except OSError:pass
                time.sleep(.2)
            (out/'openapi.json').write_text(json.dumps(json.load(urllib.request.urlopen(base+'/_stcore/agent/openapi.json')),indent=2),encoding='utf-8')
            def interact(label,**params):
                nonlocal session
                payload={**({'session_id':session} if session else {}),**params}
                req=urllib.request.Request(base+'/_stcore/agent/interact',data=json.dumps(payload).encode(),headers={'Content-Type':'application/json'})
                try:result=json.load(urllib.request.urlopen(req,timeout=120))
                except urllib.error.HTTPError as error:
                    (out/'request_error.json').write_bytes(error.read());raise
                session=result['session_id'];flat=list(nodes(result.get('tree',{})))
                assert result['status']=='ready' and not [n for n in flat if n.get('type') in {'exception','error'}],label
                (out/(label+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
                checks.append(label);return flat
            interact('overview')
            for page in ['analysis','forecast','compare','inventory','orders']:interact(page,page=page)
            # The installed Agent API explicitly reports dataframe selections as
            # action_unsupported. Exercise that real gesture in Chrome instead.
            flat=interact('order_export')
            node=next(n for n in flat if n.get('key')=='ge_orders_csv')
            response=urllib.request.urlopen(urljoin(base+'/_stcore/agent/interact',node['props']['url']))
            payload=response.read();assert response.status==200 and payload
            (out/'orders.csv').write_bytes(payload)
            positive=interact('positive_orders',widget_state={'ge_only_positive':True})
            visible=next(n for n in positive if n.get('key')=='ge_order_table')
            assert 0<visible['data']['row_count']<599
            empty=interact('empty_orders',widget_state={'ge_search':'missing SKU'})
            assert any(n.get('type')=='info' for n in empty)
            export=next(n for n in empty if n.get('key')=='ge_orders_csv')
            assert urllib.request.urlopen(urljoin(base+'/_stcore/agent/interact',export['props']['url'])).read()==payload
            interact('restore_orders',widget_state={'ge_search':'','ge_only_positive':False})
            overview=interact('overview_candidate',page='')
            picker=next(n for n in overview if n.get('key')=='ra_overview_model')
            candidate=next(v for v in picker['props']['options'] if v.startswith('Croston'))
            interact('change_candidate',widget_state={'ra_overview_model':candidate})
            interact('store_filter',widget_state={'ge_store':0})
            interact('reset',trigger={'key':'pro_reset'})
            interact('forecast_controls',page='forecast')
            interact('history_lookback',widget_state={'pro_lookback':52})
            interact('comparison',page='compare')
            full=interact('full_results_tab',widget_state={'pro_compare_tabs':'Toàn bộ 16 cấu hình'})
            assert any(n.get('type')=='dataframe' and n.get('data',{}).get('row_count')==16 for n in full)
            interact('history',page='analysis')
            empty=interact('empty_history',widget_state={'ge_dates':['2024-04-15','2024-06-03']})
            assert any(n.get('type')=='info' for n in empty)
            interact('reset_after_empty',trigger={'key':'pro_reset'})
            (out/'summary.json').write_text(json.dumps({'status':'passed','checks':checks,'http_csv_status':response.status,'csv_bytes':len(payload)},indent=2),encoding='utf-8')
            print('HTTP checks passed:',len(checks))
        finally:
            subprocess.run(['taskkill','/PID',str(proc.pid),'/T','/F'],capture_output=True);proc.wait(timeout=20)


if __name__=='__main__':main()
