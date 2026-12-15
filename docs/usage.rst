=====
Usage
=====

Install Chromium with ``python -m playwright install chromium``.

To use visualdiff in a project::

    import visualdiff

    try:
        assert not visualdiff.compare('https://example.com')
    finally:
        visualdiff.close()

The original ``visualdiff.vd`` and the documented ``visualdiff.difference``
remain available as deprecated compatibility entry points. Use
``visualdiff.compare`` instead.
