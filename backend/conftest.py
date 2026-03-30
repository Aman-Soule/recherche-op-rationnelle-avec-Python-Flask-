"""
conftest.py
───────────
Configuration pytest : ajoute le dossier backend/ au sys.path
pour que les imports fonctionnent depuis tests/.
"""
import sys, os

sys.path.insert(0, os.path.dirname(__file__))
