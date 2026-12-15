import visualdiff


def test_public_aliases():
    assert visualdiff.compare is visualdiff.vd
    assert visualdiff.difference is visualdiff.vd
    assert visualdiff.close == visualdiff.vd.close


def test_public_version():
    assert visualdiff.__version__ == '1.0.0'


def test_aliases_preserve_relative_master_path(monkeypatch):
    from pathlib import Path

    calls = []

    async def compare(url, master_path, **kwargs):
        calls.append(master_path)
        return None

    monkeypatch.setattr(visualdiff.vd.vd, 'compare', compare)
    for entry_point in (visualdiff.vd, visualdiff.compare, visualdiff.difference):
        assert entry_point('https://example.com', 'master.png') is None
    assert calls == [Path(__file__).resolve().parent / 'master.png'] * 3
