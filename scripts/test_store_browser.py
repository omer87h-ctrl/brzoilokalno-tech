"""Real catalog interactions plus an explicitly synthetic 15K capacity check."""
import functools, http.server, json, os, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
out = root / 'test-evidence/store'; out.mkdir(parents=True, exist_ok=True)
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args): pass
server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(root / '_site')))
threading.Thread(target=server.serve_forever, daemon=True).start()
try:
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ.get('TEZ_CHROME', '/usr/bin/chromium'), args=['--no-sandbox'])
        page = browser.new_page(viewport={'width': 390, 'height': 844}); errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        base = f'http://127.0.0.1:{server.server_port}'
        page.goto(base + '/free-store.html', wait_until='networkidle')
        count = page.evaluate('BL_TECH_SOFTWARE_CATALOG.length')
        assert page.locator('#software-catalog article').count() == min(count, 36)
        page.locator('#software-search').fill('Blender')
        page.wait_for_function("()=>document.querySelectorAll('#software-catalog article').length===1")
        assert page.locator('#software-catalog h3').inner_text() == 'Blender'
        assert page.locator('#software-catalog a').get_attribute('href') == 'https://www.blender.org/download/'
        page.reload(wait_until='networkidle')
        assert page.locator('#software-search').input_value() == 'Blender'
        page.locator('#software-search').fill('nema takvog programa')
        page.locator('.store-catalog-empty').wait_for()
        assert page.locator('#software-catalog article').count() == 0
        # Synthetic metadata never enters the source, build or published catalog.
        page.add_init_script("""addEventListener('DOMContentLoaded',()=>{}, {once:true});
        Object.defineProperty(window,'BL_TECH_SOFTWARE_CATALOG', {configurable:true,
          get:()=>Array.from({length:15001},(_,i)=>({id:'capacity-'+i,name:'Capacity '+i,
            category:'Synthetic capacity fixture',description:'Not a published program',
            platform:'Web',license:'Synthetic test only',url:'https://example.org/app/'+i})),set:()=>{}});""")
        page.goto(base + '/free-store.html', wait_until='networkidle')
        assert page.locator('#software-catalog article').count() == 36
        assert '15001' in page.locator('#software-count').inner_text()
        nav = page.get_by_role('navigation', name='Stranice kataloga programa', exact=True)
        nav.get_by_role('button', name='Sljedeća', exact=True).click()
        assert page.locator('#software-catalog h3').first.inner_text() == 'Capacity 36'
        page.locator('#software-search').fill('Capacity 15000')
        page.wait_for_function("()=>document.querySelectorAll('#software-catalog article').length===1")
        assert page.locator('#software-catalog h3').inner_text() == 'Capacity 15000'
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
        assert errors == [], errors
        report = {'format': 'bl-tech.store-browser/1', 'passed': True, 'realRecordCount': count,
                  'syntheticCapacityRecords': 15001, 'syntheticRecordsPublished': False,
                  'maxRenderedCards': 36, 'checks': ['real search and official publisher link',
                  'query survives reload', 'honest empty state', '15K synthetic pagination and mobile search'],
                  'published': False, 'errors': errors}
        (out / 'report.json').write_text(json.dumps(report, indent=2) + '\n'); print(json.dumps(report))
        browser.close()
finally:
    server.shutdown(); server.server_close()
