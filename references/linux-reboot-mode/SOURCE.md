# Linux reboot-mode references

Both files were fetched from Linux stable v6.12.23 and compared byte for byte with the prepared kernel tree.

| Local file | Source | License | Git blob |
|---|---|---|---|
| `reboot-mode.c` | [drivers/power/reset/reboot-mode.c](https://github.com/gregkh/linux/blob/v6.12.23/drivers/power/reset/reboot-mode.c) | GPL-2.0-or-later | `b4076b10b89376a71ff6f6c3ba807b20e673de86` |
| `reboot-mode.h` | [include/linux/reboot-mode.h](https://github.com/gregkh/linux/blob/v6.12.23/include/linux/reboot-mode.h) | GPL-2.0 | `4a2abb38d1d612ec0fdf05eb18c98b210f631b7f` |

SHA-256

- `reboot-mode.c` — `7a7fe42e7fd752315f60f12c8191ed187689d52d8aa63643fc65e5a2f2e2ba3c`
- `reboot-mode.h` — `70802cf00ff3db8f7ad75991e2027fef3ba21fd84e739a423642207e761eaaa5`

The candidate in [drivers/reboot_mode](../../drivers/reboot_mode/) preserves the implementation and adds Coding-BR module metadata. The header copy under the host tests is used to compile those tests.
