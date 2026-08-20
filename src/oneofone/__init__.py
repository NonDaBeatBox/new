"""1of1 — the differentiation engine.

Finds what makes a business one of a kind, levels it up for the exact
people it serves, and tracks its progress in a living file.
"""

from .config import Settings
from .pipeline import Engine
from .schemas import BusinessIntake

__version__ = "0.1.0"
__all__ = ["Engine", "Settings", "BusinessIntake", "__version__"]
