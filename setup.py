#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""The setup script."""
from pathlib import Path

from setuptools import setup, find_packages

readme = Path(__file__).with_name('README.md').read_text(encoding='utf-8')


def get_version(path):
    ver_path = Path(path)
    main_ns = {}
    with open(ver_path) as ver_file:
        exec(ver_file.read(), main_ns)
    return main_ns['__version__']


version = get_version('visualdiff/version.py')
requirements = (Path(__file__).parent / 'requirements' / 'requirements.txt').read_text(encoding='utf-8').splitlines()

setup(
    author="Dario Varotto",
    author_email='dario.varotto@gmail.com',
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: Developers',
        'Natural Language :: English',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
        'Programming Language :: Python :: 3.13',
    ],
    description="Automate chrome browser render diffs for website testing",
    install_requires=requirements,
    license="MIT",
    long_description=readme,
    long_description_content_type='text/markdown',
    include_package_data=True,
    keywords='visualdiff',
    name='visualdiff',
    packages=find_packages(include=['visualdiff']),
    python_requires='>=3.11',
    url='https://github.com/dariosky/visualdiff',
    version=version,
    zip_safe=False,
)
