"""Drive a real localhost Streamlit agent session; no browser or business writes."""
from pathlib import Path
import json
import re
from io import BytesIO
import csv
import hashlib
import zipfile
from urllib.parse import urljoin
import time
import urllib.request
import urllib.error
import sys
import argparse
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.config import ROOT


def nodes(node: dict):
    yield node
    for child in node.get('children',[]):yield from nodes(child)


def main() -> None:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-url',default='http://127.0.0.1:8765')
    parser.add_argument('--output-dir',type=Path,default=ROOT/'reports/dashboard')
    args=parser.parse_args()
    base=args.base_url.rstrip('/')
    from urllib.parse import urlparse
    address=urlparse(base)
    if address.scheme!='http' or address.hostname not in {'127.0.0.1','localhost'}:raise ValueError('Smoke tool only targets local test servers')
    folder=args.output_dir;folder.mkdir(exist_ok=True,parents=True)
    api=json.load(urllib.request.urlopen(base+'/_stcore/agent/openapi.json'))
    assert api['info']['x-streamlit-agent-api']=='available'
    (folder/'agent_openapi.json').write_text(json.dumps(api,indent=2),encoding='utf-8')
    records=[];downloads_verified=[];session=None;expected_globals={}
    def download(flat: list, key: str) -> bytes:
        node=next(n for n in flat if n.get('key')==key)
        url=urljoin(base+'/_stcore/agent/interact',node['props']['url'])
        response=urllib.request.urlopen(url,timeout=30);payload=response.read()
        assert payload
        downloads_verified.append({'key':key,'filename':node['props']['file_name'],'bytes':len(payload),
            'sha256':hashlib.sha256(payload).hexdigest(),'http_status':response.status})
        return payload
    def interact(label: str, **params):
        nonlocal session
        payload={**({'session_id':session} if session else {}),**params}
        started=time.perf_counter()
        request=urllib.request.Request(base+'/_stcore/agent/interact',data=json.dumps(payload,ensure_ascii=False).encode(),headers={'Content-Type':'application/json'})
        try:
            response=json.load(urllib.request.urlopen(request,timeout=120))
        except urllib.error.HTTPError as error:
            raise RuntimeError(error.read().decode()) from error
        session=response.get('session_id',session)
        for _ in range(5):
            if response.get('status')=='ready':break
            request=urllib.request.Request(base+'/_stcore/agent/interact',data=json.dumps({'session_id':session}).encode(),headers={'Content-Type':'application/json'})
            response=json.load(urllib.request.urlopen(request,timeout=120))
        flat=list(nodes(response.get('tree',{})))
        errors=[n for n in flat if n.get('type') in {'exception','error'}]
        assert response.get('status')=='ready' and not errors,(label,response.get('status'),errors)
        assert len([n for n in flat if n.get('type')=='title'])==1,label
        keys={a['key'] for a in response.get('actions',[])}
        assert {'scope_run','scope_store','scope_product','scope_dates'}<=keys,(label,keys)
        expected_globals.update({k:v for k,v in params.get('widget_state',{}).items() if k.startswith('scope_')})
        actual_values={n.get('key'):n.get('value') for n in flat}
        for k,v in expected_globals.items():assert actual_values[k]==v,(label,k,actual_values[k],v)
        log=(folder/'server_stderr.log').read_text(encoding='utf-8',errors='replace')
        traces=re.findall(r'Traceback \(most recent call last\):.*?(?=\n\d{4}-\d\d-\d\d |\Z)',log,re.S)
        unclassified=[t for t in traces if not ('proactor_events.py' in t and 'WinError 10054' in t)]
        assert not unclassified and 'Uncaught app exception' not in log and 'Dashboard operation failed' not in log,log[-3000:]
        records.append({'check':label,'status':'ready','seconds':time.perf_counter()-started,'actions':sorted(keys),
                        'known_windows_transport_disconnects_in_log':len(traces)-len(unclassified)})
        print(label,'ready',flush=True)
        return response,flat
    initial,_=interact('initial')
    for page in initial['pages']:
        interact('page:'+page['url_path'],page=page['url_path'])
    interact('store filter',widget_state={'scope_store':'Cửa hàng 61'})
    interact('product filter',widget_state={'scope_product':'Sản phẩm 124'})
    interact('forecast filtered',page='forecast')
    response,flat=interact('orders filtered',page='orders')
    order_bytes=download(flat,'orders_download')
    reader=csv.DictReader(order_bytes.decode('utf-8').splitlines());order_rows=list(reader)
    assert reader.fieldnames==['Store','Product','Orders'] and len(order_rows)==599
    interact('whatif form',page='whatif')
    response,flat=interact('whatif actual simulation',widget_state={'whatif_holding':.4,'whatif_lead':'3',
        'whatif_policy':'Tồn kho an toàn','whatif_safety':.5},trigger={'key':'run_whatif'})
    assert any(n.get('type')=='success' for n in flat)
    with zipfile.ZipFile(BytesIO(download(flat,'whatif_download'))) as archive:
        assert json.loads(archive.read('provenance.json'))['scope']=='historical_what_if_not_official'
    interact('policies filtered',page='policies')
    interact('finite grid actual simulation',trigger={'key':'policy_grid'})
    interact('quality filtered',page='quality')
    response,flat=interact('checksum actual scan',trigger={'key':'validate_sources'})
    assert any(n.get('type')=='success' for n in flat)
    response,flat=interact('export filtered',page='export')
    downloads=[n for n in flat if n.get('type')=='download_button']
    assert len(downloads)>=2
    with zipfile.ZipFile(BytesIO(download(flat,'export_report'))) as archive:
        provenance=json.loads(archive.read('provenance.json'))
        assert all(provenance.get(k) for k in ['run_id','model_id','policy_id','source_manifest_sha256'])
    assert json.loads(download(flat,'export_manifest'))['filter']['store']==61
    assert 'Hướng dẫn sử dụng' in download(flat,'manual_download').decode('utf-8')
    run_node=next(n for n in flat if n.get('key')=='scope_run')
    croston=next(v for v in run_node['props']['options'] if v.startswith('EXP03 ·'))
    interact('model selection persists',widget_state={'scope_run':croston})
    interact('date filter set',widget_state={'scope_dates':['2024-04-29','2024-05-06']})
    interact('inventory after date and model filters',page='inventory')
    response,flat=interact('export after date and model filters',page='export')
    provenance=json.loads(download(flat,'export_manifest'))
    assert provenance['run_id'].endswith('/EXP03') and provenance['filter']['start']=='2024-04-29'
    result={'status':'passed','base_url':base,'checks':records,'page_count':len(initial['pages']),
            'checks_count':len(records),'downloads_verified':downloads_verified,'browser_visual_verified':False,
            'note':'Real runtime/agent checks; browser evidence is separate. No DB/model/result writes.'}
    (folder/'agent_smoke.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    (folder/'agent_export_snapshot.json').write_text(json.dumps(response,ensure_ascii=False,indent=2),encoding='utf-8')


if __name__=='__main__':main()
