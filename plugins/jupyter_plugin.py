"""
jupyter_plugin.py
Allows dynamic import of ETL layers into a notebook for isolated testing.

Example: test fallback_manager inside notebook.

Author: Praneet Patnaik
"""

import importlib

def load_module(path: str, module_name: str):
    """
    Dynamically imports a module given its path.
    """
    import sys
    import os
    sys.path.append(os.path.abspath(path))
    return importlib.import_module(module_name)
