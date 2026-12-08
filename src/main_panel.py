#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
CutFlow Studio v1.2.0 - Modular Development Entry Point
"""

import os
import sys

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from src.ui.panel_app import launch_cutflow_panel

if __name__ == "__main__":
    launch_cutflow_panel()
else:
    launch_cutflow_panel()
