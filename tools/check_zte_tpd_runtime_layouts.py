#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compare the selected zte_tpd layouts with authorized runtime kernel BTF."""
from check_runtime_btf_layouts import main

if __name__ == '__main__':
    raise SystemExit(main(default_types=('device', 'platform_device', 'miscdevice',
                                       'mutex', 'completion', 'input_dev',
                                       'work_struct', 'timer_list', 'delayed_work')))
