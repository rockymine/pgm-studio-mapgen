#!/usr/bin/env python3
"""Fairwind at its full size. The plan is `fairwind.py`."""
import os

from fairwind import build

build(os.path.dirname(os.path.abspath(__file__)), 1)
