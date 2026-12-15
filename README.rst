Visual diff tests for Python
============================

Automate chrome browser render diffs for website testing
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Featuring Playwright, headless Chromium and Python image diffing

Installation
------------

.. code:: bash

    pip install visualdiff
    python -m playwright install chromium

Usage
-----

Create your tests calling ``visualdiff.compare(url)``, this will drive a
headless Chrome session rendering the desired URL and comparing the
resulting image with an expected one.

The expectation are stored by default in a ``visualdiff_masters`` subfolder of
the current calling test script.

There are several additional options you can use, we'll see them in the
examples

Examples
--------

.. code:: python

    import visualdiff

    try:
        assert not visualdiff.compare('https://example.com')
    finally:
        visualdiff.close()

Upgrading from 0.3.x
--------------------

Version 1.0.0 requires Python 3.11+ and replaces Pyppeteer with Playwright.
Use ``visualdiff.compare()`` for synchronous comparisons. The legacy ``vd()``
and ``difference()`` names remain callable but emit a ``DeprecationWarning``
since 1.0.0. The asynchronous ``VisualDiff.compare()`` remains supported.
No removal version has been scheduled.
Install Chromium as shown above and review reference screenshots before
regenerating them. Common interception methods are supported, but
Pyppeteer-specific objects, exceptions and internals may differ.

Credits:
--------

-  It is a long time that I wanted a tool like this one, but thanks to
   `this article from Monica
   Dinculescu <https://meowni.ca/posts/2017-puppeteer-tests/>`__ for
   finally convincing me.
-  Thanks to Mijakogi for `the outstanding work on
   Pyppeteer <https://github.com/miyakogi/pyppeteer/>`__
