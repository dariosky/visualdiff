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

Create your tests calling `visualdiff.compare(url)`, this
will drive a headless Chrome session rendering the desired URL
and comparing the resulting image with an expected one.

The expectation are stored by default in a `visualdiff_masters` subfolder of the
current calling test script.

There are several additional options you can use, we'll see them in the
examples

## Examples

```python
import visualdiff

try:
    assert not visualdiff.compare('https://example.com')
finally:
    visualdiff.close()
```

## Upgrading from 0.3.x

Version 1.0.0 requires Python 3.11+ and uses Playwright instead of Pyppeteer.
Use `visualdiff.compare()` for synchronous comparisons. The legacy `vd()` and
`difference()` names remain callable for compatibility but emit a
`DeprecationWarning` since 1.0.0. The asynchronous `VisualDiff.compare()`
remains supported. No removal version has been scheduled.

Install Chromium using the command above. Review existing reference images
before regenerating them: the new browser can render pages differently.
Common interception methods (`continue_()`, `abort()`, `respond()`) are
supported, but Pyppeteer-specific objects, exceptions and undocumented
internals are not guaranteed compatible.

## Development

Python 3.11 or newer is required for the development branch.

```bash
python -m pip install -e . -r requirements_dev.txt
python -m playwright install chromium
python -m pytest
python -m build
python -m twine check --strict dist/*
```

Set `VISUALDIFF_CHROME_EXECUTABLE` to an installed Chrome executable to use
a locally maintained browser instead of Playwright's managed Chromium.
Call `visualdiff.close()` when finished with a synchronous browser session.
For asynchronous code use `VisualDiff.compare()` and await `VisualDiff.close()`.

## Changelog

See the [release history](https://github.com/dariosky/visualdiff/blob/master/HISTORY.rst).

## Credits:

* It is a long time that I wanted a tool like this one,
but thanks to [this article from Monica Dinculescu](https://meowni.ca/posts/2017-puppeteer-tests/)
for finally convincing me.
* Thanks to Mijakogi for [the outstanding work on Pyppeteer](https://github.com/miyakogi/pyppeteer/)
