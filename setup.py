#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""The setup script."""
from pathlib import Path

from setuptools import setup, find_packages

with open('README.rst') as readme_file:
    readme = readme_file.read()

with open('HISTORY.rst') as history_file:
    history = history_file.read()


def get_version(path):
    ver_path = Path(path)
    main_ns = {}
    with open(ver_path) as ver_file:
        exec(ver_file.read(), main_ns)
    return main_ns['__version__']


version = get_version('visualdiff/version.py')
requirements = ['Pillow>=11.3', 'playwright>=1.43,<2', 'typing_extensions>=4.9']

setup(
    author="Dario Varotto",
    author_email='dario.varotto@gmail.com',
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: Developers',
        'License :: OSI Approved :: MIT License',
        'Natural Language :: English',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
        'Programming Language :: Python :: 3.13',
    ],
    description="Automate chrome browser render diffs for website testing",
    install_requires=requirements,
    license="MIT license",
    long_description=readme + '\n\n' + history,
    include_package_data=True,
    keywords='visualdiff',
    name='visualdiff',
    packages=find_packages(include=['visualdiff']),
    python_requires='>=3.11',
    url='https://github.com/dariosky/visualdiff',
    version=version,
    zip_safe=False,
)
