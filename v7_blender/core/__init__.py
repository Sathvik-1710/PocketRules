"""PocketRules v7_blender core package."""
import os
import sys

CORE_DIR = os.path.dirname(os.path.abspath(__file__))
V7_ROOT = os.path.dirname(CORE_DIR)
if CORE_DIR not in sys.path:
    sys.path.insert(0, CORE_DIR)
if V7_ROOT not in sys.path:
    sys.path.insert(0, V7_ROOT)
