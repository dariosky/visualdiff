import logging

from visualdiff import compare, close

if __name__ == '__main__':
    logging.basicConfig()
    logging.getLogger('visualdiff').setLevel(logging.DEBUG)

    assert not compare('http://example.com')
