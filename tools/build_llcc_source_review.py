#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Build and compare llcc-qcom with source-generated kernel CRCs."""
import sys
from build_kernel_only_provider_review import main

if __name__ == "__main__":
    sys.argv[1:1] = ["--provider", "llcc-qcom"]
    main()
