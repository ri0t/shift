# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

# -- Project information -----------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#project-information

from shift.scm_version import version
import sys

#import shift

#print(dir(shift))
from pathlib import Path

sys.path.insert(0, str(Path('..', '..', 'shift').resolve()))

print(sys.path)
project = 'shift'
copyright = '2025, riot'
author = 'riot'

# -- General configuration ---------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#general-configuration
extensions = [
    'sphinx.ext.autodoc',
    'sphinx_autodoc_annotation',
    'sphinx.ext.doctest',
    'sphinx.ext.autosummary',
    # 'sphinx.ext.intersphinx',
    # 'sphinx.ext.todo',
    # 'sphinx.ext.coverage',
    # 'sphinx.ext.graphviz',
    # #    'sphinx.ext.mathjax',
    # 'sphinx.ext.ifconfig',
    # 'sphinx_git',
    # 'sphinx.ext.viewcode',
    # 'sphinx_issues',
    # 'sphinxcontrib.nwdiag',
    # 'sphinxcontrib.rackdiag',
    # 'sphinxcontrib.packetdiag',
    # 'sphinxcontrib.seqdiag',
    #'sphinxcontrib.actdiag',
    #'sphinxcontrib.spelling',
    #'sphinx_click.ext',
    #'sphinxcontrib.bibtex'
]

templates_path = ['_templates']
exclude_patterns = []

autosummary_generate = True  # Turn on sphinx.ext.autosummary

# -- Options for HTML output -------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#options-for-html-output

html_theme = 'sphinx_rtd_theme'
html_static_path = ['_static']

def setup(app):
    import pkgutil, shift
    for _, name, _ in pkgutil.iter_modules(shift.__path__):
        __import__(f"{shift.__name__}.{name}")


import os, sys, importlib, pkgutil
print("PYTHONPATH:", os.environ.get("PYTHONPATH"))
print("sys.executable:", sys.executable)
print("sys.path:", sys.path[:5])
try:
    import shift
    print("package.__file__:", getattr(shift, "__file__", None))
    print("package members:", [m for m in dir(shift) if not m.startswith("_")])
except Exception as e:
    print("import package failed:", e)