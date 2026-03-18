#!/usr/bin/env python3
"""
Mini-OpenClaw CLI Entry Point
"""

import sys
import os
from pathlib import Path

# Ajouter le répertoire parent au PYTHONPATH
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

from src.cli import main

if __name__ == "__main__":
    main()