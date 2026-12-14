"""Init data"""

from __future__ import annotations

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("MolecularDockingKit")
except PackageNotFoundError:
    # Source checkouts do not necessarily have distribution metadata.
    __version__ = "0.0.1"
