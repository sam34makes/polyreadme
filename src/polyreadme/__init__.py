"""polyreadme: find what a translated README got wrong."""

from .compare import Comparison, Finding, compare
from .markdown import Document, Fact, read

__version__ = "0.1.0"
__all__ = ["Comparison", "Document", "Fact", "Finding", "compare", "read"]
