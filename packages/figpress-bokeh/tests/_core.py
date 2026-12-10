# Generated from shared/tests/_core.py by scripts/sync_shared.py; edit the source, not this file.
"""Find a shared module's copy in this package, or its source when run from `shared/tests`."""

import importlib
import sys
from pathlib import Path


def core(name: str):
    """The module `_<name>` of the package this test is copied into; else `shared/<name>.py`."""
    here = Path(__file__).resolve()
    src = here.parents[1] / "src"
    if src.is_dir():
        pkg = next((p.name for p in src.iterdir() if (p / f"_{name}.py").is_file()), None)
        if pkg:
            return importlib.import_module(f"{pkg}._{name}")
    sys.path.insert(0, str(here.parents[1]))
    return importlib.import_module(name)
