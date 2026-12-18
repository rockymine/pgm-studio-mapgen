#!/usr/bin/env python3
"""Writes this breaking board's layout, intent and refinement: `specs/break-boards.py` says what it carries."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = importlib.util.spec_from_file_location("break_boards", os.path.join(os.path.dirname(HERE), "break-boards.py"))
BOARDS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BOARDS)
BOARDS.write(os.path.basename(HERE), HERE)
