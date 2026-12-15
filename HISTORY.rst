=======
History
=======

1.0.0 (unreleased)
------------------

* Replace Pyppeteer with Playwright and its managed Chromium.
* Require Python 3.11 or newer; install Chromium with
  ``python -m playwright install chromium``.
* Make ``compare()`` the canonical synchronous entry point. Preserve
  ``vd()`` and ``difference()`` as deprecated compatibility entry points;
  both emit ``DeprecationWarning``. Retain asynchronous ``VisualDiff.compare()``.
* Provide explicit browser cleanup via ``close()``.
* Existing reference screenshots may need regeneration because browser
  rendering has changed. Review differences before accepting new baselines.
* Common request callback operations are supported by an adapter, but
  Pyppeteer-specific internals, browser objects and exception types may differ.
* Modernize packaging, CI and dependency maintenance.

0.3.0 (2018-05-12)
------------------

* Disable CSS animation, allow screenshot delay
* If save_differences==True the diff file will contain an highlighted diff-rect

0.2.3 (2018-04-11)
------------------

* First version in Continuous Integration

0.2.0 (2018-04-06)
------------------

* Beta version, things should work

0.1.0 (2018-02-18)
------------------

* First release on PyPI.
