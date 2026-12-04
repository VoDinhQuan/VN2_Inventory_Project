"""Playwright checks of the existing VN2 shell, downloads and native controls.

Uses an isolated Chrome profile and an owned local Streamlit process. All
evidence is written to a new output directory; research assets remain read-only.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
import sys
import time
import urllib.request

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from scripts.verify_graduation_edition import port

PAGES = {'overview': 'Tổng quan hệ thống', 'analysis': 'Phân tích dữ liệu',
         'forecast': 'Dự báo nhu cầu', 'compare': 'So sánh mô hình',
         'inventory': 'Quản lý tồn kho', 'orders': 'Đề xuất đặt hàng'}


def main() -> None:
    from playwright.sync_api import sync_playwright

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--widths', type=int, nargs='+', default=[1280, 1440, 1920])
    parser.add_argument('--interactions', action='store_true')
    parser.add_argument('--prototype', action='store_true')
    parser.add_argument('--skip-captures', action='store_true', help='Iterate interaction checks without repeating the viewport matrix')
    args = parser.parse_args()
    out = args.output
    out.mkdir(parents=True, exist_ok=False)
    base = f'http://127.0.0.1:{port()}'
    records: list = []
    events: list = []
    actions: list = []
    graph_checks: list = []
    started = time.perf_counter()
    with (out/'server.log').open('w', encoding='utf-8') as log:
        server = subprocess.Popen(
            [sys.executable, '-m', 'streamlit', 'run', 'dashboard/graduation_app.py',
             '--server.address=127.0.0.1', f'--server.port={base.rsplit(":",1)[1]}',
             '--server.headless=true', '--server.enableAgentApi=true'],
            cwd=ROOT, stdout=log, stderr=log, creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            for _ in range(100):
                try:
                    if urllib.request.urlopen(base+'/_stcore/health', timeout=1).read() == b'ok':
                        break
                except OSError:
                    pass
                time.sleep(.2)
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(channel='chrome', headless=True, args=['--disable-gpu'])
                context = browser.new_context(viewport={'width': 1440, 'height': 900}, accept_downloads=True)
                context.tracing.start(screenshots=True, snapshots=True)
                page = context.new_page()
                page.on('pageerror', lambda error: events.append(str(error)))
                page.set_default_timeout(30000)

                def ready(name: str) -> None:
                    page.wait_for_function("""title => document.querySelector('h1')?.innerText===title
                        && !!document.querySelector('.st-key-graduation_complete')
                        && document.querySelectorAll('[data-stale="true"]').length===0
                        && document.querySelector('.stApp')?.getAttribute('data-test-script-state')==='notRunning'""", arg=PAGES[name], timeout=90000)
                    assert page.locator('[data-testid="stException"], [data-testid="stError"]').count() == 0
                    assert page.get_by_role('dialog').count() == 0

                def navigate(name: str) -> None:
                    title = 'Tổng quan' if name == 'overview' else PAGES[name]
                    page.locator('[data-testid="stSidebarNav"]').get_by_role('link', name=title, exact=True).click()
                    ready(name)

                page.goto(base)
                ready('overview')
                for width in ([] if args.skip_captures else args.widths):
                    height = {1280: 800, 1440: 900, 1920: 1080}[width]
                    page.set_viewport_size({'width': width, 'height': height})
                    for name in PAGES:
                        navigate(name)
                        page.locator('[data-testid="stMain"]').evaluate('(el)=>el.scrollTop=0')
                        page.locator('.st-key-pro_filter').wait_for(state='visible')
                        # Plotly renders asynchronously after Streamlit's script finishes.
                        expected = {'overview': 3, 'analysis': 3, 'forecast': 1, 'compare': 4, 'inventory': 4, 'orders': 0}[name]
                        page.wait_for_function('n => document.querySelectorAll(".js-plotly-plot").length>=n', arg=expected)
                        page.evaluate('() => new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
                        geometry = page.evaluate("""() => ({width:innerWidth,document_width:document.documentElement.scrollWidth,
                            topbar:document.querySelector('.st-key-ri_topbar').getBoundingClientRect().toJSON(),
                            filters:document.querySelector('.st-key-pro_filter').getBoundingClientRect().toJSON(),
                            sidebar:document.querySelector('[data-testid="stSidebar"]').getBoundingClientRect().toJSON(),
                            clipped_metrics:[...document.querySelectorAll('[data-testid="stMetricValue"]')]
                                .filter(e=>e.scrollWidth>e.clientWidth+2).map(e=>e.innerText),
                            plot_count:document.querySelectorAll('.js-plotly-plot').length})""")
                        assert geometry['document_width'] <= width+2, geometry
                        assert geometry['topbar']['height'] >= 59, geometry
                        assert not geometry['clipped_metrics'], geometry
                        plots=page.locator('.js-plotly-plot')
                        for i in range(plots.count()):
                            plot=plots.nth(i)
                            traces=plot.evaluate('(el)=>el.data?.length || 0')
                            assert traces > 0, (name,i,'empty chart')
                            graph_checks.append({'page':name,'width':width,'plot_index':i,'traces':traces})
                        top = f'{name}_{width}_top.png'
                        page.screenshot(path=str(out/top))
                        page.locator('[data-testid="stMain"]').evaluate('(el)=>el.scrollTop=550')
                        page.screenshot(path=str(out/f'{name}_{width}_mid.png'))
                        records.append({'page': name, 'viewport': [width,height], **geometry, 'screenshot': top})
                        print(name, width, 'clipped metrics:', geometry['clipped_metrics'], flush=True)
                if args.interactions:
                    try:
                        actions = exercise_controls(page, ready, navigate, out)
                    except Exception:
                        page.screenshot(path=str(out/'interaction_failure.png'))
                        (out/'interaction_failure.html').write_text(page.content(),encoding='utf-8')
                        context.tracing.stop(path=str(out/'interaction_failure_trace.zip'))
                        raise
                if args.prototype:
                    prototype = context.new_page()
                    prototype.goto((ROOT/'reference/ui/VN2_Intelligence_Preview (1).html').as_uri())
                    prototype.set_viewport_size({'width':1440,'height':900})
                    for name, title in PAGES.items():
                        label = 'Tổng quan' if name=='overview' else title
                        prototype.locator('nav').get_by_role('button', name=label, exact=False).click()
                        prototype.screenshot(path=str(out/f'prototype_{name}.png'))
                assert not events, events
                context.tracing.stop(path=str(out/'trace.zip'))
                browser.close()
            (out/'checks.json').write_text(json.dumps({'status':'passed','pages':records,'actions':actions,
                'graph_checks':graph_checks,'js_errors':events,'seconds':time.perf_counter()-started},ensure_ascii=False,indent=2),encoding='utf-8')
        except Exception as error:
            if 'page' in locals():
                try:
                    page.screenshot(path=str(out/'failure.png'))
                    (out/'failure.html').write_text(page.content(), encoding='utf-8')
                    context.tracing.stop(path=str(out/'failure_trace.zip'))
                except Exception:
                    pass
            (out/'failure.json').write_text(json.dumps({'error':repr(error),'pages':records,'actions':actions,
                'js_errors':events},ensure_ascii=False,indent=2),encoding='utf-8')
            raise
        finally:
            subprocess.run(['taskkill','/PID',str(server.pid),'/T','/F'],capture_output=True)
            server.wait(timeout=20)


def exercise_controls(page, ready, navigate, out: Path) -> list:
    """Exercise native Streamlit controls and persist actual browser downloads."""
    import pandas as pd
    from dashboard.services import data, graduation

    actions: list = []
    stamp = data.ready()
    download_dir = out/'downloads'
    download_dir.mkdir()

    def record(label: str) -> None:
        actions.append(label)
        (out/'actions.json').write_text(json.dumps(actions, ensure_ascii=False, indent=2), encoding='utf-8')

    def choose(key: str, name: str, *, label: str | None = None, index: int = 1) -> str:
        ready(name)
        page.locator('.st-key-'+key).evaluate("el=>el.scrollIntoView({block:'center'})")
        page.wait_for_timeout(300)
        page.locator('.st-key-'+key).get_by_role('button',name='Open',exact=True).click()
        page.wait_for_timeout(150)
        if not page.get_by_role('listbox').is_visible():
            page.locator('.st-key-'+key).get_by_role('combobox').press('ArrowDown')
        page.get_by_role('listbox').wait_for()
        options = page.get_by_role('option')
        item = page.get_by_role('option', name=label, exact=True) if label is not None else options.nth(index)
        value = item.inner_text()
        item.click()
        page.wait_for_timeout(300)
        ready(name)
        record(key+': '+value)
        return value

    def download(key: str, file: str) -> Path:
        with page.expect_download() as event:
            page.locator('.st-key-'+key).get_by_role('button').click()
        target = download_dir/file
        event.value.save_as(str(target))
        assert target.stat().st_size > 0
        page.wait_for_timeout(500)
        page.wait_for_function("""() => document.querySelector('.stApp')?.getAttribute('data-test-script-state')==='notRunning'
            && document.querySelectorAll('[data-stale="true"]').length===0""",timeout=90000)
        record('download: '+key)
        return target

    def reset(name: str) -> None:
        page.locator('.st-key-pro_reset').get_by_role('button').click()
        page.wait_for_timeout(300)
        ready(name)
        record('reset: '+name)

    navigate('overview')
    first_plot=page.locator('.st-key-ge_cost .js-plotly-plot').first
    # Plotly element key is emitted on the chart root; legend click changes
    # visibility only, never the source data or metrics.
    if first_plot.count()==0:
        first_plot=page.locator('.st-key-pro_chart_ge_cost .js-plotly-plot').first
    legend=first_plot.locator('.legend .traces').first
    legend.click(force=True)
    page.wait_for_function("(el)=>el.data[0].visible==='legendonly'",
                           arg=first_plot.element_handle(), timeout=10000)
    assert first_plot.evaluate('(el)=>el.data[0].visible')=='legendonly'
    legend.click(force=True)
    page.wait_for_function("(el)=>el.data[0].visible!=='legendonly'",
                           arg=first_plot.element_handle(), timeout=10000)
    assert first_plot.evaluate('(el)=>el.data[0].visible')!='legendonly'
    record('Plotly legend hides/restores cost trace')
    choose('ge_store','overview',label='0')
    pairs = data.pairs(stamp)
    expected = sorted(pairs.loc[pairs.store_id.eq(0)].product_id.astype(str).tolist())
    page.locator('.st-key-ge_product').get_by_role('combobox').click()
    labels = page.get_by_role('option').all_text_contents()
    assert sorted(v for v in labels if v!='Tất cả') == expected, labels
    page.keyboard.press('Escape')
    choose('ge_product','overview',label=expected[-1])
    navigate('analysis')
    assert page.locator('.st-key-ge_store').get_by_role('combobox').input_value() == '0'
    history_csv = pd.read_csv(download('pro_history_table_csv','history_filtered.csv'))
    assert history_csv.store_id.eq(0).all() and history_csv.product_id.astype(str).eq(expected[-1]).all()
    history_search = page.locator('.st-key-pro_history_table_search input')
    history_search.fill('no matching observation')
    history_search.press('Enter')
    page.get_by_text('Không tìm thấy dòng khớp', exact=False).wait_for()
    record('history empty search')
    history_search.fill(''); history_search.press('Enter')
    reset('analysis')
    product_box=page.locator('.st-key-ge_product').get_by_role('combobox')
    assert product_box.input_value()=='Tất cả' or (product_box.input_value()=='' and product_box.get_attribute('placeholder')=='Tất cả')
    assert str(len(pairs))+' cặp thực tế' in page.locator('.st-key-ri_notice').inner_text()
    # Streamlit 1.67 exposes editable React Aria date segments; its hidden
    # type=date inputs are accessibility mirrors, not text entry controls.
    for segment,value in [('year','2024'),('day','15')]:
        field=page.locator('.st-key-ge_dates').get_by_role('spinbutton',name=f'{segment}, Phạm vi thời gian start date',exact=True)
        field.fill(value);field.press('Tab')
        page.wait_for_timeout(300)
    page.get_by_role('heading',name='Phân tích dữ liệu',exact=True).click()
    page.get_by_text('Không có dữ liệu lịch sử trong thời gian này.', exact=False).wait_for()
    record('historical / official date isolation')
    reset('analysis')
    navigate('overview')
    choose('ra_overview_model','overview',index=2)
    choose('ri_overview_horizon','overview',index=1)
    choose('ri_overview_horizon','overview',index=2)
    choose('ri_overview_horizon','overview',index=0)
    page.locator('.st-key-ri_reference summary').click()
    ready('overview')
    coverage = pd.read_csv(download('ri_demand_table_csv','demand_coverage.csv'))
    assert coverage.n_pairs.eq(coverage.expected_pairs).all()
    download('ri_attention_csv','attention.csv')

    navigate('forecast')
    for index in range(len(graduation.REPRESENTATIVES)):
        choose('ge_forecast_model','forecast',index=index)
        page.locator('.st-key-ri_panel_forecast_table [data-testid="stDataFrame"]').wait_for()
    choose('ge_forecast_pair','forecast',index=1)
    choose('ge_forecast_origin','forecast',index=1)
    choose('pro_lookback','forecast',index=2)
    forecast = pd.read_csv(download('pro_forecast_table_csv','forecast.csv'))
    assert set(forecast.horizon)=={1,2,3} and forecast.prediction.ge(0).all()

    navigate('compare')
    for index in range(4):
        choose('pro_compare_sort','compare',index=index)
    download('pro_reps_csv','representatives.csv')
    page.get_by_role('tab',name='Toàn bộ 16 cấu hình',exact=True).click()
    page.wait_for_timeout(300);ready('compare')
    all_models=pd.read_csv(download('pro_all_models_csv','all_models.csv'))
    assert set(all_models.experiment_id)==set(data.catalog(stamp).experiment_id)
    page.get_by_text('Toàn bộ cấu hình đã thực nghiệm',exact=True).click()
    download('ge_comparison_csv','comparison.csv')
    page.locator('.st-key-ra_runtime summary').click();ready('compare')
    download('ra_runtime_table_csv','runtime.csv')
    page.locator('.st-key-ge_explain summary').click();ready('compare')
    choose('ge_explain_model','compare',index=4)

    navigate('inventory')
    choose('ge_inventory_model','inventory',index=3)
    choose('ge_inventory_week','inventory',index=0)
    inventory=pd.read_csv(download('pro_inventory_table_csv','inventory.csv'))
    assert inventory.end_inventory.ge(0).all()
    query=page.locator('.st-key-pro_inventory_table_search input')
    query.fill('not an inventory SKU');query.press('Enter')
    page.get_by_text('Không tìm thấy dòng khớp',exact=False).wait_for()
    record('inventory empty search')
    query.fill('');query.press('Enter')
    page.locator('.st-key-ra_policy_comparison summary').click();ready('inventory')
    page.locator('.st-key-ra_policy_cost').wait_for()

    navigate('orders')
    original=download('ge_orders_csv','orders_original.csv')
    choose('ge_order_week','orders',index=1)
    choose('ge_order_week','orders',index=0)
    page.locator('.st-key-ge_only_positive label').click()
    assert page.locator('.st-key-ge_only_positive').get_by_role('checkbox').is_checked()
    page.wait_for_timeout(300);ready('orders')
    search=page.locator('.st-key-ge_search input')
    search.fill('missing SKU');search.press('Enter')
    page.get_by_text('Không tìm thấy cặp',exact=False).wait_for()
    empty_export=download('ge_orders_csv','orders_empty_view.csv')
    assert empty_export.read_bytes()==original.read_bytes()
    search.fill('');search.press('Enter')
    page.locator('.st-key-ge_only_positive label').click()
    assert not page.locator('.st-key-ge_only_positive').get_by_role('checkbox').is_checked()
    page.wait_for_timeout(300);ready('orders')
    canvas=page.locator('.st-key-ge_order_table canvas').first
    canvas.scroll_into_view_if_needed()
    bounds=canvas.bounding_box()
    assert bounds is not None
    # Glide's transparent scroller intentionally receives the pointer above
    # the painted canvas. Send a real viewport mouse event to that row.
    page.mouse.click(bounds['x']+18,bounds['y']+84)
    page.locator('.st-key-pro_decision_ge').get_by_role('heading').filter(has_text='182').wait_for()
    record('real dataframe row selection -> product 182')
    page.locator('.st-key-pro_decision_ge').scroll_into_view_if_needed()
    page.screenshot(path=str(out/'order_selected.png'))
    page.locator('.st-key-ge_policies summary').click();ready('orders')
    choose('ge_other_policy','orders',index=0)
    download('ge_other_orders_csv','advanced_orders.csv')
    page.locator('.st-key-ge_whatif summary').click();ready('orders')
    page.locator('.st-key-run_whatif').wait_for()
    record('historical what-if form available')
    page.locator('.st-key-ri_header').get_by_role('button',name='Hướng dẫn',exact=True).click()
    assert page.get_by_text('Số liệu hiển thị hoàn toàn',exact=False).is_visible()
    page.keyboard.press('Escape')
    record('page help')
    return actions


if __name__ == '__main__':
    main()
