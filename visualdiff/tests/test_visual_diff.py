from PIL import Image
import pytest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

from visualdiff import compare, close
from visualdiff.core import VisualDiff


@pytest.fixture(autouse=True)
def close_browser():
    yield
    close()


def page(color):
    return 'data:text/html,<html><body style="background:' + color + '"></body></html>'


def test_baseline_and_difference(tmp_path):
    master = tmp_path / 'master.png'
    assert compare(page('red'), master) is None
    assert master.is_file()
    assert compare(page('red'), master, master_should_exist=True) is None
    assert compare(page('blue'), master, save_differences=True)
    assert (tmp_path / 'master.diff.png').is_file()


def test_viewport(tmp_path):
    master = tmp_path / 'master.png'
    compare(page('red'), master, width=320, height=240)
    with Image.open(master) as image:
        assert image.size == (320, 240)
    assert compare(page('red'), master, width=640, height=480)


def test_missing_baseline(tmp_path):
    with pytest.raises(Exception, match='Missing master file'):
        compare(page('red'), tmp_path / 'missing.png', master_should_exist=True)


def test_pixel_comparison(tmp_path):
    a, b = tmp_path / 'a.png', tmp_path / 'b.png'
    Image.new('RGB', (10, 10), 'red').save(a)
    Image.new('RGB', (10, 10), 'red').save(b)
    assert VisualDiff.image_compare(a, b) is None
    with Image.open(b) as image:
        image.putpixel((3, 4), (0, 0, 0))
        image.save(b)
    assert VisualDiff.image_compare(a, b) == (3, 4, 4, 5)
    Image.new('RGB', (20, 10), 'red').save(b)
    assert VisualDiff.image_compare(a, b) == (0, 0, 20, 10)


@pytest.fixture
def local_site():
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.server.cookies.append(self.headers.get('Cookie', ''))
            self.send_response(200)
            self.send_header('Content-Type', 'text/html')
            self.end_headers()
            self.wfile.write(b'<html><body>Local test</body></html>')

    with ThreadingHTTPServer(('127.0.0.1', 0), Handler) as server:
        server.cookies = []
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield 'http://127.0.0.1:%s/' % server.server_port, server.cookies
        finally:
            server.shutdown()
            thread.join()


def test_interceptor_and_cookies(tmp_path, local_site):
    url, received = local_site
    seen = []

    async def intercept(request):
        seen.append(request.url)
        await request.continue_()

    compare(url, tmp_path / 'master.png', request_handler_func=intercept,
       cookies=[dict(name='test_cookie', value='YES', url=url)])
    assert url in seen
    assert any('test_cookie=YES' in cookie for cookie in received)


def test_interceptor_can_abort_and_respond(tmp_path, local_site):
    url, received = local_site

    async def respond(request):
        await request.respond({'status': 200, 'contentType': 'text/html',
                               'body': '<html><body style="background:red"></body></html>'})

    master = tmp_path / 'master.png'
    compare(url, master, request_handler_func=respond)
    assert compare(page('red'), master) is None
    assert not received

    async def abort(request):
        await request.abort()

    from playwright.async_api import Error
    with pytest.raises(Error, match='ERR_FAILED'):
        compare(url, master, request_handler_func=abort)
