#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compatibility entry point for the ZLOG exception source diagnostic."""
import os
from pathlib import Path
import sys

if __name__ == "__main__":
    script = Path(__file__).resolve().with_name("build_source_diagnostic.py")
    os.execv(sys.executable, [sys.executable, str(script), "--module", "zlog_exception", *sys.argv[1:]])
