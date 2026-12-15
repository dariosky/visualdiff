from PIL import Image
from visualdiff import compare, close

iphone_description = {
    'name': 'iPhone 5',
    'userAgent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 9_1 like Mac OS X) '
                 'AppleWebKit/601.1.46 (KHTML, like Gecko)'
                 ' Version/9.0 Mobile/13B143 Safari/601.1',
    'viewport': {
        'width': 320,
        'height': 568,
        'deviceScaleFactor': 2,
        'isMobile': True,
        'hasTouch': True,
        'isLandscape': False
    }
}


class TestEmulation:
    def test_iphone5(self, tmp_path):
        master = tmp_path / 'mobile.png'
        try:
            assert compare('data:text/html,<html><body>Mobile</body></html>',
                      master, emulate=iphone_description) is None
            with Image.open(master) as image:
                assert image.size == (640, 1136)
        finally:
            close()
