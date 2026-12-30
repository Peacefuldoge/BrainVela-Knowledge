"""Compatibility alias for the BrainVela Knowledge module."""
import sys
from importlib import import_module

_module = import_module("brainvela_knowledge.cli")
sys.modules[__name__] = _module

if __name__ == "__main__":
    _module.main()
