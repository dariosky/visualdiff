import asyncio
from pathlib import Path
from typing import Union

from typing_extensions import deprecated

from visualdiff.core import VisualDiff
from visualdiff.paths import absolute_master_path
from visualdiff.version import __version__


class DiffHelper():
    def __init__(self) -> None:
        super().__init__()
        self.vd = VisualDiff()

    def __call__(self, url: str, master_path: Union[str, Path] = None,
                 request_handler_func=None,
                 cookies=None,
                 master_should_exist=False,
                 save_differences=False,
                 width=None, height=None,
                 emulate: dict = None,
                 sleep_delay=0,
                 ):
        """
        A wrapper to easily automate diff-tests

        :param url: the url to retrieve to get a screenshot
        :param master_path: the url (if not absolute, it's relative to the caller file)
        :keyword width: the screenshot width
        :keyword height: the screenshot height
        :keyword master_should_exist: bool
        :return: None if there are no diff, otherwise a tuple with the area changed

        :type master_should_exist:bool
        """
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        if loop.is_running():
            raise RuntimeError('Use await VisualDiff.compare() inside an async function')
        master_path = absolute_master_path(url, master_path, callers_ago=2)
        diff = loop.run_until_complete(
            self.vd.compare(url,
                            master_path=master_path,
                            request_handler_func=request_handler_func,
                            cookies=cookies,
                            master_should_exist=master_should_exist,
                            save_differences=save_differences,
                            width=width, height=height,
                            emulate=emulate,
                            sleep_delay=sleep_delay,
                            )
        )
        return diff

    def close(self):
        """Close the browser from synchronous code on its owning event loop."""
        if self.vd.browser is not None:
            asyncio.get_event_loop().run_until_complete(self.vd.close())


compare = DiffHelper()
close = compare.close


class _LegacyVD:
    """Preserve the callable object and its existing browser attributes."""

    @property
    def vd(self):
        return compare.vd

    @vd.setter
    def vd(self, value):
        compare.vd = value

    def close(self):
        return compare.close()

    @deprecated("visualdiff.vd() is deprecated since 1.0.0; use visualdiff.compare() instead.")
    def __call__(self, url, master_path=None, *args, **kwargs):
        # Account for the deprecation wrapper when resolving the caller's path.
        master_path = absolute_master_path(url, master_path, callers_ago=3)
        return compare(url, master_path, *args, **kwargs)


vd = _LegacyVD()


@deprecated("visualdiff.difference() is deprecated since 1.0.0; use visualdiff.compare() instead.")
def difference(url, master_path=None, *args, **kwargs):
    master_path = absolute_master_path(url, master_path, callers_ago=3)
    return compare(url, master_path, *args, **kwargs)
