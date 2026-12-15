from pathlib import Path
import warnings

import pytest

import visualdiff


def test_public_version():
    from visualdiff.version import __version__
    assert visualdiff.__version__ == __version__


def test_legacy_browser_access():
    assert visualdiff.vd.vd is visualdiff.compare.vd


@pytest.mark.parametrize('name', ['compare', 'vd', 'difference'])
@pytest.mark.parametrize('master_path', [None, 'master.png'])
def test_public_entry_points(monkeypatch, name, master_path):
    calls = []

    async def compare(url, master_path, **kwargs):
        calls.append((master_path, kwargs))
        return None

    monkeypatch.setattr(visualdiff.compare.vd, 'compare', compare)
    entry_point = getattr(visualdiff, name)
    url = 'https://example.com'
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always', DeprecationWarning)
        assert entry_point(url, master_path, width=320) is None
    own_warnings = [w for w in caught if 'visualdiff.compare() instead' in str(w.message)]
    if name == 'compare':
        assert not own_warnings
    else:
        assert len(own_warnings) == 1
        assert own_warnings[0].category is DeprecationWarning
        assert Path(own_warnings[0].filename).resolve() == Path(__file__).resolve()
    expected = master_path or 'visualdiff_masters/https___example_com.png'
    assert calls[0][0] == Path(__file__).resolve().parent / expected
    assert calls[0][1]['width'] == 320


def test_deprecation_metadata():
    assert visualdiff.difference.__deprecated__
    assert visualdiff.vd.__call__.__deprecated__
