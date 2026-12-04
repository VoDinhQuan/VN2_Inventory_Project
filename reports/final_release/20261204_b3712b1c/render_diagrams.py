"""Parse/render editable diagrams locally with the installed Mermaid and Chrome."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import threading

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
DIAGRAMS = ROOT / 'reports/thesis_release/20261204/diagrams'
STATIC = ROOT / '.venv/Lib/site-packages/streamlit/static/static'


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(b'<html><body style="background:white;margin:24px;font-family:Arial"></body></html>')
        else:
            super().do_GET()

    def log_message(self, fmt: str, *args: object) -> None:
        pass


def main() -> None:
    module = next((STATIC / 'js').glob('mermaid.core.*.js')).name
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Handler, directory=str(STATIC)))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    records = []
    errors = []
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(channel='chrome', headless=True, args=['--disable-gpu'])
            page = browser.new_page(viewport={'width': 1800, 'height': 1200})
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.goto(f'http://127.0.0.1:{server.server_port}/')
            page.evaluate('async name => {window.m=(await import("/js/"+name)).default;'
                          'm.initialize({startOnLoad:false,securityLevel:"strict",theme:"neutral"});}', module)
            for index, path in enumerate(sorted(DIAGRAMS.glob('*.mmd'))):
                result = page.evaluate('''async ({source,id}) => {
                    const parsed=await m.parse(source);
                    const result=await m.render(id,source);
                    document.body.innerHTML=result.svg;
                    return {diagramType:parsed.diagramType,svg:result.svg};
                }''', {'source': path.read_text('utf-8'), 'id': 'diagram' + str(index)})
                with path.with_suffix('.svg').open('x', encoding='utf-8') as handle:
                    handle.write(result['svg'])
                page.locator('svg').first.screenshot(path=str(path.with_suffix('.png')))
                records.append({'file': path.relative_to(ROOT).as_posix(),
                                'diagram_type': result['diagramType'], 'status': 'parsed_and_rendered'})
            browser.close()
        if errors:
            raise ValueError(errors)
        with (OUT / 'diagram_checks.json').open('x', encoding='utf-8') as handle:
            json.dump({'diagrams': records, 'browser_errors': errors}, handle, indent=2)
        print('Mermaid parsed and rendered:', len(records))
    finally:
        server.shutdown()
        server.server_close()


if __name__ == '__main__':
    main()
