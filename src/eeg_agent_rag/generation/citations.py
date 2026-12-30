"""Compatibility alias for the BrainVela Knowledge module."""
import sys
from importlib import import_module

_module = import_module("brainvela_knowledge.generation.citations")
sys.modules[__name__] = _module
