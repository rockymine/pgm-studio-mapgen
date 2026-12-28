#!/usr/bin/env python3
"""Fairwind Mini: the plan of Fairwind at half its lengths and heights."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "outlook-fairwind"))
from fairwind import build  # noqa: E402

build(HERE, .5)
