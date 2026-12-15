import asyncio
import inspect
import logging
import os
import shutil
import tempfile
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageColor
from pyppeteer.launcher import launch

logger = logging.getLogger('visualdiff.core')


class VisualDiff:
    def __init__(self) -> None:
        super().__init__()
        self.browser = None
        if 'CI' in os.environ:
            # when in Travis CI, go in no-sandbox mode
            #  see https://github.com/miyakogi/pyppeteer/issues/60
            logger.warning("Continuous integration mode, using no-sandbox")
            self.browser_kwargs = {'args': ['--no-sandbox']}
        else:
            self.browser_kwargs = {}
        executable = os.environ.get('VISUALDIFF_CHROME_EXECUTABLE')
        if executable:
            self.browser_kwargs['executablePath'] = executable

    async def get_browser(self):
        if self.browser is None:
            self.browser = await launch(**self.browser_kwargs)

    async def get_screenshot(self, url: str,
                             request_handler_func=None,
                             sleep_delay=0,
                             width=None, height=None,
                             emulate=None,
                             **kwargs) -> Path:
        await self.get_browser()
        page = await self.browser.newPage()

        temp_path = None
        try:
            if request_handler_func:
                await page.setRequestInterception(True)

                def handle_request(request):
                    result = request_handler_func(request)
                    if inspect.isawaitable(result):
                        asyncio.ensure_future(result)

                page.on('request', handle_request)

            if width is not None or height is not None:
                viewport = dict(page.viewport)
                if width is not None:
                    viewport['width'] = width
                if height is not None:
                    viewport['height'] = height
                await page.setViewport(viewport)
            if emulate:
                await page.emulate(emulate)
            await page.goto(url, kwargs)
            await page.addStyleTag(dict(content='*{transition: none !important}'))
            await asyncio.sleep(sleep_delay)

            with tempfile.NamedTemporaryFile(prefix='visualdiff_',
                                             suffix='.png', delete=False) as temp:
                temp_path = Path(temp.name)
            await page.screenshot({'path': str(temp_path), 'type': 'png'})
            logger.debug("saved in %s", temp_path)
            return temp_path
        except BaseException:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)
            raise
        finally:
            await page.close()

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
        if self.browser is not None:
            await self.browser.close()
            self.browser = None

    async def set_cookies(self, cookies):
        await self.get_browser()
        page = await self.browser.newPage()
        try:
            for cookie in cookies:
                if cookie.get('value'):
                    await page.setCookie(cookie)
                else:
                    await page.deleteCookie(cookie)
        finally:
            await page.close()
