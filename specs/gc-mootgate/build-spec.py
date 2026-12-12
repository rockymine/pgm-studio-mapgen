#!/usr/bin/env python3
"""Writes this goal-check board's layout and intent: `specs/goal-boards.py` states it and its expected verdicts."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = importlib.util.spec_from_file_location("goal_boards", os.path.join(os.path.dirname(HERE), "goal-boards.py"))
BOARDS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BOARDS)
BOARDS.write(os.path.basename(HERE), HERE)
