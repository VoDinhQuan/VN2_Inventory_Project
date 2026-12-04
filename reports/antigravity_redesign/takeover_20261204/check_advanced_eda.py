"""Live Playwright coverage of the retained historical EDA and checksum panels."""
from pathlib import Path
import json
import subprocess
import sys
import time
import urllib.request

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT))
from scripts.verify_graduation_edition import port
from playwright.sync_api import sync_playwright


def main() -> None:
    out=Path(__file__).resolve().parent/'advanced_eda'
    out.mkdir(exist_ok=False)
    p=port();base=f'http://127.0.0.1:{p}'
    with (out/'server.log').open('w',encoding='utf-8') as log:
        server=subprocess.Popen([sys.executable,'-m','streamlit','run','dashboard/graduation_app.py',
            f'--server.port={p}','--server.address=127.0.0.1','--server.headless=true'],cwd=ROOT,
            stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            for _ in range(100):
                try:
                    if urllib.request.urlopen(base+'/_stcore/health',timeout=1).read()==b'ok':break
                except OSError:pass
                time.sleep(.2)
            with sync_playwright() as playwright:
                browser=playwright.chromium.launch(channel='chrome',headless=True,args=['--disable-gpu'])
                page=browser.new_page(viewport={'width':1440,'height':900})
                errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
                page.goto(base)
                page.locator('.st-key-graduation_complete').wait_for(timeout=90000)
                page.locator('[data-testid="stSidebarNav"]').get_by_role('link',name='Phân tích dữ liệu',exact=True).click()
                page.get_by_role('heading',name='Phân tích dữ liệu',exact=True).wait_for()
                page.locator('.st-key-ra_distribution summary').click()
                page.locator('.st-key-pro_chart_ra_histogram .js-plotly-plot').wait_for(timeout=90000)
                page.locator('.st-key-pro_chart_ra_histogram').scroll_into_view_if_needed()
                page.screenshot(path=str(out/'distribution.png'))
                page.locator('.st-key-ge_details summary').click()
                page.locator('.st-key-ge_checksums').get_by_role('button').wait_for(timeout=90000)
                page.locator('.st-key-ge_checksums').get_by_role('button').click()
                page.wait_for_function("document.querySelectorAll('.st-key-ge_details [data-testid=stDataFrame]').length>=2",timeout=90000)
                page.wait_for_function("document.querySelector('.stApp')?.getAttribute('data-test-script-state')==='notRunning'",timeout=90000)
                assert not page.locator('[data-testid="stException"],[data-testid="stError"]').count()
                assert not errors
                page.locator('.st-key-ge_details').scroll_into_view_if_needed()
                page.screenshot(path=str(out/'groups_and_checksums.png'))
                (out/'checks.json').write_text(json.dumps({'status':'passed','checks':['historical distribution rendered','segmentation table rendered','checksum button rendered actual second table'],'js_errors':errors},indent=2),encoding='utf-8')
                browser.close()
        finally:
            subprocess.run(['taskkill','/PID',str(server.pid),'/T','/F'],capture_output=True)
            server.wait(timeout=20)


if __name__=='__main__':main()
