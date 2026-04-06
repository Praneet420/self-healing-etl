# Package initializer for plugins

"""
plugins/__init__.py
Light-weight plug-in loader for the Self-Healing-ETL project.

Any folder inside `plugins/` that contains a valid Python module
(e.g. plugins/my_detector/main.py) can be hot-loaded at runtime.

Author : Praneet Patnaik
"""

from importlib import import_module, reload
from pathlib import Path
import sys
import types

# Absolute path of the plugins directory
PLUGIN_ROOT = Path(__file__).resolve().parent


def _module_name(plugin_name: str, entry_file: str) -> str:
    """
    Build a fully-qualified import path for the plug-in’s entry file.
    E.g.  plugin_name='my_detector', entry_file='main'
          → 'plugins.my_detector.main'
    """
    return f"plugins.{plugin_name}.{entry_file}"


def load_plugin(plugin_name: str, entry_file: str = "main") -> types.ModuleType:
    """
    Import (or reload) a plug-in and return the module object.

    Parameters
    ----------
    plugin_name : str
        Folder name inside `plugins/`
    entry_file : str, optional
        Python file (without .py) inside that folder to import, by default 'main'

    Returns
    -------
    types.ModuleType
        The imported (or reloaded) module.

    Raises
    ------
    FileNotFoundError
        If the requested plug-in or entry file does not exist.
    """

    plugin_dir = PLUGIN_ROOT / plugin_name
    if not plugin_dir.is_dir():
        raise FileNotFoundError(f"Plug-in folder '{plugin_name}' not found in {PLUGIN_ROOT}")

    fq_mod = _module_name(plugin_name, entry_file)

    # Make sure Python can see the top-level 'plugins' package during runtime execution (VS Code, Jupyter etc.)
    if str(PLUGIN_ROOT.parent) not in sys.path:
        sys.path.append(str(PLUGIN_ROOT.parent))

    try:
        if fq_mod in sys.modules:
            # Hot-reload → pick up code changes without restarting demo.py
            return reload(sys.modules[fq_mod])
        return import_module(fq_mod)
    except ModuleNotFoundError as exc:
        raise FileNotFoundError(
            f"Entry file '{entry_file}.py' not found inside plug-in '{plugin_name}'."
        ) from exc
