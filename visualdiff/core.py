import asyncio
import inspect
import logging
import os
import shutil
import tempfile
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageColor
from playwright.async_api import async_playwright

logger = logging.getLogger('visualdiff.core')


class InterceptedRequest:
    """Compatibility wrapper for the existing Pyppeteer-style callbacks."""

    def __init__(self, route):
        self._route = route
        self._request = route.request

    @property
    def url(self):
        return self._request.url

    @property
    def method(self):
        return self._request.method

    @property
    def headers(self):
        return self._request.headers

    @property
    def postData(self):
        return self._request.post_data

    @property
    def resourceType(self):
        return self._request.resource_type

    async def continue_(self, overrides=None):
        options = dict(overrides or {})
        if 'postData' in options:
            options['post_data'] = options.pop('postData')
        await self._route.continue_(**options)

    async def abort(self, errorCode='failed'):
        await self._route.abort(errorCode)

    async def respond(self, response):
        options = dict(response)
        if 'contentType' in options:
            options['content_type'] = options.pop('contentType')
        await self._route.fulfill(**options)


class VisualDiff:
    def __init__(self) -> None:
        super().__init__()
        self.browser = None
        self._playwright = None
        self._context = None
        self.browser_kwargs = {}
        executable = os.environ.get('VISUALDIFF_CHROME_EXECUTABLE')
        if executable:
            self.browser_kwargs['executable_path'] = executable

    async def get_browser(self):
        if self.browser is None:
            self._playwright = await async_playwright().start()
            try:
                self.browser = await self._playwright.chromium.launch(**self.browser_kwargs)
                self._context = await self.browser.new_context(viewport={'width': 800, 'height': 600})
            except BaseException:
                await self.close()
                raise

    async def get_screenshot(self, url: str,
                             request_handler_func=None,
                             sleep_delay=0,
                             width=None, height=None,
                             emulate=None,
                             **kwargs) -> Path:
        await self.get_browser()
        context = self._context
        if emulate:
            viewport = emulate.get('viewport', {})
            options = {
                'viewport': {'width': viewport.get('width', 800),
                             'height': viewport.get('height', 600)},
                'device_scale_factor': viewport.get('deviceScaleFactor', 1),
                'is_mobile': viewport.get('isMobile', False),
                'has_touch': viewport.get('hasTouch', False),
            }
            if emulate.get('userAgent'):
                options['user_agent'] = emulate['userAgent']
            context = await self.browser.new_context(**options)
            await context.add_cookies(await self._context.cookies())
        page = await context.new_page()

        temp_path = None
        try:
            if request_handler_func:
                async def handle_request(route):
                    result = request_handler_func(InterceptedRequest(route))
                    if inspect.isawaitable(result):
                        await result
                await page.route('**/*', handle_request)

            if width is not None or height is not None:
                viewport = dict(page.viewport_size)
                if width is not None:
                    viewport['width'] = width
                if height is not None:
                    viewport['height'] = height
                await page.set_viewport_size(viewport)
            if 'waitUntil' in kwargs:
                wait_until = kwargs.pop('waitUntil')
                kwargs['wait_until'] = {'networkidle0': 'networkidle',
                                        'networkidle2': 'networkidle'}.get(wait_until, wait_until)
            await page.goto(url, **kwargs)
            await page.add_style_tag(content='*{transition: none !important}')
            await asyncio.sleep(sleep_delay)

            with tempfile.NamedTemporaryFile(prefix='visualdiff_',
                                             suffix='.png', delete=False) as temp:
                temp_path = Path(temp.name)
            await page.screenshot(path=str(temp_path), type='png')
            logger.debug("saved in %s", temp_path)
            return temp_path
        except BaseException:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)
            raise
        finally:
            await page.close()
            if emulate:
                await context.close()

    @staticmethod
    def image_compare(a: Path, b: Path):
        with Image.open(a) as imga:
            with Image.open(b) as imgb:
                # remove the alpha layer
                imga, imgb = map(lambda img: img.convert('RGB'), [imga, imgb])
                if imga.size != imgb.size:
                    return (0, 0, max(imga.width, imgb.width),
                            max(imga.height, imgb.height))
                diff = ImageChops.difference(imga, imgb)
                box = diff.getbbox()
                return box

    async def compare(self, url, master_path: Path,
                      master_should_exist=False,
                      save_differences=False,
                      cookies=None,
                      **kwargs):
        if not master_path.is_absolute():
            raise Exception("Please provide an absolute master_path")

        if cookies:
            await self.set_cookies(cookies)
        screenshot = await self.get_screenshot(url, **kwargs)
        try:
            differences = None
            if master_path.exists():
                logger.debug(f"Comparing {master_path} with {screenshot}")
                differences = self.image_compare(master_path, screenshot)
                if differences is not None and save_differences:
                    self.save_diff(screenshot, differences, master_path)
                logger.info(f"Differences: {differences}")
            else:
                if master_should_exist:
                    raise Exception("Missing master file: %s" % master_path)
                logger.info("Master file missing, using the current status.")
                # ensure folder exists
                master_path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(screenshot, master_path)
        finally:
            os.unlink(str(screenshot))  # ensure that no temp files are left
        return differences

    @staticmethod
    def save_diff(screenshot, differences, master_path):
        name, ext = os.path.splitext(master_path)
        differences_path = name + ".diff" + ext
        with Image.open(screenshot) as diffimg:
            dr = ImageDraw.Draw(diffimg)
            dr.rectangle(differences, outline=ImageColor.getrgb('red'))
            diffimg.save(differences_path)

        logger.warning(
            "Copied screenshot with differences to %s" % differences_path
        )

    async def close(self):
        try:
            if self.browser is not None:
                await self.browser.close()
        finally:
            self.browser = None
            self._context = None
            if self._playwright is not None:
                await self._playwright.stop()
                self._playwright = None

    async def set_cookies(self, cookies):
        await self.get_browser()
        for cookie in cookies:
            if cookie.get('value'):
                await self._context.add_cookies([cookie])
            else:
                from urllib.parse import urlparse
                domain = cookie.get('domain') or urlparse(cookie.get('url', '')).hostname
                if not domain:
                    raise ValueError('Cookie deletion requires a domain or URL')
                await self._context.clear_cookies(name=cookie['name'], domain=domain,
                                                  path=cookie.get('path'))
