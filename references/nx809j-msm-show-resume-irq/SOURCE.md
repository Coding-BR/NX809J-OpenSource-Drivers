# msm_show_resume_irq · Fontes / Sources

## Base utilizada / Base used

- [Realme Qualcomm GIC driver](https://github.com/realme-kernel-opensource/realme_GT7pro-AndroidB-kernel-source/blob/c541ad761d9881c3f17b0e66ff404b74aaa4dd1e/drivers/irqchip/msm_show_resume_irq.c), revision `c541ad761d9881c3f17b0e66ff404b74aaa4dd1e`, GPL-2.0-only, SHA-256 `c475dae5b0f1662e92ef935c685698f22e0443906015e1e42e67f67fa2a70c2f`. Local [source](../nx809j-realme-source-review/msm_show_resume_irq.c). The GIC portion is based on this source.
- The local stock module, SHA-256 `659c66d1b9af6a699b1ac49fb7320d68c1c999222b578a3b6d98733637384058`, supplied the vendor event behavior. [Ghidra review](../../validation/msm-show-resume-irq-ghidra-review.json). As decisões foram verificadas por emulação ARM64.

## Kernel local / Local kernel

The following files come from `kernel_platform/common/` in the local NX809J Android 16 kernel archive. The build uses a copy at `KERNEL_SOURCE`. The archive has no Git revision established here. Os hashes identificam os arquivos utilizados.

| Path | License | SHA-256 |
|---|---|---|
| `drivers/android/binder_internal.h` | GPL-2.0 | `d174beebdf9073dd83e18f3ab5dada499794d235d6cec40655fdf7427d6ca9c9` |
| `include/linux/cgroup-defs.h` | GPL-2.0 | `63ceb545f0953664adf149bdf056f3ff9276a36d8529dbdfb5ed848fc868ed72` |
| `include/linux/sched.h` | GPL-2.0 | `a724699d801a7c2d05b33818a1c95b041bf867392b498cee4c11c6685e0635a9` |
| `include/linux/cred.h` | GPL-2.0-or-later | `48727ea6f978f3ebe1c61f9a1873d2d1f1da92eb3416e1ccbd749a162a5881f0` |
| `kernel/cgroup/legacy_freezer.c` | LGPL-2.1 (file header) | `0f473c32b677f9f3593010c5e3b5f76802b7b603f36f5a65d3235d62608c549c` |
| `include/linux/tracepoint.h` | GPL-2.0-only | `428bb5818c7a641aeb4f5f2b45eb204ea208e54402004a5d7a0e9018e643a3de` |
| `kernel/tracepoint.c` | GPL-2.0-or-later | `11bceb207ab5a0c67a369c8f723187ffa25446fed8ab20d1e51f479e472c972d` |

## Additional reference / Referência adicional

[Linux v6.12 legacy freezer](https://github.com/torvalds/linux/blob/v6.12/kernel/cgroup/legacy_freezer.c), tag `v6.12`, Git blob `074653f964c1d058f1dcc60dc395d77272a5ad04`, SHA-256 `373aed1343b96f57eb739b98e1ecf35d0f6847b546956c07b60d3bedb77bfab4`, LGPL-2.1 per header. Reviewed at `/tmp/nx-linux-v612-legacy-freezer.c`; the candidate uses the local kernel layout.
