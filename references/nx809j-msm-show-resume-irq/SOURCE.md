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

## Lifecycle references reviewed / Referências de ciclo de vida consultadas

- [Linux v6.12 tracepoint header](https://github.com/torvalds/linux/blob/v6.12/include/linux/tracepoint.h), GPL-2.0-only, Git blob `93a9f3070b481a7f30535d8f9eb5cb5f8f0ba88b006`, SHA-256 `3fd991d4107e3cc5d1d78c63572ba82b44fb553790cb6fa7540068693093a515`. Reviewed at `/tmp/nx-v612-tracepoint.h` for unregister synchronization.
- [Linux v6.12 device core](https://github.com/torvalds/linux/blob/v6.12/drivers/base/core.c), GPL-2.0, Git blob `048ff98dbdfd846ae67729e46d7acc9cde546a70`, SHA-256 `b1e60062e15fb552d4a65f59280c8adf872d9dfa1cbee2a6967bc7b7f2e0f762`. Reviewed at `/tmp/nx-v612-core.c` for class device destruction.
- [Kernel tracepoint documentation](https://docs.kernel.org/6.12/trace/tracepoints.html), v6.12 source [tracepoints.rst](https://github.com/torvalds/linux/blob/v6.12/Documentation/trace/tracepoints.rst), Git blob `decabcc77b567c9af7f0eace310f9efa57b063ca`, SHA-256 `c6fa34ffd134a232ed763b4daa2df004c67684425491a99d6fd8c1dc3dee911b`. Documentation reviewed at `/tmp/nx-v612-tracepoints.rst`; no file-level license header. No upstream files were copied into the candidate.
