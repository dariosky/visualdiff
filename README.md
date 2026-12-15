Visual diff tests for Python
===

### Automate chrome browser render diffs for website testing

Featuring Playwright, headless Chromium and  Python image diffing

## Installation

```bash
pip install visualdiff
python -m playwright install chromium
```

## Usage

Create your tests calling `visualdiff.vd(url)`, this
will drive a headless Chrome session rendering the desired URL
and comparing the resulting image with an expected one.

The expectation are stored by default in a `visualdiff_masters` subfolder of the
current calling test script.

There are several additional options you can use, we'll see them in the
examples

## Examples

```python
import visualdiff as vd

assert not vd.vd('https://example.com')
```

## Development

Python 3.11 or newer is required for the development branch.

```bash
python -m pip install -e . -r requirements_dev.txt
python -m playwright install chromium
python -m pytest
python -m build
python -m twine check dist/*
```

Set `VISUALDIFF_CHROME_EXECUTABLE` to an installed Chrome executable to use
a locally maintained browser instead of Playwright's managed Chromium.
Call `vd.vd.close()` when finished with a synchronous browser session.
For asynchronous code use `VisualDiff.compare()` and await `VisualDiff.close()`.

## Credits:

* It is a long time that I wanted a tool like this one,
but thanks to [this article from Monica Dinculescu](https://meowni.ca/posts/2017-puppeteer-tests/)
for finally convincing me.
* Thanks to Mijakogi for [the outstanding work on Pyppeteer](https://github.com/miyakogi/pyppeteer/)
