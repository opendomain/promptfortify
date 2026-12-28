"""Browser check of the homepage, licenses, privacy and 404 pages. SITE_LIVE=1 tests the deployed site instead of the local files."""
import mimetypes, sys
from os import environ
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'compressor/tests'))
from smoke import launch
SITE = 'https://promptfortify.com'

def local(route):
    """Serve local files under the real address, so links and icons resolve as they do once published."""
    name = route.request.url.split('#')[0].split('?')[0][len(SITE):].lstrip('/')
    file = ROOT / name / 'index.html' if not name or name.endswith('/') else ROOT / name
    found = file.is_file(); file = file if found else ROOT / '404.html'
    route.fulfill(status=200 if found else 404, body=file.read_bytes(), content_type=mimetypes.guess_type(file.name)[0] or 'text/plain')

with sync_playwright() as p:
    browser = launch(p)
    for width in (1280, 375):
        context = browser.new_context(viewport={'width': width, 'height': 800}, service_workers='block'); errors = []
        if not environ.get('SITE_LIVE'): context.route(SITE + '/**', local)
        page = context.new_page(); page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('response', lambda r: errors.append(f'{r.status} {r.url}') if r.status >= 400 and 'no-such-page' not in r.url else None)
        fits = lambda: page.evaluate('document.documentElement.scrollWidth') <= width
        page.goto(SITE + '/'); assert page.locator('.choice-card').count() == 2 and page.locator('#scanner, textarea').count() == 0; assert fits(), 'homepage is wider than the screen'
        for name in ('Compressor', 'AI skill', 'How it works'): expect(page.locator('nav').get_by_role('link', name=name)).to_be_visible()
        assert page.locator('[data-copy]').count() == 4
        for button in page.locator('[data-copy]').all(): assert 'promptfortify-skill.zip' in page.locator('#' + button.get_attribute('data-copy')).inner_text()
        starts = [t.inner_text() for t in page.locator('.start code').all()]; assert starts == ['FORTIFY this prompt', '@promptfortify', '/promptfortify', '$promptfortify'], starts
        button = page.locator('[data-copy]').first; button.click(); expect(button).not_to_have_text('Copy')
        page.locator('footer').get_by_role('link', name='Licenses').click(); page.wait_for_url(SITE + '/licenses/')
        assert page.locator('tbody tr').count() == 9 and page.locator('.license pre').count() == 10; assert fits(), 'licenses page is wider than the screen'
        for link in page.locator('td a[href^="#"]').all(): assert page.locator(f'[id="{link.get_attribute("href")[1:]}"]').count() == 1
        page.locator('footer').get_by_role('link', name='Privacy').click(); page.wait_for_url(SITE + '/privacy/'); expect(page.locator('h1')).to_have_text('Privacy'); assert fits(), 'privacy page is wider than the screen'
        assert page.goto(SITE + '/no-such-page').status == 404; expect(page.locator('h1')).to_have_text('Page not found'); assert fits()
        page.get_by_role('link', name='Open the compressor').click(); page.wait_for_url(SITE + '/p/'); expect(page.locator('#prompt')).to_be_visible(); assert fits(), 'compressor is wider than the screen'
        assert not errors, errors; context.close(); print('PASS', width)
    browser.close()
